<template>
  <input
    class="onboarding-input"
    :type="inputType"
    :id="field.id"
    v-model="form[field.id]"
    :placeholder="placeholder"
    v-bind="inputAttrs"
    @input="handleInput"
  />
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { OnboardingFieldDefinition } from '~/composables/useOnboardingSchema'
import { useI18n } from '#i18n'

const props = defineProps<{ field: OnboardingFieldDefinition; form: Record<string, any> }>()
const { t } = useI18n()

const inputType = computed(() => props.field.inputType ?? 'text')
const inputAttrs = computed(() => props.field.inputAttrs ?? {})

const placeholder = computed(() => {
  const key = props.field.placeholderKey ?? `onboarding.fields.${props.field.id}.placeholder`
  const translation = t(key)
  return translation !== key ? translation : ''
})

const handleInput = (event: Event) => {
  if (props.field.inputType !== 'number') {
    return
  }

  const target = event.target as HTMLInputElement
  const sanitized = target.value.replace(/[^0-9]/g, '')

  if (sanitized !== target.value) {
    target.value = sanitized
  }

  props.form[props.field.id] = sanitized
}
</script>
