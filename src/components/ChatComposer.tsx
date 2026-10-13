
type ChatComposerProps = {
  value: string;
  loading: boolean;
  hasActiveTrip: boolean;
  onChange: (value: string) => void;
  onSubmit: (event: React.FormEvent<HTMLFormElement>) => void;
};

export default function ChatComposer({
  value,
  loading,
  hasActiveTrip,
  onChange,
  onSubmit,
}: ChatComposerProps) {
  return (
    <form className="composer" onSubmit={onSubmit}>
      <label className="sr-only" htmlFor="travel-prompt">
        Describe your trip or answer a question
      </label>

      <textarea
        id="travel-prompt"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Describe your trip or answer a question..."
        rows={2}
        disabled={loading}
      />

      <div className="composer-footer">
        <span className="composer-hint">
          {hasActiveTrip
            ? "Continue your trip conversation."
            : "Start with your travel idea."}
        </span>

        <button
          className="send-button"
          type="submit"
          disabled={!value.trim() || loading}
        >
          {loading ? "Sending..." : "Send"} <span>↗</span>
        </button>
      </div>
    </form>
  );
}
