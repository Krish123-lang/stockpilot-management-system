import axios from "axios";

interface ApiErrorBody {
  error?: { message?: string };
  detail?: string;
}

export function apiError(error: unknown): string {
  if (axios.isAxiosError<ApiErrorBody>(error)) {
    const body = error.response?.data;
    const message = body?.error?.message ?? body?.detail;
    if (message) {
      try {
        const parsed = JSON.parse(message);
        if (Array.isArray(parsed) && typeof parsed[0]?.message === "string") {
          return parsed[0].message;
        }
        if (parsed?.message && typeof parsed.message === "string") return parsed.message;
      } catch {
        // plain text message
      }
      return message;
    }
    return error.message;
  }
  return "Something went wrong.";
}
