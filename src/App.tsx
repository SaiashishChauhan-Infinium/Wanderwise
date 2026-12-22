import { useRef, useState } from "react";
import { login, register } from "./services/api";

import {
  createTrip,
  getTrips,
  getMessages,
  sendMessage,
  sendVoice,
  getItinerary,
  updateTrip,
  deleteTrip,
  type SupportedLanguage,
} from "./services/api";

import type {
  PlanningResult,
  Trip,
} from "./services/api";

import "./App.css";
type View = "home" | "itinerary" | "details";
type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  text: string;
  audioUrl?: string;
};

type ActivityAction = {
  label: string;
  url: string;
};

type SavedItineraryActivity = {
  time: string | null;
  title: string;
  description: string;
  location: string | null;
  actions?: ActivityAction[];
};


export type SavedItineraryItem = {
  id: string;
  trip_id: string;
  day_number: number;
  date: string | null;
  time: string | null;
  title: string;
  description: string;
  location: string | null;
  actions?: ActivityAction[];
  created_at: string;
  updated_at: string;
};


const initialMessage: ChatMessage = {
  id: "welcome",
  role: "assistant",
  text: "Hi! I'm Wanderwise, your AI travel planner. 🌍\n\nTell me where you'd like to go, how long you'll be there, and what kind of experience you're looking for. I'll help you plan the perfect trip!",
};

const dayImages = [
  "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=500&q=80",
  "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=500&q=80",
  "https://images.unsplash.com/photo-1562649846-9b7f7f6f4e1e?auto=format&fit=crop&w=500&q=80",
  "https://images.unsplash.com/photo-1609766418204-94aae0ecf6d3?auto=format&fit=crop&w=500&q=80",
  "https://images.unsplash.com/photo-1510414842594-a61c69b5ae57?auto=format&fit=crop&w=500&q=80",
];

function getTripId(trip: Trip): string {
  return String((trip as Trip & { id?: string | number; trip_id?: string | number }).id
    ?? (trip as Trip & { trip_id?: string | number }).trip_id
    ?? "");
}

function App() {
  const [accessToken, setAccessToken] = useState(
    () => sessionStorage.getItem("wanderwise_access_token"),
  );
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [authEmail, setAuthEmail] = useState("");
  const [authPassword, setAuthPassword] = useState("");
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");
  const [authNotice, setAuthNotice] = useState("");

  const [view, setView] = useState<View>("home");
  const [trip, setTrip] = useState<Trip | null>(null);
  const [savedTrips, setSavedTrips] = useState<Trip[]>([]);
  const [tripsLoading, setTripsLoading] = useState(false);
  const [result, setResult] = useState<PlanningResult | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([initialMessage]);
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [recording, setRecording] = useState(false);
  const [responseLanguage, setResponseLanguage] = useState<SupportedLanguage>("en");
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  const [editTitle, setEditTitle] = useState("");
  const [editOrigin, setEditOrigin] = useState("");
  const [editDestination, setEditDestination] = useState("");
  const [editDuration, setEditDuration] = useState("");
  const [editDescription, setEditDescription] = useState("");
  const [detailsSaving, setDetailsSaving] = useState(false);
  const [deletingTripId, setDeletingTripId] = useState<string | null>(null);

  const [editStartDate, setEditStartDate] = useState("");
  const [editEndDate, setEditEndDate] = useState("");
  const [editDateFlexibility, setEditDateFlexibility] = useState("");
  const [editBudgetAmount, setEditBudgetAmount] = useState("");
  const [editBudgetCurrency, setEditBudgetCurrency] = useState("INR");
  const [editTravelersCount, setEditTravelersCount] = useState("");
  const [editTransportPreference, setEditTransportPreference] = useState("");
  const [editAccommodationPreference, setEditAccommodationPreference] = useState("");
  const [editPreferences, setEditPreferences] = useState("");

  async function handleAuthSubmit(
    event: React.FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();
    setAuthLoading(true);
    setAuthError("");
    setAuthNotice("");

    try {
      if (authMode === "register") {
        await register(authEmail, authPassword);
        setAuthMode("login");
        setAuthPassword("");
        setAuthNotice("Account created. Please log in.");
        return;
      }

      const response = await login(authEmail, authPassword);
      sessionStorage.setItem(
        "wanderwise_access_token",
        response.access_token,
      );
      setAccessToken(response.access_token);
      setAuthPassword("");
    } catch (err) {
      setAuthError(
        err instanceof Error ? err.message : "Authentication failed.",
      );
    } finally {
      setAuthLoading(false);
    }
  }

  function handleLogout() {
    sessionStorage.removeItem("wanderwise_access_token");
    setAccessToken(null);
    setAuthPassword("");
    setAuthError("");
    setAuthNotice("");
    setTrip(null);
    setSavedTrips([]);
    setResult(null);
    setMessages([initialMessage]);
    setDraft("");
    setView("home");
  }

  function loadTripIntoForm(selectedTrip: Trip) {
    setEditTitle(selectedTrip.title ?? "");
    setEditOrigin(selectedTrip.origin ?? "");
    setEditDestination(selectedTrip.destination ?? "");
    setEditDuration(
      selectedTrip.duration_days == null
        ? ""
        : String(selectedTrip.duration_days),
    );
    setEditDescription(selectedTrip.description ?? "");

    setEditStartDate(selectedTrip.start_date ?? "");
    setEditEndDate(selectedTrip.end_date ?? "");
    setEditDateFlexibility(selectedTrip.date_flexibility ?? "");
    setEditBudgetAmount(
      selectedTrip.budget_amount == null
        ? ""
        : String(selectedTrip.budget_amount),
    );
    setEditBudgetCurrency(selectedTrip.budget_currency ?? "INR");
    setEditTravelersCount(
      selectedTrip.travelers_count == null
        ? ""
        : String(selectedTrip.travelers_count),
    );
    setEditTransportPreference(selectedTrip.transport_preference ?? "");
    setEditAccommodationPreference(
      selectedTrip.accommodation_preference ?? "",
    );
    setEditPreferences((selectedTrip.preferences ?? []).join(", "));
  }

  
  if (!accessToken) {
    return (
      <div className="auth-page">
        <div className="auth-card">
          <div className="auth-brand">Wanderwise</div>
          <p className="auth-eyebrow">YOUR NEXT ADVENTURE STARTS HERE</p>

          <h1>
            {authMode === "login" ? "Welcome back" : "Create your account"}
          </h1>
          <p className="auth-description">
            {authMode === "login"
              ? "Sign in to continue planning your journeys."
              : "Create an account to save and revisit your trips."}
          </p>

          <form onSubmit={handleAuthSubmit} className="auth-form">
            <label htmlFor="auth-email">Email</label>
            <input
              id="auth-email"
              type="email"
              autoComplete="email"
              value={authEmail}
              onChange={(event) => setAuthEmail(event.target.value)}
              placeholder="you@example.com"
              required
            />

            <label htmlFor="auth-password">Password</label>
            <input
              id="auth-password"
              type="password"
              autoComplete={
                authMode === "login" ? "current-password" : "new-password"
              }
              minLength={authMode === "register" ? 12 : 1}
              value={authPassword}
              onChange={(event) => setAuthPassword(event.target.value)}
              placeholder={
                authMode === "register"
                  ? "At least 12 characters"
                  : "Enter your password"
              }
              required
            />

            {authError && <p className="auth-error">{authError}</p>}
            {authNotice && <p className="auth-notice">{authNotice}</p>}

            <button
              type="submit"
              className="primary-button auth-submit"
              disabled={authLoading}
            >
              {authLoading
                ? "Please wait..."
                : authMode === "login"
                  ? "Sign in"
                  : "Create account"}
            </button>
          </form>

          <p className="auth-switch">
            {authMode === "login"
              ? "Don't have an account?"
              : "Already have an account?"}{" "}
            <button
              type="button"
              onClick={() => {
                setAuthMode(authMode === "login" ? "register" : "login");
                setAuthError("");
                setAuthNotice("");
              }}
            >
              {authMode === "login" ? "Register" : "Sign in"}
            </button>
          </p>
        </div>
      </div>
    );
  }


  const itinerary = result?.itinerary;
  const days = itinerary?.days ?? [];
  const completed = result?.status === "completed";

  async function loadSavedTrips() {
    setTripsLoading(true);
    setError("");

    try {
      const trips = await getTrips();
      setSavedTrips(trips);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load your saved trips.",
      );
    } finally {
      setTripsLoading(false);
    }
  }

  
  async function openSavedTrip(savedTrip: Trip) {
    const tripId = getTripId(savedTrip);
    if (!tripId || loading) return;

    setLoading(true);
    setError("");

    try {
      const [savedMessages, savedItems] = await Promise.all([
        getMessages(tripId),
        getItinerary(tripId),
      ]);

      const restoredMessages: ChatMessage[] = savedMessages.map(
        (message, index) => {
          const item = message as {
            id?: string;
            role?: string;
            content?: string;
          };

          return {
            id: item.id ?? `${tripId}-message-${index}`,
            role: item.role === "user" ? "user" : "assistant",
            text: item.content ?? "",
          };
        },
      );

      const groupedDays = new Map<number, {
        day: number;
        date: string | null;
        // activities: {
        //   time: string | null;
        //   title: string;
        //   description: string;
        //   location: string | null;
        // }[];
        activities: SavedItineraryActivity[];
      }>();

      for (const item of savedItems) {
        if (!groupedDays.has(item.day_number)) {
          groupedDays.set(item.day_number, {
            day: item.day_number,
            date: item.date,
            activities: [],
          });
        }

        groupedDays.get(item.day_number)!.activities.push({
          time: item.time,
          title: item.title,
          description: item.description,
          location: item.location,
        });
      }

      setTrip(savedTrip);
      loadTripIntoForm(savedTrip);
      setMessages(
        restoredMessages.length > 0
          ? restoredMessages
          : [initialMessage],
      );
      setResult(
        savedItems.length > 0
          ? {
              status: "completed",
              response_message: "Your saved itinerary is ready.",
              questions: [],
              trip_details: {
                origin: savedTrip.origin,
                destination: savedTrip.destination,
                duration_days: savedTrip.duration_days,
                description: savedTrip.description,
              },
              itinerary: {
                days: Array.from(groupedDays.values()).sort(
                  (a, b) => a.day - b.day,
                ),
              },
            }
          : null,
      );
      setDraft("");
      setView("home");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to open this saved trip.",
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleSend(textOverride?: string) {
    const text = (textOverride ?? draft).trim();

    if (!text || loading) return;

    setError("");
    setDraft("");

    setMessages((previous) => [
      ...previous,
      {
        id: crypto.randomUUID(),
        role: "user",
        text,
      },
    ]);

    setLoading(true);

    try {
      let activeTrip = trip;

      if (!activeTrip) {
        const newTrip = await createTrip({});
        activeTrip = newTrip;
        setTrip(newTrip);
        loadTripIntoForm(newTrip);
      }

      const tripId = getTripId(activeTrip);

      const response = await sendMessage(
        tripId,
        text,
        responseLanguage,
      );

      setResult(response);

      const answer =
        response.response_message ||
        (response.status === "completed"
          ? "Your itinerary is ready! Open the Itinerary tab to explore your trip."
          : "Let's refine your travel plans. Tell me a little more.");

      setMessages((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          text: answer,
        },
      ]);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong. Please check your connection and try again.",
      );
    } finally {
      setLoading(false);
    }
  }

  
  async function handleVoiceSend(audioBlob: Blob) {
    if (loading) return;

    setError("");
    setLoading(true);

    try {
      let activeTrip = trip;

      if (!activeTrip) {
        const newTrip = await createTrip({});
        activeTrip = newTrip;
        setTrip(newTrip);
        loadTripIntoForm(newTrip);
      }

      const tripId = getTripId(activeTrip);

      if (!tripId) {
        throw new Error("Could not identify the trip. Please start a new trip.");
      }

      const response = await sendVoice(
        tripId,
        audioBlob,
        responseLanguage,
      );

      const planningResult = response.planning_result;
      setResult(planningResult);

      const answer =
        planningResult.response_message ||
        (planningResult.status === "completed"
          ? "Your itinerary is ready! Open the Itinerary tab to explore your trip."
          : "Let's refine your travel plans. Tell me a little more.");

      let audioUrl: string | undefined;

      if (response.audio?.data) {
        const binary = atob(response.audio.data);
        const bytes = new Uint8Array(binary.length);

        for (let i = 0; i < binary.length; i++) {
          bytes[i] = binary.charCodeAt(i);
        }

        const audio = new Blob([bytes], {
          type: response.audio.content_type || "audio/wav",
        });

        audioUrl = URL.createObjectURL(audio);
      }

      setMessages((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: "user",
          text: response.transcript || "Voice message",
        },
        {
          id: crypto.randomUUID(),
          role: "assistant",
          text: answer,
          audioUrl,
        },
      ]);

      // Try automatic playback; the audio controls provide a fallback.
      if (audioUrl) {
        const player = new Audio(audioUrl);

        try {
          await player.play();
        } catch {
          // The audio controls in the chat remain available.
        }
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "We couldn't process your voice message. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleSaveTripDetails(
    event: React.FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!trip) {
      setError("Start or open a trip before editing its details.");
      return;
    }

    const duration = editDuration.trim() ? Number(editDuration) : null;

    if (
      duration !== null &&
      (!Number.isInteger(duration) || duration <= 0)
    ) {
      setError("Duration must be a positive whole number.");
      return;
    }
    const budgetAmount = editBudgetAmount.trim()
      ? Number(editBudgetAmount)
      : null;

    if (
      budgetAmount !== null &&
      (!Number.isFinite(budgetAmount) || budgetAmount < 0)
    ) {
      setError("Budget must be a valid non-negative number.");
      return;
    }

    const travelersCount = editTravelersCount.trim()
      ? Number(editTravelersCount)
      : null;

    if (
      travelersCount !== null &&
      (!Number.isInteger(travelersCount) || travelersCount <= 0)
    ) {
      setError("Number of travelers must be a positive whole number.");
      return;
    }

    if (editStartDate && editEndDate && editEndDate < editStartDate) {
      setError("End date cannot be before start date.");
      return;
    }

    setDetailsSaving(true);
    setError("");

    try {
      console.log("Trip being updated:", trip);
      console.log("Trip ID being sent:", getTripId(trip));
      const updated = await updateTrip(getTripId(trip), {
        title: editTitle.trim() || null,
        origin: editOrigin.trim() || null,
        destination: editDestination.trim() || null,
        duration_days: duration,
        description: editDescription.trim() || null,

        start_date: editStartDate || null,
        end_date: editEndDate || null,
        date_flexibility: editDateFlexibility || null,
        budget_amount: budgetAmount,
        budget_currency: editBudgetCurrency,
        travelers_count: travelersCount,
        transport_preference: editTransportPreference || null,
        accommodation_preference: editAccommodationPreference || null,
        preferences: editPreferences
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean),
      });

      setTrip(updated);
      setSavedTrips((previous) =>
        previous.map((item) =>
          getTripId(item) === getTripId(updated) ? updated : item,
        ),
      );

      setResult((previous) =>
        previous
          ? {
              ...previous,
              trip_details: {
                ...previous.trip_details,
                origin: updated.origin,
                destination: updated.destination,
                duration_days: updated.duration_days,
                description: updated.description,
              },
            }
          : previous,
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to save trip details.",
      );
    } finally {
      setDetailsSaving(false);
    }
  }

  async function handleDeleteTrip(savedTrip: Trip) {
    const tripId = getTripId(savedTrip);
    if (!tripId || deletingTripId) return;

    const confirmed = window.confirm(
      `Delete "${savedTrip.title || savedTrip.destination || "this trip"}"? Its saved conversation and itinerary will also be deleted.`,
    );

    if (!confirmed) return;

    setDeletingTripId(tripId);
    setError("");

    try {
      await deleteTrip(tripId);

      setSavedTrips((previous) =>
        previous.filter((item) => getTripId(item) !== tripId),
      );

      if (trip && getTripId(trip) === tripId) {
        setTrip(null);
        setResult(null);
        setMessages([initialMessage]);
        setDraft("");
        setView("home");
      }
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to delete this trip.",
      );
    } finally {
      setDeletingTripId(null);
    }
  }


  function startNewTrip() {
    setTrip(null);
    setResult(null);
    setMessages([initialMessage]);
    setDraft("");
    setError("");
    setView("home");
  }



  async function startVoiceInput() {
    setError("");

    // Clicking the microphone again stops recording and submits the audio.
    if (mediaRecorderRef.current?.state === "recording") {
      mediaRecorderRef.current.stop();
      return;
    }

    if (loading) return;

    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      setError(
        "Audio recording isn't supported in this browser. Try the latest Chrome or type your message instead.",
      );
      return;
    }

    let stream: MediaStream | undefined;

    try {
      stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
      });

      const supportedTypes = [
        "audio/webm;codecs=opus",
        "audio/webm",
        "audio/mp4",
      ];

      const mimeType = supportedTypes.find((type) =>
        MediaRecorder.isTypeSupported(type),
      );

      const recorder = mimeType
        ? new MediaRecorder(stream, { mimeType })
        : new MediaRecorder(stream);

      audioChunksRef.current = [];

      recorder.ondataavailable = (event: BlobEvent) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      recorder.onerror = () => {
        stream?.getTracks().forEach((track) => track.stop());
        mediaRecorderRef.current = null;
        setRecording(false);
        setError("Recording failed. Please try again.");
      };

      recorder.onstop = () => {
        stream?.getTracks().forEach((track) => track.stop());
        mediaRecorderRef.current = null;
        setRecording(false);

        const audioBlob = new Blob(audioChunksRef.current, {
          type: recorder.mimeType || "audio/webm",
        });

        const debugAudioUrl = URL.createObjectURL(audioBlob);
        console.log("Test recording URL:", debugAudioUrl);

        audioChunksRef.current = [];

        if (!audioBlob.size) {
          setError("No audio was captured. Please try speaking again.");
          return;
        }
        
        console.log("Audio MIME type:", audioBlob.type);
        console.log("Audio size:", audioBlob.size, "bytes");
        console.log("Audio chunks:", audioChunksRef.current.length);

        void handleVoiceSend(audioBlob);
      };

      mediaRecorderRef.current = recorder;
      recorder.start(250);
      setRecording(true);
    } catch (err) {
      stream?.getTracks().forEach((track) => track.stop());
      mediaRecorderRef.current = null;
      setRecording(false);

      if (err instanceof DOMException && err.name === "NotAllowedError") {
        setError(
          "Microphone access was denied. Allow microphone access in your browser settings and try again.",
        );
      } else {
        setError(
          "The microphone couldn't start. Check your microphone connection and try again.",
        );
      }
    }
  }


  return (
    <div className="app-shell">
      <header className="topbar">
        <button className="brand" onClick={() => setView("home")} aria-label="Wanderwise home">
          <span className="brand-mark"><span>✦</span></span>
          <span className="brand-copy">
            <strong>Wanderwise</strong>
            <small>Plan Smarter. Travel Better.</small>
          </span>
        </button>

        <div className="assistant-pill">
          <span className="sparkle">✦</span>
          <span>Your AI travel assistant</span>
          <span className="online-dot" />
        </div>

        <div className="topbar-actions">
          <button className="new-trip-button" onClick={startNewTrip}>
            <span>＋</span> New Trip
          </button>
          <button className="profile-button" aria-label="Profile">♙</button>
        </div>
      </header>

      <div className="dashboard">
        <aside className="sidebar">
          <nav className="side-nav" aria-label="Main navigation">
            <button
              className={`nav-item ${view === "home" ? "active" : ""}`}
              onClick={() => setView("home")}
            >
              <span className="nav-icon">⌂</span> Home
            </button>
            <button
              className={`nav-item ${view === "itinerary" ? "active" : ""}`}
              onClick={() => {
                setView("itinerary");
                void loadSavedTrips();
              }}
            >
              <span className="nav-icon">▤</span> My Trips
            </button>
            <button
              className={`nav-item ${view === "details" ? "active" : ""}`}
              onClick={() => setView("details")}
            >
              <span className="nav-icon">⚙</span> Trip Details
            </button>
            <button
              className="nav-item"
              onClick={handleLogout}
            >
              <span className="nav-icon">↪</span> Log out
            </button>
          </nav>

          <div className="sidebar-promo">
            <div className="promo-icon">⌁</div>
            <p>Better travel plans, smarter conversations.</p>
            <div className="mountain-art" aria-hidden="true">
              <span className="mountain-back" />
              <span className="mountain-front" />
              <span className="tree-line">♠ ♠ ♠ ♠ ♠</span>
            </div>
            <button onClick={() => setView("home")} aria-label="Start planning">→</button>
          </div>

          <div className="sidebar-footer">
            <span className="online-dot" /> Your travel companion
          </div>
        </aside>

        <main className="main-workspace">
          {view === "home" && (
            <>
              {/* <section className="hero-banner" style={{ backgroundImage: `linear-gradient(90deg, rgba(8, 54, 49, .91), rgba(8, 54, 49, .45) 58%, rgba(8, 54, 49, .05)), url("${heroImage}")` }}>
                <div className="hero-copy">
                  <span className="eyebrow">DISCOVER. PLAN. EXPLORE.</span>
                  <h1>Where would you<br />like to go today?</h1>
                  <p>Tell us about your dream destination, dates, budget and preferences. We'll create a personalized itinerary just for you.</p>
                </div>
                <span className="hero-caption">Your next adventure starts here</span>
              </section> */}

              <section className="chat-panel">
                <div className="chat-header">
                  <div className="chat-heading-icon">✧</div>
                  <div>
                    <h2>Your Travel Planner</h2>
                    <span className="status-line"><span className="online-dot" /> AI assistant online</span>
                  </div>
                  <span className={`trip-status ${completed ? "complete" : ""}`}>
                    <span>{completed ? "✓" : "◉"}</span>
                    {completed ? "Trip completed" : trip ? "Trip in progress" : "Ready to plan"}
                  </span>
                </div>

                <div className="chat-messages" aria-live="polite">
                  {messages.map((message) => (
                    <div key={message.id} className={`message-row ${message.role}`}>
                      {message.role === "assistant" && <div className="message-avatar">✦</div>}
                      <div className="message-stack">
                        <div className="message-bubble">
                          {message.text.split("\n").map((line, index) => (
                            <span key={`${message.id}-${index}`}>
                              {line || "\u00a0"}
                              {index < message.text.split("\n").length - 1 && <br />}
                            </span>
                          ))}
                        </div>
                        {message.audioUrl && (
                          <audio
                            className="voice-reply-audio"
                            controls
                            preload="metadata"
                            src={message.audioUrl}
                          />
                        )}
                        <span className="message-time">
                          {message.role === "assistant" ? "Wanderwise" : "You"}
                        </span>
                      </div>
                      {message.role === "user" && <div className="user-avatar">♙</div>}
                    </div>
                  ))}

                  {loading && (
                    <div className="message-row assistant">
                      <div className="message-avatar">✦</div>
                      <div className="message-bubble typing-indicator">
                        <span /><span /><span /> Planning your next adventure…
                      </div>
                    </div>
                  )}
                  <div />
                </div>

                {error && <div className="error-banner" role="alert">{error}</div>}

                <form className="composer" onSubmit={(event) => { event.preventDefault(); void handleSend(); }}>
                  <span className="composer-attachment-mark" aria-hidden="true">⌁</span>
                  <select
                    value={responseLanguage}
                    onChange={(event) =>
                      setResponseLanguage(
                        event.target.value as SupportedLanguage,
                      )
                    }
                    aria-label="Voice recognition and response language"
                    title="Choose the language for voice recognition and responses"
                  >
                    <option value="en">English</option>
                    <option value="hi">हिन्दी (Hindi)</option>
                    <option value="mr">मराठी (Marathi)</option>
                  </select>
                  <textarea
                    value={draft}
                    onChange={(event) => setDraft(event.target.value)}
                    onKeyDown={(event) => {
                      if (event.key === "Enter" && !event.shiftKey) {
                        event.preventDefault();
                        void handleSend();
                      }
                    }}
                    placeholder="Tell me about your dream trip…"
                    aria-label="Your travel request"
                    rows={1}
                  />
                  <button
                    type="button"
                    className={`mic-button ${recording ? "recording" : ""}`}
                    onClick={startVoiceInput}
                    aria-label={recording ? "Listening" : "Use voice input"}
                    title={recording ? "Listening…" : "Speak your request"}
                  >
                    {recording ? "●" : "♩"}
                  </button>
                  <button className="send-button" type="submit" disabled={loading || !draft.trim()} aria-label="Send message">
                    ➤
                  </button>
                </form>
                <div className="composer-caption">✳ You can also speak your request</div>
              </section>
            </>
          )}

          {view === "itinerary" && (
            <section className="page-panel">
              <div className="page-heading">
              {tripsLoading && <p>Loading your saved trips...</p>}

              {!tripsLoading && savedTrips.length > 0 && (
                <div className="saved-trips-list">
                  <h2>Your saved trips</h2>
                  {savedTrips.map((savedTrip) => (
                    <article
                      key={getTripId(savedTrip)}
                      className="detail-card"
                    >
                      <strong>
                        {savedTrip.title || savedTrip.destination || "Trip in progress"}
                      </strong>
                      <p>
                        {savedTrip.origin || "Origin not set"} →{" "}
                        {savedTrip.destination || "Destination not set"}
                      </p>
                      {savedTrip.duration_days && (
                        <p>{savedTrip.duration_days} days</p>
                      )}

                      <div className="trip-card-actions">
                        <button
                          type="button"
                          className="primary-button"
                          disabled={loading || deletingTripId !== null}
                          onClick={() => void openSavedTrip(savedTrip)}
                        >
                          Open trip →
                        </button>

                        <button
                          type="button"
                          className="danger-button"
                          disabled={loading || deletingTripId !== null}
                          onClick={() => void handleDeleteTrip(savedTrip)}
                        >
                          {deletingTripId === getTripId(savedTrip) ? "Deleting..." : "Delete"}
                        </button>
                      </div>
                    </article>
                  ))}
                </div>
              )}
                <div>
                  <span className="eyebrow dark">YOUR JOURNEY, BEAUTIFULLY PLANNED</span>
                  <h1>{itinerary ? "Your Travel Itinerary" : "Your next adventure"}</h1>
                  <p>{itinerary ? "Every day, thoughtfully planned around you." : "Your personalized itinerary will appear here once your trip is planned."}</p>
                </div>
                {itinerary && <span className="trip-status complete">✓ {completed ? "Completed" : "Itinerary ready"}</span>}
              </div>

              {days.length > 0 ? (
                <div className="itinerary-list">
                  {days.map((day, index) => (
                    <article className="day-card" key={`${day.day}-${day.date ?? index}`}>
                      <div className="day-number">{String(day.day ?? index + 1).padStart(2, "0")}</div>
                      <div className="day-content">
                        <div className="day-heading">
                          <div>
                            <span className="day-kicker">DAY {day.day ?? index + 1}</span>
                            <h2>{day.activities?.[0]?.location || `Day ${day.day ?? index + 1} adventure`}</h2>
                            {day.date && <p>{day.date}</p>}
                          </div>
                          <span className="activity-count">{day.activities?.length ?? 0} activities</span>
                        </div>
                        <div className="day-body">
                          <img
                            src={dayImages[index % dayImages.length]}
                            alt={`Travel scenery for day ${day.day ?? index + 1}`}
                            className="day-image"
                            loading="lazy"
                          />
                          <div className="activity-list">
                            {(day.activities ?? []).map((activity, activityIndex) => (
                              <div className="activity-item" key={`${activity.time}-${activity.title}-${activityIndex}`}>
                                <span className="activity-symbol">{activityIndex === 0 ? "◷" : "⌖"}</span>
                                <div>
                                  <strong>{activity.title}</strong>
                                  {activity.time && <span className="activity-time">{activity.time}</span>}
                                  {activity.description && <p>{activity.description}</p>}
                                  {activity.location && <span className="activity-location">⌖ {activity.location}</span>}
                                  {activity.actions && activity.actions.length > 0 && (
                                    <div className="activity-actions">
                                      {activity.actions.map((action) => (
                                        <a
                                          key={`${action.label}-${action.url}`}
                                          href={action.url}
                                          target="_blank"
                                          rel="noopener noreferrer"
                                        >
                                          {action.label}
                                        </a>
                                      ))}
                                    </div>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      </div>
                    </article>
                  ))}
                </div>
              ) : (
                <div className="empty-state">
                  <div className="empty-icon">✧</div>
                  <h2>Your itinerary starts with a conversation</h2>
                  <p>Tell Wanderwise where you want to go. Once the details are ready, your day-by-day plan will be organized here.</p>
                  <button className="primary-button" onClick={() => setView("home")}>Start planning <span>→</span></button>
                </div>
              )}
            </section>
          )}

          {view === "details" && (
            <section className="page-panel">
              <div className="page-heading">
                <div>
                  <span className="eyebrow dark">MADE FOR YOUR KIND OF TRAVEL</span>
                  <h1>Trip Details</h1>
                  <p>Edit the details saved for this trip.</p>
                </div>
              </div>

              {trip ? (
                <form className="trip-details-form" onSubmit={handleSaveTripDetails}>
                  <label>
                    Trip title
                    <input
                      value={editTitle}
                      onChange={(event) => setEditTitle(event.target.value)}
                      maxLength={255}
                    />
                  </label>

                  <label>
                    Origin
                    <input
                      value={editOrigin}
                      onChange={(event) => setEditOrigin(event.target.value)}
                      maxLength={255}
                      placeholder="Starting city"
                    />
                  </label>

                  <label>
                    Destination
                    <input
                      value={editDestination}
                      onChange={(event) => setEditDestination(event.target.value)}
                      maxLength={255}
                      placeholder="Where you want to go"
                    />
                  </label>

                  <label>
                    Duration (days)
                    <input
                      type="number"
                      min="1"
                      step="1"
                      value={editDuration}
                      onChange={(event) => setEditDuration(event.target.value)}
                      placeholder="Number of days"
                    />
                  </label>

                  <label>
                    Start date
                    <input
                      type="date"
                      value={editStartDate}
                      max={editEndDate || undefined}
                      onChange={(event) => setEditStartDate(event.target.value)}
                    />
                  </label>

                  <label>
                    End date
                    <input
                      type="date"
                      value={editEndDate}
                      min={editStartDate || undefined}
                      onChange={(event) => setEditEndDate(event.target.value)}
                    />
                  </label>

                  <label>
                    Date flexibility
                    <select
                      value={editDateFlexibility}
                      onChange={(event) => setEditDateFlexibility(event.target.value)}
                    >
                      <option value="">Not specified</option>
                      <option value="fixed">Fixed dates</option>
                      <option value="flexible">Flexible dates</option>
                      <option value="approximate">Approximate dates</option>
                    </select>
                  </label>

                  <label>
                    Total budget
                    <input
                      type="number"
                      min="0"
                      step="0.01"
                      value={editBudgetAmount}
                      onChange={(event) => setEditBudgetAmount(event.target.value)}
                      placeholder="Total trip budget"
                    />
                  </label>

                  <label>
                    Currency
                    <select
                      value={editBudgetCurrency}
                      onChange={(event) => setEditBudgetCurrency(event.target.value)}
                    >
                      <option value="INR">INR — Indian Rupee</option>
                      <option value="USD">USD — US Dollar</option>
                      <option value="EUR">EUR — Euro</option>
                      <option value="GBP">GBP — British Pound</option>
                    </select>
                  </label>

                  <label>
                    Number of travelers
                    <input
                      type="number"
                      min="1"
                      step="1"
                      value={editTravelersCount}
                      onChange={(event) => setEditTravelersCount(event.target.value)}
                      placeholder="Number of people"
                    />
                  </label>

                  <label>
                    Transport preference
                    <select
                      value={editTransportPreference}
                      onChange={(event) => setEditTransportPreference(event.target.value)}
                    >
                      <option value="">Not specified</option>
                      <option value="flight">Flight</option>
                      <option value="train">Train</option>
                      <option value="bus">Bus</option>
                      <option value="car">Car</option>
                      <option value="self-drive">Self-drive</option>
                      <option value="mixed">Mixed transport</option>
                    </select>
                  </label>

                  <label>
                    Accommodation preference
                    <select
                      value={editAccommodationPreference}
                      onChange={(event) =>
                        setEditAccommodationPreference(event.target.value)
                      }
                    >
                      <option value="">Not specified</option>
                      <option value="budget">Budget stay</option>
                      <option value="comfortable">Comfortable hotel</option>
                      <option value="luxury">Luxury hotel</option>
                      <option value="hostel">Hostel</option>
                      <option value="resort">Resort</option>
                      <option value="homestay">Homestay</option>
                    </select>
                  </label>

                  <label className="full-width-field">
                    Interests and preferences
                    <input
                      value={editPreferences}
                      onChange={(event) => setEditPreferences(event.target.value)}
                      placeholder="Beaches, nightlife, food, sightseeing"
                    />
                    <small>Separate interests with commas.</small>
                  </label>

                  <label className="full-width-field">
                    Description and preferences
                    <textarea
                      value={editDescription}
                      onChange={(event) => setEditDescription(event.target.value)}
                      rows={4}
                      placeholder="Trip notes and preferences"
                    />
                  </label>

                  {error && <p className="error-banner" role="alert">{error}</p>}

                  <button
                    className="primary-button"
                    type="submit"
                    disabled={detailsSaving || loading}
                  >
                    {detailsSaving ? "Saving..." : "Save changes"}
                  </button>
                </form>
              ) : (
                <div className="empty-state">
                  <h2>No trip selected</h2>
                  <p>Start a conversation or open a saved trip to edit its details.</p>
                  <button
                    className="primary-button"
                    onClick={() => setView("home")}
                  >
                    Continue in chat →
                  </button>
                </div>
              )}
            </section>
          )}
        </main>

        <aside className="itinerary-sidebar">
          <div className="preview-tabs">
            <button className={view === "itinerary" ? "selected" : ""} onClick={() => setView("itinerary")}>
              <span>▦</span> Itinerary
            </button>
            <button className={view === "details" ? "selected" : ""} onClick={() => setView("details")}>
              <span>♧</span> Trip Details
            </button>
          </div>

          <div className="preview-heading">
            <div>
              <h2>{itinerary ? "Your Travel Itinerary" : "Your journey awaits"}</h2>
              <p>{itinerary ? `${days.length}-day journey, designed around your preferences.` : "Your personalized trip plan will appear here."}</p>
            </div>
            {itinerary && <span className={`mini-status ${completed ? "done" : ""}`}>{completed ? "✓ Ready" : "In progress"}</span>}
          </div>

          {days.length > 0 ? (
            <div className="preview-days">
              {days.map((day, index) => (
                <button className="preview-day" key={`preview-${day.day}-${index}`} onClick={() => setView("itinerary")}>
                  <span className="preview-day-number">{String(day.day ?? index + 1).padStart(2, "0")}</span>
                  <div className="preview-day-content">
                    <strong>{day.activities?.[0]?.location || `Day ${day.day ?? index + 1}`}</strong>
                    <span className="preview-date">{day.date || `${day.activities?.length ?? 0} planned activities`}</span>
                    <div className="preview-activity">
                      <img src={dayImages[index % dayImages.length]} alt="" loading="lazy" />
                      <div>
                        {(day.activities ?? []).slice(0, 2).map((activity, activityIndex) => (
                          <span key={`${activity.title}-${activityIndex}`}>⌖ {activity.title}</span>
                        ))}
                        {(day.activities?.length ?? 0) > 2 && <em>+{day.activities!.length - 2} more activities</em>}
                      </div>
                    </div>
                  </div>
                </button>
              ))}
            </div>
          ) : (
            <div className="preview-empty">
              <div className="preview-empty-art">✧</div>
              <h3>A little planning goes a long way</h3>
              <p>Start a conversation to turn your travel ideas into a day-by-day itinerary.</p>
              <button onClick={() => setView("home")}>Plan a trip →</button>
            </div>
          )}

          <div className="preview-footer">
            <span className="footer-brand-mark">✦</span>
            <div>
              <strong>Ready for your next adventure?</strong>
              <span>Let's plan something wonderful.</span>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}


export default App;