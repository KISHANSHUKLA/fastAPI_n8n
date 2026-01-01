from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.config import settings
from app.core.context import set_tenant_id, reset_tenant_id
from jose import jwt, JWTError


class TenantMiddleware(BaseHTTPMiddleware):
    """
    Middleware to extract tenant_id from the authorization header (JWT)
    and set it in the request context for multi-tenant isolation.
    """
    
    async def dispatch(self, request: Request, call_next):
        reset_tenant_id()
        
        # Extract token from Authorization header
        auth_header = request.headers.get("Authorization")
        tenant_id = None
        
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            try:
                # We decode without verifying signature first to get payload quickly
                # The actual signature verification happens in the auth dependency
                # But for safety in middleware, we should verify if possible, 
                # or rely on the fact that invalid tokens won't pass the router dependency anyway.
                # However, for query filtering to be safe, we should ideally verify.
                # Here we verify using the shared secret.
                payload = jwt.decode(
                    token, 
                    settings.SECRET_KEY, 
                    algorithms=[settings.ALGORITHM]
                )
                tenant_id = payload.get("tenant_id")
            except (JWTError, ValueError):
                # Invalid token, ignore (route handler will handle 401 if needed)
                pass
        
        if tenant_id:
            set_tenant_id(tenant_id)
            
        response = await call_next(request)
        return response
