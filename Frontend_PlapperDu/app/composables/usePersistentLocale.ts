import { ref, watch, onMounted } from 'vue'
import { useI18n } from '#imports'

type LocaleCode = 'en' | 'de'

export function usePersistentLocale() {
  const { locale, setLocale } = useI18n()

  const selectedLanguage = ref<LocaleCode>(locale.value as LocaleCode)

  onMounted(async () => {
    const savedLang = localStorage.getItem('preferredLanguage')

    if ((savedLang === 'en' || savedLang === 'de') && savedLang !== locale.value) {
      await setLocale(savedLang)     
      selectedLanguage.value = savedLang
    }
  })

  watch(selectedLanguage, async (newLocale) => {
    localStorage.setItem('preferredLanguage', newLocale)
    await setLocale(newLocale)
  })

  return {
    selectedLanguage
  }
}
