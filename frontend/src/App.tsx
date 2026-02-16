import Chat from "./components/Chat";

export default function App() {
  return (
    <div className="h-screen bg-white flex flex-col">
      <header className="border-b border-gray-200 px-4 py-3">
        <h1 className="text-lg font-semibold text-gray-900 text-center">
          Conversational Agent
        </h1>
        <p className="text-xs text-gray-400 text-center">
          LangChain + LangGraph + FastAPI
        </p>
      </header>
      <Chat />
    </div>
  );
}
