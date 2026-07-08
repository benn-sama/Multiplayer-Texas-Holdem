# libraries
from fastapi import Depends, HTTPException, APIRouter, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Annotated

# developer-created files
from models.users import Users
from security.auth import verify_password, create_access_token
from engine import engine

# prefixed router for authentication
# create the prefix route /auth
router = APIRouter(prefix="/auth", tags=["auth"])

# YOU STOPPED HERE. VERIFY UNDERNEATH IS CORRECT


# authenticates user and returns token
@router.post("/login")
def token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    if not form_data.username or len(form_data.username) > 32:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Invalid username"
        )
    if not form_data.password or len(form_data.password) > 128:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Invalid password"
        )

    # 1. fetch user by creating a session of engine
    with Session(engine) as session:
        user = session.query(Users).filter(Users.username == form_data.username).first()

    # 2. reject early if invalid
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    # 3. creates JWT payload
    token = create_access_token(user.id)

    # 4. return token
    return {"access_token": token, "token_type": "bearer"}
