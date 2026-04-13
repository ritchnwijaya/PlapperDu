import type { AxiosError } from 'axios';
// Import the shared composable that has the interceptors
import { useApiClient } from '~/composables/apiClient';

export type OnboardingStatus = {
  has_completed_parent_onboarding: boolean;
  has_completed_child_onboarding: boolean;
  parent_onboarding_completed_at?: string | null;
  child_onboarding_completed_at?: string | null;
  has_family: boolean;
};

export type ChildOnboardingResponse = {
  success: boolean;
  status: OnboardingStatus;
  child?: {
    id: number;
    name?: string;
  };
};

const extractErrorMessage = (error: unknown) => {
  const axiosError = error as AxiosError<any>;
  const data = axiosError?.response?.data as Record<string, any> | undefined;
  return (
    data?.detail ||
    data?.error ||
    data?.message ||
    axiosError?.message ||
    'Unknown onboarding error.'
  );
};

export const fetchOnboardingStatus = async (): Promise<OnboardingStatus> => {
  // Use the shared instance which has the 'Token' interceptor
  const { api } = useApiClient(); 
  try {
    const response = await api.get('onboarding/status/');
    return response.data as OnboardingStatus;
  } catch (error) {
    throw new Error(extractErrorMessage(error));
  }
};

export const completeParentOnboarding = async (payload: Record<string, any> = {}) => {
  const { api } = useApiClient();
  try {
    const response = await api.post('onboarding/parent/complete/', payload);
    return response.data as { success: boolean; status: OnboardingStatus };
  } catch (error) {
    throw new Error(extractErrorMessage(error));
  }
};

export const submitChildOnboarding = async (
  form: Record<string, any>,
  childId?: number
): Promise<ChildOnboardingResponse> => {
  const { api } = useApiClient();
  try {
    const payload = {
      ...form,
      ...(childId ? { child_id: childId } : {}),
    };
    const response = await api.post('onboarding/submit/', payload);
    return response.data as ChildOnboardingResponse;
  } catch (error) {
    throw new Error(extractErrorMessage(error));
  }
};
