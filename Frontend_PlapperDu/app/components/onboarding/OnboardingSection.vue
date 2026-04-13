<template>
  <section class="onboarding-section">
    <h2 class="onboarding-section__title">
      {{ $t(`onboarding.sections.${section.section}`) }}
    </h2>

    <OnboardingField
      v-for="field in visibleFields"
      :key="field.id"
      :field="field"
      :form="form"
      :invalid-fields="invalidFields"
    />
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import OnboardingField from '~/components/onboarding/OnboardingField.vue'
import type { OnboardingSectionDefinition } from '~/composables/useOnboardingSchema'

const props = defineProps<{
  section: OnboardingSectionDefinition
  form: Record<string, any>
  invalidFields?: string[]
}>()

const visibleFields = computed(() => {
  return props.section.fields.filter((field) => {
    if (typeof field.visible === 'function') {
      return field.visible(props.form)
    }
    return field.visible !== false
  })
})
</script>
