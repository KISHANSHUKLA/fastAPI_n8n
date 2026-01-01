import sys
import os

# Add project root to python path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.append(project_root)

from sqlalchemy import create_engine
from app.core.config import settings
from app.core.database import Base
from app.main import app
from app.models import tenant, user

def run_migrations():
    print(f"Running migrations for environment: {settings.ENV}")
    print(f"Database URL: {settings.DATABASE_URL}")
    
    try:
        engine = create_engine(settings.DATABASE_URL)
        Base.metadata.create_all(bind=engine)
        print("Versions verified and tables created successfully.")
        
        # Seed Data
        from sqlalchemy.orm import sessionmaker
        from app.core.security import hash_password
        
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        # Check if tenant exists
        tenant_obj = db.query(tenant.Tenant).filter_by(email="admin@testcorp.com").first()
        if not tenant_obj:
            print("Seeding default tenant and admin user...")
            new_tenant = tenant.Tenant(name="Test Corp", email="admin@testcorp.com")
            db.add(new_tenant)
            db.commit()
            db.refresh(new_tenant)
            
            new_user = user.User(
                email="admin@testcorp.com",
                hashed_password=hash_password("adminpassword"),
                tenant_id=new_tenant.id,
                is_admin=True,
                is_active=True
            )
            db.add(new_user)
            db.commit()
            print("Seeded: admin@testcorp.com / adminpassword")
        else:
            print("Seed data already exists.")
            
        db.close()

    except Exception as e:
        print(f"Error running migrations: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_migrations()
