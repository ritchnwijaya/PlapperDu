/**
 * Children Pinia store.
 *
 * Manages the list of child profiles across all of the user's families.
 * The active child is tracked per-family via the backend Membership model
 * and locally via localStorage for session persistence.
 */
import { defineStore } from 'pinia';
import { useApiClient } from '~/composables/apiClient';
import { useFamilyStore } from '~/stores/familyStore';
import { 
    // buildChildPayloadFromOnboarding, 
    // createChildProfile, 
    // generateChildShareCode, 
    // linkChildByCode, 
    setActiveChild as setActiveChildApi,
    listChildren, 
    normalizeChildProfile,
    updateChildProfile
} from '~/utils/childClient';

export const useChildrenStore = defineStore('children', {
    state: () => ({
        children: [],
        loading: false,
        error: null
    }),

    getters: {
        activeChild: (state) => {
            const familyStore = useFamilyStore();
            const familyId = familyStore.activeFamilyId;
            const familyKids = familyId 
                ? state.children.filter(c => c.family_id == familyId) 
                : state.children;
            const active = familyKids.find(c => c.isActive);
            if (active) return active;

            return familyKids[0] || null;
        },
        // Dynamically derive the ID from the active child
        activeChildId() {
            return this.activeChild?.id || null;
        }
    },

    actions: {

        clearData() {
            this.children = [];
            this.loading = false;
            this.error = null;
            this.shareCodes = {};
            if (typeof window !== 'undefined') {
                localStorage.removeItem('activeChildId');
            }
        },
        
        async fetchChildren() {
            this.loading = true;
            this.error = null;
            // Use the client composable
            const { api } = useApiClient(); 

            try {
                // The client func should use the api instance, 
                // but if listChildren imports its own, that's fine too.
                const children = await listChildren(); 
                this.children = children;

                // Restore active child from LocalStorage if available
                if (this.children.length > 0 && !this.activeChildId) { 
                    const storedId = (typeof window !== 'undefined' && window.localStorage)
                        ? Number(localStorage.getItem('activeChildId'))
                        : null;

                    if (storedId && this.children.some(c => c.id === storedId)) {
                        await this.setActiveChild(storedId);
                    } else if (this.children.length > 0) {
                        // Default to first child if no stored ID or stored ID invalid
                        await this.setActiveChild(this.children[0].id);
                    }
                }
            } catch (err) {
                console.error("Fehler beim Laden der Kinder:", err);
                this.error = err?.message || "Profile konnten nicht geladen werden.";
            } finally {
                this.loading = false;
            }

        },

        async setActiveChild(id) {
            try {
                this.loading = true;
                const familyStore = useFamilyStore();
                await setActiveChildApi(id); 
                const selectedChild = this.children.find(c => c.id === id);
                if (selectedChild && selectedChild.family_id !== familyStore.activeFamilyId) {
                    await familyStore.setActiveFamily(selectedChild.family_id);
                }

                this.children.forEach(child => {
                    child.isActive = (child.id === id);
                });
                
                localStorage.setItem('activeChildId', id);
                const updatedChildren = await listChildren(); 
                this.children = [...updatedChildren];
            } catch (err) {
                console.error("[Store] setActiveChild error", err);
                this.error = err?.message || "Profil konnte nicht gewechselt werden.";
            } finally {
                this.loading = false;
            }
        },

        async deleteChild(id) {
            this.loading = true;
            this.error = null;
            const { api } = useApiClient();
            try {
                await api.delete(`children/${id}/`);
                this.children = this.children.filter(c => c.id !== id);
                if (this.activeChildId === id && this.children.length) {
                    await this.setActiveChild(this.children[0].id);
                }
            } catch (err) {
                this.error = err?.message || "Kind konnte nicht gelöscht werden.";
                throw err;
            } finally {
                this.loading = false;
            }
        },

        async updateChild(id, payload) {
            this.loading = true;
            this.error = null;
            try {
                const updated = await updateChildProfile(id, payload);
                this.upsertChild(updated);
                return updated;
            } catch (err) {
                this.error = err?.message || "Kind konnte nicht gespeichert werden.";
                throw err;
            } finally {
                this.loading = false;
            }
        },

        upsertChild(child) {
            const normalized = normalizeChildProfile(child);
            const idx = this.children.findIndex(c => c.id === normalized.id);
            if (idx !== -1) {
                this.children[idx] = normalized;
            } else {
                this.children.push(normalized);
            }
            if (!this.activeChildId) {
                this.setActiveChild(normalized.id);
            }
            return normalized;
        }
    }
});
