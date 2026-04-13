<template>
  <div class="auth-container">
    <div class="icon-badge">
      <img src="~/assets/images/lock.svg" alt="lock" />
    </div>

    <h2>{{ t("auth.forgetText") }}</h2>
    <br />
    <p class="mb-4">
      {{ t("auth.linkText") }}
    </p>
    <br />

    <form @submit.prevent="submitRequest">

      <div class="input-group">
        <label for="email">{{ t("auth.emailLabel") }}</label>
        <div class="input-wrapper">
          <span class="icon"
            ><img src="~/assets/images/email.svg" alt="mail"
          /></span>
          <input type="email" id="email" v-model="email" required />
        </div>
      </div>

      <p v-if="message" class="success-message">{{ message }}</p>
      <p v-if="error" class="error-message">{{ t("auth.errorPrefix") }} {{ error }}</p>

      <button type="submit" :disabled="loading">{{ t("auth.send") }}</button>
    </form>
    <br>
    <small class="forgot-link">
      <NuxtLink to="/login">{{ t("auth.back") }}</NuxtLink>
    </small>
  </div>
</template>

<script setup>
import { ref } from "vue";
definePageMeta({
  layout: "auth",
});
const { requestPasswordReset } = useApiClient();
const { t } = useI18n();
const email = ref("");
const loading = ref(false);
const error = ref("");
const message = ref("");

async function submitRequest() {
  error.value = "";
  message.value = "";
  loading.value = true;

  try {
    const responseMessage = await requestPasswordReset(email.value);
    message.value =  t(responseMessage);
  } catch (e) {
    error.value = t("auth.notFound");
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped lang="scss">
@use "~/assets/css/auth.scss";
</style>
