from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from pydantic import BaseModel

from db import get_db
from models.friends import Friends
from models.users import Users
from serverconn.server import sio, online_users

router = APIRouter(prefix="/friends", tags=["friends"])

class FriendRequestBody(BaseModel):
    from_user_id: int
    to_user_id: int


class FriendActionBody(BaseModel):
    request_id: int



def get_friendship(db: Session, user1_id: int, user2_id: int) -> Friends | None:
    return db.query(Friends).filter(
        or_(
            and_(Friends.user_1 == user1_id, Friends.user_2 == user2_id),
            and_(Friends.user_1 == user2_id, Friends.user_2 == user1_id),
        )
    ).first()


def are_confirmed_friends(db: Session, user1_id: int, user2_id: int) -> bool:
    row = get_friendship(db, user1_id, user2_id)
    return row is not None and row.friend_confirmation is True


@router.post("/request", status_code=status.HTTP_201_CREATED)
async def send_friend_request(body: FriendRequestBody, db: Session = Depends(get_db)):
    """Send a friend request. Pushes a `friend_request` event to the recipient if online."""
    if body.from_user_id == body.to_user_id:
        raise HTTPException(status_code=400, detail="Cannot add yourself as a friend.")

    sender = db.query(Users).filter(Users.id == body.from_user_id).first()
    receiver = db.query(Users).filter(Users.id == body.to_user_id).first()
    if not sender:
        raise HTTPException(status_code=404, detail=f"User {body.from_user_id} not found.")
    if not receiver:
        raise HTTPException(status_code=404, detail=f"User {body.to_user_id} not found.")

    existing = get_friendship(db, body.from_user_id, body.to_user_id)
    if existing:
        raise HTTPException(status_code=409, detail="Friend request already exists.")

    new_request = Friends(
        user_1=body.from_user_id,
        user_2=body.to_user_id,
        friend_confirmation=False,
    )
    db.add(new_request)
    db.commit()
    db.refresh(new_request)

    target_sid = online_users.get(body.to_user_id)
    if target_sid:
        await sio.emit(
            "friend_request",
            {
                "request_id": new_request.id,
                "from_user_id": sender.id,
                "from_username": sender.username,
            },
            to=target_sid,
        )

    return {"message": "Friend request sent.", "request_id": new_request.id}


@router.post("/accept", status_code=status.HTTP_200_OK)
async def accept_friend_request(body: FriendActionBody, db: Session = Depends(get_db)):
    """Accept a pending friend request. Pushes a `friend_request_accepted` event to the original sender if online."""
    request = db.query(Friends).filter(Friends.id == body.request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Friend request not found.")
    if request.friend_confirmation:
        raise HTTPException(status_code=409, detail="Already friends.")

    request.friend_confirmation = True
    db.commit()

    accepter = db.query(Users).filter(Users.id == request.user_2).first()
    sender_sid = online_users.get(request.user_1)
    if sender_sid and accepter:
        await sio.emit(
            "friend_request_accepted",
            {
                "friendship_id": request.id,
                "user_id": accepter.id,
                "username": accepter.username,
                "online": request.user_2 in online_users,
            },
            to=sender_sid,
        )

    return {"message": "Friend request accepted."}


@router.post("/decline", status_code=status.HTTP_200_OK)
async def decline_friend_request(body: FriendActionBody, db: Session = Depends(get_db)):
    """Decline / remove a friend request or friendship."""
    request = db.query(Friends).filter(Friends.id == body.request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Friend request not found.")

    other_user_id = request.user_1   # the original sender
    was_confirmed = request.friend_confirmation

    db.delete(request)
    db.commit()

    if was_confirmed:
        other_sid = online_users.get(other_user_id)
        if other_sid:
            await sio.emit(
                "friend_removed",
                {"user_id": other_user_id, "friendship_id": body.request_id},
                to=other_sid,
            )

    return {"message": "Friend request declined / friendship removed."}

@router.get("/pending/{user_id}", status_code=status.HTTP_200_OK)
def get_pending_requests(user_id: int, db: Session = Depends(get_db)):
    rows = db.query(Friends).filter(
        Friends.user_2 == user_id,
        Friends.friend_confirmation == False,
    ).all()

    requests = []
    for row in rows:
        sender = db.query(Users).filter(Users.id == row.user_1).first()
        if sender:
            requests.append({
                "request_id": row.id,
                "from_user_id": sender.id,
                "from_username": sender.username,
            })
    return {"pending_requests": requests}


@router.get("/{user_id}", status_code=status.HTTP_200_OK)
def get_friends(user_id: int, db: Session = Depends(get_db)):
    rows = db.query(Friends).filter(
        Friends.friend_confirmation == True,
        or_(Friends.user_1 == user_id, Friends.user_2 == user_id),
    ).all()

    friends_list = []
    for row in rows:
        friend_id = row.user_2 if row.user_1 == user_id else row.user_1
        friend = db.query(Users).filter(Users.id == friend_id).first()
        if friend:
            friends_list.append({
                "user_id": friend.id,
                "username": friend.username,
                "role": friend.role,
                "online": friend_id in online_users,
                "friendship_id": row.id,
            })
    return {"friends": friends_list}