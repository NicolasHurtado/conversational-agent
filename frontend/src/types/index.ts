export interface Message {
  role: "user" | "assistant";
  content: string;
  isStreaming?: boolean;
}

export interface SessionEventData {
  session_id: string;
}

export interface TokenEventData {
  content: string;
}
