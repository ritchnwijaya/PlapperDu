<!--
  Family onboarding (step 2).
  The user can either create a new family (becomes Leader) or join an
  existing one via invite code.  Redirects to /onboarding/child on success.
-->
<template>
  <div class="onboarding-container">
    <h1>{{ $t('familyOnboarding.title') }}</h1>
    <p>{{ $t('familyOnboarding.intro') }}</p>

    <div class="family-options">
      <!-- Create Family Section -->
      <div class="family-option">
        <h2>{{ $t('familyOnboarding.create.title') }}</h2>
        <p>{{ $t('familyOnboarding.create.desc') }}</p>
        <form @submit.prevent="handleCreateFamily">
          <div class="form-group">
            <label for="familyName">{{ $t('familyOnboarding.create.label') }}</label>
            <input
              id="familyName"
              v-model="createForm.name"
              type="text"
              required
              :placeholder="$t('familyOnboarding.create.placeholder')"
            />
          </div>
          <button type="submit" :disabled="loading">
            {{ loading ? $t('common.loading') : $t('familyOnboarding.create.submit') }}
          </button>
        </form>
      </div>

      <div class="divider">OR</div>

      <!-- Join Family Section -->
      <div class="family-option">
        <h2>{{ $t('familyOnboarding.join.title') }}</h2>
        <p>{{ $t('familyOnboarding.join.desc') }}</p>
        <form @submit.prevent="handleJoinFamily">
          <div class="form-group">
            <label for="inviteCode">{{ $t('familyOnboarding.join.label') }}</label>
            <input
              id="inviteCode"
              v-model="joinForm.code"
              type="text"
              required
              :placeholder="$t('familyOnboarding.join.placeholder')"
            />
          </div>
          <button type="submit" :disabled="loading">
            {{ loading ? $t('common.loading') : $t('familyOnboarding.join.submit') }}
          </button>
        </form>
      </div>
    </div>

    <p v-if="error" class="onboarding-status onboarding-status--error">
      {{ error }}
    </p>
  </div>
</template>

<script setup lang="ts">
definePageMeta({
  layout: "onboarding",
});
import { ref, reactive } from 'vue'
import { useRouter, useLocalePath, useI18n } from '#imports'
import { useApiClient } from '~/composables/apiClient'


const router = useRouter()
const localePath = useLocalePath()
const { t } = useI18n()
const { createFamily, joinFamily } = useApiClient()

const loading = ref(false)
const error = ref('')

const createForm = reactive({
  name: ''
})

const joinForm = reactive({
  code: ''
})

const handleCreateFamily = async () => {
  loading.value = true
  error.value = ''
  try {
    await createFamily(createForm.name)
    // Success -> Go to child onboarding
    router.push(localePath('/onboarding/child'))
  } catch (err: any) {
    error.value = err.response?.data?.detail || t('familyOnboarding.error.create')
  } finally {
    loading.value = false
  }
}

const handleJoinFamily = async () => {
  loading.value = true
  error.value = ''
  try {
    await joinFamily(joinForm.code)
    // Success -> Go to child onboarding (or dashboard if children exist?)
    // For now, assume flow is linear: Parent -> Family -> Child
    router.push(localePath('/onboarding/child'))
  } catch (err: any) {
    error.value = err.response?.data?.detail || t('familyOnboarding.error.join')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.family-options {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  margin-top: 2rem;
}

.family-option {
  background: #f9f9f9;
  padding: 1.5rem;
  border-radius: 8px;
  border: 1px solid #eee;
}

.divider {
  text-align: center;
  font-weight: bold;
  color: #666;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}

.form-group input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
}

button {
  width: 100%;
  padding: 0.75rem;
  background-color: #4caf50;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.onboarding-status--error {
  color: red;
  margin-top: 1rem;
  text-align: center;
}
</style>
