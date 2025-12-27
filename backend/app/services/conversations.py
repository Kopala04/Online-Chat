from sqlalchemy.orm import Session
from sqlalchemy import select, and_, func
from ..models import Conversation, ConversationParticipant

def get_or_create_dm(db: Session, me_id: int, other_id: int) -> int:
    # Find conversation that has BOTH participants (1-on-1 DM)
    subq = (
        select(ConversationParticipant.conversation_id)
        .where(ConversationParticipant.user_id.in_([me_id, other_id]))
        .group_by(ConversationParticipant.conversation_id)
        .having(func.count() == 2)
        .subquery()
    )

    existing = db.execute(select(Conversation.id).where(Conversation.id.in_(select(subq.c.conversation_id)))).first()
    if existing:
        return existing[0]

    conv = Conversation()
    db.add(conv)
    db.flush()  # get conv.id

    db.add_all([
        ConversationParticipant(conversation_id=conv.id, user_id=me_id),
        ConversationParticipant(conversation_id=conv.id, user_id=other_id),
    ])
    db.commit()
    return conv.id
