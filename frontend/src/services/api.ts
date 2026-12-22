const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export type SupportedLanguage = "en" | "hi" | "mr";

export type CreateTripRequest = {
  title?: string | null;
  origin?: string | null;
  destination?: string | null;
  duration_days?: number | null;
  description?: string | null;

  start_date?: string | null;
  end_date?: string | null;
  date_flexibility?: string | null;

  budget_amount?: number | null;
  budget_currency?: string;
  travelers_count?: number | null;
  transport_preference?: string | null;
  accommodation_preference?: string | null;

  preferences?: string[];
};

export type Trip = {
  id: string;
  title: string | null;
  origin: string | null;
  destination: string | null;
  duration_days: number | null;
  description: string | null;

  start_date: string | null;
  end_date: string | null;
  date_flexibility: string | null;

  budget_amount: number | null;
  budget_currency: string;

  travelers_count: number | null;
  transport_preference: string | null;
  accommodation_preference: string | null;

  preferences: string[];

  created_at?: string;
  updated_at?: string;
};
// export type Trip = CreateTripRequest & {
//   id: string;
// };
export type UpdateTripRequest = Partial<CreateTripRequest>;

export type ClarificationQuestion = {
  question?: string;
  [key: string]: unknown;
};

export type ActivityAction = {
  label: string;
  url: string;
};

export type Activity = {
  time?: string | null;
  title: string;
  description?: string | null;
  location?: string | null;
  actions?: ActivityAction[];
};

export type ItineraryDay = {
  day: number;
  date?: string | null;
  activities: Activity[];
};

export type PlanningResult = {
  status: "needs_clarification" | "completed";
  response_message: string;
  questions: ClarificationQuestion[];
  trip_details: Record<string, unknown>;
  itinerary: {
    days: ItineraryDay[];
    [key: string]: unknown;
  } | null;
};

export type VoiceResponse = {
  transcript: string;
  detected_language: SupportedLanguage | string | null;
  is_mixed_language: boolean;
  planning_result: PlanningResult;
  audio: {
    content_type: string;
    data: string;
  };
};


async function request<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const token =
    typeof sessionStorage !== "undefined"
      ? sessionStorage.getItem("wanderwise_access_token")
      : null;

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      ...(options.body instanceof FormData
        ? {}
        : options.body
          ? { "Content-Type": "application/json" }
          : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`HTTP ${response.status}: ${detail}`);
  }

  return response.json() as Promise<T>;
}


export type AuthTokenResponse = {
  access_token: string;
  token_type: string;
};

export async function login(
  email: string,
  password: string,
): Promise<AuthTokenResponse> {
  const formData = new URLSearchParams();
  formData.set("username", email.trim());
  formData.set("password", password);

  const response = await fetch(
    `${API_BASE_URL}/api/v1/auth/login`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: formData.toString(),
    },
  );

  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(
      body?.detail || `Login failed: HTTP ${response.status}`,
    );
  }

  return response.json() as Promise<AuthTokenResponse>;
}



export async function register(
  email: string,
  password: string,
): Promise<{ id: string; email: string; is_active: boolean }> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/auth/register`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email: email.trim(),
        password,
      }),
    },
  );

  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(
      body?.detail || `Registration failed: HTTP ${response.status}`,
    );
  }

  return response.json();
}


export function createTrip(
  data: CreateTripRequest,
): Promise<Trip> {
  return request<Trip>("/api/v1/trips/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function updateTrip(
  tripId: string,
  data: UpdateTripRequest
): Promise<Trip> {
  const token = sessionStorage.getItem("wanderwise_access_token");

  const response = await fetch(
    `http://127.0.0.1:8000/api/v1/trips/${tripId}`,
    {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: JSON.stringify(data),
    }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(error?.detail ?? "Unable to update trip.");
  }

  return response.json();
}

export async function deleteTrip(tripId: string): Promise<void> {
  const token =
    typeof sessionStorage !== "undefined"
      ? sessionStorage.getItem("wanderwise_access_token")
      : null;

  const response = await fetch(
    `${API_BASE_URL}/api/v1/trips/${encodeURIComponent(tripId)}`,
    {
      method: "DELETE",
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    },
  );

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Could not delete trip: HTTP ${response.status}: ${detail}`);
  }
}

export function getTrips(): Promise<Trip[]> {
  return request<Trip[]>("/api/v1/trips/");
}

export function sendMessage(
  tripId: string,
  content: string,
  responseLanguage?: SupportedLanguage,
): Promise<PlanningResult> {
  return request<PlanningResult>(
    `/api/v1/trips/${encodeURIComponent(tripId)}/message`,
    {
      method: "POST",
      body: JSON.stringify({
        content,
        ...(responseLanguage
          ? { response_language: responseLanguage }
          : {}),
      }),
    },
  );
}

export function getMessages(
  tripId: string,
): Promise<unknown[]> {
  return request<unknown[]>(
    `/api/v1/trips/${encodeURIComponent(tripId)}/messages`,
  );
}

export type SavedItineraryItem = {
  id: string;
  trip_id: string;
  day_number: number;
  date: string | null;
  time: string | null;
  title: string;
  description: string;
  location: string | null;
  created_at: string;
  updated_at: string;
};

export function getItinerary(
  tripId: string,
): Promise<SavedItineraryItem[]> {
  return request<SavedItineraryItem[]>(
    `/api/v1/trips/${encodeURIComponent(tripId)}/itinerary`,
  );
}

export async function sendVoice(
  tripId: string,
  audio: Blob,
  language: SupportedLanguage,
): Promise<VoiceResponse> {
  const token = sessionStorage.getItem("wanderwise_access_token");

  if (!token) {
    throw new Error("Not authenticated. Please sign in again.");
  }

  const formData = new FormData();

  const mimeType = audio.type || "audio/webm";
  const extension = mimeType.includes("mp4") ? "mp4" : "webm";

  formData.append("file", audio, `voice.${extension}`);
  formData.append("language", language);

  const response = await fetch(
    `${API_BASE_URL}/api/v1/trips/${encodeURIComponent(tripId)}/voice`,
    {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: formData,
    },
  );

  if (!response.ok) {
    const errorBody = await response.json().catch(() => null);
    throw new Error(
      errorBody?.detail || `Voice request failed: HTTP ${response.status}`,
    );
  }

  return response.json() as Promise<VoiceResponse>;
}
