<template>
  <div class="language-list">
    <div
      v-for="(language, index) in languageSelections"
      :key="`language-${index}`"
      class="language-list__row"
    >
      <select
        class="onboarding-select"
        :id="index === 0 ? field.id : `${field.id}-${index}`"
        :value="language"
        @change="onChange(index, $event)"
      >
        <option value="">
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

      <button
        v-if="language"
        type="button"
        class="language-list__remove"
        :aria-label="t('onboarding.fields.languages.remove')"
        :title="t('onboarding.fields.languages.remove')"
        @click="removeLanguage(index)"
      >
        -
      </button>

      <button
        v-if="index === languageSelections.length - 1 && language"
        type="button"
        class="language-list__add"
        :aria-label="t('onboarding.fields.languages.addAnother')"
        :title="t('onboarding.fields.languages.addAnother')"
        @click="addLanguage"
      >
        +
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, watchEffect } from 'vue'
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
  const key = props.field.placeholderKey ?? `onboarding.fields.${props.field.id}.placeholder`
  const translation = t(key)
  return translation !== key ? translation : ''
})

const languageSelections = computed(() => {
  const current = props.form[props.field.id]
  if (Array.isArray(current) && current.length > 0) {
    return current
  }
  return ['']
})

watchEffect(() => {
  if (!Array.isArray(props.form[props.field.id]) || props.form[props.field.id].length === 0) {
    props.form[props.field.id] = ['']
  }
})

const onChange = (index: number, event: Event) => {
  const target = event.target as HTMLSelectElement
  const value = target.value
  const next = [...languageSelections.value]
  next[index] = value
  props.form[props.field.id] = next.length > 0 ? next : ['']
}

const addLanguage = () => {
  const next = [...languageSelections.value, '']
  props.form[props.field.id] = next
}

const removeLanguage = (index: number) => {
  const next = [...languageSelections.value]
  next.splice(index, 1)
  props.form[props.field.id] = next.length > 0 ? next : ['']
}
</script>
