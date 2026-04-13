// https://nuxt.com/docs/api/configuration/nuxt-config
import { resolve } from 'pathe'

export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  runtimeConfig: {
    public: {
      // Maps process.env.API_BASE_URL to config.public.apiBase
      apiBaseUrl: process.env.API_BASE_URL,
    }
  },
  devtools: { enabled: process.env.NODE_ENV === 'development' },
  // devtools: { enabled: true },
  srcDir: 'app',
  css: ['~/assets/css/onboarding.css', '~/assets/css/main.scss'],

  modules: [
    '@nuxtjs/i18n',
    '@pinia/nuxt',
  ],
  i18n: {
    locales: [
      { code: 'en', name: 'English', file: 'en.json' },
      { code: 'de', name: 'Deutsch', file: 'de.json' }
    ],
    defaultLocale: 'de',
    strategy: 'prefix_except_default',
    detectBrowserLanguage: {
      useCookie: true,           // Recommended: Stores the detected language in a cookie
      cookieKey: 'i18n_redirected', // Cookie key
      redirectOn: 'root',        // Redirect user to the preferred language only when they visit the site root
      alwaysRedirect: false,     // Only redirect if the current path isn't recognized
    },
    vueI18n: resolve('./i18n.config.ts')
  }
});
