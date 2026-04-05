import sys
import os
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.core.security import hash_password
from app.models import Role, Permission, RolePermission, User
from app.utils.id import generate_id
from app.values.seed import PERMISSIONS, ROLE_PERMISSIONS

def seed():
    db: Session = SessionLocal()

    try:
        print("Seeding roles...")
        roles: dict[str, Role] = {}
        for role_name in ROLE_PERMISSIONS.keys():
            role = Role(id=generate_id(), name=role_name)
            db.add(role)
            roles[role_name] = role
        db.flush()

        print("Seeding permissions...")
        perms: dict[str, Permission] = {}
        for perm_name, perm_desc in PERMISSIONS:
            perm = Permission(
                id=generate_id(),
                name=perm_name,
                description=perm_desc
            )
            db.add(perm)
            perms[perm_name] = perm
        db.flush()

        print("Seeding role-permission mappings...")
        for role_name, perm_names in ROLE_PERMISSIONS.items():
            for perm_name in perm_names:
                rp = RolePermission(
                    role_id=roles[role_name].id,
                    permission_id=perms[perm_name].id,
                )
                db.add(rp)
        db.flush()

        print("Creating sample users...")
        sample_users = [
            {
                "name": "Admin User",
                "email": "admin@fintech.com",
                "password": "T42#@fwDER3",
                "role": "Admin",
            },
            {
                "name": "Alice Analyst",
                "email": "alice@fintech.com",
                "password": "@efWe3KT42f",
                "role": "Analyst",
            },
            {
                "name": "Victor Viewer",
                "email": "victor@fintech.com",
                "password": "5FqFE232nVg",
                "role": "Viewer",
            },
        ]

        for u in sample_users:
            user = User(
                id=generate_id(),
                name=u["name"],
                email=u["email"],
                password_hash=hash_password(u["password"]),
                role_id=roles[u["role"]].id,
                is_active=True,
            )
            db.add(user)
            print(f"Created {u['role']}: {u['email']} / {u['password']}")

        db.commit()
        print("\n Seed completed successfully!")

    except Exception as e:
        db.rollback()
        print(f"Seed failed: {e}")
        raise

    finally:
        db.close()

    
if __name__ == "__main__":
    seed()