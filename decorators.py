from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt


def role_required(required_role: str):
    """
    Decorator factory that creates a decorator to check for a specific role.

    Args:
        required_role: The role required ('employer' or 'applicant')

    Returns:
        Decorator function that verifies JWT and role
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            # Verify JWT is present and valid
            verify_jwt_in_request()

            # Get the identity and claims from the JWT
            current_user_id = get_jwt_identity()
            claims = get_jwt()
            user_role = claims.get('role')

            # Check if user has the required role
            if user_role != required_role:
                return jsonify({
                    'error': 'Access denied',
                    'message': f'This endpoint requires {required_role} role'
                }), 403

            # Attach user_id to kwargs for convenience
            kwargs['current_user_id'] = current_user_id
            return fn(*args, **kwargs)
        return wrapper
    return decorator


# Pre-built decorators for common roles
employer_required = role_required('employer')
applicant_required = role_required('applicant')


def get_current_user_id():
    """Helper to get current user ID from JWT."""
    verify_jwt_in_request()
    return get_jwt_identity()


def get_current_user_role():
    """Helper to get current user role from JWT."""
    verify_jwt_in_request()
    claims = get_jwt()
    return claims.get('role')