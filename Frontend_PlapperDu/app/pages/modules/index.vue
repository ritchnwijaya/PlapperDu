<template>
  <div class="page-container">
    <div class="content-container">
      
      <div class="header-section">
        <h1 class="page-title">{{ $t("navigationBar.LearnIcon")}}</h1>
      </div>

      <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>{{ $t("modules.loading")}}</p>
      </div>
      
      <div v-else-if="error" class="error-state">
          {{ error }}
      </div>

      <div v-else class="timeline-wrapper">
        
        <div class="timeline-line"></div>

        <div
          v-for="(module, index) in requiredModules"
          :key="module.id"
          class="timeline-item"
          :class="{ 'locked': !module.is_unlocked, 'completed': module.is_completed }"
        >
          <div class="timeline-marker">
            <div class="bubble">
              <span>{{ index + 1 }}</span>
            </div>
          </div>

          <div class="timeline-content">
            <div class="module-card" @click="module.is_unlocked && openModule(module.id)">
              
              <div class="card-image">
                <img
                  v-if="module.thumbnail_url"
                  :src="module.thumbnail_url"
                  :class="{ grayscale: !module.is_unlocked }"
                  alt="Module Icon"
                />
                <span v-else class="placeholder-icon">📚</span>
              </div>

              <div class="card-details">
                <div class="card-text">
                  <div class="card-header-row">
                    <h3>{{ module.title }}</h3>
                    <span v-if="module.is_completed" class="badge-done">
                        <svg xmlns="http://www.w3.org/2000/svg" class="check-icon" viewBox="0 0 20 20" fill="currentColor">
                            <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                        </svg>
                        {{ $t('modules.done') }}
                    </span>
                  </div>
                  <p class="desc">{{ module.description }}</p>
                  
                  <p v-if="!module.is_unlocked" class="lock-hint">
                     🔒 {{ getLockReasonText(module) }}
                  </p>
                </div>

                <div class="card-action">
                  <button 
                    v-if="module.is_unlocked"
                    class="action-btn"
                    :class="{ 'review-btn': module.is_completed }" 
                    @click.stop="openModule(module.id)"
                  >
                    {{ module.is_completed ? ($t("modules.review") || 'Wiederholen') : ($t("modules.start") || 'Starten') }}
                  </button>
                  <div v-else class="locked-bar">
                    {{ $t("modules.locked") || 'Gesperrt' }}
                  </div>
                </div>
              </div>

            </div>
          </div>
        </div>

        <div v-if="optionalModules.length > 0" class="optional-separator">
           <span class="opt-text">{{ $t("modules.optionalTitle")}}</span>
        </div>

        <div
          v-for="module in optionalModules"
          :key="`opt-${module.id}`"
          class="timeline-item optional"
          :class="{ 'locked': !module.is_unlocked }"
        >
          <div class="timeline-marker">
            <div class="bubble blue">★</div>
          </div>
          <div class="timeline-content">
             <div class="module-card" @click="module.is_unlocked && openModule(module.id)">
              <div class="card-image gray-bg">
                 <img
                    v-if="module.thumbnail_url"
                    :src="module.thumbnail_url"
                    :class="{ grayscale: !module.is_unlocked }"
                    alt="Module Icon"
                  />
                  <span v-else class="placeholder-icon">🌟</span>
              </div>
              <div class="card-details">
                <div class="card-text">
                  <h3>{{ module.title }}</h3>
                  <p class="desc">{{ module.description }}</p>
                </div>
                <div class="card-action">
                   <button v-if="module.is_unlocked" class="action-btn" @click.stop="openModule(module.id)">
                    Start
                  </button>
                  <div v-else class="locked-bar">{{ $t("modules.locked") || 'Gesperrt' }}</div>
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
import { ref, onMounted, computed } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useI18n } from "#imports";
import { useApiClient } from '~/composables/apiClient';

const { fetchModulesList, setSimulatedDate } = useApiClient();
const { t } = useI18n(); 
const route = useRoute();
const router = useRouter();

/** @returns {'en' | 'de'} The current active language determined by the URL path. */
const currentLang = computed(() => route.path.startsWith("/en/") ? "en" : "de");

/** @returns {string} The URL prefix used for locale-aware routing. */
const localePrefix = computed(() => (currentLang.value === "en" ? "/en" : ""));

/** @type {import('vue').Ref<boolean>} Indicates if the module list is currently loading. */
const loading = ref(true);

/** @type {import('vue').Ref<string|null>} Holds error messages if the data fetch fails. */
const error = ref(null);

/** @type {import('vue').Ref<Array<Object>>} Holds the list of mandatory learning modules. */
const requiredModules = ref([]);

/** @type {import('vue').Ref<Array<Object>>} Holds the list of optional/bonus learning modules. */
const optionalModules = ref([]);

/** @type {import('vue').Ref<string>} Bound to an input field (if present) to simulate future dates for testing time-locks. */
const fakeDate = ref('');

// --- TIME TRAVEL FUNCTIONS ---
/**
 * Pushes a simulated date to the backend API and refreshes the module list to test time-locked features.
 * @returns {Promise<void>}
 */
async function travelInTime() {
  if (!fakeDate.value) return;
  try {
    loading.value = true;
    await setSimulatedDate(fakeDate.value);
    await refreshModules(); 
  } catch (e) { console.error(e); } 
  finally { loading.value = false; }
}

/**
 * Resets the simulated date on the backend API back to the current real-world date.
 * @returns {Promise<void>}
 */
async function resetTime() {
  fakeDate.value = '';
  loading.value = true;
  await setSimulatedDate(null);
  await refreshModules();
  loading.value = false;
}

// --- DATA FETCHING ---
/**
 * Fetches the complete list of available modules (required and optional) from the backend API.
 * @returns {Promise<void>}
 */
async function refreshModules() {
  const data = await fetchModulesList();
  requiredModules.value = data.Required || []; 
  optionalModules.value = data.Optional || [];
}

onMounted(async () => {
  try {
    loading.value = true;
    await refreshModules();
  } catch (e) {
    error.value = "Failed to load modules list.";
  } finally {
    loading.value = false;
  }
});

/**
 * Navigates the user to the timeline overview for a specific learning module.
 * @param {string|number} moduleId - The unique identifier of the module to open.
 * @returns {void}
 */
function openModule(moduleId) {
  router.push(`${localePrefix.value}/modules/${moduleId}`);
}

/**
 * Evaluates why a module is locked and returns the corresponding localized message or dynamic countdown.
 * @param {Object} module - The module object containing lock criteria and availability dates.
 * @returns {string} A localized explanatory string or countdown for the locked state.
 */
function getLockReasonText(module) {
    const reason = module.lock_reason;
    if (!reason) return t('modules.locked');

    if (reason === 'wait_7_days' && module.available_at) {
        const now = new Date();
        const available = new Date(module.available_at);
        const diffTime = available - now;
        const diffDays = Math.max(0, Math.ceil(diffTime / (1000 * 60 * 60 * 24))); 

        if (diffDays > 0) return t('modules.locked_countdown', { days: diffDays });
        else return t('modules.available_soon');
    }

    const map = {
        'finish_previous': 'modules.lock_reason.finish_previous',
        'wait_7_days': 'modules.lock_reason.wait_7_days',
        'complete_basis_first': 'modules.lock_reason.basis_first'
    };
    
    const key = map[reason];
    return key ? t(key) : reason;
}
</script>

<style scoped lang="scss">
  @use "~/assets/css/learn.scss";

.card-image {
  flex-shrink: 0;
  background-color: #F1F5F9;
  border-radius: 0.75rem;
  height: 10rem;
  display: flex;
  justify-content: center;
  align-items: center;
  overflow: hidden;

  img {
    width: 100%; 
    height: 100%; 
    object-fit: contain;
    padding: 0.625rem;
  }
  .placeholder-icon { font-size: 3rem; }
  .grayscale { filter: grayscale(1); opacity: 0.5; }
  &.gray-bg { background-color: #F1F5F9; }
}

.card-details {
    flex-grow: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 1rem;
}

.card-text {
    h3 { 
        margin: 0; 
        margin-bottom: 0.2rem;
        font-size: 1.2rem; 
        color: var(--text-main); 
        font-weight: 700;
        line-height: 1.3;
        white-space: pre-line;
        overflow: break-word;
    }
    .desc { 
        margin: 0; 
        font-size: 0.95rem; 
        color: var(--text-grey); 
        line-height: 1.5; 
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .lock-hint { 
      font-size: 0.85rem; 
      color: #DC2626; 
      margin-top: 0.5rem; 
      font-weight: 500; 
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
}

.card-header-row {
    display: flex; 
    justify-content: space-between; 
    align-items: flex-start; 
    gap: 1rem;
}

.optional-separator {
  margin: 2rem 0;
  text-align: center;
  padding-left: 0;
  position: relative;
    
    .opt-text {
        font-weight: 700; 
        color: var(--primary-blue); 
    }
}



/* DESKTOP (Tablet and up) */
@media (min-width: 37.5rem) {

  .optional-separator{
    margin: 2rem 0 2rem 4.2rem; 
    padding-left: 1.5rem;
    text-align: left;
  }
  .module-card {
    flex-direction: row; 
    align-items: stretch;
  }
    
  .card-image {
    width: 200px;
    height: auto; 
    min-height: 140px;
  }
    
  .card-action {
    align-self: flex-start; 
    min-width: 140px;
  }
}


</style>