const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export type SupportedLanguage = "en" | "hi" | "mr";

export type CreateTripRequest = {
  title: string;
  origin: string;
  destination: string;
  duration_days: number;
  description: string;
};

export type Trip = CreateTripRequest & {
  id: string;
};

export type ClarificationQuestion = {
  question?: string;
  [key: string]: unknown;
};

export type Activity = {
  time?: string | null;
  title: string;
  description?: string | null;
  location?: string | null;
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
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      ...(options.body instanceof FormData
        ? {}
        : options.body
          ? { "Content-Type": "application/json" }
          : {}),
      ...options.headers,
    },
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`HTTP ${response.status}: ${detail}`);
  }

  return response.json() as Promise<T>;
}

export function createTrip(
  data: CreateTripRequest,
): Promise<Trip> {
  return request<Trip>("/api/v1/trips/", {
    method: "POST",
    body: JSON.stringify(data),
  });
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





export async function sendVoice(
  tripId: string,
  audio: Blob,
  language: SupportedLanguage,
): Promise<VoiceResponse> {
  const formData = new FormData();

  const mimeType = audio.type || "audio/webm";
  const extension = mimeType.includes("mp4") ? "mp4" : "webm";

  formData.append("file", audio, `voice.${extension}`);
  formData.append("language", language);

  const response = await fetch(
    `${API_BASE_URL}/api/v1/trips/${tripId}/voice`,
    {
      method: "POST",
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


