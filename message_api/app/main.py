from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

try:
    from app.config import Settings, get_settings
    from app.db import get_db, init_db
    from app.models import Message
    from app.schemas import MessageOut, MessageUpdate
    from app.security import require_token
except ModuleNotFoundError:
    from config import Settings, get_settings
    from db import get_db, init_db
    from models import Message
    from schemas import MessageOut, MessageUpdate
    from security import require_token


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Message API", version="0.1.0", lifespan=lifespan)


@app.get("/health", dependencies=[Depends(require_token)])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/message", response_model=MessageOut, dependencies=[Depends(require_token)])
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

    db.commit()
    db.refresh(message)

    return MessageOut(id=message.id, message=message.content, updated_at=message.updated_at)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
