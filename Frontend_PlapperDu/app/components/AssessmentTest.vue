<template>
  <div class="test-container" v-if="testData">
    <div class="test-header">
      <button @click="goBack" class="back-link">← Zurück</button>
      <h2>{{ testData.title }}</h2>
      <div class="progress-bar">
        <div class="fill" :style="{ width: progressPercentage + '%' }"></div>
      </div>
      <p class="step-text">Seite {{ currentPage + 1 }} von {{ totalPages }}</p>
    </div>

    <div v-if="currentSection === 'words'" class="word-section">
      <p class="instruction">Welche dieser Wörter hat Ihr Kind schon einmal benutzt?</p>
      
      <div class="word-grid">
        <div 
          v-for="word in visibleWords" 
          :key="word" 
          class="word-chip" 
          :class="{ selected: selectedWords.has(word) }"
          @click="toggleWord(word)"
        >
          {{ word }}
          <span class="check-icon" v-if="selectedWords.has(word)">✓</span>
        </div>
      </div>
    </div>

    <div v-else-if="currentSection === 'grammar'" class="grammar-section">
      <p class="instruction">Fragen zur Grammatik</p>
      
      <div class="grammar-list">
        <div 
          v-for="q in visibleGrammarQuestions" 
          :key="q.id" 
          class="grammar-card"
        >
          <p class="q-text">{{ q.text }}</p>

          <div v-if="q.type === 'boolean'" class="options-row">
            <button 
              class="option-btn" 
              :class="{ active: grammarAnswers[q.id] === true }"
              @click="setGrammarAnswer(q.id, true)"
            >
              Ja
            </button>
            <button 
              class="option-btn" 
              :class="{ active: grammarAnswers[q.id] === false }"
              @click="setGrammarAnswer(q.id, false)"
            >
              Nein
            </button>
          </div>

          <div v-else-if="q.type === 'selection'" class="options-col">
            <button 
              v-for="opt in q.options" 
              :key="opt"
              class="option-block"
              :class="{ active: grammarAnswers[q.id] === opt }"
              @click="setGrammarAnswer(q.id, opt)"
            >
              {{ opt }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <div class="controls">
      <button v-if="currentPage > 0" @click="prevPage" class="nav-btn secondary">Zurück</button>
      <div class="spacer"></div>
      
      <button 
        v-if="!isLastPage" 
        @click="nextPage" 
        class="nav-btn primary"
      >
        Weiter
      </button>
      
      <button 
        v-else 
        @click="finishTest" 
        class="nav-btn success"
      >
        Abschließen
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useAssessmentStore } from '~/stores/assessmentStore';
import { SBE_DATA } from '~/utils/sbeData';

const router = useRouter();
const store = useAssessmentStore();
const testData = ref(null);

// State
const selectedWords = ref(new Set());
const grammarAnswers = ref({});
const currentPage = ref(0);
const WORDS_PER_PAGE = 16; 

onMounted(() => {
    // Determine which test is active from store
    const testId = store.currentTestType; 
    if (testId && SBE_DATA[testId]) {
        testData.value = SBE_DATA[testId];
    } else {
        router.push('/progress');
    }
});

const allWords = computed(() => testData.value?.words || []);
const hasGrammar = computed(() => testData.value?.grammarQuestions?.length > 0);

// Pagination
const wordPages = computed(() => Math.ceil(allWords.value.length / WORDS_PER_PAGE));
const totalPages = computed(() => wordPages.value + (hasGrammar.value ? 1 : 0));

const currentSection = computed(() => {
    if (currentPage.value < wordPages.value) return 'words';
    return 'grammar';
});

const visibleWords = computed(() => {
    const start = currentPage.value * WORDS_PER_PAGE;
    return allWords.value.slice(start, start + WORDS_PER_PAGE);
});

const visibleGrammarQuestions = computed(() => {
    if (!hasGrammar.value) return [];
    const allQ = testData.value.grammarQuestions;
    
    // Only show questions if condition is met
    // SBE-3 Rule: If Q1 is NO, hide everything else. 
    if (grammarAnswers.value['g1_combos'] === false) {
        return [allQ[0]]; // Show only Q1
    }
    return allQ;
});

const isLastPage = computed(() => currentPage.value === totalPages.value - 1);
const progressPercentage = computed(() => ((currentPage.value + 1) / totalPages.value) * 100);


function toggleWord(word) {
    if (selectedWords.value.has(word)) selectedWords.value.delete(word);
    else selectedWords.value.add(word);
}

function setGrammarAnswer(id, val) {
    grammarAnswers.value[id] = val;
}

function nextPage() {
    currentPage.value++;
    window.scrollTo(0,0);
}

function prevPage() {
    currentPage.value--;
    window.scrollTo(0,0);
}

function goBack() {
    router.push('/progress');
}

async function finishTest() {
    // Format results for backend
    const results = {
        words: Array.from(selectedWords.value),
        grammar: grammarAnswers.value
    };
    await store.submitAssessment(results);
    router.push('/progress');
}
</script>

<style lang="scss" scoped>
.test-container {
    padding: 20px;
    max-width: 600px;
    margin: 0 auto;
    padding-bottom: 80px; 
}

.test-header {
    margin-bottom: 25px;
    h2 { margin: 10px 0 5px; font-size: 1.4rem; color: #333; }
    .back-link { border: none; background: none; color: #666; cursor: pointer; padding: 0; font-size: 0.9rem; }
    .step-text { text-align: right; color: #999; font-size: 0.8rem; margin-top: 5px; }
}

.progress-bar {
    height: 6px;
    background: #eee;
    border-radius: 3px;
    margin-top: 10px;
    overflow: hidden;
    .fill { height: 100%; background: #ff9800; transition: width 0.3s ease; }
}

.instruction {
    font-size: 1.1rem;
    font-weight: 600;
    color: #444;
    margin-bottom: 20px;
    text-align: center;
}

.word-grid {
    display: grid;
    grid-template-columns: 1fr 1fr; /* Two columns */
    gap: 15px;
}

.word-chip {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 15px 10px;
    background-color: white;
    border: 2px solid #ffcc80;
    border-radius: 12px;
    color: #555;
    font-weight: 500;
    cursor: pointer;
    text-align: center;
    position: relative;
    transition: all 0.2s ease;
    user-select: none;
    font-size: 0.95rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.03);

    /* Clicked state */
    &.selected {
        background-color: #ff9800; 
        border-color: #ff9800;
        color: white;
        font-weight: 700;
        box-shadow: 0 4px 8px rgba(255, 152, 0, 0.3);
        transform: translateY(-2px);
    }
    
    .check-icon {
        position: absolute;
        right: 10px;
        top: 50%;
        transform: translateY(-50%);
        font-size: 0.8rem;
    }
}
/* Grammar section */ 
.grammar-list {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.grammar-card {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #eee;
    box-shadow: 0 2px 5px rgba(0,0,0,0.05);

    .q-text { font-weight: 600; margin-bottom: 15px; color: #333; }
}

.options-row {
    display: flex;
    gap: 10px;
    .option-btn {
        flex: 1;
        padding: 10px;
        border: 2px solid #eee;
        border-radius: 8px;
        background: white;
        font-weight: bold;
        color: #666;
        cursor: pointer;
        &.active { border-color: #ff9800; background: #fff3e0; color: #e65100; }
    }
}

.options-col {
    display: flex;
    flex-direction: column;
    gap: 10px;
    .option-block {
        width: 100%;
        padding: 12px;
        text-align: left;
        border: 2px solid #eee;
        border-radius: 8px;
        background: white;
        cursor: pointer;
        color: #555;
        &.active { border-color: #ff9800; background: #fff3e0; color: #e65100; font-weight: 600; }
    }
}

.controls {
    position: fixed;
    bottom: 0;
    left: 0;
    width: 100%;
    background: white;
    padding: 15px 20px;
    display: flex;
    box-shadow: 0 -2px 10px rgba(0,0,0,0.05);
    z-index: 100;
}

.spacer { flex: 1; }

.nav-btn {
    padding: 12px 25px;
    border-radius: 30px;
    border: none;
    font-weight: bold;
    font-size: 1rem;
    cursor: pointer;
    
    &.primary { background: #333; color: white; }
    &.secondary { background: #f5f5f5; color: #666; }
    &.success { background: #4CAF50; color: white; }
}
</style>