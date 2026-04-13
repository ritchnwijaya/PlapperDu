import { defineStore } from 'pinia';
import { useApiClient } from '~/composables/apiClient';

export const useDiaryStore = defineStore('diary', {
    state: () => ({
        entries: [],
        loading: false
    }),
    
    actions: {
        async fetchEntries(childId) {
            if (!childId) return;
            this.loading = true;
            const { api } = useApiClient();
            try {
                // Fetch entries for this child
                const res = await api.get(`diary/entries/?child=${childId}`);
                this.entries = res.data;
            } catch (e) {
                console.error("Failed to load diary", e);
            } finally {
                this.loading = false;
            }
        },

        async addEntry(payload) {
            const { api } = useApiClient();
            try {
                const res = await api.post('diary/entries/', payload);
                // Add new entry to the top
                this.entries.unshift(res.data);
                return true;
            } catch (e) {
                console.error("Failed to save entry", e);
                throw e; 
            }
        },

        async updateEntry(id, payload) {
            const { api } = useApiClient();
            try {
                // PATCH request to update specific entry
                const res = await api.patch(`diary/entries/${id}/`, payload);
                
                // Update local state immediately
                const index = this.entries.findIndex(e => e.id === id);
                if (index !== -1) {
                    this.entries[index] = res.data;
                }
                return true;
            } catch (e) {
                console.error("Failed to update entry", e);
                throw e; 
            }
        },

        async deleteEntry(id) {
            const { api } = useApiClient();
            try {
                await api.delete(`diary/entries/${id}/`);
                
                this.entries = this.entries.filter(e => e.id !== id);
                
                return true;
            } catch (e) {
                console.error("Failed to delete entry", e);
                throw e; 
            }
        }
    }
});