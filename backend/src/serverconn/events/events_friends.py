from sqlalchemy import or_, and_
from sqlalchemy.orm import Session

from serverconn.server import sio, online_users
from db import SessionLocal
from models.friends import Friends
from models.message import Message


def _are_friends(db: Session, user1_id: int, user2_id: int) -> bool:
    row = db.query(Friends).filter(
        Friends.friend_confirmation == True,
        or_(
            and_(Friends.user_1 == user1_id, Friends.user_2 == user2_id),
            and_(Friends.user_1 == user2_id, Friends.user_2 == user1_id),
        ),
    ).first()
    return row is not None


@sio.on("private_message")
async def private_message(sid: str, data: dict):
    session = await sio.get_session(sid)
    sender_id: int | None = session.get("user_id") if session else None

    if sender_id is None:
        await sio.emit("error", {"message": "Not authenticated."}, to=sid)
        return

    to_user_id: int | None = data.get("to_user_id")
    content: str = (data.get("content") or "").strip()

    if not to_user_id or not content:
        await sio.emit(
            "error",
            {"message": "Payload must include 'to_user_id' and 'content'."},
            to=sid,
        )
        return

    if sender_id == to_user_id:
        await sio.emit("error", {"message": "Cannot message yourself."}, to=sid)
        return

    db = SessionLocal()
    try:
        if not _are_friends(db, sender_id, to_user_id):
            await sio.emit(
                "error",
                {"message": "You can only message confirmed friends."},
                to=sid,
            )
            return

        msg = Message(sender_id=sender_id, receiver_id=to_user_id, content=content)
        db.add(msg)
        db.commit()
        db.refresh(msg)

        payload = {
            "message_id": msg.id,
            "from_user_id": sender_id,
            "to_user_id": to_user_id,
            "content": content,
            "sent_at": msg.sent_at.isoformat(),
        }

        receiver_sid = online_users.get(to_user_id)
        if receiver_sid:
            await sio.emit("private_message", payload, to=receiver_sid)

        await sio.emit("message_sent", payload, to=sid)
    finally:
        db.close()


@sio.on("get_history")
async def get_history(sid: str, data: dict):
    session = await sio.get_session(sid)
    user_id: int | None = session.get("user_id") if session else None

    if user_id is None:
        await sio.emit("error", {"message": "Not authenticated."}, to=sid)
        return

    with_user_id: int | None = data.get("with_user_id")
    limit: int = min(int(data.get("limit", 50)), 200)

    if not with_user_id:
        await sio.emit(
            "error",
            {"message": "Payload must include 'with_user_id'."},
            to=sid,
        )
        return

    db = SessionLocal()
    try:
        if not _are_friends(db, user_id, with_user_id):
            await sio.emit(
                "error",
                {"message": "You can only view messages with confirmed friends."},
                to=sid,
            )
            return

        messages = (
            db.query(Message)
            .filter(
                or_(
                    and_(Message.sender_id == user_id, Message.receiver_id == with_user_id),
                    and_(Message.sender_id == with_user_id, Message.receiver_id == user_id),
                )
            )
            .order_by(Message.sent_at.desc())
            .limit(limit)
            .all()
        )

        history = [
            {
                "message_id": m.id,
                "from_user_id": m.sender_id,
                "to_user_id": m.receiver_id,
                "content": m.content,
                "sent_at": m.sent_at.isoformat(),
            }
            for m in reversed(messages)
        ]

        await sio.emit("message_history", {"messages": history}, to=sid)
    finally:
        db.close()