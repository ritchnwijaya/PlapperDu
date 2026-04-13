<template>
  <select
    class="onboarding-select"
    :id="field.id"
    v-model="form[field.id]"
  >
    <option v-if="placeholder" value="">
      {{ placeholder }}
    </option>
    <option
      v-for="option in options"
      :key="option.value"
      :value="option.value"
    >
      {{ getOptionLabel(option) }}
    </option>
  </select>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useOptionLabel } from '~/composables/useOptionLabel'
import type { OnboardingFieldDefinition } from '~/composables/useOnboardingSchema'
import { useI18n } from '#i18n'

const props = defineProps<{ field: OnboardingFieldDefinition; form: Record<string, any> }>()
const { t } = useI18n()
const { getOptionLabel } = useOptionLabel()

const options = computed(() => {
  if (typeof props.field.options === 'function') {
    return props.field.options(props.form)
  }
  return props.field.options ?? []
})

const placeholder = computed(() => {
  if (!props.field.placeholderKey) {
    return ''
  }
  const translation = t(props.field.placeholderKey)
  return translation !== props.field.placeholderKey ? translation : ''
})
</script>
