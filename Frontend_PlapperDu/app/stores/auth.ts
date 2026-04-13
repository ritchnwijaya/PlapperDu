import { defineStore } from 'pinia'

interface User {
  username: string
  email: string
  weekly_reminders_enabled: boolean;
  task_reminders_enabled: boolean;
  daily_shorts_enabled: boolean;
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null as User | null,
  }),
  
  getters: {
    isLoggedIn: (state) => !!state.user,
    username: (state) => state.user?.username ?? '',
  },

  actions: {
    // This action would handle checking localStorage and populating the state
    initializeUser() {
      const stored = localStorage.getItem('authUser')
      if (stored) {
        try {
          this.user = JSON.parse(stored) as User
        } catch (e) {
          console.error('Failed to parse authUser:', e)
          this.user = null
        }
      }
    },

    setUserData(userData: User) {
    this.user = userData;
    localStorage.setItem('authUser', JSON.stringify(userData));
  },
    
    // This action would be called when the user logs in
    login(userData: User) {
      this.user = userData
      localStorage.setItem('authUser', JSON.stringify(userData))
    },
    
    // This action would be called when the user logs out
    logout() {
      this.user = null
      localStorage.removeItem('authUser')
    },

    updateNotificationSettings(weekly: boolean, task: boolean, daily: boolean) {
      if (this.user) {
        this.user = {
          ...this.user,
          weekly_reminders_enabled: weekly,
          task_reminders_enabled: task,
          daily_shorts_enabled: daily
        };

        localStorage.setItem('authUser', JSON.stringify(this.user));
      } else {
        console.error("No user found in store to update!");
      }
    }
  },
})