export type LanguageOption = {
  value: string
  label: string
}

type LanguageDefinition = {
  value: string
  labels: {
    en: string
    de: string
  }
}

const LANGUAGE_DEFINITIONS: LanguageDefinition[] = [
  { value: 'de', labels: { en: 'German', de: 'Deutsch' } },
  { value: 'tr', labels: { en: 'Turkish', de: 'Türkisch' } },
  { value: 'ru', labels: { en: 'Russian', de: 'Russisch' } },
  { value: 'vi', labels: { en: 'Vietnamese', de: 'Vietnamesisch' } },
  { value: 'uk', labels: { en: 'Ukrainian', de: 'Ukrainisch' } },
  { value: 'pl', labels: { en: 'Polish', de: 'Polnisch' } },
  { value: 'es', labels: { en: 'Spanish', de: 'Spanisch' } },
  { value: 'it', labels: { en: 'Italian', de: 'Italienisch' } },
  { value: 'el', labels: { en: 'Greek', de: 'Griechisch' } },
  { value: 'fr', labels: { en: 'French', de: 'Französisch' } },
  { value: 'en', labels: { en: 'English', de: 'Englisch' } },
  { value: 'he', labels: { en: 'Hebrew', de: 'Hebräisch' } },
  { value: 'hu', labels: { en: 'Hungarian', de: 'Ungarisch' } },
  { value: 'cs', labels: { en: 'Czech', de: 'Tschechisch' } },
  { value: 'sk', labels: { en: 'Slovak', de: 'Slowakisch' } },
  { value: 'bcs', labels: { en: 'Bosnian-Croatian-Serbian', de: 'Bosnisch-Kroatisch-Serbisch' } },
  { value: 'sq', labels: { en: 'Albanian', de: 'Albanisch' } },
  { value: 'pt', labels: { en: 'Portuguese', de: 'Portugiesisch' } },
  { value: 'pt-BR', labels: { en: 'Portuguese (Brazil)', de: 'Portugiesisch (Brasilien)' } },
  { value: 'th', labels: { en: 'Thai', de: 'Thailändisch' } },
  { value: 'ti', labels: { en: 'Tigrinya', de: 'Tigrinya' } },
  { value: 'so', labels: { en: 'Somali', de: 'Somalisch' } },
  { value: 'sv', labels: { en: 'Swedish', de: 'Schwedisch' } },
  { value: 'no', labels: { en: 'Norwegian', de: 'Norwegisch' } },
  { value: 'ta', labels: { en: 'Tamil', de: 'Tamilisch' } },
  { value: 'zh', labels: { en: 'Chinese', de: 'Chinesisch' } },
  { value: 'ka', labels: { en: 'Georgian', de: 'Georgisch' } },
  { value: 'nl', labels: { en: 'Dutch', de: 'Niederländisch' } },
  { value: 'bg', labels: { en: 'Bulgarian', de: 'Bulgarisch' } },
  { value: 'fa', labels: { en: 'Persian', de: 'Persisch' } },
  { value: 'ca', labels: { en: 'Catalan', de: 'Katalanisch' } },
  { value: 'ro', labels: { en: 'Romanian', de: 'Rumänisch' } },
  { value: 'ku', labels: { en: 'Kurdish', de: 'Kurdisch' } },
  { value: 'gsw', labels: { en: 'Swiss German', de: 'Schweizerdeutsch' } },
  { value: 'hsb', labels: { en: 'Upper Sorbian', de: 'Obersorbisch' } },
  { value: 'dsb', labels: { en: 'Lower Sorbian', de: 'Niedersorbisch' } }
]

export const getLanguageOptions = (locale: string = 'en') => {
  const normalizedLocale = locale?.toLowerCase() ?? 'en'
  const useGerman = normalizedLocale.startsWith('de')

  return LANGUAGE_DEFINITIONS.map((entry) => ({
    value: entry.value,
    label: useGerman ? entry.labels.de : entry.labels.en
  }))
}
