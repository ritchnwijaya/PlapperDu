<template>
  <div class="page-container" v-if="assessment">
    <button class="back-link" @click="goBack()">
            <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
        </button>  

    <div class="header-section">
            
      <div class="header-content">
          <h1 class="page-title">{{ $t('progress.history.title') }}</h1>
          <p class="date-info">{{ formatDate(assessment.created_at) }}</p>
      </div>
    </div>

    <div class="content-container">
        
        <div class="score-card">
            
            <h3 class="test-type-title">{{ assessment.test_type_label }}</h3>

            <h2 v-if="isFRAKIS">{{ $t('progress.history.evaluation') }}</h2>
            
            <h4 v-else>
                {{ $t('progress.history.evaluationLabel') }} 
                <span :class="getStatusClass(assessment.result_status)">
                    {{ assessment.result_label || (assessment.result_status === 'RISK' ? $t('progress.history.risk') : $t('progress.history.unobtrusive')) }}
                </span>
            </h4>

            <p class="age-info">{{ $t('progress.history.childAge', { age: assessment.child_age_months }) }}</p>

            <div v-if="isFRAKIS && normTable" class="norm-table-container">
                 <div class="section-header border-bottom">
                    <h4>{{ $t('progress.history.vocabulary') }}</h4>
                 </div>
                 <div class="score-row main-score mb-medium mt-small">
                    <span>{{ $t('progress.history.achieved') }}</span>
                    <span class="score-val">{{ assessment.vocabulary_score || assessment.total_word_count }} {{ $t('progress.history.words') }}</span>
                </div>
                <p class="table-label mb-small">{{ $t('progress.history.comparisonValues', { age: assessment.child_age_months }) }}</p>
                <div class="norm-row excellent" :class="{ active: assessment.result_status === 'EXCELLENT' }">
                    <span class="range-name">{{ $t('progress.history.norm.above') }}</span>
                    <span class="range-val">{{ $t('progress.history.norm.from', { val: normTable.excellent }) }}</span>
                </div>
                <div class="norm-row" :class="{ active: assessment.result_status === 'UPPER_NORM' }">
                    <span class="range-name">{{ $t('progress.history.norm.upper') }}</span>
                    <span class="range-val">{{ normTable.upper }} - {{ normTable.excellent - 1 }}</span>
                </div>
                <div class="norm-row" :class="{ active: assessment.result_status === 'MIDDLE_NORM' }">
                    <span class="range-name">{{ $t('progress.history.norm.middle') }}</span>
                    <span class="range-val">{{ normTable.middle }} - {{ normTable.upper - 1 }}</span>
                </div>
                <div class="norm-row" :class="{ active: assessment.result_status === 'LOWER_NORM' }">
                    <span class="range-name">{{ $t('progress.history.norm.lower') }}</span>
                    <span class="range-val">{{ normTable.lower }} - {{ normTable.middle - 1 }}</span>
                </div>
                <div class="norm-row risk" :class="{ active: assessment.result_status === 'RISK' }">
                    <span class="range-name">{{ $t('progress.history.norm.below') }}</span>
                    <span class="range-val">0 - {{ normTable.lower - 1 }}</span>
                </div>
            </div>

            <div v-if="isFRAKIS && grammarStats" class="grammar-eval-container">
                <div class="section-header border-bottom mt-large">
                    <h4>{{ $t('progress.history.grammarDevelopment') }}</h4>
                </div>
                <p class="table-intro mb-medium mt-small">{{ $t('progress.history.comparisonIntro', { age: assessment.child_age_months }) }}</p>
                <div v-for="q in getQuestions()" :key="q.id" class="grammar-row-item">
                    <div class="g-header">
                        <span class="g-label">{{ q.text.split('?')[0] }}</span>
                        <span class="user-answer" :class="getEvaluationClass(q.id, getAnswer(q.id))">
                            {{ getAnswer(q.id) || '-' }}
                        </span>
                    </div>
                    <div class="g-stat-text" v-if="getAnswer(q.id)">
                        <span>
                            <b>{{ getPercentage(q.id, getAnswer(q.id)) }}%</b> {{ $t('progress.history.peerComparison', { answer: getAnswer(q.id) }) }}
                        </span>
                        <div v-if="getAnswer(q.id) === 'noch nicht'" class="g-context">
                            <span v-if="isRareAnswer(q.id)" class="warn">
                                {{ $t('progress.history.rareWarning') }}
                            </span>
                            <span v-else class="info">
                                {{ $t('progress.history.commonInfo') }}
                            </span>
                        </div>
                        <div v-else class="g-context">
                            <span class="success">{{ $t('progress.history.ageAppropriate') }}</span>
                        </div>
                    </div>
                </div>
            </div>

            <div v-else-if="assessment.assessment_type.includes('KT2') || assessment.assessment_type.includes('SBE-2')">
                <div class="score-row">
                    <span>{{ $t('progress.history.totalScore') }}</span>
                    <span class="score-val">{{ assessment.total_score }}</span>
                </div>
                <div class="norm-hint">
                    {{ $t('progress.history.normTotal', { score: sbe2Norm }) }}
                </div>
            </div>

            <div v-else-if="assessment.assessment_type.includes('KT3') || assessment.assessment_type.includes('SBE-3')">
                <div class="score-row">
                    <span>{{ $t('progress.history.totalScore') }}</span>
                    <span class="score-val">{{ assessment.total_score }}</span>
                </div>
                <div class="norm-hint mb-medium">
                    {{ $t('progress.history.normTotal', { score: sbe3Norm.total }) }}
                </div>
                
                <div v-if="assessment.grammar_score !== null" class="score-row">
                    <span>{{ $t('progress.history.grammar') }}</span>
                    <span class="score-val">{{ assessment.grammar_score }}</span>
                </div>
                <div v-if="assessment.grammar_score !== null" class="norm-hint">
                    {{ $t('progress.history.normGrammar', { score: sbe3Norm.grammar }) }}
                </div>
            </div>
        </div>

        <div v-if="showResultInfo" class="result-info">
            <div v-if="assessment.result_status === 'RISK'">
                <p>{{ $t('progress.history.resultInfo.risk') }}</p>
                <p><strong>{{ $t('progress.history.resultInfo.riskRec') }}</strong></p>
            </div>
            <p v-else-if="assessment.result_status === 'LOWER_NORM'">{{ $t('progress.history.resultInfo.lowerNorm') }}</p>
            <p v-else>{{ $t('progress.history.resultInfo.ok') }}</p>
        </div>

        <div class="details-section">
            <div class="tabs-container">
                <div class="tabs">
                    <button 
                        :class="{ active: activeTab === 'words' }" 
                        @click="activeTab = 'words'"
                    >
                        {{ $t('progress.tabs.wordList') }} ({{ wordCount }})
                    </button>
                    <button 
                        :class="{ active: activeTab === 'combos' }" 
                        @click="activeTab = 'combos'"
                    >
                        {{ $t('progress.tabs.sentencesCombos') }} ({{ displayedCombos.length }})
                    </button>
                </div>
                <div class="tab-line">
                    <div class="active-indicator" :class="{ right: activeTab === 'combos' }"></div>
                </div>
            </div>

            <div v-if="activeTab === 'words'" class="word-grid">
                <span 
                    v-for="(item, index) in displayedWords" 
                    :key="index" 
                    class="bubble" 
                    :class="{ manual: item.isManual }"
                >
                    {{ item.text }}
                </span>
                <p v-if="displayedWords.length === 0" class="empty-text">{{ $t('progress.history.noWordsSelected') }}</p>
            </div>

            <div v-if="activeTab === 'combos'" class="combo-list">
                <div v-for="(item, idx) in displayedCombos" :key="idx" class="combo-item">
                    {{ typeof item === 'string' ? item : item.phrase }}
                </div>
                <p v-if="displayedCombos.length === 0" class="empty-text">{{ $t('progress.history.noCombos') }}</p>
            </div>
        </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAssessmentStore } from '~/stores/assessmentStore';
import { SBE_DATA } from '~/utils/sbeData';

const route = useRoute();
const router = useRouter();
const store = useAssessmentStore();
const assessment = ref(null);
const loading = ref(true);
const activeTab = ref('words');

onMounted(async () => {
    try {
        const data = await store.fetchAssessmentDetail(route.params.id);
        assessment.value = data;
    } catch (e) {
        console.error(e);
        router.push('/progress');
    }
});

/** * Indicates whether the loaded assessment is a FRAKIS assessment.
 * @returns {boolean} True when `assessment_type` contains `FRAKIS`, otherwise false.
 */
const isFRAKIS = computed(() => {
    return assessment.value?.assessment_type?.includes('FRAKIS');
});

/** * Controls visibility of the result information box.
 * @returns {boolean} True for all FRAKIS results, or only when status is `RISK` for SBE/KT.
 */
const showResultInfo = computed(() => {
    if (!assessment.value) return false;
    
    // Always show detailed feedback for FRAKIS
    if (isFRAKIS.value) return true;
    
    // For SBE/KT, only show if the result is NOT age-appropriate (RISK)
    return assessment.value.result_status === 'RISK';
});

/** * Provides the SBE-2 norm threshold based on child age in months.
 * @returns {number} Norm cutoff score for SBE-2.
 */
const sbe2Norm = computed(() => {
    if (!assessment.value) return 0;
    const age = assessment.value.child_age_months;
    if (age <= 22) return 13;
    return 19;
});

/** * Provides SBE-3 norm thresholds (total and grammar) based on child age in months.
 * @returns {{ total: number, grammar: number }} Norm cutoff scores for SBE-3.
 */
const sbe3Norm = computed(() => {
    if (!assessment.value) return { total: 0, grammar: 0 };
    const age = assessment.value.child_age_months;
    
    if (age <= 34) return { total: 119, grammar: 10 };
    if (age <= 37) return { total: 123, grammar: 11 };
    return { total: 142, grammar: 12 };
});

/** * Resolves the FRAKIS vocabulary norm table for the child age (clamped to 18-30 months).
 * @returns {{ excellent: number, upper: number, middle: number, lower: number } | null} Age-specific norm ranges or null.
 */
const normTable = computed(() => {
    if (!isFRAKIS.value || !assessment.value || !assessment.value.child_age_months) return null;
    let age = assessment.value.child_age_months;
    if (age < 18) age = 18; 
    if (age > 30) age = 30;
    return SBE_DATA['frakis_k']?.norms[age] || null;
});

/** * Resolves FRAKIS grammar peer statistics for the child age (clamped to 18-30 months).
 * @returns {Record<string, Record<string, number>> | null} Grammar distribution data by question and answer, or null.
 */
const grammarStats = computed(() => {
    if (!isFRAKIS.value || !assessment.value || !assessment.value.child_age_months) return null;
    let age = assessment.value.child_age_months;
    if (age < 18) age = 18; 
    if (age > 30) age = 30;
    return SBE_DATA['frakis_k']?.grammar_stats[age] || null;
});

/** * Merges spoken and manually added words into a display-friendly list.
 * @returns {Array<{ text: string, isManual: boolean }>} Combined word entries.
 */
const displayedWords = computed(() => {
    if (!assessment.value) return [];
    const spoken = (assessment.value.spoken_words || []).map(w => ({ 
        text: (typeof w === 'string' ? w : w.word), 
        isManual: false 
    }));
    const manual = (assessment.value.manual_words || []).map(w => ({ 
        text: (typeof w === 'string' ? w : w.word), 
        isManual: true 
    }));
    return [...spoken, ...manual];
});

/** * Counts all words shown in the word tab.
 * @returns {number} Number of displayed words.
 */
const wordCount = computed(() => displayedWords.value.length);

/** * Provides the list of recorded word combinations.
 * @returns {Array<string | { phrase: string }>} Word combinations for display.
 */
const displayedCombos = computed(() => assessment.value?.word_combinations || []);

/** * Returns FRAKIS grammar questions metadata.
 * @returns {Array<{ id: string | number, text: string }>} Grammar question list.
 */
function getQuestions() { 
    return SBE_DATA['frakis_k']?.grammarQuestions || []; 
}

/** * Gets the stored answer for a specific grammar question.
 * @param {string | number} qId - Grammar question identifier.
 * @returns {string | null | undefined} Answer value for the question, if available.
 */
function getAnswer(qId) {
    if (!assessment.value || !assessment.value.grammar_answers) return null;
    let answers = assessment.value.grammar_answers;
    if (typeof answers === 'string') { 
        try { answers = JSON.parse(answers); } catch(e){} 
    }
    return answers[qId];
}

/** * Gets peer percentage for a specific answer to a grammar question.
 * @param {string | number} qId - Grammar question identifier.
 * @param {string} answer - Selected answer text.
 * @returns {number} Percentage of peers with the same answer.
 */
function getPercentage(qId, answer) {
    if (!grammarStats.value || !grammarStats.value[qId]) return 0;
    return grammarStats.value[qId][answer] || 0;
}

/** * Checks whether "noch nicht" is considered rare for a grammar question.
 * @param {string | number} qId - Grammar question identifier.
 * @returns {boolean} True when "noch nicht" frequency is below 15%.
 */
function isRareAnswer(qId) {
    if (!grammarStats.value || !grammarStats.value[qId]) return false;
    return grammarStats.value[qId]['noch nicht'] < 15;
}

/** * Determines evaluation badge class for a grammar answer.
 * @param {string | number} questionId - Grammar question identifier.
 * @param {string | null | undefined} answer - User answer.
 * @returns {string} CSS class name for the evaluation state.
 */
function getEvaluationClass(questionId, answer) {
    if (!grammarStats.value) return '';
    if (answer !== 'noch nicht') return 'eval-success'; 
    if (isRareAnswer(questionId)) return 'eval-danger'; 
    return 'eval-warning';
}

/** * Formats an ISO/date string into German locale date.
 * @param {string | Date | null | undefined} dateStr - Input date value.
 * @returns {string} Formatted date string (de-DE) or empty string.
 */
function formatDate(dateStr) {
    if (!dateStr) return '';
    return new Date(dateStr).toLocaleDateString('de-DE');
}

/** * Navigates back to the previous route.
 * @returns {void}
 */
function goBack() { 
    router.back(); 
}

/** * Maps result status to a visual status class.
 * @param {string} status - Assessment result status.
 * @returns {'risk' | 'warn' | 'ok'} CSS class key for status styling.
 */
function getStatusClass(status) {
    if (status === 'RISK') return 'risk';
    if (status === 'LOWER_NORM') return 'warn';
    return 'ok';
}
</script>

<style lang="scss" scoped>
/* --- PAGE LAYOUT --- */
@use "~/assets/css/progress.scss";
.page-container {
  display: flex;
  flex-direction: column;
}

.content-container{
    padding:0;
}

.header-section {
  margin-bottom: 0rem;
  text-align: center;
}

.page-title {
  color: var(--primary-blue);
}

.date-info {
  margin-top: 0.5rem; color: var(--text-grey); font-size: 0.95rem;
}

/* --- SCORE CARD --- */
.score-card {
  background: var(--white);
  border-radius: var(--radius);
  padding: 2rem;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
  border: 1px solid #E2E8F0;

  .test-type-title {
      font-size: 1.5rem;
      color: var(--primary-blue);
      margin-top: 0;
      margin-bottom: 1rem;
      font-weight: 800;
      padding-bottom: 0.5rem;
      border-bottom: 2px solid #F1F5FE;
  }

  h2 { font-size: 1.4rem; color: var(--text-dark); margin-top: 0; margin-bottom: 5px; }

  h4 {
    margin-top: 0; margin-bottom: 1rem; color: var(--text-dark); font-size: 1.1rem; font-weight: 600;

    span.risk { color: #991B1B; }
    span.warn { color: #e65100; }
    span.ok { color: #2e7d32; }
  }

  .age-info { color: var(--text-grey); font-size: 0.9rem; margin-top: 5px; margin-bottom: 1.5rem; }

  .section-header {
    margin-bottom: 1rem;
    &.border-bottom { border-bottom: 1px solid #E2E8F0; padding-bottom: 0.8rem; }
    h4 { margin: 0; color: var(--text-dark); font-size: 1.1rem; }
  }

  .score-row {
    display: flex; justify-content: space-between; margin: 10px 0;
    font-size: 1rem; font-weight: 600; color: var(--text-dark);
    .score-val { color: var(--primary-blue); font-weight: 800; }
    &.main-score { font-size: 1.2rem; }
  }

  .norm-hint {
    font-size: 0.85rem; color: var(--text-grey); text-align: right; margin-bottom: 5px;
  }
}

.mb-small { margin-bottom: 10px; }
.mb-medium { margin-bottom: 20px; }
.mt-small { margin-top: 10px; }
.mt-large { margin-top: 30px; }

/* NORM TABLE */
.norm-table-container {
  margin-top: 1rem;
  .table-label { font-size: 0.9rem; color: var(--text-grey); margin-bottom: 0.5rem; }

  .norm-row {
    display: flex; justify-content: space-between; padding: 10px 12px;
    border-radius: 8px; font-size: 0.95rem; color: var(--text-dark);
    border-bottom: 1px solid #F8FAFC;

    &:last-child { border-bottom: none; }

    &.active {
      background-color: #E0F2FE; color: #0369A1; font-weight: 700;
      &.risk { background-color: #FEE2E2; color: #991B1B; }
      &.excellent { background-color: #F3E8FF; color: #6B21A8; }
    }
    .range-val { font-family: monospace; font-weight: 600; }
  }
}

/* GRAMMAR STATS */
.grammar-eval-container {
  margin-top: 2rem;

  .grammar-row-item {
    background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 12px;
    padding: 1rem; margin-bottom: 10px;

    .g-header {
      display: flex; justify-content: space-between; align-items: center;
      margin-bottom: 0.5rem; font-weight: 600; color: var(--text-dark); font-size: 0.95rem;

      .user-answer {
        font-size: 0.8rem; padding: 4px 10px; border-radius: 6px; text-transform: capitalize; font-weight: 700;
        &.eval-success { background-color: #DCFCE7; color: #166534; }
        &.eval-warning { background-color: #FEF3C7; color: #B45309; }
        &.eval-danger { background-color: #FEE2E2; color: #991B1B; }
      }
    }

    .g-stat-text {
      font-size: 0.9rem; color: var(--text-grey);
      .g-context {
        margin-top: 4px; font-size: 0.85rem;
        .warn { color: #DC2626; font-weight: bold; }
        .info { color: var(--text-grey); font-style: italic; }
        .success { color: #16A34A; }
      }
    }
  }
}

/* RESULT INFO BOX */
.result-info {
  background: var(--white);
  margin-top: 2rem;
  padding: 1.5rem; border-radius: 12px;
  color: var(--text-dark); font-size: 0.95rem; line-height: 1.6;
  border: 1px solid #E2E8F0;

  p {
    margin: 0;
  }
}

/* DETAILS SECTION (Tabs) */
.details-section {
  margin-top: 2rem;
}

.tabs-container { margin-bottom: 1.5rem; }

.tabs {
  display: flex; justify-content: space-around;
  button {
    flex: 1; background: none; border: none; font-size: 1rem; font-weight: 600;
    color: var(--text-grey); padding: 10px 0; cursor: pointer; transition: color 0.2s;
    &.active { color: var(--primary-blue); }
  }
}

.tab-line {
  height: 2px; background: #E2E8F0; position: relative; width: 100%;
}

.active-indicator {
  position: absolute; height: 3px; background: var(--primary-blue); width: 50%;
  left: 0; transition: left 0.3s ease; top: -1px;
  &.right { left: 50%; }
}


.empty-text {
  color: var(--text-grey); font-style: italic; text-align: center; margin-top: 30px;
}
</style>