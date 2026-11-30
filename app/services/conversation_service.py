from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.database.models import Conversation, Message


def create_conversation(db: Session, user_id: str):
    conversation = Conversation(id=str(uuid4()), user_id=user_id)

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation.id


def get_conversation_history(db: Session, conversation_id: str, user_id: str):
    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == user_id)
        .first()
    )

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.id.asc())
        .all()
    )

    return [{"role": message.role, "content": message.content} for message in messages]


def add_message(db: Session, conversation_id: str, role: str, content: str):
    message = Message(conversation_id=conversation_id, role=role, content=content)

    db.add(message)
    db.commit()


# def clear_conversation(conversation_id: str, user_id: str):
#     conversation = conversations.get(conversation_id)

#     if not conversation or conversation["user_id"] != user_id:
#         conversations.pop(conversation_id, None)
