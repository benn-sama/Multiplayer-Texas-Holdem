from fastapi import APIRouter, Depends, HTTPException, Body, status
from sqlalchemy.orm import Session
from typing import Annotated
from pydantic import BaseModel
from sqlalchemy import insert

from models.users import Users
from security.auth import hash_password
from engine import engine

class UserCreate(BaseModel):
    username: str
    password: str

router = APIRouter(prefix="/create-user", tags=["register"])

@router.post("/register")
def create_user(form_data: UserCreate):
  username = form_data.username
  password  = form_data.password

  if not username or len(username) > 12:
     raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Invalid username"
     )
  
  if not password or len(password) < 6:
      raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Invalid password"
     )
  
  # create session of engine and insert new user with password
  with Session(engine) as session:
     try:
      hashed_pass = hash_password(password)

      stmt = insert(Users).values(username=username, password=hashed_pass, role="player")
      result = session.execute(stmt)
      session.commit()
     except Exception as e:
        session.rollback()
        raise e
  
  return {"success": "True"}