<template>
  <div class="auth-container">
    <div class="icon-badge">
      <img class="ver" v-if="status === 'success' || status === 'pending'" src="~/assets/images/ver.svg" alt="Success" />
      <img class="ver" v-else-if="status === 'error'" src="~/assets/images/error.svg" alt="Error" />
    </div>
    
    <h1>{{ t("auth.AccountVerification") }}</h1>
    <br>

    <div v-if="status === 'pending'">{{ t("auth.Authprocess") }}</div>

    <div v-else-if="status === 'error'">
      <h2>{{ t("auth.AuthError") }}</h2>
      <br />
      <p v-if="!resendSuccess"> 
        {{ t("auth.ErrorText") }} {{ errorMessage }}
      </p>

      <p v-if="resendSuccess" style="color: green; font-weight: bold;">
        {{ t("auth.resendVerify")  }}
      </p>
      <br>

      <div class="input-wrapper" v-if="!route.query.email && !resendSuccess">
          <span class="icon"
            ><img src="~/assets/images/email.svg" alt="mail"
          /></span>
          <input v-model="email" type="email" :placeholder="$t('auth.enterEmail')" />
        </div>

      <button class="btn"
        v-if="!resendSuccess"
        @click="handleResend" 
        :disabled="resendLoading"
      >
        {{ resendLoading ? '...' : t("auth.Resend") }}
      </button>
      
      <button class="btn" v-if="resendSuccess">
        <NuxtLink class="btn-link"to="/login">{{t("auth.ClickLogin")}}</NuxtLink>
      </button>
    </div>

    <div v-else-if="status === 'success'">
      <h2>{{ t("auth.AuthSuccess") }}</h2>
      <br />
      <p>{{ t("auth.SuccessText") }}</p>
      <button class="btn"><NuxtLink to="/login" class="btn-link">{{t("auth.ClickLogin")}}</NuxtLink></button>
    </div>
  </div>
</template>

<script setup>
definePageMeta({
  layout: "auth",
});

const route = useRoute();
const { resendActivationEmail, verifyEmail } = useApiClient();
const { t } = useI18n();
const status = ref("pending");
const errorMessage = ref("");
const resendLoading = ref(false);
const resendSuccess = ref('');
const email = ref(''); 

const uid = route.query.uid;
const token = route.query.token;

async function handleResend() {

  const targetEmail = route.query.email || email.value; 

  if (!targetEmail) {
    errorMessage.value = "Please enter your email.";
    return;
  }

  resendLoading.value = true;
  resendSuccess.value = '';
  errorMessage.value = '';

  try {
    const response = await resendActivationEmail(targetEmail);
    resendSuccess.value = response.message; 
  } catch (err) {
    // Show the specific error from Django (e.g., "Account already active")
    errorMessage.value = err.response?.data?.error || "Error sending email.";
  } finally {
    resendLoading.value = false;
  }
}

onMounted(async () => {
  if (!uid || !token) {
    status.value = "error";
    errorMessage.value = t("auth.invalidLink");;
    return;
  }
  try {
    await verifyEmail(uid, token);
    status.value = "success";
  } catch (err) {
    status.value = "error";
    errorMessage.value = err.response?.data?.error || "Verification failed.";
  }
});
</script>

<style scoped lang="scss">
@use "~/assets/css/auth.scss";

</style>
