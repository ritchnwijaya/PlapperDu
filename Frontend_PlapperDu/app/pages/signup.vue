<template>
  <div class="wrapper">
    
    <div class="login">
      <div class="logo">
        <img src="~/assets/images/PlapperDu.svg" alt="Logo" />
        <h1 class="brand-logo">PlapperDu</h1>
      </div>
      <h2>{{ t("auth.title.signup") }}</h2>
      <form @submit.prevent="submitSignup">
        <p v-if="loading" class="loading-message">
          {{ t("auth.loading.signup") }}
        </p>

        <div class="input-group">
          <label for="email">{{ t("auth.emailLabel") }}</label>
          <div class="input-wrapper">
            <span class="icon"
              ><img src="~/assets/images/email.svg" alt="mail"
            /></span>
            <input type="email" id="email" v-model="email" required />
          </div>
        </div>

        <div class="input-group">
          <label for="username">{{ t("auth.usernameLabel") }}</label>
          <div class="input-wrapper">
            <span class="icon"
              ><img src="~/assets/images/user.svg" alt="user"
            /></span>
            <input
              type="text"
              id="username"
              v-model="username"
              required
              minlength="3"
            />
          </div>
        </div>

        <div class="input-group">
          <label for="password">{{ t("auth.passwordLabel") }}</label>

          <div class="input-wrapper">
            <span class="icon"
              ><img src="~/assets/images/lock.svg" alt="lock"
            /></span>
            <input :type="showPassword ? 'text' : 'password'" id="password" v-model="password" required minlength="8"/>
            <button type="button" class="eye-button" @click="showPassword = !showPassword" aria-label="Toggle password visibility">
            <img :src="showPassword ? eye : eyeOff" alt="toggle password"/>
            </button>
          </div>
          <small>{{ t("auth.passwordHint") }}</small>
        </div>

        <button type="submit" :disabled="loading">
          {{ t("auth.button.signup") }}
        </button>
        <p v-if="success" class="success-message">{{ success }}</p>
        <p v-if="error" class="error-message">
          {{ t("auth.errorPrefix") }} {{ error }}
        </p>
      </form>
    </div>

    <div class="link-footer-actions">
      <p class="link-switch">
        {{ t("auth.link.alreadyRegistered") }}
        <NuxtLink to="/login">{{ t("auth.link.goToLogin") }}</NuxtLink>
      </p>
    </div>

    <div class="language_option">
      <label class="custom-radio">
        <input type="radio" value="de" v-model="selectedLanguage" />
        <span class="radio-marker"></span>
        <p>{{ $t("auth.language.german") }}</p>
      </label>

      <label class="custom-radio">
        <input type="radio" value="en" v-model="selectedLanguage" />
        <span class="radio-marker"></span>
        <p>{{ $t("auth.language.english") }}</p>
      </label>
    </div>
  </div>
</template>

<script setup>
definePageMeta({
  layout: "auth",
});

import { useI18n, useLocalePath } from "#imports";
import { ref } from "vue";
import eye from "~/assets/images/eye.svg";
import eyeOff from "~/assets/images/eye-off.svg";

const router = useRouter();
const { signUp: authSignUp } = useAuth();

const { t } = useI18n();
const localePath = useLocalePath();
const { selectedLanguage } = usePersistentLocale();

// State variables
const username = ref("");
const password = ref("");
const showPassword = ref(false);

const email = ref("");
const loading = ref(false);
const error = ref("");
const success = ref("");

async function submitSignup() {
  error.value = "";
  success.value = "";
  loading.value = true;

  // Client-side validation
  if (
    username.value.length < 3 ||
    password.value.length < 8 ||
    email.value.length < 5
  ) {
    error.value = t("auth.validation.signup");
    loading.value = false;
    return;
  }

  try {
    const res = await authSignUp(username.value, email.value, password.value,selectedLanguage.value);

    success.value = t("auth.checkEmail");

    setTimeout(() => {
      router.push(localePath('/login'))
    }, 3000); 
    
  } catch (e) {
    error.value = e.message;
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped lang="scss">
@use "~/assets/css/auth.scss";
</style>
