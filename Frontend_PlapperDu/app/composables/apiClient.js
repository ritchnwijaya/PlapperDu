import axios from 'axios';

export const useApiClient = () => {
  const config = useRuntimeConfig();
  const API_BASE = config.public.apiBaseUrl;
  const API_BASE_CLEAN = API_BASE ? API_BASE.replace(/\/+$/, '') : 'http://127.0.0.1:8000';

  const api = axios.create({
    baseURL: API_BASE_CLEAN,
    withCredentials: true,
  });

  api.interceptors.request.use((reqConfig) => {
    const token = useCookie('auth_token').value;
    const authRoutes = ['users/login/', 'users/signup/', 'users/password-reset/', 'users/verify-email', 'users/resend-activation/'];
    const isAuthRoute = authRoutes.some(route => reqConfig.url.includes(route));

    if (token && !isAuthRoute) {
      reqConfig.headers.Authorization = `Bearer ${token}`;
    } else {
      delete reqConfig.headers.Authorization;
    }

    const isFormData = typeof FormData !== 'undefined' && reqConfig.data instanceof FormData;
    if (reqConfig.headers) {
      if (typeof reqConfig.headers.set === 'function') {
        if (isFormData) {
          reqConfig.headers.delete('Content-Type');
        } else {
          reqConfig.headers.set('Content-Type', 'application/json');
        }
      } else if (isFormData) {
        delete reqConfig.headers['Content-Type'];
        delete reqConfig.headers['content-type'];
      } else if (!reqConfig.headers['Content-Type'] && !reqConfig.headers['content-type']) {
        reqConfig.headers['Content-Type'] = 'application/json';
      }
    } else if (!isFormData) {
      reqConfig.headers = { 'Content-Type': 'application/json' };
    }

    let lang = reqConfig.params?.lang;

    // Fallbacks for client-only contexts.
    if (!lang && typeof window !== 'undefined') {
      const i18nCookie = document.cookie
        .split('; ')
        .find(row => row.startsWith('i18n_redirected='))
        ?.split('=')[1];

      const storedLang = localStorage.getItem('appLang');

      if (i18nCookie) {
        lang = i18nCookie;
      } else if (storedLang) {
        lang = storedLang;
      }

      const path = window.location.pathname || '';
      if (path.startsWith('/en/')) lang = 'en';
    }

    if (!lang) {
      lang = 'de';
    }

    reqConfig.params = { ...(reqConfig.params || {}), lang };

  return reqConfig;

  }
);

api.interceptors.response.use(
    (response) => response, 
    (error) => {
      // Use useAuth and useLocalePath inside the interceptor
      const { logout } = useAuth();
      const localePath = useLocalePath();

      if (error.response && error.response.status === 401) {
        // 1. Clear the local state/cookies
        logout(); 
        
        // 2. Redirect to login
        // The return is important to stop the original failed call
        return navigateTo(localePath('/login'));
      }
      return Promise.reject(error);
    }
  );

  const setSimulatedDate = async (dateStr) => {
    await api.post('content/dev/time-travel/', { simulated_date: dateStr });
  };

  const markStepStarted = async (stepId) => {
  await api.post(`content/steps/${stepId}/start/`);
};

  const markStepComplete = async (stepId) => {
    await api.post(`content/steps/${stepId}/complete/`);
  };

  const fetchOnboardingStatus = async () => {
    const response = await api.get('onboarding/status/');
    return response.data;
  };

async function fetchModulesList() {
    const response = await api.get('/content/modules/available/'); 
    return response.data;
}

  const fetchModuleData = async (moduleId) => {
    const response = await api.get(`content/modules/${moduleId}/`);
    return response.data;
  };

  const submitAssessmentResults = async (data) => {
    const response = await api.post('progress/submit/', data);
    return response.data;
  };

  const createFamily = async (name) => {
    const response = await api.post('/families/', { name });
    return response.data;
  };

  const joinFamily = async (code) => {
    const response = await api.post('/families/join/', { code });
    return response.data;
  };

  const resendActivationEmail = async (email) => {
    const response = await api.post('users/resend-activation/', { email });
    return response.data;
  };

  const verifyEmail = async (uid, token) => {
    const response = await api.post('users/verify-email/', { uid, token });
    return response.data;
  };

  const removeFamilyMember = async (familyId, memberId) => {
    const response = await api.delete(`/families/${familyId}/members/${memberId}/`);
    return response.data;
  };

  const leaveFamily = async (familyId) => {
    const response = await api.post(`/families/${familyId}/leave/`);
    return response.data;
  };

  const updateFamilyMemberRole = async (familyId, memberId, roleId) => {
    const response = await api.patch(`/families/${familyId}/members/${memberId}/`, {
      role_id: roleId
    });
    return response.data;
  };

  const fetchTimeline = async (lang) => {
    const config = lang ? { params: { lang } } : undefined;
    const response = await api.get('content/timeline/', config);
    return response.data;
  };

  const fetchCurrentUser = async () => {
    const response = await api.get('/users/me/');
    return response.data;
  };

  const fetchFamilies = async () => {
    const response = await api.get('/families/');
    return response.data;
  };

  const fetchChildren = async () => {
    const response = await api.get('/children/');
    return response.data;
  };

  const createChild = async (payload) => {
    const response = await api.post('/children/', payload);
    return response.data;
  };

  const deleteChild = async (childId) => {
    const response = await api.delete(`/children/${childId}/`);
    return response.data;
  };

  const fetchFamilyRoles = async () => {
    const response = await api.get('/families/roles/');
    return response.data;
  };

  const createFamilyInvite = async (familyId, roleId) => {
    const response = await api.post(`/families/${familyId}/invite/`, {
      role_id: roleId
    });
    return response.data;
  };

  const updateUserProfile = async (payload) => {
    const response = await api.patch('users/me/', payload);
    return response.data;
  };

  const deleteUserProfile = async () => {
    const response = await api.delete('users/me/');
    return response.data;
  };

  const fetchPracticeDashboard = async () => {
    const response = await api.get('practice/exercises/dashboard/');
    return response.data;
  };

  const startPracticeWeek = async (exerciseId) => {
    const response = await api.post('practice/progress/start/', { exercise: exerciseId });
    return response.data;
  };

  const completePracticeProgress = async (data) => {
    const response = await api.post('practice/progress/complete/', data);
    return response.data;
  };

  const requestPasswordReset = async (email) => {
    const response = await api.post('users/password-reset/', { email });
    return response.data?.detail || 'auth.resetSent';
  };

const confirmPasswordReset = async (token, password) => {
  try {
    const response = await api.post('users/password-reset/confirm/', { 
      token, 
      password 
    });
    return response.data?.status || 'Password wurde aktualisiert.';
  } catch (error) {
    const errorMsg = error.response?.data?.password?.[0] || 
                     error.response?.data?.detail || 
                     'Reset fehlgeschlagen.';
    throw new Error(errorMsg);
  }
};

const changePassword = async (old_password, new_password) => {
  try {
    const response = await api.post('users/change-password/', { 
      old_password,
      new_password
    });
    return response.data;
  } catch (error) {
    const data = error.response?.data;
    
    if (data && typeof data === 'object') {
      const firstError = Object.values(data).flat()[0];
      throw new Error(firstError); 
    }
    
    throw new Error('An unexpected error occurred.');
  }
};

const uploadProfileImage = async (file) => {
  const formData = new FormData();
  formData.append('avatar', file);

  const response = await api.patch('users/me/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

const updateNotificationSettings = async (settings) => {
    const response = await api.patch('notifications/settings/', settings);
    return response.data;
  };

const fetchNotifications = async () => {
  const response = await api.get('notifications/');
  return response.data;
};

const markNotificationAsRead = async (id) => {
  const response = await api.patch(`notifications/${id}/`);
  return response.data;
};

const markAllNotificationsAsRead = async () => {
    const response = await api.patch('notifications/');
    return response.data;
};


  return {
    api,
    setSimulatedDate,
    markStepStarted,
    markStepComplete,
    fetchOnboardingStatus,
    fetchModulesList,
    fetchModuleData,
    submitAssessmentResults,
    createFamily,
    joinFamily,
    resendActivationEmail,
    verifyEmail,
    removeFamilyMember,
    leaveFamily,
    updateFamilyMemberRole,
    fetchTimeline,
    fetchCurrentUser,
    fetchFamilies,
    fetchChildren,
    createChild,
    deleteChild,
    fetchFamilyRoles,
    createFamilyInvite,
    updateUserProfile,
    deleteUserProfile,
    fetchPracticeDashboard,
    startPracticeWeek,
    completePracticeProgress,
    requestPasswordReset,
    confirmPasswordReset,
    changePassword,
    uploadProfileImage,
    updateNotificationSettings,
    fetchNotifications,
    markNotificationAsRead,
    markAllNotificationsAsRead
  };
};

export const requestPasswordReset = async (email) => {
  const client = useApiClient();
  return client.requestPasswordReset(email);
};

export const confirmPasswordReset = async (token, password) => {
  const client = useApiClient();
  return client.confirmPasswordReset(token, password);
};

export const uploadProfileImage = async (file) => {
  const client = useApiClient();
  return client.uploadProfileImage(file);
};

export const updateNotificationSettings = async (settings) => {
  const client = useApiClient();
  return client.updateNotificationSettings(settings);
};

export const deleteUserProfile = async () => {
  const client = useApiClient();
  return client.deleteUserProfile();
};

export const fetchNotifications = async () => {
  const client = useApiClient();
  return client.fetchNotifications();
};

export const markNotificationAsRead = async (id) => {
  const client = useApiClient();
  return client.markNotificationAsRead(id);
};

export const markAllNotificationsAsRead = async () => {
  const client = useApiClient();
  return client.markAllNotificationsAsRead();
};
