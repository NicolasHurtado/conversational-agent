# Conversational Agent

Chat app with streaming responses powered by Claude (Haiku 4.5).

## Tech Stack

- **Backend:** Python, FastAPI, LangChain, LangGraph
- **Frontend:** React, TypeScript, Vite, Tailwind CSS
- **Infra:** Docker Compose, Nginx

## Setup

1. Add your API key in `backend/.env`:

```
ANTHROPIC_API_KEY=sk-ant-...
```

2. Run:

```bash
docker compose up --build
```

3. Open http://localhost:3000

## Project Structure

```
backend/
  app/
    main.py          # FastAPI app + CORS
    routes.py        # API endpoints (chat, history, health)
    graph.py         # LangGraph conversation flow
    session.py       # In-memory session management
    models.py        # Pydantic schemas

frontend/
  src/
    App.tsx          # Main component
    api/chat.ts      # SSE streaming client
    components/      # Chat UI components
    types/           # TypeScript types
```

## API

| Endpoint                   | Method | Description                  |
|----------------------------|--------|------------------------------|
| `/api/chat`                | POST   | Send message (SSE streaming) |
| `/api/history/{session_id}`| GET    | Get conversation history     |
| `/api/health`              | GET    | Health check                 |

## 📞 Contact

For any inquiries about the project, contact us at [nicolashurtado0712@gmail.com](mailto:nicolashurtado0712@gmail.com).

---

Developed with ❤️ by Nicolas Hurtado
