<template>
  <div class="onboarding-container">
    <button class="back-link" @click="handleBack">
          <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
      </button>
    <h1>{{ $t('onboarding.title') }}</h1>
    <p>{{ $t('onboarding.intro') }}</p>

    <div class="onboarding-current">
      {{ $t('onboarding.currentChild', { number: childNumber }) }}
    </div>

    <ClientOnly>
      <form @submit.prevent="handleSubmit()">
        <OnboardingSection
          v-for="section in schema"
          :key="section.section"
          :section="section"
          :form="form"
          :invalid-fields="invalidFields"
        />

        <div class="onboarding-actions">
          <button class="onboarding-submit" type="submit" :disabled="loading">
            {{ loading ? $t('onboarding.loading') : $t('onboarding.submit') }}
          </button>

          <button
            class="onboarding-submit onboarding-submit--ghost"
            type="button"
            :disabled="loading"
            @click="handleSubmit(true)"
          >
            {{ loading ? $t('onboarding.loading') : $t('onboarding.submitAndAdd') }}
          </button>

          <p v-if="message" class="onboarding-status onboarding-status--success">
            {{ message }}
          </p>
          <p v-if="error" class="onboarding-status onboarding-status--error">
            {{ error }}
          </p>
        </div>
      </form>
      
      <template #fallback>
        <div class="loading-placeholder">Loading form...</div>
      </template>
    </ClientOnly>
  </div>
</template>

<script setup lang="ts">
definePageMeta({
  layout: "onboarding",
  hideNav: false
});

import { onMounted, reactive, ref, watch } from 'vue'
import { useI18n, useLocalePath, useRouter } from '#imports'
import { useOnboardingSchema } from '~/composables/useOnboardingSchema'
import { useOnboardingSubmit } from '~/composables/useOnboardingSubmit'
import { fetchOnboardingStatus } from '~/utils/onboardingClient'
import { useChildrenStore } from '~/stores/childrenStore'
import { useFamilyStore } from '~/stores/familyStore'
import { useAuth } from '~/composables/useAuth'

const router = useRouter()
const localePath = useLocalePath()
const childrenStore = useChildrenStore()
const familyStore = useFamilyStore()
const { t } = useI18n()
const { user, fetchMe, token } = useAuth()

const form = reactive<Record<string, any>>({
  birthdate: '',
  languages: [],
  family_id: null
})
const childNumber = ref(1)

const schema = useOnboardingSchema(form)

// Initialize form defaults
schema.forEach((section) => {
  section.fields.forEach((field) => {
    if (!(field.id in form)) {
      if (field.initialValue !== undefined) {
        form[field.id] = field.initialValue
      } else if (field.type === 'checkboxes' || field.type === 'languageList') {
        form[field.id] = []
      } else {
        form[field.id] = ''
      }
    }
  })
})

const { submitForm, loading, message, error, invalidFields } = useOnboardingSubmit(form, schema)

const resetForm = () => {
  schema.forEach((section) => {
    section.fields.forEach((field) => {
      if (field.initialValue !== undefined) {
        form[field.id] = field.initialValue
      } else if (field.type === 'checkboxes' || field.type === 'languageList') {
        form[field.id] = []
      } else {
        form[field.id] = ''
      }
    })
  })
}

const route = useRoute();

const handleBack = () => {
  // Check if the URL has ?from=onboarding
  if (route.query.from === 'onboarding') {
    router.push(localePath('/onboarding/parent'));
  } else {
    router.push(localePath('/profile'));
  }
};

const normalizeLanguages = (value: unknown) =>
  Array.isArray(value) ? value.filter(Boolean) : [];

const syncMainLanguage = (languages: string[]) => {
  if (languages.length === 1) {
    form.mainLanguage = languages[0];
    return;
  }
  if (languages.length === 0) {
    form.mainLanguage = '';
    return;
  }
  if (form.mainLanguage && !languages.includes(form.mainLanguage)) {
    form.mainLanguage = '';
  }
};

const guardAccess = async () => {
  if (token.value && !user.value) {
    try {
      await fetchMe()
    } catch (e) {
      return router.replace(localePath('/login'))
    }
  }

  if (!user.value) {
    return router.replace(localePath('/login'))
  }

  try {
    const status = await fetchOnboardingStatus()
    
    if (!status.has_completed_parent_onboarding) {
      router.replace(localePath('/onboarding/parent'))
      return
    }
    
    await childrenStore.fetchChildren().catch(() => {})
    if (!familyStore.families.length) {
      await familyStore.fetchFamilies().catch(() => {})
    }
    if (familyStore.activeFamilyId) {
      form.family_id = familyStore.activeFamilyId
    }

    childNumber.value = (childrenStore.children.filter(c => c.family_id === familyStore.activeFamilyId).length || 0) + 1
  } catch (err) {
    const message = (err as Error)?.message || ''
    console.error('Could not load onboarding status', err)
    
    if (message.toLowerCase().includes('auth') || (err as any)?.response?.status === 401) {
      router.replace(localePath('/login'))
    }
  }
}

const handleSubmit = async (addAnother = false) => {
  const response = await submitForm()
  if (!response) return

  const createdName = response?.child?.name
  // 1. Fetch updated children list to count them
  await childrenStore.fetchChildren().catch(() => {})

  if (createdName) {
    message.value = t('onboarding.childSaved', { name: createdName })
  }

  if (addAnother) {
    childNumber.value += 1
    resetForm()
    message.value = createdName
      ? t('onboarding.childSaved', { name: createdName })
      : t('onboarding.readyForNext')
    return
  }

  // 2. LOGIC: Check count to decide destination
  // Filter by family to be safe (if familyStore active)
  const currentFamilyChildren = childrenStore.children.filter(
    (c) => c.family_id === familyStore.activeFamilyId
  )
  
  // If count is > 1, the user already had children before -> Dashboard
  // If count is 1, this is the very first child -> Tutorial
  const target = currentFamilyChildren.length > 1 
    ? localePath('/dashboard') 
    : localePath('/tutorial')

  try {
    await router.replace(target)
  } catch (err) {
    window.location.href = target
  }
}

onMounted(guardAccess)

watch(
  () => form.languages,
  (value) => {
    const languages = normalizeLanguages(value);
    syncMainLanguage(languages);
  },
  { immediate: true }
);
</script>