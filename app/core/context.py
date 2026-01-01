from contextvars import ContextVar
from typing import Optional

# Context variable to store the current tenant ID
_tenant_id_ctx_var: ContextVar[Optional[int]] = ContextVar("tenant_id", default=None)


def get_tenant_id() -> Optional[int]:
    """Get content of tenant_id context variable"""
    return _tenant_id_ctx_var.get()


def set_tenant_id(tenant_id: int):
    """Set content of tenant_id context variable"""
    _tenant_id_ctx_var.set(tenant_id)


def reset_tenant_id():
    """Reset content of tenant_id context variable"""
    _tenant_id_ctx_var.set(None)
