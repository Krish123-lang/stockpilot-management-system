import { apiClient } from "../lib/apiClient";
import type {
  AppNotification,
  NotificationPreferences,
} from "../types/notifications";

export const notificationService = {
  list: async (): Promise<AppNotification[]> => {
    const { data } = await apiClient.get<AppNotification[]>("/api/v1/notifications");
    return data;
  },
  markRead: (id: string) => apiClient.post(`/api/v1/notifications/${id}/read`),
  preferences: async (): Promise<NotificationPreferences> => {
    const { data } = await apiClient.get<NotificationPreferences>(
      "/api/v1/notification-preferences"
    );
    return data;
  },
  updatePreferences: (payload: NotificationPreferences) =>
    apiClient.patch("/api/v1/notification-preferences", payload),
};
