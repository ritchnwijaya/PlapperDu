<template>
  <div class="auth-container">
    <div class="icon-badge">
      <img src="~/assets/images/lock.svg" alt="lock" />
    </div>

    <h2>{{ t("auth.setPassword") }}</h2>
    <p class="mb-4">{{ t("auth.setText") }}</p>
    <br>
    
    <form @submit.prevent="submitConfirmation">

      <div class="input-group">
          <label for="new_password">{{ t("auth.newPassword") }}</label>
          <div class="input-wrapper">
            <span class="icon"
              ><img src="~/assets/images/lock.svg" alt="lock"
            /></span>
            <input :type="showPassword ? 'text' : 'password'" id="new_password" v-model="new_password" required minlength="8"/>
            <button type="button" class="eye-button" @click="showPassword = !showPassword" aria-label="Toggle password visibility">
            <img :src="showPassword ? eye : eyeOff" alt="toggle password"/>
            </button>
          </div>
          <small class="left">{{ t('auth.passwordHint') }}</small>
      </div>
      

      <div class="input-group">
          <label for="confirm_password">{{ t("auth.confirmPassword") }}</label>
          <div class="input-wrapper">
            <span class="icon"
              ><img src="~/assets/images/lock.svg" alt="lock"
            /></span>
            <input :type="showPassword_confirm ? 'text' : 'password'" id="confirm_password" v-model="confirm_password" required minlength="8"/>
            <button type="button" class="eye-button" @click="showPassword_confirm = !showPassword_confirm" aria-label="Toggle password visibility">
            <img :src="showPassword_confirm ? eye : eyeOff" alt="toggle password"/>
            </button>
          </div>
      </div>

      <p v-if="message" class="success-message">{{ message }}</p>
      <p v-if="error" class="error-message">{{ error }}</p>

      <button type="submit" :disabled="loading || new_password !== confirm_password">
        {{ loading ? 'Updating...' : 'Reset Password' }}
      </button>
    </form>
    <br>
    <small class="forgot-link">
      <NuxtLink to="/login">{{ t("auth.back") }}</NuxtLink>
    </small>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import eye from "~/assets/images/eye.svg";
import eyeOff from "~/assets/images/eye-off.svg";

definePageMeta({
  layout: "auth",
});

const router = useRouter();
const route = useRoute();
const { t } = useI18n();
const localePath = useLocalePath();
const showPassword = ref(false);
const new_password = ref('');
const showPassword_confirm = ref(false);
const confirm_password = ref('');
const loading = ref(false);
const error = ref('');
const message = ref('');


const token = ref('');

onMounted(() => {
  token.value = route.query.token || route.params.token;
  
  if (!token.value) {
    error.value = t("auth.invalid");
  }
});

async function submitConfirmation() {
  try {
    const responseData = await confirmPasswordReset(token.value, new_password.value);
    message.value = t("auth.passReset");
    setTimeout(() => {
      router.push(localePath('/login'))
    }, 3000); 
  } catch (e) {
    error.value = e.response?.data?.password?.[0] || e.response?.data?.detail || e.message;
  }
}
</script>

<style scoped lang="scss">
@use "~/assets/css/auth.scss";
</style>