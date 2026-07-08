"""
Creates two test users directly in the database for local testing.
Run from the src/ directory: python create_test_users.py
"""

from db import SessionLocal
from models.users import Users
from security.auth import hash_password


def create_user(db, username: str, password: str, role: str) -> Users:
    user = Users(username=username, password=hash_password(password), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def main():
    db = SessionLocal()
    try:
        user1 = create_user(db, username="alice", password="password123", role="player")
        user2 = create_user(db, username="bob",   password="password123", role="player")
        print(f"Created user: id={user1.id} username={user1.username}")
        print(f"Created user: id={user2.id} username={user2.username}")
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    main()