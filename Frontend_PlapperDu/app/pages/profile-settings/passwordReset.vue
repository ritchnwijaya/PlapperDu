<template>
  <div class="page">
    <div class="header">
      <button class="back-link" @click="router.back()">
          <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
      </button>
      <div class="title-container">
        <h2 class="title">{{ t("profile.settings.changePassword") }}</h2>
        <p class="subtitle">{{ t("profile.settings.passSubtitle") }}</p>
      </div>
    </div>

    <form @submit.prevent="handlePasswordChange" id="passwordForm" class="password-form">
      <div class="form-group">
        <label>{{ t("profile.settings.currentPassword") }}</label>
        <div class="input-wrapper">
          <input
            :type="showOld ? 'text' : 'password'"
            v-model="passwords.old"
            required
          />
          <button type="button" class="eye-button" @click="showOld = !showOld">
            <img :src="showOld ? eye : eyeOff" alt="toggle password" />
          </button>
        </div>
      </div>

      <div class="form-group">
        <label>{{ t("profile.settings.newPassword") }}</label>
        <div class="input-wrapper">
          <input
            :type="showNew ? 'text' : 'password'"
            v-model="passwords.new"
            required
          />
          <button type="button" class="eye-button" @click="showNew = !showNew">
            <img :src="showNew ? eye : eyeOff" alt="toggle password" />
          </button>
        </div>
      </div>

      <div class="form-group">
        <label>{{ t("profile.settings.confirmPassword") }}</label>
        <div class="input-wrapper">
          <input type="password" v-model="passwords.confirm" required />
        </div>
      </div>
    </form>
    <button type="submit" form="passwordForm" class="save-btn" :disabled="loading">
        {{
          loading
            ? t("profile.settings.saving")
            : t("profile.settings.saveChanges")
        }}
      </button>
  </div>
</template>

<script setup>
import { ref, reactive } from "vue";
import { useRouter } from "vue-router";
import { useI18n } from "vue-i18n";
import eye from "~/assets/images/eye.svg";
import eyeOff from "~/assets/images/eye-off.svg";

const { t } = useI18n();
const router = useRouter();
const { changePassword } = useApiClient();

const loading = ref(false);
const showOld = ref(false);
const showNew = ref(false);

const passwords = reactive({
  old: "",
  new: "",
  confirm: "",
});

const handlePasswordChange = async () => {
  if (passwords.new !== passwords.confirm) {
    alert(t("profile.settings.passwordMismatch"));
    return;
  }

  loading.value = true;
  try {
    await changePassword(passwords.old, passwords.new);

    alert(t("profile.settings.passwordSuccess"));
  } catch (error) {
    console.error("Full Error Object:", error);
    alert(error.message);
  } finally {
    loading.value = false;
  }
};
</script>
<style lang="scss" scoped>
@use "~/assets/css/settings.scss";
.password-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  background: white;
  border-radius: var(--radius-card);
  padding: 1.5rem;
  box-shadow: var(--shadow-soft);

  .form-group {
    display: flex;
    flex-direction: column;
    gap: 0.7rem;


    label {
      font-weight: 600;
      padding-left: 0.5rem;
      padding-bottom: 0;
    }
  }

  .input-wrapper {
    position: relative;
    display: flex;
    align-items: center;

    input {
      width: 100%;
      padding: 0.85rem 1.25rem;
      background: #ffffff;
      border: 1.5px solid #e5e7eb;
      border-radius: var(--radius-btn);
      font-size: 1rem;
      transition: all 0.2s ease;

      &:focus {
        outline: none;
        border-color: var(--brand-blue-hover);
        box-shadow: var(--shadow-soft);
      }
    }
  }
}

.eye-button {
  position: absolute;
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  display: flex;
  align-items: center;
  right: 1rem;
  opacity: 0.5;
  transition: opacity 0.2s;

  &:hover {
    opacity: 0.7;
  }

  img {
    width: 1.25rem;
    height: 1.25rem;
    opacity: 0.6;
  }
}

</style>
