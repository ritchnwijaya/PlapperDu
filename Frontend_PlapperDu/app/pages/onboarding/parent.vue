<!--
  Parent onboarding (step 1).
  Collects caregiver name and relationship, then POSTs to
  /onboarding/parent/complete/.  Redirects to /onboarding/family on success.
-->
<template>
  <div class="onboarding-container">
    <h1>{{ t('parentOnboarding.title') }}</h1>
    <p>{{ t('parentOnboarding.intro') }}</p>

    <form novalidate @submit.prevent="submitParentOnboarding">
      <div class="onboarding-section">
        <div class="onboarding-field" :class="{ 'onboarding-field--error': invalidFields.includes('caregiverName') }">
          <label class="onboarding-label" for="caregiverName">
            <span>{{ t('parentOnboarding.fields.caregiverName.label') }}</span>
          </label>
          <input
            id="caregiverName"
            v-model="form.caregiverName"
            class="onboarding-input"
            type="text"
            :placeholder="t('parentOnboarding.fields.caregiverName.placeholder')"
            :aria-invalid="invalidFields.includes('caregiverName')"
            aria-required="true"
          >
        </div>

        <div class="onboarding-field" :class="{ 'onboarding-field--error': invalidFields.includes('relationship') }">
          <label class="onboarding-label" for="relationship">
            <span>{{ t('parentOnboarding.fields.relationship.label') }}</span>
          </label>
          <select
            id="relationship"
            v-model="form.relationship"
            class="onboarding-select"
            :aria-invalid="invalidFields.includes('relationship')"
            aria-required="true"
          >
            <option value="">{{ t('parentOnboarding.fields.relationship.placeholder') }}</option>
            <option
              v-for="option in relationshipOptions"
              :key="option.value"
              :value="option.value"
            >
              {{ t(option.labelKey) }}
            </option>
          </select>
        </div>

        <div class="onboarding-field">
          <label class="onboarding-label" for="goals">
            <span>{{ t('parentOnboarding.fields.goals.label') }}</span>
          </label>
          <textarea
            id="goals"
            v-model="form.goals"
            class="onboarding-input"
            rows="3"
            :placeholder="t('parentOnboarding.fields.goals.placeholder')"
          ></textarea>
        </div>
      </div>

      <div class="onboarding-section onboarding-choice">
        <h2 class="onboarding-section__title">
          {{ t('parentOnboarding.familyChoice.title') }}
        </h2>
        <p class="onboarding-hint">
          {{ t('parentOnboarding.familyChoice.hint') }}
        </p>

        <div class="choice-grid">
          <label :class="['choice-card', familyMode === 'create' ? 'is-active' : '']">
            <input
              v-model="familyMode"
              type="radio"
              value="create"
              name="familyChoice"
            >
            <div>
              <strong>{{ t('parentOnboarding.familyChoice.create.title') }}</strong>
              <p>{{ t('parentOnboarding.familyChoice.create.desc') }}</p>
            </div>
          </label>

          <label :class="['choice-card', familyMode === 'join' ? 'is-active' : '']">
            <input
              v-model="familyMode"
              type="radio"
              value="join"
              name="familyChoice"
            >
            <div>
              <strong>{{ t('parentOnboarding.familyChoice.join.title') }}</strong>
              <p>{{ t('parentOnboarding.familyChoice.join.desc') }}</p>
            </div>
          </label>
        </div>

        <div
          v-if="familyMode === 'create'"
          class="onboarding-field code-entry"
          :class="{ 'onboarding-field--error': invalidFields.includes('familyName') }"
        >
          <label class="onboarding-label" for="familyName">
            <span>{{ t('parentOnboarding.familyChoice.nameLabel') }}</span>
          </label>
          <input
            id="familyName"
            v-model="form.familyName"
            class="onboarding-input"
            type="text"
            :placeholder="t('parentOnboarding.familyChoice.namePlaceholder')"
            :aria-invalid="invalidFields.includes('familyName')"
            aria-required="true"
          >
        </div>

        <div
          v-if="familyMode === 'join'"
          class="onboarding-field code-entry"
          :class="{ 'onboarding-field--error': invalidFields.includes('inviteCode') }"
        >
          <label class="onboarding-label" for="inviteCode">
            <span>{{ t('parentOnboarding.familyChoice.codeLabel') }}</span>
          </label>
          <input
            id="inviteCode"
            v-model="inviteCode"
            class="onboarding-input"
            type="text"
            :placeholder="t('parentOnboarding.familyChoice.codePlaceholder')"
            autocomplete="one-time-code"
            :aria-invalid="invalidFields.includes('inviteCode')"
            aria-required="true"
          >
          <p v-if="codeError" class="onboarding-status onboarding-status--error">
            {{ codeError }}
          </p>
        </div>
      </div>

      <div class="onboarding-actions">
        <button class="onboarding-submit" type="submit" :disabled="loading">
          <span v-if="loading">{{ t('onboarding.loading') }}</span>
          <span v-else-if="familyMode === 'join'">{{ submitJoinLabel }}</span>
          <span v-else>{{ submitCreateLabel }}</span>
        </button>

        <p v-if="message" class="onboarding-status onboarding-status--success">
          {{ message }}
        </p>
        <p v-if="error" class="onboarding-status onboarding-status--error">
          {{ error }}
        </p>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
definePageMeta({
  layout: "onboarding",
  hideNav: true
});
import { onMounted, reactive, ref, watch } from 'vue'
import { useLocalePath, useI18n, useRouter } from '#imports'
import { completeParentOnboarding, fetchOnboardingStatus } from '~/utils/onboardingClient'
import { useChildrenStore } from '~/stores/childrenStore'

const router = useRouter()
const localePath = useLocalePath()
const { t } = useI18n()
const childrenStore = useChildrenStore()
// 2. GET USER, TOKEN AND FETCHME
const { user, fetchMe, token, createFamily, joinFamily } = useAuth()

const relationshipOptions = [
  { value: 'mother', labelKey: 'parentOnboarding.fields.relationship.options.mother' },
  { value: 'father', labelKey: 'parentOnboarding.fields.relationship.options.father' },
  { value: 'guardian', labelKey: 'parentOnboarding.fields.relationship.options.guardian' },
  { value: 'other', labelKey: 'parentOnboarding.fields.relationship.options.other' }
]

const form = reactive({
  caregiverName: '',
  relationship: '',
  goals: '',
  familyName: ''
})

const loading = ref(false)
const message = ref('')
const error = ref('')
const invalidFields = ref<string[]>([])
const familyMode = ref<'create' | 'join'>('create')
const inviteCode = ref('')
const codeError = ref('')
const draftKey = 'parentOnboardingDraft'
const translateWithFallback = (key: string, fallback: string) => {
  const translated = t(key);
  if (!translated || translated === key) return fallback;
  return translated;
};

const submitCreateLabel = computed(() =>
  translateWithFallback('parentOnboarding.submit', 'Weiter zum Kinder-Onboarding')
);

const submitJoinLabel = computed(() =>
  translateWithFallback('parentOnboarding.submitJoin', 'Weiter zum Dashboard')
);

const loadDraft = () => {
  if (typeof window === 'undefined') return;
  try {
    const raw = window.localStorage.getItem(draftKey);
    if (!raw) return;
    const draft = JSON.parse(raw);
    if (draft && typeof draft === 'object') {
      if (typeof draft.caregiverName === 'string') form.caregiverName = draft.caregiverName;
      if (typeof draft.relationship === 'string') form.relationship = draft.relationship;
      if (typeof draft.goals === 'string') form.goals = draft.goals;
    }
  } catch (error) {
    console.warn('Failed to load onboarding draft', error);
  }
};

const saveDraft = () => {
  if (typeof window === 'undefined') return;
  window.localStorage.setItem(
    draftKey,
    JSON.stringify({
      caregiverName: form.caregiverName,
      relationship: form.relationship,
      goals: form.goals
    })
  );
};

const hydrateFromUser = () => {
  if (!user.value) return;
  if (!form.caregiverName.trim() && user.value.full_name) {
    form.caregiverName = user.value.full_name;
  }
  if (!form.relationship && user.value.role) {
    form.relationship = user.value.role;
  }
};

const collectInvalidFields = () => {
  const fields: string[] = []
  if (!form.caregiverName.trim()) {
    fields.push('caregiverName')
  }
  if (!form.relationship) {
    fields.push('relationship')
  }
  if (familyMode.value === 'create' && !form.familyName.trim()) {
    fields.push('familyName')
  }
  if (familyMode.value === 'join' && !inviteCode.value.trim()) {
    fields.push('inviteCode')
  }
  return fields
}

// 3. UPDATE THE REDIRECT LOGIC TO WAIT FOR AUTH
const redirectIfAlreadyCompleted = async () => {
  // A. Guard: If we have a token but no user, fetch the user first
  if (token.value && !user.value) {
    try {
      await fetchMe()
    } catch (e) {
      return router.replace(localePath('/login'))
    }
  }

  // B. Guard: If still no user, kick to login
  if (!user.value) {
    return router.replace(localePath('/login'))
  }

  // C. Now safe to call API
  try {
    const status = await fetchOnboardingStatus()
    if (status.has_completed_parent_onboarding) {
      // If they have a family, go to child onboarding or dashboard
      if (status.has_family) {
         await childrenStore.fetchChildren().catch(() => {})
         if (status.has_completed_child_onboarding || childrenStore.children.length > 0) {
           router.replace(localePath('/dashboard'))
           return
         }
         router.replace(localePath('/onboarding/child'))
         return
      }
      // If no family, stay here (or we could have a separate family step, but we are merging it)
      // Actually if they completed parent onboarding but have no family, they should probably stay here 
      // to complete the family step. But the current logic assumes "completed parent onboarding" means 
      // this form is done. 
      // Since we are merging, "completed parent onboarding" might need to be re-evaluated.
      // For now, let's assume if they haven't joined a family, they need to do this step.
    }
  } catch (err: any) {
    const message = (err as Error)?.message || ''
    console.error('Could not fetch onboarding status', err)
    
    // Check for 401 specifically
    if (message.toLowerCase().includes('auth') || err.response?.status === 401) {
      router.replace(localePath('/login'))
    }
  }
}

const submitParentOnboarding = async () => {
  loading.value = true
  message.value = ''
  error.value = ''
  codeError.value = ''
  invalidFields.value = collectInvalidFields()

  if (!form.caregiverName.trim() || !form.relationship) {
    error.value = t('parentOnboarding.validation')
    loading.value = false
    return
  }

  if (familyMode.value === 'create' && !form.familyName.trim()) {
    error.value = t('parentOnboarding.familyChoice.nameRequired')
    loading.value = false
    return
  }

  if (familyMode.value === 'join' && !inviteCode.value.trim()) {
    codeError.value = t('parentOnboarding.familyChoice.codeRequired')
    loading.value = false
    return
  }

  try {
    // 1. Save Parent Details
    await completeParentOnboarding({ 
      caregiverName: form.caregiverName,
      relationship: form.relationship,
      goals: form.goals
    })

    // 2. Create or Join Family
    if (familyMode.value === 'create') {
      await createFamily(form.familyName)
    } else {
      await joinFamily(inviteCode.value)
    }

    message.value = t('parentOnboarding.success')
    setTimeout(() => {
      const target = familyMode.value === 'join'
        ? localePath('/dashboard')
        : localePath('/onboarding/child')
      router.replace(target)
    }, 400)

  } catch (err: any) {
    const msg = (err as Error)?.message || t('parentOnboarding.error')
    // Try to extract backend error
    const backendMsg = err.response?.data?.detail || msg
    
    if (familyMode.value === 'join') {
      codeError.value = backendMsg
    } else {
      error.value = backendMsg
    }
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadDraft()
  redirectIfAlreadyCompleted()
})

watch(
  [() => form.caregiverName, () => form.relationship, () => form.goals, () => form.familyName, inviteCode, familyMode],
  () => {
    if (invalidFields.value.length > 0) {
      invalidFields.value = collectInvalidFields()
    }
    saveDraft()
  }
)

watch(
  () => user.value,
  () => {
    hydrateFromUser();
  },
  { immediate: true }
);
</script>

<style scoped>
.onboarding-choice {
  margin-top: 1.5rem;
}

.onboarding-section__title {
  margin-bottom: 0.25rem;
}

.onboarding-hint {
  color: #4a5568;
  margin-bottom: 1rem;
}

.choice-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.choice-card {
  display: flex;
  gap: 0.75rem;
  align-items: flex-start;
  padding: 0.9rem 1rem;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  background: #fff;
  cursor: pointer;
  transition: all 0.2s ease;
}

.choice-card input {
  margin-top: 0.25rem;
}

.choice-card.is-active {
  border-color: var(--brand-blue);
  box-shadow: 0 6px 18px rgba(90, 135, 233, 0.22);
}

.choice-card p {
  margin: 0.15rem 0 0;
  color: #4a5568;
}

.code-entry {
  margin-top: 0.5rem;
}
</style>
