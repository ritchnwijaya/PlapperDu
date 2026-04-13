// composables/useAuth.js

export const useAuth = () => {
  // Use the shared instance (ensures Base URL is correct)
  const { api } = useApiClient(); 
  
  const token = useCookie('auth_token', { 
    path: '/',
    maxAge: 60 * 60 * 24 * 7 
  });
  
  const user = useState('auth_user', () => null);

  // --- 1. SIGN UP ---
  const signUp = async (username, email, password,preferred_language) => {
    try {
      // using api.post ensures we use the correct API_BASE from useApiClient
      const response = await api.post('users/signup/', { username, email, password,preferred_language });
      return response.data;
    } catch (error) {
      // Try to get a specific error message (e.g., "Email already exists")
      const data = error.response?.data || {};
      const firstError = Object.values(data).flat()[0]; 
      const msg = firstError || 'Signup failed';
      throw new Error(msg);
    }
  };

  // --- 2. FETCH USER PROFILE ---
  const fetchMe = async () => {
    // If no token, stop immediately
    if (!token.value) return;

    try {
      const response = await api.get('users/me/'); 
      user.value = response.data;
    } catch (e) {
      // Only logout on 401
      if (e.response?.status === 401) {
        console.error("FetchMe 401: Token invalid or expired.");
        logout();
      }
    }
  };

  // --- 3. LOGIN ---

  const login = async (username, password,preferred_language) => {
    try {
      // The interceptor now handles removing the Authorization header
      const response = await api.post('users/login/', { username, password,preferred_language });
      
      const receivedToken = response.data.token || response.data.key;
      if (!receivedToken) throw new Error("No token received");
      
      token.value = receivedToken; 
      await fetchMe();
      return response.data;
    } catch (error) {
      // Pull correct error message from Django
      const msg = error.response?.data?.error || error.response?.data?.detail || 'Login failed';
      throw new Error(msg);
    }
  };

  // --- 4. LOGOUT ---
  const logout = async () => {
    const childrenStore = useChildrenStore();
    const token = useCookie('auth_token');
    token.value = null;
    childrenStore.clearData();
    return navigateTo('/login');
  };

  // --- 5. FAMILY ---
  const createFamily = async (name) => {
    const response = await api.post('families/', { name });
    // Optionally refresh user/me if family info is part of user profile
    await fetchMe(); 
    return response.data;
  };

  const joinFamily = async (code) => {
    const response = await api.post('families/join/', { code });
    // Optionally refresh user/me
    await fetchMe();
    return response.data;
  };

  // Don't forget to expose signUp here!
  return { user, token, login, signUp, logout, fetchMe, createFamily, joinFamily };
};