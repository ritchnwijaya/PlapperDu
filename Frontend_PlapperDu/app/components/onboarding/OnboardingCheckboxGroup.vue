<template>
  <div class="onboarding-checkboxes">
    <label
      v-for="option in options"
      :key="option.value"
      class="onboarding-checkboxes__option"
    >
      <input
        type="checkbox"
        :value="option.value"
        :checked="isSelected(option.value)"
        @change="toggleOption(option.value)"
      />
      <span>{{ getOptionLabel(option) }}</span>
    </label>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useOptionLabel } from '~/composables/useOptionLabel'
import type { OnboardingFieldDefinition } from '~/composables/useOnboardingSchema'

const props = defineProps<{ field: OnboardingFieldDefinition; form: Record<string, any> }>()
const { getOptionLabel } = useOptionLabel()

const options = computed(() => {
  if (typeof props.field.options === 'function') {
    return props.field.options(props.form)
  }
  return props.field.options ?? []
})

const selectedValues = computed(() => {
  const current = props.form[props.field.id]
  return Array.isArray(current) ? current : []
})

const isSelected = (value: string | number) => selectedValues.value.includes(value)

const toggleOption = (value: string | number) => {
  const next = new Set(selectedValues.value)
  if (next.has(value)) {
    next.delete(value)
  } else {
    next.add(value)
  }
  props.form[props.field.id] = Array.from(next)
}
</script>
