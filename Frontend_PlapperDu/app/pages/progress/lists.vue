<template>
  <div class="page-container">

      <button class="back-link" @click="router.back()">
          <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
      </button>

    <div class="content-container">

        <div class="header-section">
            <div class="header-content">
                <h1 class="page-title">{{ $t('progress.index.vocabulary') }}</h1>
                <p class="subtitle" v-if="currentChild">{{ $t('progress.lists.vocabularyOf', { name: currentChild.name }) }}</p>
            </div>
        </div>

        <div v-if="!currentChild || loadingData" class="loading-state">
            <div class="spinner"></div>
            <p>{{ $t('progress.common.loading') }}</p>
        </div>

        <div v-else>
            
            <div class="input-card" v-if="familyStore.canEditVocab">
                <div class="input-row">
                    <input 
                        v-model="newItemInput" 
                        :placeholder="getInputPlaceholder"
                        @keyup.enter="detectAndAdd"
                        :disabled="isInputDisabled"
                        class="main-input"
                    />
                    <button id="add-word-btn" @click="detectAndAdd" :disabled="!newItemInput.trim() || isInputDisabled" class="btn-add">
                        <svg xmlns="http://www.w3.org/2000/svg" class="icon-plus" viewBox="0 0 20 20" fill="currentColor">
                            <path fill-rule="evenodd" d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z" clip-rule="evenodd" />
                        </svg>
                    </button>
                </div>
                
                <transition name="fade">
                    <span 
                        v-if="feedback.message" 
                        class="feedback-msg"
                        :class="feedback.type"
                    >
                        {{ feedback.message }}
                    </span>
                </transition>
            </div>

            <div v-else class="readonly-banner">
                <p>Ansichtsmodus: Nur Administratoren und Editoren können Wörter hinzufügen.</p>
            </div>

            <div class="tabs-container">
                <div class="tabs">
                    <button 
                        :class="{ active: activeTab === 'words' }" 
                        @click="activeTab = 'words'"
                    >
                        {{ $t('progress.tabs.wordList') }} ({{ localData.words.length }})
                    </button>
                    <button 
                        :class="{ active: activeTab === 'combos' }" 
                        @click="activeTab = 'combos'"
                        style="position: relative;"
                    >
                        {{ $t('progress.tabs.sentencesCombos') }} ({{ localData.combinations.length }})
                        <span v-if="!isComboUnlocked" class="lock-icon">🔒</span>
                    </button>
                </div>
                <div class="tab-line">
                    <div class="active-indicator" :class="{ right: activeTab === 'combos' }"></div>
                </div>
            </div>

            <div class="list-area">
                
                <div v-if="activeTab === 'words'" class="word-grid">
                    <span 
                        v-for="(item, index) in localData.words" 
                        :key="index" 
                        class="bubble"
                        :class="{ 'clickable': familyStore.canEditVocab }"
                        @click="familyStore.canEditVocab && openDeleteModal(item.word)" 
                    >
                        {{ item.word }}
                    </span>
                     <div v-if="localData.words.length === 0" class="empty-state">
                        <p>{{ $t('progress.lists.noWords') }}</p>
                     </div>
                </div>

                <div v-else-if="activeTab === 'combos'" class="combo-list">
                    
                    <div v-if="!isComboUnlocked" class="locked-message">
                        <div class="lock-circle"></div>
                        <h4>{{ $t('progress.lists.lockedTitle') }}</h4>
                        <p class="small">{{ $t('progress.lists.lockedDesc') }}</p>
                    </div>

                    <template v-else>
                        <div 
                            v-for="combo in localData.combinations" 
                            :key="combo" 
                            class="combo-item"
                            :class="{ 'clickable': familyStore.canEditVocab }"
                            @click="familyStore.canEditVocab && openDeleteModal(combo)"
                        >
                            <span class="combo-text"> {{ combo }}</span>
                            <span v-if="familyStore.canEditVocab" class="delete-hint">✕</span>
                        </div>
                        
                        <div v-if="localData.combinations.length === 0" class="empty-state">
                            <p>{{ $t('progress.lists.noCombos') }}</p>
                        </div>
                    </template>
                </div>
            </div>
        </div>

        <div v-if="showModal && familyStore.canEditVocab" class="modal-overlay" @click.self="closeModal">
            <div class="modal-content">
                <h3>{{ $t('progress.modals.delete.title', { item: selectedWord }) }}</h3>
                <p class="modal-desc">{{ $t('progress.modals.delete.desc') }}</p>
                <div class="modal-actions">
                    <button @click="closeModal" class="btn-cancel">{{ $t('progress.modals.delete.cancel') }}</button>
                    <button @click="confirmDelete" class="btn-delete">{{ $t('progress.modals.delete.confirm') }}</button>
                </div>
            </div>
        </div>

        <div v-if="showUnlockModal && familyStore.canEditVocab" class="modal-overlay" @click.self="cancelUnlock">
            <div class="modal-content">
                <h3>{{ $t('progress.modals.unlock.title') }}</h3>
                <p class="modal-text">
                    {{ $t('progress.modals.unlock.desc') }}
                </p>
                
                <div class="modal-actions">
                    <button @click="cancelUnlock" class="btn-cancel">{{ $t('progress.modals.unlock.notYet') }}</button>
                    <button @click="confirmUnlockAndAdd" class="btn-confirm">{{ $t('progress.modals.unlock.yes') }}</button>
                </div>
            </div>
        </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue';
import { useRouter } from 'vue-router';
import { useAssessmentStore } from '~/stores/assessmentStore';
import { useChildrenStore } from '~/stores/childrenStore';
import { useFamilyStore } from '~/stores/familyStore'; 
import { useI18n } from 'vue-i18n';
import { useTutorialStore } from '~/stores/tutorialStore';

const { t } = useI18n();
const router = useRouter();
const store = useAssessmentStore();
const childrenStore = useChildrenStore();
const familyStore = useFamilyStore(); 
const tutorialStore = useTutorialStore();

/** @type {import('vue').Ref<'words' | 'combos'>} The currently active tab. */
const activeTab = ref('words');

/** @type {import('vue').Ref<string>} Text input bound to the main input field. */
const newItemInput = ref('');

/** @type {import('vue').Ref<boolean>} Indicates if the vocabulary data is currently fetching. */
const loadingData = ref(false);

/** @type {import('vue').Ref<{words: Array<Object>, combinations: Array<string>}>} The fetched lists of words and sentences. */
const localData = ref({ words: [], combinations: [] });

/** @type {import('vue').Ref<{message: string, type: string}>} Configuration for temporary toast/feedback messages. */
const feedback = ref({ message: '', type: '' });

/** @type {import('vue').Ref<boolean>} Controls visibility of the delete confirmation modal. */
const showModal = ref(false); 

/** @type {import('vue').Ref<boolean>} Controls visibility of the feature unlock prompt. */
const showUnlockModal = ref(false); 

/** @type {import('vue').Ref<string>} The specific word or combination selected for deletion. */
const selectedWord = ref('');

/** @type {import('vue').Ref<boolean>} Indicates whether the sentence/combinations feature is unlocked for the user. */
const isComboUnlocked = ref(false); 

/** @returns {Object|null} The currently active child profile from the store. */
const currentChild = computed(() => childrenStore.activeChild);

/**
 * Checks if the child's recorded language phase implies they use word combinations.
 * @returns {boolean} True if the phase matches combination/sentence stages.
 */
const hasComboPhase = () => {
    const phase = currentChild.value?.language_phase;
    if (!phase) return false;
    const normalized = String(phase).trim().toLowerCase();
    return ['word_combinations', 'combinations', 'sentences', 'word_combos'].includes(normalized);
};

/** * Determines if the input field should be disabled.
 * @returns {boolean} True if the user lacks edit permissions or if the active combo tab is still locked. 
 */
const isInputDisabled = computed(() => {
    if (!familyStore.canEditVocab) return true;
    return activeTab.value === 'combos' && !isComboUnlocked.value;
});

/** * Provides contextual placeholder text for the input field.
 * @returns {string} The localized placeholder text based on the active tab and lock state. 
 */
const getInputPlaceholder = computed(() => {
    if (activeTab.value === 'words') return t('progress.lists.placeholder.word');
    if (!isComboUnlocked.value) return t('progress.lists.placeholder.locked');
    return t('progress.lists.placeholder.combo');
});

onMounted(async () => {
    const promises = [];
    if (childrenStore.children.length === 0) promises.push(childrenStore.fetchChildren());
    promises.push(familyStore.fetchFamilies());
    await Promise.all(promises);
    
    await loadData();

    // --- TUTORIAL TRIGGER ---
    if (tutorialStore.allScreens.length === 0) await tutorialStore.initTutorial();
    tutorialStore.startGroup('lists');
});

/**
 * Loads vocabulary data from the backend and verifies/updates the local combo unlock status.
 * @returns {Promise<void>}
 */
async function loadData() {
    if(!childrenStore.activeChildId) return;
    
    const unlockKey = `combo_unlocked_${childrenStore.activeChildId}`;
    let unlocked = localStorage.getItem(unlockKey) === 'true';
    if (!unlocked && hasComboPhase()) {
        unlocked = true;
        localStorage.setItem(unlockKey, 'true');
    }
    isComboUnlocked.value = unlocked;

    loadingData.value = true;
    localData.value = await store.fetchVocabulary(childrenStore.activeChildId);
    loadingData.value = false;
}

watch(() => childrenStore.activeChildId, loadData);

/**
 * Evaluates the user input to determine if it is a single word or a combination/sentence, 
 * handles feature lock logic, and triggers the save process.
 * @returns {void}
 */
function detectAndAdd() {
    if (!familyStore.canEditVocab) return;

    const val = newItemInput.value.trim();
    if (!val) return;
    
    if (activeTab.value === 'combos' && !isComboUnlocked.value) return;

    if (val.includes(' ')) {
        if (!isComboUnlocked.value) {
            showUnlockModal.value = true;
            return;
        } else {
            addItem('combo');
            activeTab.value = 'combos';
        }
    } else {
        if (activeTab.value === 'words') addItem('word');
        else if (isComboUnlocked.value) addItem('combo');
    }
}

/**
 * Unlocks the combination feature manually, saves the state locally, and adds the pending item.
 * @returns {void}
 */
function confirmUnlockAndAdd() {
    if (!currentChild.value) return;

    localStorage.setItem(`combo_unlocked_${currentChild.value.id}`, 'true');
    isComboUnlocked.value = true;
    
    addItem('combo');
    activeTab.value = 'combos';
    
    showUnlockModal.value = false;
}

/**
 * Closes the combo unlock prompt modal without saving.
 * @returns {void}
 */
function cancelUnlock() {
    showUnlockModal.value = false;
}

/**
 * Submits a new word or combination to the backend, preventing duplicates.
 * @param {'word' | 'combo'} type - The type of entry being added.
 * @returns {Promise<void>}
 */
async function addItem(type) {
    if (!currentChild.value) return;
    
    const val = newItemInput.value.trim();

    let alreadyExists = false;
    if (type === 'word') {
        alreadyExists = localData.value.words.some(
            w => w.word.toLowerCase() === val.toLowerCase()
        );
    } else {
        alreadyExists = localData.value.combinations.some(
            c => c.toLowerCase() === val.toLowerCase()
        );
    }

    if (alreadyExists) {
        showFeedback('Existiert bereits', 'warning');
        return;
    }

    try {
        const words = type === 'word' ? [val] : [];
        const combos = type === 'combo' ? [val] : [];

        await store.submitManualEntry(currentChild.value.id, words, combos);
        
        newItemInput.value = '';
        showFeedback('✓ Gespeichert', 'success');
        await loadData(); 
    } catch (e) {
        alert("Fehler beim Speichern. Keine Berechtigung?");
    }
}

/**
 * Displays a temporary feedback message to the user.
 * @param {string} msg - The message or key to display.
 * @param {'success' | 'warning'} type - The CSS styling category for the message.
 * @returns {void}
 */
function showFeedback(msg, type) {
    let translatedMsg = msg;
    if (msg === 'Existiert bereits') translatedMsg = t('progress.lists.feedback.exists');
    if (msg === '✓ Gespeichert') translatedMsg = t('progress.lists.feedback.saved');

    feedback.value = { message: translatedMsg, type: type };
    setTimeout(() => {
        feedback.value = { message: '', type: '' };
    }, 2000);
}

/**
 * Opens the deletion confirmation modal for a specific word or sentence.
 * @param {string} word - The item to be deleted.
 * @returns {void}
 */
function openDeleteModal(word) {
    if (!familyStore.canEditVocab) return;
    selectedWord.value = word;
    showModal.value = true;
}

/**
 * Closes the deletion confirmation modal.
 * @returns {void}
 */
function closeModal() {
    showModal.value = false;
    selectedWord.value = '';
}

/**
 * Submits the deletion request to the backend and reloads the lists.
 * @returns {Promise<void>}
 */
async function confirmDelete() {
    if (!currentChild.value || !selectedWord.value) return;
    await store.deleteWord(currentChild.value.id, selectedWord.value);
    closeModal();
    await loadData(); 
}
</script>

<style lang="scss" scoped>
    @use "~/assets/css/progress.scss";

/* INPUT CARD */
.input-card {
    background: #FAFAFA; /* Slightly distinct from white content bg */
    border-radius: var(--radius);
    padding: 1.2rem;
    margin-bottom: 2rem;
    position: relative;
    border: 1px solid #E2E8F0;
}

.readonly-banner {
    text-align: center;
    background: #F1F5F9;
    padding: 1rem;
    border-radius: var(--radius);
    margin-bottom: 2rem;
    color: var(--text-grey);
    font-style: italic;
    font-size: 0.9rem;
    border: 1px solid #E2E8F0;
}

.input-row { display: flex; gap: 10px; }

.main-input {
    flex: 1;
    padding: 12px 16px;
    border: 2px solid #E2E8F0;
    border-radius: 12px;
    font-size: 1rem;
    transition: border-color 0.2s;
    outline: none;
    background: white;
    
    &:focus { border-color: var(--primary-blue); }
    &:disabled { background: #F8FAFC; cursor: not-allowed; }
}

.btn-add {
    background: var(--primary-blue);
    color: white;
    border: none;
    width: 50px;
    border-radius: 12px;
    cursor: pointer;
    display: flex; align-items: center; justify-content: center;
    transition: background 0.2s;
    
    &:hover:not(:disabled) { background: var(--primary-dark); }
    &:disabled { background: #CBD5E1; cursor: not-allowed; }
    
    .icon-plus { width: 24px; height: 24px; }
}

.feedback-msg {
    position: absolute; bottom: -30px; left: 0; right: 0; text-align: center;
    font-size: 0.9rem; font-weight: 600;
    &.success { color: #10B981; }
    &.warning { color: #F59E0B; }
}

/* TABS */
.tabs-container { margin-bottom: 2rem; }

.tabs {
    display: flex; justify-content: space-around; margin-bottom: 0.5rem;
    
    button {
        flex: 1; background: none; border: none; font-size: 1rem; font-weight: 600;
        color: var(--text-grey); padding: 10px 0; cursor: pointer; transition: color 0.2s;
        
        &.active { color: var(--primary-blue); }
    }
}

.tab-line {
    height: 2px; background: #E2E8F0; position: relative; width: 100%; border-radius: 2px;
}

.active-indicator {
    position: absolute; height: 3px; background: var(--primary-blue); width: 50%; top: -1px;
    left: 0; transition: left 0.3s ease; border-radius: 2px;
    &.right { left: 50%; }
}

.delete-hint { font-size: 0.8rem; color: #EF4444; opacity: 0; transition: opacity 0.2s; }

/* LOCKED STATE */
.locked-message {
    text-align: center; padding: 3rem; background: #FAFAFA; border-radius: 12px; border: 1px dashed #E2E8F0;
    
    .lock-circle { 
        width: 50px; height: 50px; background: #F1F5F9; border-radius: 50%; 
        display: flex; align-items: center; justify-content: center; margin: 0 auto 1rem auto; font-size: 1.5rem; 
    }
    h4 { margin: 0 0 0.5rem 0; color: var(--text-dark); }
    .small { margin: 0; font-size: 0.9rem; color: var(--text-grey); }
}

.empty-state { text-align: center; padding: 3rem; color: var(--text-grey); font-style: italic; }

/* MODALS */
.modal-overlay {
    position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0, 0, 0, 0.5);
    display: flex; justify-content: center; align-items: center; z-index: 1000;
}

.modal-content {
    background: white; padding: 2rem; border-radius: 16px; width: 90%; max-width: 400px; text-align: center;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
    
    h3 { margin: 0 0 1rem 0; color: var(--text-dark); }
    .modal-desc, .modal-text { margin-bottom: 2rem; color: var(--text-grey); line-height: 1.5; }
}

.modal-actions {
    display: flex; gap: 1rem;
    button {
        flex: 1; padding: 0.8rem; border-radius: 8px; border: none; font-weight: 600; cursor: pointer;
    }
}

.btn-cancel { background: #F1F5F9; color: var(--text-dark); &:hover { background: #E2E8F0; } }
.btn-delete { background: #FEE2E2; color: #EF4444; &:hover { background: #FECACA; } }
.btn-confirm { background: var(--primary-blue); color: white; &:hover { background: var(--primary-dark); } }

/* LOADING */
.loading-state { text-align: center; padding: 3rem; color: var(--text-grey); display: flex; flex-direction: column; align-items: center; }
.spinner { width: 40px; height: 40px; border: 4px solid #E2E8F0; border-top: 4px solid var(--primary-blue); border-radius: 50%; animation: spin 1s linear infinite; margin-bottom: 1rem; }

@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
.fade-enter-active, .fade-leave-active { transition: opacity 0.3s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

@media (max-width: 37.5rem) {
    .page-title{
    margin: 0;
    padding: 0;
    }
    .subtitle{
        margin: 0.5rem 0 0 0;
    }

    .content-container {
        padding: 0;
    }

    .header-section{
        padding-top: 1rem;
    }
    
    .card-grid { grid-template-columns: 1fr; }
}
</style>
