import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from app.core.database import SessionLocal
from app.models.audit import AuditLog
from app.core.context import get_tenant_id

class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception as e:
            status_code = 500
            raise e
        finally:
            process_time = time.time() - start_time
            
            # Extract tenant_id from context (set by TenantMiddleware)
            tenant_id = get_tenant_id()
            
            # Extract user_id if available (e.g. from request state set by auth dependency, though tough in middleware)
            # For now, we'll leave user_id null or extract from token manually if critical. 
            # Ideally, audit logging happens *after* auth, but middleware runs around it.
            # We can inspect request.user if AuthenticationMiddleware is compliant.
            user_id = None
            # if hasattr(request, "user") and hasattr(request.user, "id"):
            #      user_id = request.user.id
            
            # Log to database
            # We use a separate session to ensure logging works even if the main transaction fails
            try:
                db = SessionLocal()
                audit_log = AuditLog(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    method=request.method,
                    url=str(request.url),
                    status_code=status_code,
                    process_time=process_time,
                    ip_address=request.client.host if request.client else None,
                    user_agent=request.headers.get("user-agent")
                )
                db.add(audit_log)
                db.commit()
                db.close()
            except Exception as log_exc:
                # Fallback logging if DB write fails, to avoid breaking the request
                print(f"Failed to write audit log: {log_exc}")

        return response
