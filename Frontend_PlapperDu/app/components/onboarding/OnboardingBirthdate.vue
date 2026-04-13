<template>
  <input
    class="onboarding-input"
    type="date"
    :id="field.id"
    :max="maxDate"
    :value="form[field.id]"
    :placeholder="placeholder"
    @input="onInput"
  />
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { OnboardingFieldDefinition } from '~/composables/useOnboardingSchema'
import { useI18n } from '#i18n' 

const props = defineProps<{ field: OnboardingFieldDefinition; form: Record<string, any> }>()

const { t } = useI18n()

const maxDate = new Date().toISOString().split('T')[0]

const placeholder = computed(() => {
  const key = props.field.placeholderKey ?? `onboarding.fields.${props.field.id}.placeholder`
  const translation = t(key)
  return translation !== key ? translation : ''
})

const onInput = (event: Event) => {
  const target = event.target as HTMLInputElement
  const value = target.value
  props.form[props.field.id] = value
}
</script>
