<template>
  <div class="page-container">
    
    <div class="learning-header">
      <button class="back-link" @click="goBack">
          <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
      </button>
    </div>

    <div class="content-container">
      
      <div v-if="loading" class="state-msg">
        {{ $t("modules.loading") }}
      </div>

      <div v-else-if="!currentStepData" class="state-msg error">
        <h3>Error: Could not load step data.</h3>
        <p>Please check if Module {{ route.params.moduleId }} Step {{ route.params.stepOrder }} exists.</p>
        <button class="action-btn" @click="goBack">Go Back</button>
      </div>

      <div v-else class="step-card-container">
      <div class="step-top-row">
        <div class="step-badge">
          {{ $t('modules.step') }} {{ currentStepData.order }}
        </div>

        <div 
          v-if="currentStepData.step_type === 'CONTENT' && currentStepData.sources" 
          class="info-icon-wrapper"
        >
          <button class="info-circle-btn" @click="showSources = !showSources">
            i
          </button>
          
          <div v-if="showSources" class="sources-popover">
            <h4>{{ $t('modules.sourcesTitle') }}</h4>
            <div class="sources-content">
              {{ currentStepData.sources }}
            </div>
          </div>
        </div>
        </div>
      
        <h2 class="step-title">{{ currentStepData.step_title }}</h2>

        
        

        <div class="component-wrapper">
          
          <div v-if="currentStepData.step_type === 'QUIZ'">
            <QuizComponent :step="currentStepData" :module-title="moduleData?.title" @answered="finishStep" />
          </div>

          <div v-else-if="currentStepData.step_type === 'KNOWLEDGE'">
            <QuizComponent :step="currentStepData" :module-title="moduleData?.title" @answered="finishStep" />
          </div>

          <div v-else-if="currentStepData.step_type === 'CONTENT'">
            <ContentComponent
              :step="currentStepData"
              :module-title="moduleData?.title"
              @done="finishStep"
            />
          </div>

          <div v-else-if="currentStepData.step_type === 'TASK'">
            <TaskComponent :step="currentStepData" @completed="finishStep" />
          </div>

        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import QuizComponent from '~/components/Learning/QuizComponent.vue';
import ContentComponent from '~/components/Learning/ContentComponent.vue';
import TaskComponent from '~/components/Learning/TaskComponent.vue';

const { fetchModuleData, markStepComplete, markStepStarted } = useApiClient();

const route = useRoute();
const router = useRouter();

/** @returns {'en' | 'de'} The current active language determined by the URL path. */
const currentLang = computed(() => route.path.startsWith('/en') ? 'en' : 'de');

/** @returns {string} The URL prefix used for locale-aware routing. */
const localePrefix = computed(() => currentLang.value === 'en' ? '/en' : '');

/** @returns {string} The ID of the current module extracted from the route parameters. */
const moduleId = computed(() => route.params.moduleId);

/** @returns {number} The sequence order of the current step, parsed as an integer. */
const stepOrderInt = computed(() => parseInt(route.params.stepOrder));

/** @type {import('vue').Ref<Object|null>} Holds the fetched data for the entire module. */
const moduleData = ref(null);

/** @type {import('vue').Ref<boolean>} Indicates whether the module data is currently being fetched. */
const loading = ref(true);

// --- NAVIGATION ---
/**
 * Navigates the user back to the module's step overview (timeline) page.
 * @returns {void}
 */
function goBack() {
  router.push(`${localePrefix.value}/modules/${moduleId.value}`);
}

// --- DATA FETCHING ---
/**
 * Fetches the complete module data, locates the current step, and marks it as started in the backend.
 * @returns {Promise<void>}
 */
async function loadStepData() {
    const id = moduleId.value;

    if (!id || id === 'undefined' || isNaN(parseInt(id))) {
        loading.value = false;
        goBack();
        return;
    }

    try {
      const data = await fetchModuleData(id); 
        moduleData.value = data;
        
        const step = data.steps?.find(s => s.order === stepOrderInt.value);
        
        if (step && step.id) {
            try {
                await markStepStarted(step.id);
            } catch (startError) {
                console.warn("Could not mark step as started, but continuing...", startError);
            }
          }
    } catch (e) {
        console.error("API Call Failed:", e);
        goBack();
        return;
    } finally {
        loading.value = false;
    }
}

onMounted(() => {
    loadStepData();
});

/** @returns {Object|null} The specific step data object that matches the current step order. */
const currentStepData = computed(() => {
    if (!moduleData.value?.steps || moduleData.value.steps.length === 0) return null;
    return moduleData.value.steps.find(step => step.order === stepOrderInt.value);
});

/**
 * Marks the current step as complete via the API and navigates the user back to the module overview.
 * @returns {Promise<void>}
 */
async function finishStep() {
    const currentModuleId = moduleId.value;
    
    // 1. SAVE PROGRESS TO BACKEND
    try {
        if (currentStepData.value && currentStepData.value.id) {
            await markStepComplete(currentStepData.value.id);
        }
    } catch (e) {
        console.error("Failed to save step progress", e);
    }

    router.push(`${localePrefix.value}/modules/${currentModuleId}`);
}

/** @type {import('vue').Ref<boolean>} Controls the visibility of the sources/references popover. */
const showSources = ref(false);

onMounted(() => {
  window.addEventListener('click', (e) => {
    if (!e.target.closest('.info-icon-wrapper')) {
      showSources.value = false;
    }
  });
});
</script>

<style scoped lang="scss">
@use "~/assets/css/learn.scss";


.learning-header {
  padding: 0;
}

.step-card-container {
  background-color: var(--white);
  border-radius: var(--radius-card); 
  padding: 2.5rem;
  box-shadow: var(--shadow-soft);
  position: relative;
  min-height: 60vh;
}

/* Step Badge (e.g. "Step 1") */
.step-badge {
  display: inline-block;
  background-color: var(--brand-blue-disabled); 
  color: var(--brand-blue-dark);
  font-weight: 700;
  padding: 0.4rem 1rem;
  border-radius: var(--radius-btn);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.step-title {
  font-size: 2rem;
  text-align: center;
  color: var(--text-main);
  margin: 1.15rem 0;
}

/* --- COMPONENT WRAPPER --- */
.component-wrapper {
  /* This ensures the quiz/content fits nicely inside */
  width: 100%;
}

/* --- LOADING / ERROR --- */
.state-msg {
  text-align: center;
  margin-top: 4rem;
  font-weight: 600;
  color: var(--brand-blue);
  
  &.error {
    color: #d9534f;
  }
}

.action-btn {
  margin-top: 1rem;
  padding: 0.8rem 1.5rem;
  background-color: var(--brand-coral);
  color: white;
  border: none;
  border-radius: var(--radius-btn);
  cursor: pointer;
}

.step-top-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.info-icon-wrapper {
  position: relative; 
  display: inline-block;
}



.info-circle-btn {
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  border: 2px solid var(--brand-blue);
  background: white;
  color: var(--brand-blue);
  font-weight: 1000;
  font-size: 1rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;

  &:hover {
    background: var(--brand-blue);
    color: white;
  }
}

.sources-popover {
  position: absolute;
  top: 3rem;
  right: 0;
  width: 80vw;
  max-width: 40rem;
  background: white;
  border: 1px solid #ddd;
  padding: 1rem;
  border-radius: 8px;
  box-shadow: var(--shadow-soft);
  z-index: 100;
  text-align: left;
  font-size: 0.85rem;

  h4 {
    margin-top: 0;
    font-size: 0.9rem;
    color: var(--brand-blue-dark);
    border-bottom: 1px solid #eee;
    padding-bottom: 0.5rem;
  }

  .sources-content {
    white-space: pre-wrap; 
    word-wrap: break-word; 
    line-height: 1.6;      
  }
}

/* --- MOBILE ADJUSTMENTS --- */
@media (max-width: 600px) {
  .step-card-container {
    padding: 1.5rem;
  }
  
  .step-title {
    font-size: 1.4rem;
  }
}

.step-main-title {
  font-size: 1.8rem;
  font-weight: 800;
  color: var(--text-main);
  margin: 0 0 1.5rem 0;
}
</style>