import type { TranslatableOption } from './useOptionLabel'
import { getLanguageOptions } from '~/utils/languageOptions'
import { useI18n } from '#i18n'

export type OnboardingOption = TranslatableOption

export type OnboardingFieldDefinition = {
  id: string
  type: 'text' | 'select' | 'birthdate' | 'checkboxes' | 'languageList'
  placeholderKey?: string
  options?: OnboardingOption[] | ((form: Record<string, any>) => OnboardingOption[])
  visible?: (form: Record<string, any>) => boolean
  required?: boolean
  validate?: (value: any) => boolean
  inputType?: string
  infoKey?: string
  initialValue?: any
  inputAttrs?: Record<string, any>
}

export type OnboardingSectionDefinition = {
  section: 'basic' | 'development' | 'family'
  fields: OnboardingFieldDefinition[]
}

type OptionTemplate = { key: string; value?: string | number }

const localeModules = import.meta.glob<{ default: Record<string, any> }>('~~/i18n/locales/*.json', {
  eager: true
})
const firstLocaleData = Object.values(localeModules)[0]?.default ?? {}
const optionSets = firstLocaleData?.onboarding?.options ?? {}

const buildOptions = (group: string, fallbackTemplates: OptionTemplate[]) => {
  const translationKeys =
    optionSets && optionSets[group] && typeof optionSets[group] === 'object'
      ? Object.keys(optionSets[group] as Record<string, any>)
      : []

  const baseTemplates = fallbackTemplates.filter(
    (template) => translationKeys.length === 0 || translationKeys.includes(template.key)
  )

  const extraTemplates: OptionTemplate[] = translationKeys
    .filter((key) => !fallbackTemplates.some((template) => template.key === key))
    .map((key) => ({ key }))

  const templates: OptionTemplate[] = [...baseTemplates, ...extraTemplates]

  if (templates.length === 0) {
    return fallbackTemplates.map((template) => ({
      value: template.value ?? template.key,
      labelKey: `onboarding.options.${group}.${template.key}`
    }))
  }

  return templates.map((template) => ({
    value: template.value ?? template.key,
    labelKey: `onboarding.options.${group}.${template.key}`
  }))
}

const yesNoUnsureOptions = buildOptions('booleanExtended', [
  { key: 'yes' },
  { key: 'no' },
  { key: 'unsure' }
])

const vocabOptionMap = buildOptions('vocabCount', [
  { key: 'none', value: 'none' },
  { key: 'oneToTen', value: '1-10' },
  { key: 'tenToFifty', value: '10-50' },
  { key: 'moreThanFifty', value: '50+' }
])

const parseAgeInMonths = (value: any): number | null => {
  const age = Number(value)
  return Number.isFinite(age) && age >= 0 ? age : null
}

const parseBirthdate = (value: any): Date | null => {
  if (typeof value !== 'string' || value.trim() === '') {
    return null
  }

  const date = new Date(value)
  if (Number.isNaN(date.getTime())) {
    return null
  }

  const today = new Date()
  if (date > today) {
    return null
  }

  return date
}

const calculateAgeInMonths = (birthdate: Date): number => {
  const today = new Date()
  let months = (today.getFullYear() - birthdate.getFullYear()) * 12
  months += today.getMonth() - birthdate.getMonth()
  if (today.getDate() < birthdate.getDate()) {
    months -= 1
  }
  return Math.max(months, 0)
}

const getAgeInMonths = (form: Record<string, any>) => {
  const birthdate = parseBirthdate(form.birthdate)
  if (birthdate) {
    return calculateAgeInMonths(birthdate)
  }
  return parseAgeInMonths(form.ageInMonths)
}

const getSelectedLanguageOptions = (
  selected: unknown,
  languageOptions: OnboardingOption[],
  locale: string
): OnboardingOption[] => {
  const selectedValues = Array.isArray(selected) ? selected.filter(Boolean) : []

  if (selectedValues.length === 0) {
    return []
  }

  const knownLanguages = languageOptions.filter((option) =>
    selectedValues.includes(option.value)
  )

  const customLanguages: OnboardingOption[] = selectedValues
    .filter((value) => !knownLanguages.some((option) => option.value === value))
    .map((value) => ({
      value,
      label: String(value)
    }))

  return [...knownLanguages, ...customLanguages].sort((a, b) =>
    (a.label ?? String(a.value)).localeCompare(b.label ?? String(b.value), locale || 'en')
  )
}

const getVocabOptions = (form: Record<string, any>) => {
  const age = getAgeInMonths(form)

  if (age === null) {
    return vocabOptionMap
  }

  if (age < 12) {
    return vocabOptionMap.filter((option) => option.value === 'none' || option.value === '1-10')
  }

  if (age < 24) {
    return vocabOptionMap.filter(
      (option) => option.value === 'none' || option.value === '1-10' || option.value === '10-50'
    )
  }

  return vocabOptionMap
}

export const useOnboardingSchema = (form: Record<string, any>): OnboardingSectionDefinition[] => {
  const { locale } = useI18n()
  const getLanguagesForLocale = () => getLanguageOptions(locale.value || 'en')

 /*  const locale = useState<string>('app-locale')
  const getLanguagesForLocale = () => getLanguageOptions(locale.value || 'en') */

  return [
    {
      section: 'basic',
      fields: [
        {
          id: 'childName',
          type: 'text',
          placeholderKey: 'onboarding.fields.childName.placeholder',
          required: true,
          validate: (value) => typeof value === 'string' && value.trim().length > 0
        },
        {
          id: 'birthdate',
          type: 'birthdate',
          placeholderKey: 'onboarding.fields.birthdate.placeholder',
          required: true,
          validate: (value) => parseBirthdate(value) !== null
        },
        {
          id: 'languages',
          type: 'languageList',
          options: () => getLanguagesForLocale(),
          required: true,
          initialValue: [],
          validate: (value) => Array.isArray(value) && value.filter(Boolean).length > 0
        },
        {
          id: 'mainLanguage',
          type: 'select',
          placeholderKey: 'onboarding.fields.mainLanguage.placeholder',
          options: (currentForm) =>
            getSelectedLanguageOptions(currentForm.languages, getLanguagesForLocale(), locale.value),
          visible: (currentForm) =>
            Array.isArray(currentForm.languages) && currentForm.languages.filter(Boolean).length > 1,
          required: true,
          validate: (value) => value !== ''
        }
      ]
    },
    {
      section: 'development',
      fields: [
        {
          id: 'vocabCount',
          type: 'select',
          options: (currentForm) => getVocabOptions(currentForm),
          required: true,
          validate: (value) => value !== ''
        },
        {
          id: 'twoWordSentences',
          type: 'select',
          options: yesNoUnsureOptions,
          infoKey: 'onboarding.fields.twoWordSentences.info',
          visible: (currentForm) => {
            const age = getAgeInMonths(currentForm)
            const hasVocab = currentForm.vocabCount && currentForm.vocabCount !== 'none'
            return hasVocab && age !== null && age >= 18
          }
        },
        {
          id: 'understanding',
          type: 'select',
          options: yesNoUnsureOptions,
          infoKey: 'onboarding.fields.understanding.info'
        }
      ]
    },
    // Family section removed for now (no active questions)
  ]
}
