import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.core.security import hash_password
from app.models.user import User
from app.models.tenant import Tenant
from app.core.tokens import create_access_token

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session() -> Generator:
    """
    Creates a fresh database session for a test.
    Rolls back transaction after test completes.
    """
    # Create tables
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        # Drop tables after test to ensure clean state
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session) -> Generator:
    """
    FastAPI TestClient with overridden database dependency.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
            
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def test_tenant(db_session):
    """Creates a test tenant."""
    tenant = Tenant(name="Test Corp", email="test@example.com")
    db_session.add(tenant)
    db_session.commit()
    db_session.refresh(tenant)
    return tenant

@pytest.fixture(scope="function")
def test_user(db_session, test_tenant):
    """Creates a test admin user."""
    user = User(
        email="admin@testcorp.com",
        hashed_password=hash_password("password123"),
        tenant_id=test_tenant.id,
        is_admin=True,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture(scope="function")
def auth_header(test_user):
    """Returns Authorization header for the test user."""
    access_token = create_access_token(
        data={
            "sub": test_user.email,
            "user_id": test_user.id,
            "tenant_id": test_user.tenant_id,
            "is_admin": test_user.is_admin
        }
    )
    return {"Authorization": f"Bearer {access_token}"}
