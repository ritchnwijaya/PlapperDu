import { defineStore } from 'pinia';
import { useApiClient } from "~/composables/apiClient";

export const useNotificationStore = defineStore('notifications', {
  state: () => ({
    notifications: [],
    loading: false
  }),
  getters: {
    unreadCount: (state) => state.notifications.filter(n => !n.is_read).length
  },
  actions: {
    async loadNotifications() {
      const { fetchNotifications } = useApiClient();
      this.loading = true;
      try {
        const data = await fetchNotifications();
        this.notifications = data || [];
      } finally {
        this.loading = false;
      }
    },
    async markAsRead(id) {
      const { markNotificationAsRead } = useApiClient();
      try {
        await markNotificationAsRead(id);
        const index = this.notifications.findIndex(n => n.id === id);
        if (index !== -1) {
          this.notifications[index].is_read = true;
        }
      } catch (err) {
        console.error("Failed to mark as read", err);
      }
    }
  }
});