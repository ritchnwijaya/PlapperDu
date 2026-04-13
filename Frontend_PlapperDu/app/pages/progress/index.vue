<template>
  <div class="progress-page">
    
    <div v-if="childrenStore.loading || familyStore.loading" class="loading-overlay">
        <div class="spinner"></div>
        <p>{{ $t('progress.index.loadingProfiles') }}</p>
    </div>

    <div v-else-if="!currentChild" class="empty-state-container">
        <div class="empty-card">
            <p>{{ $t('progress.index.addProfileFirst') }}</p>
        </div>
    </div>

    <div v-else class="content-wrapper">
        
        <div class="header-section">
            <h1 class="page-headline">{{ $t('progress.index.title') }}</h1>

            <div class="child-profile-card">
                <div class="profile-left">
                    <div class="avatar-circle">
                        {{ currentChild.name.charAt(0) }}
                    </div>
                    <div class="text-info">
                        <div class="kids">
                            <h2>{{ currentChild.name }}</h2>
                            <span class="status-badge">{{ $t('progress.index.active') }}</span>
                        </div>
                        <p class="age-text">{{ $t('progress.index.ageMonths', {age: currentAge} ) }}</p>
                        
                        <p v-if="currentChild.main_language" class="lang-text">
                            {{ $t('progress.index.mainLanguage', { lang: getLanguageLabel(currentChild.main_language) }) }}
                        </p>
                    </div>

                </div>
            </div>
        </div>

        <div class="main-card chart-card">
            <div class="card-header-text">
                <h3>{{ $t('progress.index.chartTitle') }}</h3>

                    <div class="text-info">
                        <div class="name-row">
                            <p class="lang-text">{{ $t('progress.index.child', {name:currentChild.name}) }}</p>
                            <p class="lang-text">{{ $t('progress.index.ageMonths', {age: currentAge} ) }}</p>
                        
                        <p v-if="currentChild.main_language" class="lang-text">
                            {{ $t('progress.index.mainLanguage', { lang: getLanguageLabel(currentChild.main_language) }) }}
                        </p>
                        </div>
                    </div> 

            </div>
            <div class="chart-wrapper">
                <ProgressChart :childId="currentChild.id" />
            </div>
        </div>
        
        <div class="action-grid">
            
            <div 
                id="diary-card-container" 
                class="nav-card blue-accent" 
                @click="router.push(localePath('/progress/diary'))"
            >
                <div class="card-icon-area">
                    <svg xmlns="http://www.w3.org/2000/svg" class="nav-icon" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34c-.39-.39-1.02-.39-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"/>
                    </svg>
                </div>
                <div class="card-content">
                    <h4>{{ $t('progress.index.diaryTitle') }}</h4>
                    <p>{{ $t('progress.index.diaryDescription') }} {{ currentChild.name }}.</p>
                </div>
                <div class="arrow-icon">&gt;</div>
            </div>

            <div id="list-card-container" class="nav-card blue-accent">
                
                <div v-if="showComboBlock && !isComboUnlocked && familyStore.canEditProgress" class="vocab-wrapper locked">
                    <div class="card-icon-area">🔒</div>
                    <div class="card-content">
                        <h4>{{ $t('progress.index.vocabulary') }}</h4>
                        <p>{{ $t('progress.index.comboUnlock.question') }}</p>
                        <div class="mini-actions">
                            <button @click.stop="unlockCombos" class="btn-mini-yes">{{ $t('progress.index.comboUnlock.yes') }}</button>
                            <button @click.stop="postponeCombos" class="btn-mini-no">{{ $t('progress.index.later') }}</button>
                        </div>
                    </div>
                </div>

                <div v-else class="vocab-wrapper" @click="goToLists">
                    <div class="card-icon-area">
                        <svg xmlns="http://www.w3.org/2000/svg" class="nav-icon" viewBox="0 0 24 24" fill="currentColor">
                            <path d="M18 2H6c-1.1 0-2 .9-2 2v16c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zM6 4h5v8l-2.5-1.5L6 12V4z"/>
                        </svg>
                    </div>
                    <div class="card-content">
                        <h4>{{ $t('progress.index.vocabulary') }}</h4>
                        <p>{{ $t('progress.index.whichWords') }}</p>
                    </div>
                    <div class="arrow-icon">&gt;</div>
                </div>
            </div>

            <div id="test-card-container" class="nav-card blue-accent" @click="router.push(localePath('/progress/assessments'))">
                <div class="card-icon-area" style="background: #4B72CF; color: white;">
                    <svg xmlns="http://www.w3.org/2000/svg" class="nav-icon" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M14 2H6c-1.1 0-2 .9-2 2v16c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V8l-6-6zM6 20V4h7v5h5v11H6z"/>
                    </svg>
                </div>
                <div class="card-content">
                    <h4>{{ $t('progress.index.questionnaire') }}</h4>
                    <p>{{ $t('progress.index.questionnaireDescription') }}</p>
                </div>
                <div class="arrow-icon">&gt;</div>
            </div>

        </div>
        
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRouter } from 'vue-router';
import { useTutorialStore } from '~/stores/tutorialStore';
import { useAssessmentStore } from '~/stores/assessmentStore';
import { useChildrenStore } from '~/stores/childrenStore'; 
import { useFamilyStore } from '~/stores/familyStore'; 
import ProgressChart from '~/components/ProgressChart.vue';
import { useI18n } from 'vue-i18n';

const localePath = useLocalePath();
const tutorialStore = useTutorialStore();
const { t, locale } = useI18n();
const router = useRouter();
const assessmentStore = useAssessmentStore();
const childrenStore = useChildrenStore();
const familyStore = useFamilyStore(); 

/** @type {import('vue').Ref<Array<Object>>} Holds the assessment history for the active child. */
const history = ref([]);

/** @returns {Object|null} The currently active child profile. */
const currentChild = computed(() => childrenStore.activeChild);

/** @returns {Array<Object>} List of children belonging to the currently active family. */
const familyChildren = computed(() => {
    const activeFamilyId = familyStore.activeFamilyId;
    if (!activeFamilyId) return childrenStore.children;
    return childrenStore.children.filter(c => c.family_id === activeFamilyId);
});

/** @type {import('vue').Ref<boolean>} Tracks whether the word combinations feature is unlocked. */
const isComboUnlocked = ref(false);

/** @type {import('vue').Ref<boolean>} Controls the visibility of the combo unlock prompt or feature block. */
const showComboBlock = ref(false);

/**
 * Translates a language code into its localized display name.
 * @param {string} code - Language code (e.g., 'de', 'en').
 * @returns {string} Localized language name.
 */
function getLanguageLabel(code) {
    if (!code) return '';
    try {
        const displayNames = new Intl.DisplayNames([locale.value], { type: 'language' });
        return displayNames.of(code);
    } catch (e) {
        return code.toUpperCase();
    }
}

/**
 * Checks if the active child's language phase implies the use of word combinations.
 * @returns {boolean} True if the phase matches combination stages.
 */
function hasComboPhase() {
    const phase = currentChild.value?.language_phase;
    if (!phase) return false;
    const normalized = String(phase).trim().toLowerCase();
    return ['word_combinations', 'combinations', 'sentences', 'word_combos'].includes(normalized);
}

/**
 * Evaluates local storage, language phase, and test history to determine 
 * if the combo feature should be unlocked, locked, or prompted.
 * @returns {void}
 */
function checkComboStatus() {
    if (!currentChild.value) return;
    const childId = currentChild.value.id;
    const unlockKey = `combo_unlocked_${childId}`;
    const postponeKey = `combo_postponed_${childId}`;
    
    let unlocked = localStorage.getItem(unlockKey) === 'true';
    
    if (!unlocked && hasComboPhase()) {
        unlocked = true;
        localStorage.setItem(unlockKey, 'true');
    }
    
    if (!unlocked && history.value && history.value.length > 0) {
        const hasComboTest = history.value.some(h => h.uses_combinations === true);
        if (hasComboTest) {
            unlocked = true;
            localStorage.setItem(unlockKey, 'true');
        }
    }
    
    if (unlocked) {
        isComboUnlocked.value = true;
        showComboBlock.value = true;
        return;
    }
    
    const postponedDate = localStorage.getItem(postponeKey);
    if (postponedDate) {
        const date = new Date(postponedDate);
        const now = new Date();
        const diffDays = (now - date) / (1000 * 60 * 60 * 24);
        if (diffDays < 7) {
            showComboBlock.value = false;
            return;
        }
    }
    
    isComboUnlocked.value = false;
    showComboBlock.value = true;
}

/**
 * Manually unlocks the combo feature and saves the state to local storage.
 * @returns {void}
 */
function unlockCombos() {
    if (!currentChild.value) return;
    localStorage.setItem(`combo_unlocked_${currentChild.value.id}`, 'true');
    isComboUnlocked.value = true;
}

/**
 * Postpones the combo unlock prompt for 7 days via local storage.
 * @returns {void}
 */
function postponeCombos() {
    if (!currentChild.value) return;
    localStorage.setItem(`combo_postponed_${currentChild.value.id}`, new Date().toISOString());
    showComboBlock.value = false;
}

/** @returns {number} The active child's calculated age in months. */
const currentAge = computed(() => {
    if (!currentChild.value || !currentChild.value.birthdate) return 0;
    const birth = new Date(currentChild.value.birthdate);
    const now = new Date();
    let months = (now.getFullYear() - birth.getFullYear()) * 12;
    months -= birth.getMonth();
    months += now.getMonth();
    if (now.getDate() < birth.getDate()) months--;
    return months <= 0 ? 0 : months;
});

/**
 * Fetches and filters the assessment history for the currently active child.
 * @returns {Promise<void>}
 */
async function loadHistory() {
    if (childrenStore.activeChildId) {
        const allHistory = await assessmentStore.fetchHistory(); 
        history.value = allHistory.filter(h => h.child === childrenStore.activeChildId);
    }
}

/**
 * Navigates the user to the vocabulary lists page.
 * @returns {void}
 */
function goToLists() { 
    router.push(localePath('/progress/lists')); 
}

watch(() => childrenStore.activeChild, async (newId) => {
    if (newId) {
        await loadHistory();
        checkComboStatus();
    }
}, { immediate: true, deep: true });

onMounted(async () => {
    const promises = [];
    if (childrenStore.children.length === 0) {
        promises.push(childrenStore.fetchChildren());
    }
    promises.push(familyStore.fetchFamilies()); 
    await Promise.all(promises);
    
    await loadHistory();
    checkComboStatus();

    // Ensure tutorial data is loaded (if not already)
    if (tutorialStore.allScreens.length === 0) {
        await tutorialStore.initTutorial();
    }

    tutorialStore.startGroup('progress');
});
</script>

<style lang="scss" scoped>

.progress-page{
    background-color: #f5f7fA;
    min-height: 100vh;
    padding: 2rem;
    color: var(--text-main);
}

.content-wrapper {
    max-width: 53.125rem;
    margin: 0 auto;
    padding: 2rem 0rem;
}

.header-section { margin-bottom: 2rem; }
.page-headline { 
    font-size: 2.2rem; 
    font-weight: 800; 
    color: var(--text-main); 
    margin: 0 0 1rem 0;
}

.child-profile-card {
    background: var(--white);
    padding: 1.2rem 2rem;
    border: 1px solid #DBEAFE;
    border-radius: var(--radius-card); 
    box-shadow: var(--shadow-soft);
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    /* MOBILE STACK FIX */
    @media (min-width: 37.5rem) {
        display: none;
    }
}

.profile-left { 
    width: 100%;
    display: flex; 
    align-items: center; 
    gap: 1.5rem; }

.avatar-circle {
    width: 52px; height: 52px;
    background: white; border: 2px solid var(--primary-blue); color: var(--primary-blue);
    border-radius: 50%; display: flex; justify-content: center; align-items: center;
    font-size: 1.8rem; font-weight: 550;
}

.text-info { flex-grow: 1; }

.name-row, .kids { 
    display: flex; 
    align-items: center; 
    gap: 0.3rem; 
}

.kids{
    justify-content: space-between;
}

@media (max-width: 37.5rem) {
        .name-row{
            display: none;
        } 
    }

h2 { margin: 0; font-size: 1.2rem; color: var(--text-main); }

.status-badge {
    font-size: 0.7rem; background: #DCFCE7; color: #166534;
    padding: 0.25rem 0.8rem; border-radius: 20px; font-weight: 700; border: 1px solid #bbf7d0;
    text-transform: uppercase;
}

.age-text { margin: 0; font-size: 0.95rem; color: var(--text-grey); }
.lang-text { margin: 0; font-size: 0.75rem; color: var(--primary-blue); font-weight: 600; }

/* --- SWITCHER DROPDOWN BUTTON --- */
.switcher-container { position: relative; }
.switcher-btn {
    background-color: var(--primary-blue);
    color: white;
    border: none;
    padding: 0.6rem 1.2rem;
    border-radius: 8px;
    font-weight: 500;
    font-size: 0.9rem;
    cursor: pointer;
    transition: background 0.2s;
    display: flex; align-items: center; gap: 0.5rem;
}
.switcher-btn:hover { background-color: var(--brand-blue-dark); }

.hidden-select {
    position: absolute; top: 0; left: 0; width: 100%; height: 100%;
    opacity: 0; cursor: pointer;
}

/* Ensure full width on mobile for switcher */
@media (max-width: 37.5rem) {
    .profile-right { width: 100%; }
    .switcher-container, .switcher-btn { width: 100%; justify-content: center; }
    .page-headline { font-size: 1.7rem; } 
    .content-wrapper{ padding: 0;}
}

/* --- CHART CARD --- */
.main-card {
    background: var(--white);
    border-radius: var(--radius-card); 
    padding: 0rem; 
    margin-bottom: 2.5rem;
    box-shadow: var(--shadow-soft);
    border: 1px solid #DBEAFE;
    max-height: 35.625rem;

    h3{
        padding: 1.5rem 0 0 1.5rem;
    }

    p{
        padding-left: 1.5rem;
    }
}
.card-header-text h3 { margin: 0.5rem; font-size: 1.2rem; margin-bottom: 1rem}
.card-header-text p { margin: 0.3rem 0 0 0; margin-left: 1rem; color: var(--text-grey); }

.chart-wrapper {
    min-height: 400px;
    position: relative;
    width: 100%;
    margin-top: 0.5rem;
    padding: 0 0.5rem 0 0.5rem;
    margin-bottom: 0.7rem;
    border-radius: 24px;
}

/* --- GRID --- */
.action-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin-bottom: 3rem;
    @media (max-width: 37.5rem) { grid-template-columns: 1fr; }
}

.nav-card {
    background: var(--white);
    border-radius: 20px; padding: 1.5rem;
    display: flex; align-items: center; gap: 1.2rem;
    border: 1px solid #E2E8F0; cursor: pointer;
    box-shadow: var(--shadow-soft);
    transition: transform 0.2s;
    min-height: 10rem;
}
.nav-card:hover { transform: translateY(-3px); }

.card-icon-area {
    width: 60px; height: 70px; display: flex; justify-content: center; align-items: center;
    border-radius: 12px; flex-shrink: 0;
}
.blue-accent .card-icon-area { background: #4B72CF; color: white; }
.white-accent .card-icon-area { background: #F1F5F9; color: var(--text-main); border: 1px solid #E2E8F0; }

.nav-icon { width: 32px; height: 32px; }

.card-content {
    flex: 1;
    h4 { margin: 0; font-size: 1.2rem; color: #000; font-weight: 700; margin-bottom: 0.3rem; }
    p { margin: 0; font-size: 0.85rem; color: var(--text-grey); line-height: 1.4; }
    
    .viewer-msg { font-size: 0.8rem; color: #d32f2f; font-style: italic; line-height: 1.3; }
}

.arrow-icon { margin-left: auto; font-size: 1.2rem; color: var(--primary-blue); font-weight: 700; }

/* Vocab States */
.vocab-wrapper { display: flex; align-items: center; gap: 1.2rem; width: 100%; }
.vocab-wrapper.locked { opacity: 0.8; }
.mini-actions { margin-top: 0.7rem; display: flex; gap: 0.5rem; }
.btn-mini-yes { background: var(--primary-blue); color: white; border: none; padding: 10px 25px; border-radius: 6px; cursor: pointer; }
.btn-mini-no { background: #E2E8F0; color: #333; border: none; padding: 10px 20px; border-radius: 6px; cursor: pointer; }

/* --- LOADING --- */
.loading-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(255,255,255,0.95); z-index: 1000; display: flex; flex-direction: column; justify-content: center; align-items: center; color: var(--primary-blue); }
.spinner { width: 40px; height: 40px; border: 4px solid #E2E8F0; border-top: 4px solid var(--primary-blue); border-radius: 50%; animation: spin 1s linear infinite; margin-bottom: 1rem; }
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
</style>
