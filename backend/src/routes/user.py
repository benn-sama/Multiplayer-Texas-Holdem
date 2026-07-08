from fastapi import APIRouter, Depends, HTTPException, status, Query
from security.auth import require_valid_token
from sqlalchemy.orm import Session

from engine import engine
from models.users import Users

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/search")
def search_users(
    name: str = Query(..., min_length=1, description="Username to search for"),
    limit: int = Query(20, ge=1, le=100),
    _=Depends(require_valid_token),
):
    with Session(engine) as session:
        users = (
            session.query(Users)
            .filter(Users.username.ilike(f"%{name}%"))
            .limit(limit)
            .all()
        )
    return [{"id": u.id, "username": u.username} for u in users]

@router.get("/{user_id}")
def get_user(user_id: int, _=Depends(require_valid_token)):
    with Session(engine) as session:
        user = session.query(Users).filter(Users.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return {"id": user.id, "username": user.username}