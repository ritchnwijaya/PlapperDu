export const usePracticeApi = () => {
  const { api } = useApiClient();

  const getDashboard = async () => {
    try {
      const response = await api.get('practice/exercises/dashboard/');
      return response.data;
    } catch (error) {
      console.error('Error fetching practice dashboard:', error);
      throw error;
    }
  };

  const startExercise = async (id: number | string) => {
    try {
      const response = await api.post('practice/progress/start/', { exercise: id });
      return response.data;
    } catch (error) {
        console.error('Error starting exercise:', error);
      throw error;
    }
  };

  const completeExercise = async (id: number | string, data: any = {}) => {
    try {
      const response = await api.post('practice/progress/complete/', { exercise: id, ...data });
      return response.data;
    } catch (error) {
        console.error('Error completing exercise:', error);
      throw error;
    }
  };

  const logDailyPractice = async (id: number | string) => {
    try {
        const response = await api.post('practice/progress/log_daily/', { exercise: id });
        return response.data;
    } catch (error) {
        console.error('Error logging daily practice:', error);
        throw error;
    }
  }

  const removeExercise = async (id: number | string) => {
    try {
        const response = await api.post('practice/progress/remove/', { exercise: id });
        return response.data;
    } catch (error) {
        console.error('Error removing exercise:', error);
        throw error;
    }
  }

  return {
    getDashboard,
    startExercise,
    completeExercise,
    logDailyPractice,
    removeExercise
  };
};