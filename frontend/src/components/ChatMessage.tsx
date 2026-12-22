
export type ChatMessageData = {
  id: string;
  role: "user" | "assistant";
  text: string;
};

type ChatMessageProps = {
  message: ChatMessageData;
};

export default function ChatMessage({ message }: ChatMessageProps) {
  const isAssistant = message.role === "assistant";

  return (
    <article
      className={`message message-${message.role}`}
      aria-label={isAssistant ? "Assistant message" : "Your message"}
    >
      {isAssistant && <div className="avatar">✳</div>}

      <div className="message-content">
        <span className="message-author">
          {isAssistant ? "Wanderwise" : "You"}
        </span>
        <div className="message-bubble">{message.text}</div>
      </div>
    </article>
  );
}
