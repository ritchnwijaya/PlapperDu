"""
Family cleanup services.

Keeps cleanup rules in one place so all delete paths (leave family, remove
member, delete profile) behave consistently.
"""

from __future__ import annotations

from typing import Iterable

from children.models import Child

from .models import Family, Membership


def _normalize_family_ids(families: Iterable[object]) -> set[int]:
    """
    Accept Family instances or raw IDs and return unique integer IDs.
    """
    family_ids: set[int] = set()
    for family in families:
        if family is None:
            continue
        family_id = getattr(family, "id", family)
        if family_id:
            family_ids.add(int(family_id))
    return family_ids


def cleanup_orphaned_families(families: Iterable[object]) -> list[int]:
    """
    Delete children + families for all families that have zero members.

    Returns the IDs that were deleted.
    """
    family_ids = _normalize_family_ids(families)
    if not family_ids:
        return []

    non_orphaned_ids = set(
        Membership.objects.filter(family_id__in=family_ids)
        .values_list("family_id", flat=True)
    )
    orphaned_ids = sorted(family_ids - non_orphaned_ids)
    if not orphaned_ids:
        return []

    # Explicit child cleanup first so the business rule is obvious in code.
    Child.objects.filter(family_id__in=orphaned_ids).delete()
    Family.objects.filter(id__in=orphaned_ids).delete()
    return orphaned_ids


def cleanup_orphaned_family(family: object) -> bool:
    """
    Convenience wrapper for a single family.
    """
    return bool(cleanup_orphaned_families([family]))

