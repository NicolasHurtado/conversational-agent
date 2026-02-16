import json
import logging
import time

from fastapi import APIRouter, HTTPException
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage
from sse_starlette.sse import EventSourceResponse

from app.graph import graph
from app.models import MessageRequest, MessageResponse, SessionResponse
from app.session import session_manager

logger = logging.getLogger("app.routes")

router = APIRouter(prefix="/api")


@router.post("/chat")
async def chat(request: MessageRequest):
    """Send a message and receive a streaming SSE response."""
    if request.session_id and session_manager.exists(request.session_id):
        session_id = request.session_id
        logger.info("POST /api/chat — session %s resumed", session_id[:8])
    else:
        session_id = session_manager.create_session()
        logger.info("POST /api/chat — new session %s", session_id[:8])

    logger.info("Session %s: user says: %.100s%s", session_id[:8], request.message, "..." if len(request.message) > 100 else "")

    session_manager.add_user_message(session_id, request.message)
    conversation_history = session_manager.get_messages(session_id)

    async def event_generator():
        yield {"event": "session", "data": json.dumps({"session_id": session_id})}

        full_response = ""
        token_count = 0
        start_time = time.time()

        try:
            logger.info("Session %s: streaming started", session_id[:8])

            async for chunk, metadata in graph.astream(
                {"messages": conversation_history},
                stream_mode="messages",
            ):
                if isinstance(chunk, AIMessageChunk) and chunk.content and isinstance(chunk.content, str):
                    full_response += chunk.content
                    token_count += 1
                    yield {
                        "event": "token",
                        "data": json.dumps({"content": chunk.content}),
                    }

            elapsed = time.time() - start_time
            session_manager.add_assistant_message(session_id, full_response)
            logger.info(
                "Session %s: streaming done — %d tokens, %d chars, %.2fs",
                session_id[:8], token_count, len(full_response), elapsed,
            )
            yield {"event": "done", "data": json.dumps({"session_id": session_id})}

        except Exception as e:
            logger.error("Session %s: error during streaming — %s", session_id[:8], str(e))
            yield {"event": "error", "data": json.dumps({"error": str(e)})}

    return EventSourceResponse(event_generator())


@router.get("/history/{session_id}")
async def get_history(session_id: str):
    """Retrieve conversation history for a session."""
    if not session_manager.exists(session_id):
        logger.warning("GET /api/history — session not found: %s", session_id[:8])
        raise HTTPException(status_code=404, detail="Session not found")

    messages = session_manager.get_messages(session_id)
    logger.info("GET /api/history — session %s, %d messages", session_id[:8], len(messages))

    history = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            history.append(MessageResponse(role="user", content=msg.content))
        elif isinstance(msg, AIMessage):
            history.append(MessageResponse(role="assistant", content=msg.content))

    return SessionResponse(session_id=session_id, messages=history)


@router.get("/health")
async def health():
    return {"status": "ok"}
