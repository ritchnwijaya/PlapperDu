import type { AxiosError } from 'axios'
import type { ChildProfile } from '~/types/child'


const extractMessage = (error: unknown) => {
  const axiosError = error as AxiosError<any>
  const data = axiosError?.response?.data as Record<string, any> | undefined
  return (
    data?.detail ||
    data?.error ||
    data?.message ||
    axiosError?.message ||
    'Unknown children API error.'
  )
}

const deriveBirthdateFromAge = (ageInMonths?: number | null) => {
  const months = Number(ageInMonths)
  if (!Number.isFinite(months)) {
    return null
  }

  const birth = new Date()
  birth.setDate(1)
  birth.setMonth(birth.getMonth() - months)
  return birth.toISOString().slice(0, 10)
}

export const normalizeChildProfile = (raw: any): ChildProfile => {
  const rawAge = raw?.age_in_months ?? raw?.ageInMonths
  const ageInMonths = Number(rawAge)
  const birthdate = raw?.birthdate || raw?.date_of_birth || deriveBirthdateFromAge(ageInMonths)
  const familyId = raw?.family_id ?? raw?.family ?? null

  let languages = raw?.languages ?? raw?.language ?? ''
  if (Array.isArray(languages)) {
    languages = languages.filter(Boolean).join(', ')
  }

  const id = Number(raw?.id ?? raw?.pk ?? 0)

  return {
    id,
    name: raw?.name || raw?.childName || '',
    birthdate: birthdate || null,
    age_in_months: Number.isFinite(ageInMonths) ? ageInMonths : null,
    languages: languages || '',
    main_language: raw?.main_language ?? raw?.mainLanguage ?? null,
    avatar: raw?.avatar ?? raw?.image ?? null,
    language_phase: raw?.language_phase ?? raw?.languagePhase ?? null,
    relationship: raw?.relationship ?? null,
    isActive: !!(raw?.is_active ?? raw?.isActive ?? false),
    family_id: familyId !== null ? Number(familyId) : null
  }
}

export const buildChildPayloadFromOnboarding = (form: Record<string, any>) => {
  const ageInMonths = Number(form.ageInMonths ?? form.age_in_months)
  const languages = Array.isArray(form.languages)
    ? form.languages.filter(Boolean)
    : typeof form.languages === 'string'
      ? form.languages.split(',').map((entry) => entry.trim()).filter(Boolean)
      : []

  return {
    name: form.childName ?? form.name,
    age_in_months: Number.isFinite(ageInMonths) ? ageInMonths : null,
    birthdate: deriveBirthdateFromAge(ageInMonths),
    languages: languages.join(', '),
    main_language: form.mainLanguage ?? form.main_language ?? null
  }
}

export const listChildren = async (): Promise<ChildProfile[]> => {
  const {api} = useApiClient()
  try {
    const response = await api.get('children/')
    const items: any[] = Array.isArray(response.data) ? response.data : []
    return items.map(normalizeChildProfile)
  } catch (error) {
    throw new Error(extractMessage(error))
  }
}

export const createChildProfile = async (payload: Record<string, any>): Promise<ChildProfile> => {
  const {api} = useApiClient()
  try {
    const response = await api.post('children/', payload)
    return normalizeChildProfile(response.data)
  } catch (error) {
    throw new Error(extractMessage(error))
  }
}

export const setActiveChild = async (childId: number): Promise<ChildProfile> => {
  const { api } = useApiClient();
  try {
    const response = await api.post(`children/${childId}/set-active/`);
    return normalizeChildProfile(response.data);
  } catch (error) {
    throw new Error(extractMessage(error));
  }
};

export const updateChildProfile = async (
  childId: number,
  payload: Record<string, any>
): Promise<ChildProfile> => {
  const { api } = useApiClient()
  try {
    const response = await api.patch(`children/${childId}/`, payload)
    return normalizeChildProfile(response.data)
  } catch (error) {
    throw new Error(extractMessage(error))
  }
}
