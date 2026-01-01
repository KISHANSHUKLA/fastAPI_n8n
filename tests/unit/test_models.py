from app.models.tenant import Tenant
from app.models.user import User

def test_tenant_user_relationship(db_session):
    # Create tenant
    tenant = Tenant(name="RelCorp", email="rel@example.com")
    db_session.add(tenant)
    db_session.commit()
    
    # Create user associated with tenant
    user = User(
        email="user@relcorp.com", 
        hashed_password="hash", 
        tenant_id=tenant.id
    )
    db_session.add(user)
    db_session.commit()
    
    # Verify relationship
    db_session.refresh(tenant)
    db_session.refresh(user)
    
    assert len(tenant.users) == 1
    assert tenant.users[0].email == "user@relcorp.com"
    assert user.tenant.name == "RelCorp"

def test_cascade_delete(db_session):
    # Create tenant and user
    tenant = Tenant(name="CascadeCorp", email="cascade@example.com")
    db_session.add(tenant)
    db_session.commit()
    
    user = User(email="del@cat.com", hashed_password="pw", tenant_id=tenant.id)
    db_session.add(user)
    db_session.commit()
    
    # Delete tenant
    db_session.delete(tenant)
    db_session.commit()
    
    # Verify user is deleted
    found_user = db_session.query(User).filter_by(email="del@cat.com").first()
    assert found_user is None
