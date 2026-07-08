from bcrypt import hashpw
import bcrypt
from db import SessionLocal
from models.users import Users


# --- Mock user data ---
MOCK_USERS = [
    {"username": "admin", "password": "adminpass123", "role": "admin"},
    {"username": "alice", "password": "alicepass123", "role": "user"},
    {"username": "bob", "password": "bobpass123", "role": "user"},
    {"username": "charlie", "password": "charliepass123", "role": "user"},
]


def seed_users():
    db = SessionLocal()

    try:
        # Avoid duplicate seeding
        existing = db.query(Users).count()
        if existing > 0:
            print(f"Skipping seed: {existing} user(s) already exist in the database.")
            return

        users = [
            Users(
                username=u["username"],
                password=hashpw(u["password"].encode(), bcrypt.gensalt()),
                role=u["role"],
            )
            for u in MOCK_USERS
        ]

        db.add_all(users)
        db.commit()
        print(f"Seeded {len(users)} mock users successfully.")

    except Exception as e:
        db.rollback()
        print(f"Seeding failed, rolling back: {e}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_users()
