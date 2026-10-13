
import type { PlanningResult } from "../services/api";

type ItineraryViewProps = {
  result: PlanningResult | null;
};

export default function ItineraryView({ result }: ItineraryViewProps) {
  if (result?.status !== "completed" || !result.itinerary) {
    return null;
  }

  return (
    <section className="itinerary-section">
      <div className="itinerary-heading">
        <div>
          <span className="eyebrow">YOUR JOURNEY, ORGANIZED</span>
          <h2>Your travel itinerary</h2>
        </div>
        <span className="completed-label">Plan completed</span>
      </div>

      {result.itinerary.days.map((day) => (
        <article className="day-card" key={day.day}>
          <div className="day-heading">
            <span className="day-number">
              {String(day.day).padStart(2, "0")}
            </span>
            <div>
              <h3>Day {day.day}</h3>
              {day.date && <p>{day.date}</p>}
            </div>
          </div>

          <div className="activity-list">
            {day.activities.map((activity, index) => (
              <div className="activity" key={`${day.day}-${index}`}>
                {activity.time && (
                  <span className="activity-time">{activity.time}</span>
                )}

                <div className="activity-details">
                  <strong>{activity.title}</strong>

                  {activity.description && <p>{activity.description}</p>}

                  {activity.location && (
                    <span className="activity-location">
                      ⌖ {activity.location}
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </article>
      ))}
    </section>
  );
}
