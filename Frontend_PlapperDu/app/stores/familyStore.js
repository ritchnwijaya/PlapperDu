/**
 * Family Pinia store.
 *
 * Central state for the user's families, active family selection, roles,
 * and invite codes.  All family-scoped permission checks (canInvite,
 * canDoTests, canEditVocab, canAddDiary) are derived as getters from
 * the active family's `my_permissions` array returned by the backend.
 */
import { defineStore } from 'pinia';
import { useApiClient } from '~/composables/apiClient';

export const useFamilyStore = defineStore('family', {
    state: () => ({
        families: [],
        activeFamilyId: null,
        loading: false,
        error: null,
        roles: [],
        currentInviteCode: null
    }),

    getters: {
        activeFamily: (state) => {
            if (!state.activeFamilyId) return state.families[0] || null;
            return state.families.find(f => f.id == state.activeFamilyId) || state.families[0] || null;
        },
        
        // 1. Can Invite? (Leader)
        canInvite(state) {
            return this.activeFamily?.my_permissions?.includes('add_familyinvite') ?? false;
        },
        
        // 2. Can Do Assessments? (Leader Only)
        // Checks specifically for 'add_assessmenthistory'
        canDoTests(state) {
            return this.activeFamily?.my_permissions?.includes('add_assessmenthistory') ?? false;
        },

        // 3. Can Edit Vocabulary/Diary? (Leader + Editor)
        // We use 'change_child' as the proxy permission for editing vocab
        canEditVocab(state) {
            return this.activeFamily?.my_permissions?.includes('change_child') ?? false;
        },

        // Legacy support if you use this elsewhere
        canEditProgress(state) {
            return this.activeFamily?.my_permissions?.includes('add_assessmenthistory') ?? false;
        },
        canDoTests(state) {
            return this.activeFamily?.my_permissions?.includes('add_assessmenthistory') ?? false;
        },

        // 2. Can Edit Vocab? (Leader + Editor)
        canEditVocab(state) {
            return this.activeFamily?.my_permissions?.includes('change_child') ?? false;
        },

        // 3. NEW: Can Write Diary? (Everyone)
        canAddDiary(state) {
            // Checks for the specific diary permission we just added
            return this.activeFamily?.my_permissions?.includes('add_diaryentry') ?? false;
        },
    },

    actions: {
        async fetchFamilies() {
            this.loading = true;
            this.error = null;
            const { api } = useApiClient();
            
            try {
                const response = await api.get('/families/');
                this.families = response.data;
                
                // Set active based on backend flag (persistent session)
                const active = this.families.find(f => f.is_active);
                if (active) {
                    this.activeFamilyId = active.id;
                } else if (this.families.length > 0 && !this.activeFamilyId) {
                    this.activeFamilyId = this.families[0].id;
                } else if (this.families.length === 0) {
                    this.activeFamilyId = null;
                }
            } catch (err) {
                console.error('Error fetching families:', err);
                this.error = err.response?.data?.detail || err.message || 'Failed to load families';
            } finally {
                this.loading = false;
            }
        },

        async fetchRoles() {
            const { api } = useApiClient();
            try {
                const response = await api.get('/families/roles/');
                this.roles = response.data;
            } catch (err) {
                console.error('Error fetching roles:', err);
            }
        },

        async createFamily(name) {
            this.loading = true;
            this.error = null;
            const { api } = useApiClient();

            try {
                const response = await api.post('/families/', { name });
                // Re-fetch or push to list
                await this.fetchFamilies();
                this.activeFamilyId = response.data.id;
                return response.data;
            } catch (err) {
                console.error('Error creating family:', err);
                throw new Error(err.response?.data?.detail || 'Failed to create family');
            } finally {
                this.loading = false;
            }
        },

        async joinFamily(code) {
            this.loading = true;
            this.error = null;
            const { api } = useApiClient();

            try {
                const response = await api.post('/families/join/', { code });
                await this.fetchFamilies();
                this.activeFamilyId = response.data.id;
                return response.data;
            } catch (err) {
                console.error('Error joining family:', err);
                throw new Error(err.response?.data?.detail || 'Failed to join family');
            } finally {
                this.loading = false;
            }
        },

        async generateInvite(roleId) {
            if (!this.activeFamilyId) return;
            
            const { api } = useApiClient();
            try {
                const response = await api.post(`/families/${this.activeFamilyId}/invite/`, {
                    role_id: roleId
                });
                this.currentInviteCode = response.data.code;
                return response.data;
            } catch (err) {
                console.error('Error generating invite:', err);
                throw new Error(err.response?.data?.detail || 'Failed to generate invite');
            }
        },

        async setActiveFamily(id) {
            this.activeFamilyId = Number(id) || id;
            const { api } = useApiClient();
            try {
                // Determine new active child for this family is handled by backend state
                await api.post(`/families/${id}/set-active/`);
            } catch (err) {
                console.error('Failed to set active family on backend', err);
            }
        }
    }
});
