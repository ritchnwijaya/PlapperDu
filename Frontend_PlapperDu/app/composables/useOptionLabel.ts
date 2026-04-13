import { useI18n } from '#i18n'

export type TranslatableOption = {
  value: string | number
  labelKey?: string
  label?: string
}

export const useOptionLabel = () => {
  const { t } = useI18n()

  const getOptionLabel = (option: TranslatableOption) => {
    if (option.label) {
      return option.label
    }

    if (option.labelKey) {
      const translated = t(option.labelKey)
      return translated !== option.labelKey ? translated : option.labelKey
    }

    return String(option.value)
  }

  return { getOptionLabel }
}
