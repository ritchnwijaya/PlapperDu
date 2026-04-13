<template>
  <div class="page-container">

      <button class="back-link" @click="goBack()">
          <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
      </button>

    <div class="content-container">

        <div class="header-section">
            <div class="header-content">
                <h1 class="page-title">{{ $t('progress.index.questionnaireHeadline') }}</h1>
            </div>
        </div>

        <div v-if="loading" class="loading-state">
            <div class="spinner"></div>
            <p>{{ $t('progress.common.loading') || 'Lade Daten...' }}</p>
        </div>

        <div v-else>
            
            <div class="section-container">
                <div class="card-grid">
                      
                      <div v-if="showGermanSBE2" class="test-block-card" :class="getCardClass('KT2', 21, 24)">
                          <div class="card-header-row">
                              <h4>SBE-2-KT (Deutsch)</h4>
                              <span class="status-pill" :class="getBadgeClass('KT2', 21, 24)">
                                  {{ getStatusText('KT2', 21, 24) }}
                              </span>
                          </div>
                          
                          <div class="card-main">
                              <p class="desc-text" v-if="isTestDone('KT2')">{{ $t('progress.index.testCards.completed') }}</p>
                              <p class="desc-text" v-else-if="currentAge < 21">{{ $t('progress.index.testCards.unlockIn', { months: 21 - currentAge }) }}</p>
                              <p class="desc-text" v-else-if="currentAge > 24">{{ $t('progress.index.testCards.expired') }}</p>
                              <p class="desc-text" v-else>{{ $t('progress.index.testCards.subtitleAge', { min: 21, max: 24 }) }}</p>
                          </div>

                          <div class="card-footer">
                              <button 
                                v-if="!isTestDone('KT2') && familyStore.canEditProgress"
                                @click="startAssessment('kt2')" 
                                class="action-btn"
                                :class="(currentAge >= 21 && currentAge <= 24) ? 'btn-blue' : 'btn-disabled'"
                                :disabled="currentAge < 21 || currentAge > 24"
                              >
                                  {{ $t('progress.index.testCards.start') }}
                              </button>
                              
                              <div v-else-if="!isTestDone('KT2') && !familyStore.canEditProgress" class="viewer-hint">
                                  {{ $t('progress.index.testCards.adminOnly') || 'Nur für Administratoren' }}
                              </div>

                              <div v-else class="check-icon">
                                  <span>{{ $t('progress.index.testCards.statusDone') }}</span>
                                  <svg xmlns="http://www.w3.org/2000/svg" class="icon-check" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" /></svg>
                              </div>
                          </div>
                      </div>

                      <div v-for="test in detectedTests" :key="test.id" class="test-block-card" :class="getCardClass(test.id, 21, 24)">
                          <div class="card-header-row">
                              <h4>{{ test.title }}</h4>
                              <span class="status-pill" :class="getBadgeClass(test.id, 21, 24)">{{ getStatusText(test.id, 21, 24) }}</span>
                          </div>
                          
                          <div class="card-main">
                              <p class="desc-text" v-if="isTestDone(test.id)">{{ $t('progress.index.testCards.completed') }}</p>
                              <p class="desc-text" v-else-if="currentAge < 21">{{ $t('progress.index.testCards.unlockIn', { months: 21 - currentAge }) }}</p>
                              <p class="desc-text" v-else>{{ $t('progress.index.testCards.subtitleAge', { min: 21, max: 24 }) }}</p>
                          </div>

                          <div class="card-footer">
                              <button 
                                v-if="!isTestDone(test.id) && familyStore.canEditProgress" 
                                @click="startAssessment(test.id)" 
                                class="action-btn" 
                                :class="(currentAge >= 21 && currentAge <= 24) ? 'btn-blue' : 'btn-disabled'"
                                :disabled="currentAge < 21 || currentAge > 24"
                              >
                                {{ $t('progress.index.testCards.start') }}
                              </button>

                              <div v-else-if="!isTestDone(test.id) && !familyStore.canEditProgress" class="viewer-hint">
                                  {{ $t('progress.index.testCards.adminOnly') || 'Nur für Administratoren' }}
                              </div>

                              <div v-else class="check-icon">
                                  <span>{{ $t('progress.index.testCards.statusDone') }}</span>
                                  <svg xmlns="http://www.w3.org/2000/svg" class="icon-check" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" /></svg>
                              </div>
                          </div>
                      </div>

                      <div class="test-block-card" :class="getCardClass('FRAKIS_K', 27, 30)">
                          <div class="card-header-row">
                              <h4>FRAKIS-K</h4>
                              <span class="status-pill" :class="getBadgeClass('FRAKIS_K', 27, 30)">{{ getStatusText('FRAKIS_K', 27, 30) }}</span>
                          </div>
                          
                          <div class="card-main">
                              <p class="desc-text" v-if="isTestDone('FRAKIS_K')">{{ $t('progress.index.testCards.completed') }}</p>
                              <p class="desc-text" v-else-if="currentAge < 27">{{ $t('progress.index.testCards.unlockIn', { months: 27 - currentAge }) }}</p>
                              <p class="desc-text" v-else>{{ $t('progress.index.testCards.subtitleAgeStandard', { min: 27, max: 30, stdMin: 18, stdMax: 30 }) }}</p>
                          </div>

                          <div class="card-footer">
                              <button 
                                v-if="!isTestDone('FRAKIS_K') && familyStore.canEditProgress" 
                                @click="startAssessment('frakis_k')" 
                                class="action-btn" 
                                :class="(currentAge >= 27 && currentAge <= 30) ? 'btn-blue' : 'btn-disabled'"
                                :disabled="currentAge < 27 || currentAge > 30"
                              >
                                {{ $t('progress.index.testCards.start') }}
                              </button>

                              <div v-else-if="!isTestDone('FRAKIS_K') && !familyStore.canEditProgress" class="viewer-hint">
                                  {{ $t('progress.index.testCards.adminOnly') || 'Nur für Administratoren' }}
                              </div>

                              <div v-else class="check-icon">
                                  <span>{{ $t('progress.index.testCards.statusDone') }}</span>
                                  <svg xmlns="http://www.w3.org/2000/svg" class="icon-check" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" /></svg>
                              </div>
                          </div>
                      </div>

                      <div class="test-block-card" :class="getCardClass('KT3', 32, 40)">
                          <div class="card-header-row">
                              <h4>SBE-3-KT</h4>
                              <span class="status-pill" :class="getBadgeClass('KT3', 32, 40)">{{ getStatusText('KT3', 32, 40) }}</span>
                          </div>
                          
                          <div class="card-main">
                              <p class="desc-text" v-if="isTestDone('KT3')">{{ $t('progress.index.testCards.completed') }}</p>
                              <p class="desc-text" v-else-if="currentAge < 32">{{ $t('progress.index.testCards.unlockIn', { months: 32 - currentAge }) }}</p>
                              <p class="desc-text" v-else>{{ $t('progress.index.testCards.subtitleAge', { min: 32, max: 40 }) }}</p>
                          </div>

                          <div class="card-footer">
                              <button 
                                v-if="!isTestDone('KT3') && familyStore.canEditProgress" 
                                @click="startAssessment('kt3')" 
                                class="action-btn" 
                                :class="(currentAge >= 32 && currentAge <= 40) ? 'btn-blue' : 'btn-disabled'"
                                :disabled="currentAge < 32 || currentAge > 40"
                              >
                                {{ $t('progress.index.testCards.start') }}
                              </button>

                              <div v-else-if="!isTestDone('KT3') && !familyStore.canEditProgress" class="viewer-hint">
                                  {{ $t('progress.index.testCards.adminOnly') || 'Nur für Administratoren' }}
                              </div>

                              <div v-else class="check-icon">
                                  <span>{{ $t('progress.index.testCards.statusDone') }}</span>
                                  <svg xmlns="http://www.w3.org/2000/svg" class="icon-check" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" /></svg>
                              </div>
                          </div>
                      </div>
                </div>
            </div>
            
            <div class="section-container" v-if="sbeHistory.length > 0">
                <div class="section-header">
                    <h3>{{ $t('progress.index.historyTitle') }}</h3>
                </div>
                
                <div class="card-grid">
                    <div v-for="item in sbeHistory" :key="item.id" class="history-card" @click="goToDetail(item.id)">
                        
                        <div class="history-header">
                            <span class="date-badge">{{ formatDate(item.date_completed) }}</span>
                            <span class="status-pill mini" :class="getHistoryBadgeClass(item)">
                                {{ getHistoryBadgeLabel(item) }}
                            </span>
                        </div>

                        <div class="history-body">
                            <h4>{{ item.test_type_label }}</h4>
                            <div class="user-row">
                                <span class="user-label">{{ $t('progress.history.conductedBy') || 'Durchgeführt von:' }}</span>
                                <span class="user-name">{{ item.parent_name || 'Admin' }}</span>
                            </div>
                        </div>

                        <div class="history-footer">
                            <span>{{ $t('progress.history.viewDetails') || 'Details ansehen' }}</span>
                            <span class="arrow-icon">&gt;</span>
                        </div>

                    </div>
                </div>
            </div>
            
            <div v-else class="empty-history">
                <div class="section-header">
                    <h3>{{ $t('progress.index.historyTitle') }}</h3>
                </div>
                <p>{{ $t('progress.index.noHistory') }}</p>
            </div>

        </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRouter } from 'vue-router';
import { useAssessmentStore } from '~/stores/assessmentStore';
import { useChildrenStore } from '~/stores/childrenStore'; 
import { useFamilyStore } from '~/stores/familyStore'; 
import { useTutorialStore } from '~/stores/tutorialStore';
import { SBE_DATA } from '~/utils/sbeData';
import { useI18n } from 'vue-i18n';
const localePath = useLocalePath()

const { t } = useI18n();
const router = useRouter();
const assessmentStore = useAssessmentStore();
const childrenStore = useChildrenStore();
const familyStore = useFamilyStore(); 
const tutorialStore = useTutorialStore();
const history = ref([]);
const loading = ref(true);

const currentChild = computed(() => childrenStore.activeChild);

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

const detectedTests = computed(() => {
    if (!currentChild.value || !currentChild.value.main_language) return [];
    
    // 1. Get the main language
    const mainLang = currentChild.value.main_language.trim().toLowerCase();

    // 2. Full Map of supported SBE-2 bilingual tests
    const LANG_MAP = { 
        'türkisch': 'kt2_tr', 'turkish': 'kt2_tr', 'tr': 'kt2_tr',
        'russisch': 'kt2_ru', 'russian': 'kt2_ru', 'ru': 'kt2_ru',
        'vietnamesisch': 'kt2_vi', 'vietnamese': 'kt2_vi', 'vi': 'kt2_vi',
        'ukrainisch': 'kt2_uk', 'ukrainian': 'kt2_uk', 'ua': 'kt2_uk', 'uk': 'kt2_uk',
        'polnisch': 'kt2_pl', 'polish': 'kt2_pl', 'pl': 'kt2_pl',
        'spanisch': 'kt2_es', 'spanish': 'kt2_es', 'es': 'kt2_es',
        'italienisch': 'kt2_it', 'italian': 'kt2_it', 'it': 'kt2_it',
        'griechisch': 'kt2_el', 'greek': 'kt2_el', 'el': 'kt2_el', 'gr': 'kt2_el',
        'französisch': 'kt2_fr', 'french': 'kt2_fr', 'fr': 'kt2_fr',
        'englisch': 'kt2_en', 'english': 'kt2_en', 'en': 'kt2_en',
        'hebräisch': 'kt2_he', 'hebrew': 'kt2_he', 'he': 'kt2_he', 'il': 'kt2_he',
        'ungarisch': 'kt2_hu', 'hungarian': 'kt2_hu', 'hu': 'kt2_hu',
        'tschechisch': 'kt2_cs', 'czech': 'kt2_cs', 'cs': 'kt2_cs', 'cz': 'kt2_cs',
        'slowakisch': 'kt2_sk', 'slovak': 'kt2_sk', 'sk': 'kt2_sk',
        'albanisch': 'kt2_sq', 'albanian': 'kt2_sq', 'sq': 'kt2_sq', 'al': 'kt2_sq',
        'portugiesisch': 'kt2_pt', 'portuguese': 'kt2_pt', 'pt': 'kt2_pt',
        'brasilien': 'kt2_pt_br', 'brasilianisch': 'kt2_pt_br', 'pt-br': 'kt2_pt_br',
        'thai': 'kt2_th', 'thailändisch': 'kt2_th', 'th': 'kt2_th',
        'tigrinya': 'kt2_ti', 'tigrin': 'kt2_ti', 'ti': 'kt2_ti',
        'somali': 'kt2_so', 'somalisch': 'kt2_so', 'so': 'kt2_so',
        'schwedisch': 'kt2_sv', 'swedish': 'kt2_sv', 'sv': 'kt2_sv', 'se': 'kt2_sv',
        'norwegisch': 'kt2_no', 'norwegian': 'kt2_no', 'no': 'kt2_no',
        'tamil': 'kt2_ta', 'tamilisch': 'kt2_ta', 'ta': 'kt2_ta',
        'chinesisch': 'kt2_zh', 'chinese': 'kt2_zh', 'zh': 'kt2_zh', 'cn': 'kt2_zh',
        'georgisch': 'kt2_ka', 'georgian': 'kt2_ka', 'ka': 'kt2_ka', 'ge': 'kt2_ka',
        'niederländisch': 'kt2_nl', 'dutch': 'kt2_nl', 'nl': 'kt2_nl',
        'bulgarisch': 'kt2_bg', 'bulgarian': 'kt2_bg', 'bg': 'kt2_bg',
        'persisch': 'kt2_fa', 'persian': 'kt2_fa', 'farsi': 'kt2_fa', 'fa': 'kt2_fa',
        'katalanisch': 'kt2_ca', 'catalan': 'kt2_ca', 'ca': 'kt2_ca',
        'rumänisch': 'kt2_ro', 'romanian': 'kt2_ro', 'ro': 'kt2_ro',
        'kurdisch': 'kt2_kmr', 'kurdish': 'kt2_kmr', 'kurmanji': 'kt2_kmr', 'kmr': 'kt2_kmr', 'ku': 'kt2_kmr',
        'schweizerdeutsch': 'kt2_ch', 'swiss german': 'kt2_ch', 'ch': 'kt2_ch',
        'sorbisch': 'kt2_hsb', 'hsb': 'kt2_hsb',
        'niedersorbisch': 'kt2_dsb', 'dsb': 'kt2_dsb'
    };

    // 3. Find match ONLY for the main language
    const testId = LANG_MAP[mainLang];
    
    // If main language is German, detectedTests stays empty (handled by showGermanSBE2)
    if (!testId || mainLang === 'deutsch' || mainLang === 'german' || mainLang === 'de') {
        return [];
    }

    // 4. Return only the one matching test
    const data = SBE_DATA[testId];
    return [{
        id: testId,
        title: data ? data.title : testId.toUpperCase()
    }];
});

// LOGIC: Show German SBE2 if:
// 1. Test is already done (History exists)
// 2. Main language is German/Empty
// 3. OR No bilingual tests were detected (Fallback)
const showGermanSBE2 = computed(() => {
    if (!currentChild.value) return false;
    
    // 1. If done, always show
    if (isTestDone('KT2')) return true;

    // 2. Fallback: If no bilingual tests found, show standard
    if (detectedTests.value.length === 0) return true;

    const main = (currentChild.value.main_language || '').toLowerCase().trim();
    
    // 3. If main language is German (or empty), show standard
    if (!main) return true;
    if (main === 'deutsch' || main === 'german' || main === 'de') return true;
    
    // Otherwise hide it (because bilingual test takes precedence)
    return false;
});

async function loadHistory() {
    if (childrenStore.activeChildId) {
        const allHistory = await assessmentStore.fetchHistory(); 
        history.value = allHistory.filter(h => h.child === childrenStore.activeChildId);
    }
}

const sbeHistory = computed(() => {
    return history.value.filter(h => h.assessment_type !== 'MANUAL').sort((a,b) => new Date(b.date_completed) - new Date(a.date_completed));
});

function isTestDone(type) { if (!history.value) return false; return history.value.some(h => h.assessment_type === type.toUpperCase()); }

function getCardClass(type, minAge, maxAge) { 
    if (isTestDone(type)) return 'done';
    
    // VIEWER: If not done, it is "locked" visually
    if (!familyStore.canEditProgress) return 'locked'; 
    
    if (currentAge.value < minAge || currentAge.value > maxAge) return 'locked'; 
    return 'unlocked'; 
}

function getBadgeClass(type, minAge, maxAge) { 
    if (isTestDone(type)) return 'status-done'; 
    
    // VIEWER: If not done, status is locked/closed
    if (!familyStore.canEditProgress) return 'status-locked';
    
    if (currentAge.value < minAge || currentAge.value > maxAge) return 'status-locked'; 
    return 'status-open'; 
}

function getStatusText(type, minAge, maxAge) { 
    if (isTestDone(type)) return t('progress.index.testCards.statusDone'); 
    
    // VIEWER: If not done, text says "Gesperrt" (Locked)
    if (!familyStore.canEditProgress) return t('progress.index.testCards.statusLocked');
    
    if (currentAge.value < minAge) return t('progress.index.testCards.statusLocked'); 
    if (currentAge.value > maxAge) return t('progress.index.testCards.statusExpired'); 
    return t('progress.index.testCards.statusOpen'); 
}

function getHistoryBadgeClass(item) {
    const status = item.result_status;
    if (status === 'RISK') return 'tag-risk';
    if (status === 'LOWER_NORM') return 'tag-warn';
    return 'tag-ok';
}

function getHistoryBadgeLabel(item) {
    const status = item.result_status;
    if (status === 'LOWER_NORM') return t('progress.history.norm.lower'); 
    if (status === 'MIDDLE_NORM') return t('progress.history.norm.middle');
    if (status === 'UPPER_NORM') return t('progress.history.norm.upper');
    if (status === 'EXCELLENT') return t('progress.history.norm.above');
    if (status === 'RISK') return t('progress.history.risk');
    return t('progress.history.unobtrusive');
}

function goBack() {
    router.push(localePath('/progress'));
}

function startAssessment(type) { assessmentStore.startTest(type); router.push(localePath('/progress/test')); }
function goToDetail(id) { router.push(localePath(`/progress/history/${id}`)); }
function formatDate(dateString) { return new Date(dateString).toLocaleDateString('de-DE', { day: '2-digit', month: '2-digit', year: 'numeric' }); }

watch(() => childrenStore.activeChild, async (newId) => {
    if (newId) {
        await loadHistory();
    }
}, { immediate: true, deep: true });

onMounted(async () => {
    loading.value = true;
    const promises = [];
    if (childrenStore.children.length === 0) {
        promises.push(childrenStore.fetchChildren());
    }
    promises.push(familyStore.fetchFamilies()); 
    await Promise.all(promises);
    
    await loadHistory();
    loading.value = false;

    //do this AFTER loading is false so the elements (like "test-back") exist
    if (tutorialStore.allScreens.length === 0) await tutorialStore.initTutorial();
    tutorialStore.startGroup('assessments');
});
</script>

<style lang="scss" scoped>
    @use "~/assets/css/progress.scss";


.page-title{
    margin: 0;
}
.subtitle { 
    color: var(--text-grey); 
    margin-top: 0; 
}

.section-container { margin-bottom: 3rem; }
.section-header { margin-bottom: 1.5rem; h3 { font-size: 1.3rem; margin: 0; } p { color: var(--text-grey); margin: 0; } }

/* CARD GRID */
.card-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; 
    @media (max-width: 37.5rem) { grid-template-columns: 1fr; }
}

.test-block-card {
    background: var(--white);
    border-radius: 20px;
    padding: 1.5rem;
    border: 1px solid #E2E8F0;
    transition: transform 0.2s, box-shadow 0.2s;
    display: flex; flex-direction: column; justify-content: space-between;
    min-height: 200px;
    box-shadow: 0 4px 6px -1px rgba(0,0,0,0.03);

    &:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 15px rgba(59, 130, 246, 0.1);
        border-color: var(--primary-blue);
    }

    &.locked { opacity: 0.7; background: #F8FAFC; pointer-events: none; }
    &.done { background: #F0FDF4; border-color: #BBF7D0; }
}

.card-header-row {
    display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;
    h4 { margin: 0; font-size: 1.1rem; color: var(--text-dark); font-weight: 700; }
}

.status-pill {
    font-size: 0.65rem; padding: 3px 10px; border-radius: 12px; background: #E0F2FE; color: #0369A1; font-weight: 700; text-transform: uppercase;
    white-space: nowrap; /* Prevent wrapping */
    
    &.status-done { background: #DCFCE7; color: #166534; }
    &.status-locked { background: #F1F5F9; color: #64748B; }
}

.card-main { margin-bottom: 1.5rem; flex-grow: 1; }
.desc-text { margin: 0; font-size: 0.9rem; color: var(--text-grey); line-height: 1.5; }

.card-footer { border-top: 1px solid #F1F5F9; padding-top: 1rem; }

.action-btn {
    width: 100%; padding: 0.7rem; border-radius: 10px; border: none; font-weight: 600; cursor: pointer; transition: background 0.2s;
    
    &.btn-blue { background: var(--primary-blue); color: white; &:hover { background: #2563EB; } }
    &.btn-disabled { background: #CBD5E1; color: #64748B; cursor: not-allowed; }
}

.viewer-hint {
    text-align: center;
    font-size: 0.8rem;
    color: #d32f2f;
    font-style: italic;
    padding: 0.5rem;
    background: #FEF2F2;
    border-radius: 8px;
}

.check-icon {
    display: flex; align-items: center; justify-content: center; gap: 0.5rem; color: #16A34A; font-weight: 700; font-size: 0.9rem;
    .icon-check { width: 22px; height: 22px; }
}

/* HISTORY CARD */
.history-card {
    background: var(--white);
    border-radius: 20px;
    padding: 1.5rem;
    border: 1px solid #E2E8F0;
    cursor: pointer;
    transition: transform 0.2s, box-shadow 0.2s;
    box-shadow: 0 4px 6px -1px rgba(0,0,0,0.03);
    display: flex; flex-direction: column; justify-content: space-between;
    
    &:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 15px rgba(59, 130, 246, 0.1);
        border-color: var(--primary-blue);
    }
    
    .history-header {
        display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;
        .date-badge { font-size: 0.85rem; color: var(--text-grey); font-weight: 600; }
        .status-pill.mini { font-size: 0.7rem; padding: 2px 8px; border-radius: 10px; }
    }
    
    .history-body {
        margin-bottom: 1.5rem; flex-grow: 1;
        h4 { margin: 0 0 0.5rem 0; font-size: 1.1rem; color: var(--text-dark); }
        
        .user-row { font-size: 0.85rem; color: var(--text-grey); display: flex; gap: 0.4rem; align-items: center; }
        .user-name { font-weight: 700; color: var(--text-dark); }
    }
    
    .history-footer {
        display: flex; justify-content: space-between; align-items: center;
        border-top: 1px solid #F1F5F9; padding-top: 1rem;
        font-size: 0.9rem; color: var(--primary-blue); font-weight: 600;
    }
}

.arrow-icon { margin-left: auto; font-size: 1.2rem; color: var(--primary-blue); font-weight: 700; }

.tag-ok { background: #DCFCE7; color: #166534; }
.tag-risk { background: #FEF2F2; color: #991B1B; }
.tag-warn { background: #FFF7ED; color: #9A3412; }

.loading-state { text-align: center; padding: 3rem; color: var(--text-grey); display: flex; flex-direction: column; align-items: center; }
.spinner { width: 40px; height: 40px; border: 4px solid #E2E8F0; border-top: 4px solid var(--primary-blue); border-radius: 50%; animation: spin 1s linear infinite; margin-bottom: 1rem; }
.empty-history { text-align: center; padding: 3rem; color: var(--text-grey); font-style: italic; }

@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }


@media (max-width: 37.5rem) {
    .page-title{
    margin: 0;
    padding: 0;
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