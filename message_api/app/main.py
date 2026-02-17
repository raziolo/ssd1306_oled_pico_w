from contextlib import asynccontextmanager
from datetime import datetime, timezone
import os

from fastapi import Depends, FastAPI
from sqlalchemy import select
from sqlalchemy.orm import Session

try:
    from app.config import Settings, get_settings
    from app.db import get_db, init_db
    from app.models import Message, MessageHistory
    from app.schemas import HistoryItem, HistoryOut, MessageOut, MessageUpdate
    from app.security import require_token
except ModuleNotFoundError:
    from config import Settings, get_settings
    from db import get_db, init_db
    from models import Message, MessageHistory
    from schemas import HistoryItem, HistoryOut, MessageOut, MessageUpdate
    from security import require_token


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Message API", version="0.1.0", lifespan=lifespan)
API_PREFIX = os.getenv("API_PREFIX", "/api/v1")


def _latest_history(db: Session) -> MessageHistory | None:
    return db.execute(
        select(MessageHistory).order_by(MessageHistory.id.desc()).limit(1)
    ).scalar_one_or_none()


@app.get("{}/health".format(API_PREFIX), dependencies=[Depends(require_token)])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("{}/message".format(API_PREFIX), response_model=MessageOut, dependencies=[Depends(require_token)])
def current_message(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> MessageOut:
    latest = _latest_history(db)
    if latest is not None:
        return MessageOut(id=latest.id, message=latest.content, updated_at=latest.created_at)

    # No history yet: return empty payload with synthetic id 0.
    message = db.get(Message, settings.message_row_id)
    if message is not None:
        return MessageOut(id=0, message=message.content, updated_at=message.updated_at)
    return MessageOut(id=0, message="", updated_at=datetime.now(timezone.utc))


@app.post("{}/message".format(API_PREFIX), response_model=MessageOut, dependencies=[Depends(require_token)])
def update_message(
    payload: MessageUpdate,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> MessageOut:
    message = db.get(Message, settings.message_row_id)
    if message is None:
        message = Message(id=settings.message_row_id, content=payload.message)
        db.add(message)
    else:
        message.content = payload.message

    history_row = MessageHistory(content=payload.message)
    db.add(history_row)
    db.commit()
    db.refresh(history_row)
    db.refresh(message)

    return MessageOut(id=history_row.id, message=history_row.content, updated_at=history_row.created_at)


@app.get("{}/history".format(API_PREFIX), response_model=HistoryOut, dependencies=[Depends(require_token)])
def message_history(db: Session = Depends(get_db), limit: int = 20) -> HistoryOut:
    safe_limit = max(1, min(100, int(limit)))
    rows = db.execute(
        select(MessageHistory).order_by(MessageHistory.id.desc()).limit(safe_limit)
    ).scalars().all()

    items = [
        HistoryItem(id=row.id, message=row.content, updated_at=row.created_at)
        for row in rows
    ]
    return HistoryOut(items=items)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
