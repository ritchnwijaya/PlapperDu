export const useChallengesApi = () => {
  const { api } = useApiClient();

  const getDashboard = async () => {
    try {
      const response = await api.get('challenges/dashboard/');
      return response.data;
    } catch (error) {
      console.error('Error fetching challenges dashboard:', error);
      throw error;
    }
  };

  /**
   * Helper to ensure a progress object exists for a challenge.
   * If it doesn't exist, it creates one.
   * If it exists, it returns it.
   */
  const createProgress = async (challengeId: number | string) => {
    try {
      const response = await api.post('challenges/progress/', { challenge: challengeId });
      return response.data;
    } catch (error) {
      console.error('Error creating challenge progress:', error);
      throw error;
    }
  };

  const completeChallenge = async (progressId: number | string) => {
    try {
      // Send local day index (0=Mon, 6=Sun) for timezone accuracy
      const jsDay = new Date().getDay(); // JS: 0=Sun, 1=Mon, ..., 6=Sat
      const dayIndex = jsDay === 0 ? 6 : jsDay - 1; // Convert to 0=Mon, 6=Sun
      
      const response = await api.post(`challenges/progress/${progressId}/complete/`, { day_index: dayIndex });
      return response.data;
    } catch (error) {
      console.error('Error completing challenge:', error);
      throw error;
    }
  };

  const toggleFavorite = async (progressId: number | string, isFavorite: boolean) => {
    try {
      // Standard PATCH to update the boolean field
      const response = await api.patch(`challenges/progress/${progressId}/`, { is_favorite: isFavorite });
      return response.data;
    } catch (error) {
      console.error('Error toggling favorite:', error);
      throw error;
    }
  };

  return {
    getDashboard,
    createProgress,
    completeChallenge,
    toggleFavorite
  };
};
