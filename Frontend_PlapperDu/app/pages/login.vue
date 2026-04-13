<template>
  <div class="wrapper">
    <div class="login">
      <div class="logo">
        <img src="~/assets/images/PlapperDu.svg" alt="Logo" />
        <h1 class="brand-logo">PlapperDu</h1>
      </div>
      <h2>{{ t("auth.title.login") }}</h2>
      <form @submit.prevent="submitLogin">
        <p v-if="loading" class="loading-message">
          {{ t("auth.loading.login") }}
        </p>

        <div class="input-group">
          <label for="username">{{ t("auth.usernameLabel") }}</label>
          <div class="input-wrapper">
            <span class="icon"
              ><img src="~/assets/images/user.svg" alt="user"
            /></span>
            <input type="text" id="username" v-model="username" required />
          </div>
        </div>

        <div class="input-group">
          <label for="password">{{ t("auth.passwordLabel") }}</label>

          <div class="input-wrapper">
            <span class="icon"
              ><img src="~/assets/images/lock.svg" alt="lock"
            /></span>
            <input :type="showPassword ? 'text' : 'password'" id="password" v-model="password" required />
            <button type="button" class="eye-button" @click="showPassword = !showPassword" aria-label="Toggle password visibility">
            <img :src="showPassword ? eye : eyeOff" alt="toggle password"/>
            </button>
          </div>
          <small class="forgot-link">
            <NuxtLink :to="localePath('/password/request')">{{
              t("auth.forgetPassword")
            }}</NuxtLink>
          </small>
        </div>

        <button type="submit" :disabled="loading">
          {{ t("auth.button.login") }}
        </button>
        <p v-if="error" class="error-message">
          {{ t("auth.errorPrefix") }} {{ error }}
        </p>
      </form>
    </div>
    <div class="link-footer-actions">
      <p class="link-switch">
        {{ t("auth.link.noAccountYet") }}
        <NuxtLink :to="localePath('/signup')">{{
          t("auth.link.goToSignup")
        }}</NuxtLink>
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
const authStore = useAuthStore();
const { login: authLogin } = useAuth();

const { t } = useI18n();
const localePath = useLocalePath();
const { selectedLanguage } = usePersistentLocale();

const username = ref("");
const password = ref("");
const showPassword = ref(false);

const loading = ref(false);
const error = ref("");
async function submitLogin() {
  error.value = "";
  loading.value = true;

  if (!username.value || !password.value) {
    error.value = t("auth.validation.login");
    loading.value = false;
    return;
  }

  try {
    const response = await authLogin(username.value, password.value,selectedLanguage.value);
    
    if (response && response.user) {
       authStore.login(response.user);
    } else {
       const { fetchMe, user: authUser } = useAuth();
       await fetchMe();
       authStore.login(authUser.value);
    }

    const path = localePath("/onboarding");
    await router.replace(path);

  } catch (e) {
    console.error("Login API failed:", e);
    error.value = t("auth.wrong");
  } finally {
    loading.value = false;
  }
}

</script>

<style scoped lang="scss">
@use "~/assets/css/auth.scss";

</style>
