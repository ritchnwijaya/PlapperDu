<template>
  <div class="page-container">
    
    <div class="module-nav-header">
      <button class="back-link" @click="router.push(localePath('/modules'))">
          <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
      </button>
    </div>

    <div class="content-container">
      
      <div v-if="loading" class="loading-state">
        <div class="spinner"></div>
        <p>{{ $t("modules.loading") }}</p>
      </div>

      <div v-else-if="error" class="error-state">{{ error }}</div>

      <div v-else-if="moduleData" class="timeline-container">
        
        <div class="header-section">
          <span class="sub-label">{{ $t('navigationBar.LearnIcon') }}</span>
          <h1 class="page-title">{{ moduleData.title }}</h1>
          <p class="description">{{ moduleData.description }}</p>
        </div>

        <div class="timeline-wrapper">
          
          <div class="timeline-line"></div>

          <div 
            v-for="(step, index) in moduleData.steps" 
            :key="step.id" 
            class="timeline-item"
            :class="{ 'locked': step.is_locked, 'completed': step.is_completed, 'in-progress': step.is_started && !step.is_completed }"
          >
            
            <div class="timeline-marker">
              <div class="bubble">
                <span>{{ index + 1 }}</span>
              </div>
            </div>

            <div class="timeline-content">
              <div class="step-card" @click="!step.is_locked && goToStep(step)">
                
                <div class="card-details">
                  <div class="card-top-row">
                    <span class="step-type-label">
                      {{ getStepTypeLabel(step.step_type) }}
                    </span>
                    <span v-if="step.is_completed" class="badge-done">
                        <svg xmlns="http://www.w3.org/2000/svg" class="check-icon" viewBox="0 0 20 20" fill="currentColor">
                            <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                        </svg>
                        {{ $t('modules.done') }}
                    </span>
                  </div>

                  <h3>{{ step.step_title }}</h3>
                </div>

                <div class="card-action">
                  <button v-if="step.is_completed" class="action-btn review-btn" @click.stop="goToStep(step)">
                    {{ $t('modules.review')}}
                  </button>

                  <button v-else-if="step.is_started && !step.is_completed" class="action-btn continue-btn" @click.stop="goToStep(step)">
                    {{ $t('modules.continue')}}
                  </button>

                  <button v-else-if="!step.is_locked" class="action-btn" @click.stop="goToStep(step)">
                    {{ $t('modules.start') }}
                  </button>
                  
                  <div v-else class="locked-bar">
                    {{ $t('modules.locked') }}
                  </div>
                </div>

              </div>
            </div>

          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useApiClient } from '~/composables/apiClient';
import { useI18n } from 'vue-i18n';

const route = useRoute();
const router = useRouter();
const { fetchModuleData, markStepStarted } = useApiClient();
const { t } = useI18n();
const localePath = useLocalePath()

/** @returns {'en' | 'de'} The current active language determined by the URL path. */
const currentLang = computed(() => route.path.startsWith('/en') ? 'en' : 'de');

/** @returns {string} The URL prefix used for locale-aware routing. */
const localePrefix = computed(() => currentLang.value === 'en' ? '/en' : '');

/** @type {import('vue').Ref<Object|null>} Holds the fetched data for the selected learning module and its steps. */
const moduleData = ref(null);

/** @type {import('vue').Ref<boolean>} Indicates if the module timeline data is currently loading. */
const loading = ref(true);

/** @type {import('vue').Ref<string|null>} Holds error messages if the module data fetch fails. */
const error = ref(null);

/** @returns {string} The ID of the current module extracted from the route parameters. */
const moduleId = computed(() => route.params.moduleId);

onMounted(async () => {
  if (!moduleId.value) return;
  
  try {
    loading.value = true;
    moduleData.value = await fetchModuleData(moduleId.value);
  } catch (e) {
    error.value = "Failed to load module details.";
    console.error(e);
  } finally {
    loading.value = false;
  }
});

/**
 * Navigates to a specific step in the module timeline, marking it as started in the backend if necessary.
 * @param {Object} step - The step object containing details like id, order, and completion status.
 * @returns {Promise<void>}
 */
async function goToStep(step) {
  if (!step.is_started && !step.is_completed) {
    try {
      await markStepStarted(step.id);
      // Optional: Update local state so UI changes to "Continue" immediately
      step.is_started = true;
    } catch (e) {
      console.error("Could not mark step as started", e);
    }
  }
  
  router.push(`${localePrefix.value}/modules/${moduleId.value}/steps/${step.order}`);
}

/**
 * Translates the raw backend step type into a localized, user-friendly label.
 * @param {string} type - The raw step type code (e.g., 'QUIZ', 'CONTENT', 'TASK').
 * @returns {string} The localized label for the UI.
 */
function getStepTypeLabel(type) {
  const map = {
    'QUIZ': t('modules.Quiz'),
    'KNOWLEDGE': t('modules.Knowledge'),
    'CONTENT': t('modules.Content'),
    'TASK': t('modules.Task') 
  };
  return map[type] || t('modules.step');
}
</script>

<style scoped lang="scss">
  @use "~/assets/css/learn.scss";

.sub-label {
    display: block;
    color: var(--primary-blue);
    font-size: 0.9rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 0.5rem;
}

.description {
    color: var(--text-grey);
    margin: 0;
    font-size: 1.05rem;
    text-align: justify;
    white-space: pre-line; 
    word-wrap: break-word;
}

/* STEP CARD */
.step-card {
gap: 1.5rem;
min-height: 0;
}

.card-details {
    flex: 1;
    display: flex;
    flex-direction: column;
}

.card-top-row {
    display: flex; 
    justify-content: space-between; 
    align-items: center;
}

.step-type-label {
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--text-grey);
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

h3 {
    margin: 0.5rem 0 0 0;
    font-size: 1.2rem;
    color: var(--text-main);
    font-weight: 700;
}

/* ACTIONS */
.card-action { 
    margin-top: auto;
    padding-top: 1rem; 
}



/* MOBILE */
@media (max-width: 37.5rem) {
    .content-container { padding-bottom: 1rem; }
}
</style>