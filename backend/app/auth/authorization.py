from typing import Iterable, Sequence


def _extract_role_names(user) -> Iterable[str]:
    roles = getattr(user, "roles", None)
    if roles is None:
        return []

    names = []
    for r in roles:
        # role object may expose `name` attribute
        name = getattr(r, "name", None)
        if name:
            names.append(name)
    return names


def has_role(user, role_name: str) -> bool:
    """Return True if user has a role matching `role_name`."""
    return role_name in _extract_role_names(user)


def has_any_role(user, role_names: Sequence[str]) -> bool:
    """Return True if user has any role in `role_names`."""
    user_roles = set(_extract_role_names(user))
    for rn in role_names:
        if rn in user_roles:
            return True
    return False
