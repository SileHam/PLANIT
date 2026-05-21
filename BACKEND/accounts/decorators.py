from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def role_required(*roles):
    """Autorise uniquement les utilisateurs ayant l'un des rôles fournis."""

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.user.is_authenticated and (
                request.user.role in roles
                or ("admin" in roles and request.user.est_admin_role())
                or request.user.is_superuser
            ):
                return view_func(request, *args, **kwargs)
            messages.error(request, "Vous n'avez pas les droits necessaires.")
            return redirect("events:index")

        return _wrapped_view

    return decorator
