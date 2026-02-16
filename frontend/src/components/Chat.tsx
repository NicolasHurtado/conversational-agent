import { useState } from "react";
import { streamChat } from "../api/chat";
import type { Message } from "../types";
import ChatInput from "./ChatInput";
import MessageList from "./MessageList";

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSend = async (text: string) => {
    setMessages((prev) => [...prev, { role: "user", content: text }]);
    setIsLoading(true);

    setMessages((prev) => [
      ...prev,
      { role: "assistant", content: "", isStreaming: true },
    ]);

    await streamChat({
      message: text,
      sessionId,
      onSession: (id) => setSessionId(id),
      onToken: (content) => {
        setMessages((prev) => {
          const updated = [...prev];
          const last = updated[updated.length - 1];
          updated[updated.length - 1] = {
            ...last,
            content: last.content + content,
          };
          return updated;
        });
      },
      onDone: () => {
        setMessages((prev) => {
          const updated = [...prev];
          updated[updated.length - 1] = {
            ...updated[updated.length - 1],
            isStreaming: false,
          };
          return updated;
        });
        setIsLoading(false);
      },
      onError: (error) => {
        console.error("Stream error:", error);
        setMessages((prev) => {
          const updated = [...prev];
          const last = updated[updated.length - 1];
          if (last.role === "assistant" && last.isStreaming) {
            updated[updated.length - 1] = {
              ...last,
              content: last.content || "Error: could not get a response.",
              isStreaming: false,
            };
          }
          return updated;
        });
        setIsLoading(false);
      },
    });
  };

  return (
    <div className="flex flex-col h-screen max-w-3xl mx-auto">
      <MessageList messages={messages} />
      <ChatInput onSend={handleSend} disabled={isLoading} />
    </div>
  );
}
