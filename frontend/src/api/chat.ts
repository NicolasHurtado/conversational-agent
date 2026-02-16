import { fetchEventSource } from "@microsoft/fetch-event-source";
import type { SessionEventData, TokenEventData } from "../types";

const API_BASE = "/api";

interface StreamChatParams {
  message: string;
  sessionId: string | null;
  onSession: (sessionId: string) => void;
  onToken: (content: string) => void;
  onDone: () => void;
  onError: (error: string) => void;
}

export async function streamChat({
  message,
  sessionId,
  onSession,
  onToken,
  onDone,
  onError,
}: StreamChatParams): Promise<void> {
  await fetchEventSource(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, session_id: sessionId }),

    onmessage(ev) {
      switch (ev.event) {
        case "session": {
          const data: SessionEventData = JSON.parse(ev.data);
          onSession(data.session_id);
          break;
        }
        case "token": {
          const data: TokenEventData = JSON.parse(ev.data);
          onToken(data.content);
          break;
        }
        case "done":
          onDone();
          break;
        case "error": {
          const data = JSON.parse(ev.data);
          onError(data.error);
          break;
        }
      }
    },

    onerror(err) {
      onError(err?.message || "Connection error");
      throw err;
    },
  });
}
