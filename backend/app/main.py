import os
from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session, aliased

from .db.session import Base, engine, get_db
from .models import User, Message
from .schemas import RegisterIn, LoginIn, TokenOut, UserOut, StartConversationIn
from .core.security import hash_password, verify_password, create_access_token, decode_token
from .services.conversations import get_or_create_dm
from .ws.manager import ConnectionManager
from .services.permissions import assert_is_participant
from .models import User, Message, Conversation, ConversationParticipant
from sqlalchemy import select, func

from sqlalchemy.orm import aliased
from sqlalchemy import func

bearer_scheme = HTTPBearer()

app = FastAPI(title="Chat App")
manager = ConnectionManager()

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1|192\.168\.0\.\d+):3000$",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/__ping")
def ping():
    return {"ok": True, "file": __file__}



# For quick start (later use Alembic properly)
Base.metadata.create_all(bind=engine)


def get_current_user_id(creds=Depends(bearer_scheme)) -> int:
    try:
        sub = decode_token(creds.credentials)
        return int(sub)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")



@app.post("/auth/register", response_model=UserOut)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    if db.execute(select(User).where(User.username == payload.username)).first():
        raise HTTPException(400, "Username already taken")
    if db.execute(select(User).where(User.email == payload.email)).first():
        raise HTTPException(400, "Email already used")

    u = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return UserOut(id=u.id, username=u.username, email=u.email)


@app.post("/auth/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    row = db.execute(select(User).where(User.username == payload.username)).first()
    if not row:
        raise HTTPException(401, "Invalid credentials")
    u = row[0]
    if not verify_password(payload.password, u.password_hash):
        raise HTTPException(401, "Invalid credentials")
    return TokenOut(access_token=create_access_token(str(u.id)))


@app.get("/users", response_model=list[UserOut])
def list_users(me_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    users = db.execute(select(User).where(User.id != me_id)).scalars().all()
    return [UserOut(id=u.id, username=u.username, email=u.email) for u in users]


@app.get("/conversations", response_model=list[dict])
def list_conversations(me_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    CP_ME = aliased(ConversationParticipant)
    CP_OTHER = aliased(ConversationParticipant)

    last_msg_subq = (
        select(Message.conversation_id, func.max(Message.id).label("last_message_id"))
        .group_by(Message.conversation_id)
        .subquery()
    )

    rows = db.execute(
        select(
            Conversation.id.label("conversation_id"),
            User.id.label("other_user_id"),
            User.username.label("other_username"),
            Message.body.label("last_message"),
            Message.created_at.label("last_message_at"),
        )
        # conversations where I'm a participant
        .join(CP_ME, CP_ME.conversation_id == Conversation.id)
        .where(CP_ME.user_id == me_id)
        # join the OTHER participant (not me)
        .join(CP_OTHER, (CP_OTHER.conversation_id == Conversation.id) & (CP_OTHER.user_id != me_id))
        .join(User, User.id == CP_OTHER.user_id)
        # last message
        .outerjoin(last_msg_subq, last_msg_subq.c.conversation_id == Conversation.id)
        .outerjoin(Message, Message.id == last_msg_subq.c.last_message_id)
        .order_by(Message.created_at.desc().nullslast(), Conversation.id.desc())
    ).all()

    return [
        {
            "conversation_id": r.conversation_id,
            "other_user_id": r.other_user_id,
            "other_username": r.other_username,
            "last_message": r.last_message,
            "last_message_at": str(r.last_message_at) if r.last_message_at else None,
        }
        for r in rows
    ]




@app.get("/conversations/{conversation_id}/messages", response_model=list[dict])
def get_messages(
    conversation_id: int,
    me_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    # Security: only participants can read
    try:
        assert_is_participant(db, conversation_id, me_id)
    except PermissionError:
        raise HTTPException(status_code=403, detail="Not your conversation")

    # ✅ Return sender_username with each message
    rows = db.execute(
        select(Message, User.username)
        .join(User, User.id == Message.sender_id)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.id.asc())
    ).all()

    return [
        {
            "id": m.id,
            "conversation_id": m.conversation_id,
            "sender_id": m.sender_id,
            "sender_username": username,
            "body": m.body,
            "created_at": str(m.created_at),
        }
        for (m, username) in rows
    ]

@app.post("/conversations", response_model=dict)
@app.post("/conversations/", response_model=dict)  # accepts trailing slash too
def start_conversation(
    payload: StartConversationIn,
    me_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if payload.user_id == me_id:
        raise HTTPException(400, "Cannot DM yourself")
    conv_id = get_or_create_dm(db, me_id, payload.user_id)
    return {"conversation_id": conv_id}


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket, token: str, db: Session = Depends(get_db)):
    try:
        user_id = int(decode_token(token))
    except Exception:
        await ws.close(code=1008)
        return

    await manager.connect(user_id, ws)

    try:
        while True:
            data = await ws.receive_json()
            event = data.get("type")

            if event == "message.send":
                conv_id = int(data["conversation_id"])
                body = str(data["body"]).strip()
                temp_id = data.get("temp_id")

                if not body:
                    continue

                # ✅ Security: only participants can send
                try:
                    assert_is_participant(db, conv_id, user_id)
                except PermissionError:
                    await manager.send_to_user(user_id, {"type": "error", "detail": "Not your conversation"})
                    continue

                msg = Message(conversation_id=conv_id, sender_id=user_id, body=body)
                db.add(msg)
                db.commit()
                db.refresh(msg)

                # ✅ sender username for realtime payload
                sender_username = db.execute(
                    select(User.username).where(User.id == user_id)
                ).scalar_one()

                # find participant ids in this conversation
                from .models import ConversationParticipant
                participants = db.execute(
                    select(ConversationParticipant.user_id)
                    .where(ConversationParticipant.conversation_id == conv_id)
                ).all()
                participant_ids = [p[0] for p in participants]

                payload = {
                    "type": "message.new",
                    "message": {
                        "id": msg.id,
                        "conversation_id": conv_id,
                        "sender_id": user_id,
                        "sender_username": sender_username,
                        "body": msg.body,
                        "created_at": str(msg.created_at),
                    },
                }

                for uid in participant_ids:
                    await manager.send_to_user(uid, payload)

                if temp_id is not None:
                    await manager.send_to_user(
                        user_id,
                        {
                            "type": "message.ack",
                            "temp_id": temp_id,
                            "message_id": msg.id,
                            "created_at": str(msg.created_at),
                        },
                    )

    except WebSocketDisconnect:
        manager.disconnect(user_id, ws)
