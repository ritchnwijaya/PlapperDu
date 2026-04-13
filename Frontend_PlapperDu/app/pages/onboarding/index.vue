<template>
  <div class="onboarding-container">
    <h1>{{ t('parentOnboarding.flowCheck.title') }}</h1>
    <p v-if="loading">{{ t('parentOnboarding.flowCheck.loading') }}</p>
    <p v-else-if="error" class="onboarding-status onboarding-status--error">
      {{ error }}
    </p>
    <p v-else class="onboarding-status onboarding-status--success">
      {{ t('parentOnboarding.flowCheck.redirect') }}
    </p>
  </div>
</template>

<!--
  Onboarding router page.
  Checks the user's onboarding completion flags via the API and redirects
  to the appropriate step: /parent -> /family -> /child -> /dashboard.
-->
<script setup lang="ts">
definePageMeta({
  layout: "onboarding",
});
import { onMounted, ref } from 'vue'
import { useLocalePath, useI18n, useRouter } from '#imports'
import { fetchOnboardingStatus, type OnboardingStatus } from '~/utils/onboardingClient'
import { useChildrenStore } from '~/stores/childrenStore'
import { useAuth } from '~/composables/useAuth' // IMPORT AUTH


const router = useRouter()
const localePath = useLocalePath()
const { t } = useI18n()
const { user, fetchMe, token } = useAuth() // USE AUTH

const loading = ref(true)
const error = ref('')

const childrenStore = useChildrenStore()

const redirectForStatus = async (status: OnboardingStatus) => {
  if (!status.has_completed_parent_onboarding) {
    router.replace(localePath('/onboarding/parent'))
    return
  }

  // If they have completed parent onboarding but no family, they should probably go back to parent onboarding
  // because we merged the family step into parent onboarding.
  // However, if "has_completed_parent_onboarding" is true, the backend thinks they are done with that step.
  // We might need to check if they have a family.
  if (!status.has_family) {
     // If we send them to parent onboarding, the "redirectIfAlreadyCompleted" in parent.vue might kick them out.
     // We need to make sure parent.vue allows them to stay if they don't have a family.
     router.replace(localePath('/onboarding/parent'))
     return
  }

  await childrenStore.fetchChildren().catch(() => {})

  if (!status.has_completed_child_onboarding && childrenStore.children.length === 0) {
    router.replace(localePath('/onboarding/child'))
    return
  }

  router.replace(localePath('/dashboard'))
}

const loadStatus = async () => {
  loading.value = true
  error.value = ''

  // 1. Fix: Ensure user is loaded first
  if (token.value && !user.value) {
    try {
      await fetchMe()
    } catch (e) {
      router.replace(localePath('/login'))
      return
    }
  }

  if (!user.value) {
    router.replace(localePath('/login'))
    return
  }

  try {
    const status = await fetchOnboardingStatus()
    await redirectForStatus(status)
  } catch (err) {
    const message = (err as Error)?.message || t('parentOnboarding.flowCheck.error')
    error.value = message
    if (message.toLowerCase().includes('auth') || (err as any)?.response?.status === 401) {
      router.replace(localePath('/login'))
    }
  } finally {
    loading.value = false
  }
}

onMounted(loadStatus)
</script>