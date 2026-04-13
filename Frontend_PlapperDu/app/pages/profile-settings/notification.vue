<template>
  <div class="page">
    <div class="header">
      <button class="back-link" @click="router.back()">
          <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
      </button>
      <h1 class="title">{{ t('profile.settings.notifications') }}</h1>
    </div>

    <div class="settings-card">
      <div class="section">
        <h2 class="section-title">{{ t('notifications.titleReminders')}}</h2>
        <div class="setting-item">
          <span>{{t('profile.settings.weeklyReminder')}}</span>
          <label class="switch">
            <input type="checkbox" v-model="settings.weekly_reminders_enabled">
            <span class="slider"></span>
          </label>
        </div>
        <div class="divider"></div>
        <div class="setting-item">
          <span>{{t('profile.settings.taskReminder')}}</span>
          <label class="switch">
            <input type="checkbox" v-model="settings.task_reminders_enabled">
            <span class="slider"></span>
          </label>
        </div>
        <div class="divider"></div>
        <div class="setting-item">
          <span>{{ t('profile.settings.dailyShorts') }}</span>
          <label class="switch">
            <input type="checkbox" v-model="settings.daily_shorts_enabled">
            <span class="slider"></span>
          </label>
        </div>
      </div>

    </div>

    <button class="save-btn" :disabled="isLoading" @click="handleSave">
      {{ t('profile.settings.saveChanges') }}
    </button>
  </div>
</template>

<script setup>
import { reactive, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import { set } from '@vueuse/core';

const { t } = useI18n();
const router = useRouter();
const authStore = useAuthStore(); 
const { updateNotificationSettings } = useApiClient();
const isLoading = ref(false);

const settings = reactive({
  weekly_reminders_enabled: authStore.user?.weekly_reminders_enabled ?? true,
  task_reminders_enabled: authStore.user?.task_reminders_enabled ?? true,
  daily_shorts_enabled: authStore.user?.daily_shorts_enabled ?? true
});

onMounted(() => {
  authStore.initializeUser();
  if (authStore.user) {
    settings.weekly_reminders_enabled = authStore.user.weekly_reminders_enabled ?? true;
    settings.task_reminders_enabled = authStore.user.task_reminders_enabled ?? true;
    settings.daily_shorts_enabled =  authStore.user.daily_shorts_enabled ?? true;
  }
});
const handleSave = async () => {
  isLoading.value = true;
  try {
    await updateNotificationSettings({
      weekly_reminders_enabled: settings.weekly_reminders_enabled,
      task_reminders_enabled: settings.task_reminders_enabled,
      daily_shorts_enabled: settings.daily_shorts_enabled,
    });
    
    // B. Update the Frontend (Pinia + LocalStorage)
    if (authStore.user) {
      const updatedUser = {
        ...authStore.user,
        weekly_reminders_enabled: settings.weekly_reminders_enabled,
        task_reminders_enabled: settings.task_reminders_enabled,
        daily_shorts_enabled: settings.daily_shorts_enabled,
      };
      
      authStore.setUserData(updatedUser); 
    }

    alert("Settings saved!");
  } catch (error) {
    console.error('Save failed:', error);
  } finally {
    isLoading.value = false;
  }
};

</script>

<style scoped lang="scss">
@use "~/assets/css/settings.scss";

.divider {
  border: none;
  border-top: 1px solid #f0f4f8;
  margin: 10px 0;
}

/* Custom Switch Styling */
.switch {
  position: relative;
  display: inline-block;
  width: 50px;
  height: 28px;

  input { opacity: 0; width: 0; height: 0; }

  .slider {
    position: absolute;
    cursor: pointer;
    top: 0; left: 0; right: 0; bottom: 0;
    background-color: var(--gray-disabled);
    transition: .3s;
    border-radius: 34px;

    &:before {
      position: absolute;
      content: "";
      height: 20px;
      width: 20px;
      left: 4px;
      bottom: 4px;
      background-color: white;
      transition: .3s;
      border-radius: 50%;
    }
  }

  input:checked + .slider {
    background-color: var(--brand-blue-hover); 
  }

  input:checked + .slider:before {
    transform: translateX(22px);
  }
}
</style>