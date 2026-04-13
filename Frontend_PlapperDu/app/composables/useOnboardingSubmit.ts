import { ref } from 'vue'
import { useI18n } from '#i18n'
import { submitChildOnboarding, type OnboardingStatus } from '~/utils/onboardingClient'
import { useChildrenStore } from '~/stores/childrenStore'
import type { OnboardingSectionDefinition } from './useOnboardingSchema'

export const useOnboardingSubmit = (
  form: Record<string, any>,
  schema?: OnboardingSectionDefinition[]
) => {
  const loading = ref(false)
  const message = ref('')
  const error = ref('')
  const lastStatus = ref<OnboardingStatus | null>(null)
  const invalidFields = ref<string[]>([])
  const childrenStore = useChildrenStore()

  const { t } = useI18n()

  const validateForm = () => {
    invalidFields.value = []

    if (!schema) {
      return true
    }

    const isFieldVisible = (field: OnboardingSectionDefinition['fields'][number]) => {
      if (typeof field.visible === 'function') {
        return field.visible(form)
      }
      return field.visible !== false
    }

    const isEmpty = (value: any) => {
      if (Array.isArray(value)) {
        return value.filter(Boolean).length === 0
      }
      if (typeof value === 'string') {
        return value.trim() === ''
      }
      return value === undefined || value === null
    }

    const invalid = schema
      .flatMap((section) => section.fields)
      .filter((field) => {
        if (!isFieldVisible(field)) {
          return false
        }

        const value = form[field.id]

        if (field.required && isEmpty(value)) {
          return true
        }

        if (field.validate) {
          return !field.validate(value)
        }

        return false
      })
      .map((field) => field.id)

    if (invalid.length > 0) {
      invalidFields.value = invalid
      error.value = t('onboarding.validation')
      return false
    }

    invalidFields.value = []
    return true
  }

  const submitForm = async () => {
    loading.value = true
    message.value = ''
    error.value = ''

    if (!validateForm()) {
      loading.value = false
      return null
    }

    try {
      // CHANGED: We now call the API directly. The backend creates the child.
      const response = await submitChildOnboarding(form)

      const childId = response?.child?.id
      const twoWordValue = form.twoWordSentences ?? form.two_word_sentences
      const normalizedTwoWord =
        typeof twoWordValue === 'string'
          ? twoWordValue.trim().toLowerCase()
          : twoWordValue === true
            ? 'yes'
            : ''
      if (childId && normalizedTwoWord === 'yes' && typeof window !== 'undefined') {
        localStorage.setItem(`combo_unlocked_${childId}`, 'true')
      }
      
      // Update the store so the new child appears in the app immediately
      await childrenStore.fetchChildren().catch(() => {})

      lastStatus.value = response?.status ?? null
      message.value = t('onboarding.success')
      
      // Return the response directly (it contains the 'child' object now)
      return response
    } catch (err) {
      console.error('Onboarding submit failed:', err)
      const serverMessage = (err as Error)?.message
      error.value = serverMessage ? String(serverMessage) : t('onboarding.error')
      return null
    } finally {
      loading.value = false
    }
  }

  return {
    submitForm,
    loading,
    message,
    error,
    lastStatus,
    invalidFields
  }
}
