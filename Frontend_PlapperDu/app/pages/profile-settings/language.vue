<template>
  <div class="page">
    <div class="header">
      <button class="back-link" @click="router.push(localePath('/profile'))">
          <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
      </button>
      <h1 class="title">{{ t("profile.settings.selectLanguage") }}</h1>
    </div>

    <div class="language-list">
      <div 
        v-for="lang in availableLanguages" 
        :key="lang.code" 
        class="settings-card"
        :class="{ 'is-active': locale === lang.code }"
        @click="switchLanguage(lang.code)"
      >
        <div class="language-info">
          <div class="text-wrapper">
            <span class="language-name">{{ lang.name }}</span>
          </div>
        </div>
        
        <div class="selection-indicator">
          <div v-if="locale === lang.code" class="check-mark">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
              <polyline points="20 6 9 17 4 12"></polyline>
            </svg>
          </div>
          <div v-else class="empty-circle"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n';
const { t, locale, setLocale } = useI18n();
const { updateNotificationSettings } = useApiClient();
const localePath = useLocalePath();
const authStore = useAuthStore();
const router = useRouter();

const availableLanguages = [
  { 
    name: t("auth.language.german"), 
    code: 'de', 
  },
  { 
    name: t("auth.language.english"), 
    code: 'en', 
  }
];


const switchLanguage = async (code) => {
  try {
    // This will update the URL prefix and redirect automatically
    await setLocale(code);
    await updateNotificationSettings({
      preferred_language: code
    });

    if (authStore.user) {
      authStore.setUserData({
        ...authStore.user,
        preferred_language: code
      });
    }
  } catch (error) {
    console.error("Failed to switch language:", error);
  }
};

</script>
<style lang="scss" scoped>
@use "~/assets/css/settings.scss";

.language-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.settings-card{
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.25rem;
  border: 1px solid white;
  
  &:hover {
    background-color: #f9fafb;
    
  }

  &.is-active {
    border-color: var(--brand-blue); 
  }
}

.language-info {
  display: flex;
  align-items: center;
  gap: 1.25rem;

  .text-wrapper {
    display: flex;
    flex-direction: column;
    
    .language-name {
      font-weight: 600;
      font-size: 1rem;
    }
  }
}

.selection-indicator {
  .check-mark {
    width: 1.75rem;
    height: 1.75rem;
    background-color: var(--brand-blue); 
    color: white;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    
    svg {
      width: 0.875rem;
      height: 0.875rem;
    }
  }

  .empty-circle {
    width: 1.75rem;
    height: 1.75rem;
    border: 2px solid #e5e7eb;
    border-radius: 50%;
    background-color: #fff;
  }
}
</style>