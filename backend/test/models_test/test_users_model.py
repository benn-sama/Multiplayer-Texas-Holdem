from sqlalchemy.inspection import inspect
from sqlalchemy import Integer, String, LargeBinary

from models.users import Users


def col(model, name: str):
    mapper = inspect(model)
    assert name in mapper.columns, f"Missing column '{name}' on {model.__name__}"
    return mapper.columns[name]


# Verifies the Users model is mapped to the correct database table.
# Prevents ORM queries from pointing at the wrong table.
def test_users_tablename():
    assert Users.__tablename__ == "users"


# Ensures all required user columns exist.
# If authentication-related fields are missing,
# login and security logic will fail.
def test_users_columns_exist():
    mapper = inspect(Users)
    expected = {"id", "username", "password", "role"}
    actual = set(mapper.columns.keys())
    assert expected.issubset(actual), f"Users missing columns: {expected - actual}"


# Confirms the Users table has a non-null primary key.
# Required for user lookup, authentication, and relationships.
def test_users_id_primary_key_and_not_null():
    c = col(Users, "id")
    assert c.primary_key is True
    assert c.nullable is False
    assert isinstance(c.type, Integer)


# Ensures usernames are required and limited to 32 characters.
# This enforces consistency with UI and prevents oversized input.
def test_users_username_string_32_not_null():
    c = col(Users, "username")
    assert isinstance(c.type, String)
    assert c.type.length == 32, f"Expected username length 32, got {c.type.length}"
    assert c.nullable is False


# Verifies passwords are stored as binary data and required.
# This ensures we are storing hashed passwords, not plaintext.
def test_users_password_largebinary_not_null():
    c = col(Users, "password")
    assert isinstance(c.type, LargeBinary)
    assert c.nullable is False


# Confirms role is required and constrained in size.
# Prevents invalid or oversized role values that could break auth logic.
def test_users_role_string_8_not_null():
    c = col(Users, "role")
    assert isinstance(c.type, String)
    assert c.type.length == 8, f"Expected role length 8, got {c.type.length}"
    assert c.nullable is False
