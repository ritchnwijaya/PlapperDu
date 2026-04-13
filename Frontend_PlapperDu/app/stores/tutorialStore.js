import { defineStore } from 'pinia';
import { useApiClient } from '~/composables/apiClient';

export const useTutorialStore = defineStore('tutorial', {
    state: () => ({
        isActive: false,
        allScreens: [],   // Holds ALL screens from the backend
        activeQueue: [],  // The specific screens showing NOW (e.g. only 'challenges')
        currentScreenIndex: 0,
        seenGroups: [],   // Tracks which groups the user has finished
    }),
    
    getters: {
        // We now look at activeQueue, not allScreens
        currentScreen: (state) => state.activeQueue[state.currentScreenIndex],
        isLastScreen: (state) => state.activeQueue.length > 0 && state.currentScreenIndex === state.activeQueue.length - 1,
    },

    actions: {
        async initTutorial() {
            // 1. Load seen groups from LocalStorage
            if (import.meta.client) {
                const seen = localStorage.getItem('lesa_seen_tutorials');
                if (seen) {
                    try {
                        this.seenGroups = JSON.parse(seen);
                    } catch (e) {
                        this.seenGroups = [];
                    }
                }
            }

            // 2. Fetch all screens from backend
            const { api } = useApiClient();
            try {
                const res = await api.get('/tutorial/screens/');
                this.allScreens = res.data;
            } catch (e) {
                console.error("Tutorial load failed", e);
            }
        },

        /**
         * Starts a specific tutorial flow (e.g., 'onboarding', 'challenges').
         * Checks if the user has already seen it.
         */
        startGroup(groupName, force = false) {
            // If we've seen this group and aren't forcing it, do nothing.
            if (!force && this.seenGroups.includes(groupName)) {
                return;
            }

            // Filter screens that belong to this group
            const groupScreens = this.allScreens.filter(s => s.group === groupName);

            if (groupScreens.length === 0) {
                console.warn(`Tutorial group '${groupName}' not found or empty.`);
                return;
            }

            // Activate
            this.activeQueue = groupScreens;
            this.currentScreenIndex = 0;
            this.isActive = true;
        },

        checkRoute(currentPath) {
            if (!this.isActive || !this.currentScreen) return false;

            const targetScreen = this.currentScreen;
            
            // If the screen has no specific route requirement, it matches everything (overlays)
            if (!targetScreen.route_path) return true;

            // Normalize paths: remove trailing slashes
            const normCurrent = currentPath.replace(/\/$/, '');
            const normTarget = targetScreen.route_path.replace(/\/$/, '');

            // Check if current path matches target
            const isMatch = normCurrent === normTarget || normCurrent.endsWith(normTarget);

            return isMatch;
        },

        advanceStep() {
            if (!this.isLastScreen) {
                this.currentScreenIndex++;
            } else {
                this.endTutorial();
            }
        },

        endTutorial() {
            // 1. Mark the current group as "Seen"
            if (this.currentScreen && this.currentScreen.group) {
                const group = this.currentScreen.group;
                if (!this.seenGroups.includes(group)) {
                    this.seenGroups.push(group);
                    if (import.meta.client) {
                        localStorage.setItem('lesa_seen_tutorials', JSON.stringify(this.seenGroups));
                    }
                }
            }

            // 2. Reset State
            this.isActive = false;
            this.activeQueue = [];
            this.currentScreenIndex = 0;
        }
    }
});