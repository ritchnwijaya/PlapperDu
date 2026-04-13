from typing import Iterable, Optional
from datetime import date

from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_date
from rest_framework.exceptions import ValidationError

from .models import Child

# We now import Membership to check Family access
from families.models import Membership 

def ensure_child_access(user, child_id: int, allowed_roles: Optional[Iterable[str]] = None) -> Child:
    """
    Ensures the given user is a member of the Child's Family.
    Raises PermissionDenied if not in the family or role not allowed.
    """
    child = get_object_or_404(Child, pk=child_id)

    # 1. Security Check: Does the child belong to a family?
    if not child.family:
        # Edge case: Child exists but isn't linked to a family yet.
        # Usually implies data error or admin-only access.
        raise PermissionDenied("Dieses Kind ist keiner Familie zugeordnet.")

    # 2. Membership Check: Is the User in that Family?
    membership = Membership.objects.filter(user=user, family=child.family).first()
    
    if not membership:
        raise PermissionDenied("Kein Zugriff auf dieses Kind (Sie sind nicht in der Familie).")

    # 3. Role Check (Optional)
    if allowed_roles:
        # Handle cases where membership.role is a String OR a FamilyRole object
        user_role_val = membership.role
        
        # If role is a Foreign Key to FamilyRole, get the name. Otherwise use string value.
        if hasattr(user_role_val, 'name'):
            current_role_name = user_role_val.name
        else:
            current_role_name = str(user_role_val)

        allowed_set = set(allowed_roles)
        
        if current_role_name not in allowed_set:
            raise PermissionDenied(f"Keine Berechtigung. Benötigt: {allowed_roles}, Aktuell: {current_role_name}")

    return child


def build_languages_value(raw_languages) -> str:
    if isinstance(raw_languages, str):
        return raw_languages
    if isinstance(raw_languages, (list, tuple)):
        return ", ".join([str(item) for item in raw_languages if str(item).strip()])
    return ""


def parse_age_in_months(value) -> Optional[int]:
    try:
        number = int(value)
        if number < 0:
            raise ValidationError("ageInMonths darf nicht negativ sein.")
        return number
    except (TypeError, ValueError):
        return None


def parse_birthdate(value) -> Optional[date]:
    if isinstance(value, date):
        parsed = value
    elif isinstance(value, str):
        parsed = parse_date(value)
    else:
        parsed = None

    if not parsed:
        return None

    today = date.today()
    if parsed > today:
        return None

    return parsed


def calculate_age_in_months(birthdate: date) -> int:
    today = date.today()
    months = (today.year - birthdate.year) * 12
    months += today.month - birthdate.month
    if today.day < birthdate.day:
        months -= 1
    return max(months, 0)


