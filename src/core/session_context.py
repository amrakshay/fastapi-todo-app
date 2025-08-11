from contextvars import ContextVar, Token
from typing import Optional, Any
from starlette.middleware.base import BaseHTTPMiddleware

# Thread-safe context storage
session_context: ContextVar[dict] = ContextVar("session_context", default={})


def get_context_value(key: str) -> Any:
    """
    Get a specific value from the session context.
    
    Args:
        key: The context key to retrieve
        
    Returns:
        The value for the key, or None if not found
    """
    return session_context.get().get(key)


def set_context_value(key: str, value: Any) -> Token:
    """
    Set a specific value in the session context.
    
    Args:
        key: The context key to set
        value: The value to set
        
    Returns:
        Token for context reset
    """
    context = session_context.get().copy()  # Avoid modifying the default dict
    context[key] = value
    return session_context.set(context)


def reset_context(token: Token):
    """
    Reset the session context to a previous state.
    
    Args:
        token: The token returned by set_context_value
    """
    session_context.reset(token)


# Convenience functions for common context values
def get_tenant_id() -> Optional[str]:
    """Get the current tenant ID from context."""
    return get_context_value("tenant_id")


def set_tenant_id(tenant_id: str) -> Token:
    """Set the tenant ID in context."""
    return set_context_value("tenant_id", tenant_id)


def get_user_id() -> Optional[int]:
    """Get the current user ID from context."""
    return get_context_value("user_id")


def set_user_id(user_id: Optional[int]) -> Optional[Token]:
    """Set the user ID in context."""
    if user_id is not None:
        return set_context_value("user_id", user_id)
    return None


def get_user_role() -> Optional[str]:
    """Get the current user role from context."""
    return get_context_value("user_role")


def set_user_role(user_role: str) -> Optional[Token]:
    """Set the user role in context."""
    if user_role:
        return set_context_value("user_role", user_role)
    return None


def get_email() -> Optional[str]:
    """Get the current user email from context."""
    return get_context_value("email")


def set_email(email: str) -> Optional[Token]:
    """Set the user email in context."""
    if email:
        return set_context_value("email", email)
    return None


class SessionContextMiddleware(BaseHTTPMiddleware):
    """
    Middleware to extract request context and set session variables.
    
    Follows PAIG enterprise patterns for session context management.
    Extracts tenant_id, user_id, user_role, and email from headers.
    """
    
    async def dispatch(self, request, call_next):
        """
        Process request and set session context from headers.
        
        Args:
            request: The incoming HTTP request
            call_next: The next middleware/handler in the chain
            
        Returns:
            HTTP response
        """
        # Set up context tokens for cleanup
        context_tokens = []
        
        try:
            # Extract and set tenant ID (required)
            tenant_id = request.headers.get('x-tenant-id')
            if tenant_id:
                token = set_tenant_id(tenant_id)
                context_tokens.append(token)
            
            # Extract and set user ID (optional)
            user_id_header = request.headers.get('x-user-id')
            if user_id_header:
                try:
                    user_id = int(user_id_header)
                    token = set_user_id(user_id)
                    if token:
                        context_tokens.append(token)
                except ValueError:
                    pass  # Invalid user ID format, skip
            
            # Extract and set user role (optional)
            user_role = request.headers.get('x-user-role')
            if user_role:
                token = set_user_role(user_role)
                if token:
                    context_tokens.append(token)
            
            # Extract and set email (optional)
            email = request.headers.get('email')
            if email:
                token = set_email(email)
                if token:
                    context_tokens.append(token)
            
            # Process the request
            response = await call_next(request)
            return response
            
        except Exception as exception:
            raise exception
        finally:
            # Clean up context
            for token in reversed(context_tokens):  # Reset in reverse order
                reset_context(token) 