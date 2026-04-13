"""
Onboarding views.

The onboarding flow has three stages:
1. Parent onboarding  - Collect caregiver name and relationship.
2. Family setup       - Create or join a family (handled by family views).
3. Child onboarding   - Create the first child profile, auto-creating a
                        family if the user doesn't have one yet.

Each stage sets a completion flag on the User model so the frontend can
resume from the correct step after login.
"""

import logging
from typing import Any, Dict, List

from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db import transaction
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from children.models import Child
from families.models import Family, Membership, FamilyRole
from children.utils import (
    build_languages_value,
    ensure_child_access,
    parse_birthdate,
    calculate_age_in_months,
)

logger = logging.getLogger(__name__)
User = get_user_model()

# Dev-only in-memory snapshots of onboarding payloads (not persisted).
_ONBOARDING_SUBMISSIONS: List[Dict[str, Any]] = []
_PARENT_ONBOARDING_SUBMISSIONS: List[Dict[str, Any]] = []

# Fields required by the child onboarding endpoint.
_DEFAULT_REQUIRED_FIELDS = (
    "childName",
    "birthdate",
    "languages",
    "mainLanguage",
    "vocabCount",
)

def _has_word_combinations(payload: Dict[str, Any]) -> bool:
    """Return True if the payload indicates the child uses two-word sentences."""
    value = payload.get("twoWordSentences") or payload.get("two_word_sentences")
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    normalized = str(value or "").strip().lower()
    return normalized in {"yes", "ja", "true", "1"}

def _required_fields() -> List[str]:
    """Return the list of required fields for child onboarding (configurable via settings)."""
    fields = getattr(settings, "ONBOARDING_REQUIRED_FIELDS", _DEFAULT_REQUIRED_FIELDS)
    if isinstance(fields, str):
        parsed = [field.strip() for field in fields.split(",") if field.strip()]
        return parsed or list(_DEFAULT_REQUIRED_FIELDS)
    return list(fields)

def _is_blank(value: Any) -> bool:
    """Return True if value is None or a whitespace-only string."""
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    return False

def _build_status_payload(user: User) -> Dict[str, Any]:
    """Build the onboarding status response dict for the given user."""
    return {
        "has_completed_parent_onboarding": bool(getattr(user, "has_completed_parent_onboarding", False)),
        "has_completed_child_onboarding": bool(getattr(user, "has_completed_child_onboarding", False)),
        "parent_onboarding_completed_at": getattr(user, "parent_onboarding_completed_at", None),
        "child_onboarding_completed_at": getattr(user, "child_onboarding_completed_at", None),
        "has_family": user.families.exists(),
    }

class OnboardingStatusView(APIView):
    """
    Return the user's onboarding completion flags.

    GET /api/v1/onboarding/status/
    Used by the frontend to decide which onboarding step to show.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(_build_status_payload(request.user))

class ParentOnboardingView(APIView):
    """
    Submit parent/caregiver information (step 1 of onboarding).

    POST /api/v1/onboarding/parent/complete/
    Payload: { caregiverName, relationship }

    Persists full_name and role on the User and sets the
    has_completed_parent_onboarding flag.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        payload = request.data or {}
        if not isinstance(payload, dict):
            return Response({"error": "Payload must be a JSON object."}, status=status.HTTP_400_BAD_REQUEST)

        # Keep a local snapshot for debugging and support checks in development.
        submission = {
            "id": len(_PARENT_ONBOARDING_SUBMISSIONS) + 1,
            "received_at": timezone.now().isoformat(),
            "payload": payload,
            "user": request.user.pk,
        }
        _PARENT_ONBOARDING_SUBMISSIONS.append(submission)

        # Persist normalized caregiver fields and completion flags on the user.
        user = request.user
        fields_to_update = []
        full_name = payload.get("caregiverName") or payload.get("full_name") or payload.get("fullName")
        relationship = payload.get("relationship") or payload.get("role")

        if isinstance(full_name, str) and full_name.strip():
            user.full_name = full_name.strip()
            fields_to_update.append("full_name")

        if isinstance(relationship, str) and relationship.strip():
            user.role = relationship.strip()
            fields_to_update.append("role")

        if not user.has_completed_parent_onboarding:
            user.has_completed_parent_onboarding = True
            fields_to_update.append("has_completed_parent_onboarding")
        
        user.parent_onboarding_completed_at = timezone.now()
        fields_to_update.append("parent_onboarding_completed_at")
        
        if fields_to_update:
            user.save(update_fields=fields_to_update)

        return Response({
            "success": True, 
            "status": _build_status_payload(user)
        }, status=status.HTTP_200_OK)

class ChildOnboardingView(APIView):
    """
    Submit child profile data (step 3 of onboarding).

    POST /api/v1/onboarding/submit/
    Payload: { childName, birthdate, languages, mainLanguage, vocabCount,
               twoWordSentences?, family_id? }

    If the user has no family yet, one is auto-created and the user becomes
    Leader.  The child is linked to the resolved family and auto-set as the
    active child if it is the first one.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        payload = request.data or {}
        if not isinstance(payload, dict):
            return Response({"error": "Payload must be a JSON object."}, status=status.HTTP_400_BAD_REQUEST)

        required_fields = _required_fields()
        missing = [f for f in required_fields if f not in payload or _is_blank(payload[f])]
        if missing:
            return Response({"error": f"Missing required fields: {', '.join(missing)}"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            with transaction.atomic():
                # Resolve the family from payload first; otherwise use/create a fallback family.
                family_id = payload.get('family_id')
                user_family = None
                
                if family_id:
                    membership = Membership.objects.filter(user=request.user, family_id=family_id).first()
                    if membership:
                        user_family = membership.family
                
                if not user_family:
                    membership = Membership.objects.filter(user=request.user).first()
                    if membership:
                        user_family = membership.family
                    else:
                        user_family = Family.objects.create(name=f"{request.user.username}'s Family")

                        admin_role = FamilyRole.objects.get_default_admin_role()

                        membership = Membership.objects.create(
                            user=request.user,
                            family=user_family,
                            role=admin_role 
                        )

                # Create child profile with normalized onboarding fields.
                child_name = payload.get('childName') or payload.get('name') or "Kind"
                birthdate = parse_birthdate(payload.get('birthdate') or payload.get('date_of_birth'))
                if not birthdate:
                    return Response({"error": "Invalid birthdate."}, status=status.HTTP_400_BAD_REQUEST)
                age_in_months = calculate_age_in_months(birthdate)
                language_phase = "word_combinations" if _has_word_combinations(payload) else ""
                child = Child.objects.create(
                    name=child_name.strip(),
                    birthdate=birthdate,
                    age_in_months=age_in_months,
                    languages=build_languages_value(payload.get('languages', '')),
                    main_language=payload.get('mainLanguage') or payload.get('main_language'),
                    language_phase=language_phase,
                    family=user_family
                )

                # Auto-select the child when it is the first family child or no active child is set.
                if membership and (user_family.children.count() == 1 or not membership.current_child):
                    membership.current_child = child
                    membership.save()

                # Keep local submission history for development diagnostics.
                submission = {
                    "id": len(_ONBOARDING_SUBMISSIONS) + 1,
                    "received_at": timezone.now().isoformat(),
                    "payload": payload,
                    "user": request.user.pk,
                }
                _ONBOARDING_SUBMISSIONS.append(submission)
                
                user = request.user
                user.has_completed_child_onboarding = True
                user.child_onboarding_completed_at = timezone.now()
                user.save(update_fields=["has_completed_child_onboarding", "child_onboarding_completed_at"])

                return Response({
                    "success": True,
                    "status": _build_status_payload(user),
                    "child": {"id": child.id, "name": child.name},
                }, status=status.HTTP_201_CREATED)

        except Exception as exc:
            logger.exception("Onboarding error")
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)


