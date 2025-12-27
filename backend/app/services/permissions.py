from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import ConversationParticipant

def assert_is_participant(db: Session, conversation_id: int, user_id: int) -> None:
    row = db.execute(
        select(ConversationParticipant.id).where(
            ConversationParticipant.conversation_id == conversation_id,
            ConversationParticipant.user_id == user_id,
        )
    ).first()
    if not row:
        raise PermissionError("Not a participant")
