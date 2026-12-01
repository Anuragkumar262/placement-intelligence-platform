"""
Script to manage T&P Administrator accounts.
Usage:
    python scripts/manage_admin.py --list
    python scripts/manage_admin.py --promote <email> [--role tnp|admin]
    python scripts/manage_admin.py --create <email> <password> [--role tnp|admin]
"""

import sys
import os
import argparse

# Add parent directory to sys.path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app import models, utils

def list_users():
    db = SessionLocal()
    try:
        users = db.query(models.User).order_by(models.User.id).all()
        print(f"\n{'ID':<5} {'Email':<35} {'Role':<15} {'Created At'}")
        print("-" * 75)
        for u in users:
            print(f"{u.id:<5} {u.email:<35} {u.role:<15} {str(u.created_at)}")
        print(f"\nTotal users: {len(users)}\n")
    finally:
        db.close()

def promote_user(email: str, role: str):
    db = SessionLocal()
    try:
        clean_email = email.strip()
        user = db.query(models.User).filter(models.User.email == clean_email).first()
        if not user:
            print(f"[!] Error: No user found with email '{clean_email}'.")
            return False

        old_role = user.role
        user.role = role
        db.commit()
        print(f"[+] Success: User '{clean_email}' promoted from '{old_role}' to '{role}'.")
        return True
    finally:
        db.close()

def create_admin(email: str, password: str, role: str):
    db = SessionLocal()
    try:
        clean_email = email.strip()
        existing = db.query(models.User).filter(models.User.email == clean_email).first()
        if existing:
            print(f"[!] User with email '{clean_email}' already exists with role '{existing.role}'.")
            print(f"    To change their role to '{role}', run: python scripts/manage_admin.py --promote {clean_email} --role {role}")
            return False

        hashed = utils.hash_password(password)
        new_user = models.User(
            email=clean_email,
            password_hash=hashed,
            role=role
        )
        db.add(new_user)
        db.commit()
        print(f"[+] Success: Created new admin user '{clean_email}' with role '{role}'.")
        return True
    finally:
        db.close()

def main():
    parser = argparse.ArgumentParser(description="Manage T&P Admin accounts in Placement Intelligence Platform.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true", help="List all users and their roles")
    group.add_argument("--promote", type=str, metavar="EMAIL", help="Promote existing user to admin/tnp")
    group.add_argument("--create", nargs=2, metavar=("EMAIL", "PASSWORD"), help="Create new admin/tnp user")
    
    parser.add_argument("--role", type=str, default="tnp", choices=["tnp", "admin"], help="Role to assign (default: tnp)")

    args = parser.parse_args()

    if args.list:
        list_users()
    elif args.promote:
        promote_user(args.promote, args.role)
    elif args.create:
        create_admin(args.create[0], args.create[1], args.role)

if __name__ == "__main__":
    main()
