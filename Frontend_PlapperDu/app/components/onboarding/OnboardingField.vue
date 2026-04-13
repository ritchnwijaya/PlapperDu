<template>
  <div v-if="isVisible" class="onboarding-field" :class="{ 'onboarding-field--error': isInvalid }">
    <label class="onboarding-label" :for="field.id">
      <span>{{ label }}</span>
      <button
        v-if="infoText"
        class="onboarding-label__info"
        type="button"
        :aria-label="infoText"
        :aria-expanded="isInfoOpen"
        :aria-controls="`onboarding-info-${field.id}`"
        @click="toggleInfo"
      >
        i
      </button>
    </label>

    <p
      v-if="infoText && isInfoOpen"
      :id="`onboarding-info-${field.id}`"
      class="onboarding-info"
    >
      {{ infoText }}
    </p>

    <component
      :is="componentName"
      :field="field"
      :form="form"
    />

<!--     <p v-if="helperText" class="onboarding-helper">
      {{ helperText }}
    </p> -->
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import OnboardingInput from '~/components/onboarding/OnboardingInput.vue'
import OnboardingSelect from '~/components/onboarding/OnboardingSelect.vue'
import OnboardingBirthdate from '~/components/onboarding/OnboardingBirthdate.vue'
import OnboardingCheckboxGroup from '~/components/onboarding/OnboardingCheckboxGroup.vue'
import OnboardingLanguageList from '~/components/onboarding/OnboardingLanguageList.vue'
import type { OnboardingFieldDefinition } from '~/composables/useOnboardingSchema'
import { useI18n } from '#i18n' // <-- Add this import

const props = defineProps<{
  field: OnboardingFieldDefinition
  form: Record<string, any>
  invalidFields?: string[]
}>()
const { t } = useI18n()
const isInfoOpen = ref(false)

const componentName = computed(() => {
  switch (props.field.type) {
    case 'select':
      return OnboardingSelect
    case 'checkboxes':
      return OnboardingCheckboxGroup
    case 'birthdate':
      return OnboardingBirthdate
    case 'languageList':
      return OnboardingLanguageList
    default:
      return OnboardingInput
  }
})

const label = computed(() => t(`onboarding.fields.${props.field.id}.label`))

const infoText = computed(() => {
  if (!props.field.infoKey) {
    return ''
  }
  const translation = t(props.field.infoKey)
  return translation !== props.field.infoKey ? translation : ''
})

const toggleInfo = () => {
  isInfoOpen.value = !isInfoOpen.value
}
/* 
const helperText = computed(() => {
  const key = `onboarding.fields.${props.field.id}.helper`
  const translation = t(key)
  return translation !== key ? translation : ''
})
 */
const isVisible = computed(() => {
  if (typeof props.field.visible === 'function') {
    return props.field.visible(props.form)
  }
  return props.field.visible !== false
})

const isInvalid = computed(() => props.invalidFields?.includes(props.field.id) ?? false)
</script>
