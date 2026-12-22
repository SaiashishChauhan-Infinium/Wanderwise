
type HeaderProps = {
  hasActiveTrip: boolean;
  onNewTrip: () => void;
};

export default function Header({
  hasActiveTrip,
  onNewTrip,
}: HeaderProps) {
  return (
    <header className="topbar">
      <a className="brand" href="#" aria-label="Wanderwise home">
        <span className="brand-icon">✳</span>
        <span>Wanderwise</span>
      </a>

      <div className="topbar-actions">
        {hasActiveTrip && (
          <span className="trip-indicator">Trip active</span>
        )}
        <button
          className="new-trip-button"
          type="button"
          onClick={onNewTrip}
        >
          + New trip
        </button>
      </div>
    </header>
  );
}
