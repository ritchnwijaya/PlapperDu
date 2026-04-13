<template>
  <div class="page-container" v-if="testData">
    <button @click="handleBack" class="back-link">
      <svg
        xmlns="http://www.w3.org/2000/svg"
        class="back-icon"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M10 19l-7-7m0 0l7-7m-7 7h18"
        />
      </svg>
      {{ currentPage > 0 ? $t("test.prevPage") : "" }}
    </button>

    <div class="test-header" v-if="currentSection !== 'results'">
      <h2 class="test-title">{{ testData.title }}</h2>

      <div class="progress-wrapper">
        <div class="progress-bar">
          <div class="fill" :style="{ width: progressPercentage + '%' }"></div>
        </div>
        <p class="step-text">
          {{
            $t("test.step", {
              current: currentStepDisplay,
              total: totalStepsDisplay,
            })
          }}
        </p>
      </div>
    </div>

    <div class="test-content">
      <div v-if="currentSection === 'words'" class="word-section">
        <p class="instruction">{{ $t("test.wordInstruction") }}</p>
        <div class="word-grid">
          <div
            v-for="word in visibleWords"
            :key="word"
            class="word-chip"
            :class="{ selected: selectedWords.has(word) }"
            @click="toggleWord(word)"
          >
            <span class="word-text">{{ word }}</span>
            <div class="checkbox-circle">
              <svg
                v-if="selectedWords.has(word)"
                xmlns="http://www.w3.org/2000/svg"
                class="check-icon"
                viewBox="0 0 20 20"
                fill="currentColor"
              >
                <path
                  fill-rule="evenodd"
                  d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                  clip-rule="evenodd"
                />
              </svg>
            </div>
          </div>
        </div>
      </div>

      <div v-else-if="currentSection === 'manual_words'" class="manual-section">
        <div class="input-card">
          <label>{{ $t("test.manualWordsLabel") }}</label>
          <textarea
            v-model="manualWordsInput"
            :placeholder="$t('test.manualWordsPlaceholder')"
            class="text-input"
            rows="6"
          ></textarea>
        </div>
      </div>

      <div
        v-else-if="currentSection === 'grammar_intro'"
        class="grammar-intro-section"
      >
        <div class="grammar-card intro-card">
          <p class="q-text">{{ testData.grammarQuestions[0].text }}</p>
          <div class="options-row">
            <button
              class="option-btn"
              :class="{
                active:
                  grammarAnswers[testData.grammarQuestions[0].id] === true,
              }"
              @click="setGrammarAnswer(testData.grammarQuestions[0].id, true)"
            >
              {{ $t("test.yes") }}
            </button>
            <button
              class="option-btn"
              :class="{
                active:
                  grammarAnswers[testData.grammarQuestions[0].id] === false,
              }"
              @click="setGrammarAnswer(testData.grammarQuestions[0].id, false)"
            >
              {{ $t("test.no") }}
            </button>
          </div>
        </div>
      </div>

      <div
        v-else-if="
          currentSection === 'grammar_part1' ||
          currentSection === 'grammar_part2' ||
          currentSection === 'grammar_frakis'
        "
        class="grammar-section"
      >
        <div class="grammar-list">
          <div
            v-for="(q, index) in visibleGrammarQuestions"
            :key="q.id"
            class="grammar-card"
          >
            <p class="q-label">{{ getQuestionNumber(index) }}. {{ q.text }}</p>

            <div v-if="q.type === 'boolean'" class="options-row">
              <button
                class="option-btn"
                :class="{ active: grammarAnswers[q.id] === true }"
                @click="setGrammarAnswer(q.id, true)"
              >
                {{ $t("test.yes") }}
              </button>
              <button
                class="option-btn"
                :class="{ active: grammarAnswers[q.id] === false }"
                @click="setGrammarAnswer(q.id, false)"
              >
                {{ $t("test.no") }}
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

      <div
        v-else-if="currentSection === 'manual_combos'"
        class="manual-section"
      >
        <div class="input-card">
          <label>{{ $t("test.combosLabel") }}</label>
          <textarea
            v-model="manualCombosInput"
            :placeholder="$t('test.combosPlaceholder')"
            class="text-input"
            rows="6"
          ></textarea>
        </div>
      </div>

      <div v-else-if="currentSection === 'finish'" class="manual-section">
        <div class="finish-card">
          <div class="icon-wrapper"></div>
          <h3>{{ $t("test.almostDone") }}</h3>
          <p>{{ $t("test.allAnswered") }}</p>
          <p class="sub-text">{{ $t("test.clickFinish") }}</p>
        </div>
      </div>

      <div
        v-else-if="currentSection === 'results' && finalResult"
        class="results-section"
      >
        <div class="result-header">
          <h2 v-if="finalResult.testType === 'FRAKIS'">
            {{ $t("progress.history.evaluation") }}
          </h2>
          <h2 v-else>{{ $t("test.completed") }}</h2>

          <p class="age-info">
            {{ $t("progress.history.childAge", { age: finalResult.childAge }) }}
          </p>
        </div>

        <div class="score-card">
          <div
            v-if="finalResult.testType === 'FRAKIS' && finalResult.normTable"
            class="norm-table-container"
          >
            <h3 class="clean-heading">
              {{ $t("progress.history.vocabulary") }}
            </h3>

            <div class="achieved-row">
              <span class="label">{{ $t("progress.history.achieved") }}</span>
              <span class="value"
                >{{ finalResult.totalScore }}
                {{ $t("progress.history.words") }}</span
              >
            </div>

            <p class="comparison-sub">
              {{
                $t("progress.history.comparisonValues", {
                  age: finalResult.childAge,
                })
              }}
            </p>

            <div class="norm-list">
              <div
                class="clean-norm-row excellent"
                :class="{ active: finalResult.status === 'EXCELLENT' }"
              >
                <span class="range-name">{{
                  $t("progress.history.norm.above")
                }}</span>
                <span class="range-val"
                  >ab {{ finalResult.normTable.excellent }}</span
                >
              </div>
              <div
                class="clean-norm-row upper-norm"
                :class="{ active: finalResult.status === 'UPPER_NORM' }"
              >
                <span class="range-name">{{
                  $t("progress.history.norm.upper")
                }}</span>
                <span class="range-val"
                  >{{ finalResult.normTable.upper }} –
                  {{ finalResult.normTable.excellent - 1 }}</span
                >
              </div>
              <div
                class="clean-norm-row middle-norm"
                :class="{ active: finalResult.status === 'MIDDLE_NORM' }"
              >
                <span class="range-name">{{
                  $t("progress.history.norm.middle")
                }}</span>
                <span class="range-val"
                  >{{ finalResult.normTable.middle }} –
                  {{ finalResult.normTable.upper - 1 }}</span
                >
              </div>
              <div
                class="clean-norm-row lower-norm"
                :class="{ active: finalResult.status === 'LOWER_NORM' }"
              >
                <span class="range-name">{{
                  $t("progress.history.norm.lower")
                }}</span>
                <span class="range-val"
                  >{{ finalResult.normTable.lower }} –
                  {{ finalResult.normTable.middle - 1 }}</span
                >
              </div>
              <div
                class="clean-norm-row risk"
                :class="{ active: finalResult.status === 'RISK' }"
              >
                <span class="range-name">{{
                  $t("progress.history.norm.below")
                }}</span>
                <span class="range-val"
                  >0 – {{ finalResult.normTable.lower - 1 }}</span
                >
              </div>
            </div>
          </div>

          <div
            v-if="finalResult.testType === 'FRAKIS' && finalResult.grammarStats"
            class="grammar-eval-container"
          >
            <h3 class="clean-heading mt-large">
              {{ $t("progress.history.grammar") }}
            </h3>

            <p class="comparison-sub">
              {{
                $t("progress.history.comparisonIntro", {
                  age: finalResult.childAge,
                })
              }}
            </p>

            <div
              v-for="q in testData.grammarQuestions"
              :key="q.id"
              class="grammar-row-item"
            >
              <div class="g-header">
                <span class="g-label">{{ q.text.split("?")[0] }}</span>
                <span
                  class="user-answer"
                  :class="getEvaluationClass(q.id, grammarAnswers[q.id])"
                >
                  {{ grammarAnswers[q.id] || "-" }}
                </span>
              </div>
              <div class="g-stat-text" v-if="grammarAnswers[q.id]">
                <span>
                  <b
                    >{{
                      finalResult.grammarStats[q.id][grammarAnswers[q.id]]
                    }}%</b
                  >
                  {{
                    $t("progress.history.peerComparison", {
                      answer: grammarAnswers[q.id],
                    })
                  }}
                </span>
                <div
                  v-if="grammarAnswers[q.id] === 'noch nicht'"
                  class="g-context"
                >
                  <span
                    v-if="finalResult.grammarStats[q.id]['noch nicht'] < 15"
                    class="warn"
                  >
                    {{ $t("progress.history.rareWarning") }}
                  </span>
                  <span v-else class="info">
                    {{ $t("progress.history.commonInfo") }}
                  </span>
                </div>
                <div v-else class="g-context">
                  <span class="success">{{
                    $t("progress.history.ageAppropriate")
                  }}</span>
                </div>
              </div>
            </div>
          </div>

          <div
            v-else-if="
              finalResult.testType === 'SBE-2' ||
              finalResult.testType === 'SBE-3'
            "
          >
            <h3 class="clean-heading">
              {{ $t("progress.history.evaluation") }}
            </h3>

            <div class="achieved-row">
              <span class="label">{{ $t("test.totalValue") }}</span>
              <span class="value">{{ finalResult.totalScore }}</span>
            </div>

            <p class="comparison-sub">
              {{
                $t("progress.history.comparisonValues", {
                  age: finalResult.childAge,
                })
              }}
            </p>

            <div class="norm-list">
              <div
                class="clean-norm-row upper-norm"
                :class="{
                  active:
                    finalResult.totalScore >=
                    getSafeNorms(finalResult).minTotal,
                }"
              >
                <span class="range-name">{{
                  $t("progress.history.resultInfo.ok")
                }}</span>
                <span class="range-val"
                  >≥ {{ getSafeNorms(finalResult).minTotal }}</span
                >
              </div>
              <div
                class="clean-norm-row risk"
                :class="{
                  active:
                    finalResult.totalScore < getSafeNorms(finalResult).minTotal,
                }"
              >
                <span class="range-name">{{
                  $t("progress.history.resultInfo.risk")
                }}</span>
                <span class="range-val"
                  >&lt; {{ getSafeNorms(finalResult).minTotal }}</span
                >
              </div>
            </div>

            <div v-if="finalResult.testType === 'SBE-3'" class="mt-large">
              <h3 class="clean-heading">{{ $t("test.grammarValue") }}</h3>

              <div class="achieved-row">
                <span class="label">{{ $t("test.grammarValue") }}</span>
                <span class="value">{{ finalResult.grammarScore }}</span>
              </div>

              <p class="comparison-sub">
                {{
                  $t("progress.history.comparisonValues", {
                    age: finalResult.childAge,
                  })
                }}
              </p>

              <div class="norm-list">
                <div
                  class="clean-norm-row upper-norm"
                  :class="{
                    active:
                      finalResult.grammarScore >=
                      getSafeNorms(finalResult).minGrammar,
                  }"
                >
                  <span class="range-name">{{
                    $t("progress.history.resultInfo.ok")
                  }}</span>
                  <span class="range-val"
                    >≥ {{ getSafeNorms(finalResult).minGrammar }}</span
                  >
                </div>
                <div
                  class="clean-norm-row risk"
                  :class="{
                    active:
                      finalResult.grammarScore <
                      getSafeNorms(finalResult).minGrammar,
                  }"
                >
                  <span class="range-name">{{
                    $t("progress.history.resultInfo.risk")
                  }}</span>
                  <span class="range-val"
                    >&lt; {{ getSafeNorms(finalResult).minGrammar }}</span
                  >
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="result-info">
          <p v-if="finalResult.status === 'RISK'">
            {{ $t("progress.history.resultInfo.risk") }}<br />
            <strong>{{ $t("progress.history.resultInfo.riskRec") }}</strong>
          </p>
          <p v-else-if="finalResult.status === 'LOWER_NORM'">
            {{ $t("progress.history.resultInfo.lowerNorm") }}
          </p>
          <p v-else>
            {{ $t("progress.history.resultInfo.ok") }}
          </p>
        </div>
      </div>
    </div>

    <div class="footer-controls" v-if="currentSection !== 'results'">
      <button
        v-if="!isLastStep"
        @click="nextPage"
        class="action-btn primary-blue"
        :disabled="!canProceed"
      >
        {{ $t("test.next") }}
      </button>

      <button
        v-else
        @click="finishTest"
        class="action-btn success"
        :disabled="!canProceed || isSubmitting"
      >
        <span v-if="isSubmitting">{{ $t("test.saving") }}</span>
        <span v-else>{{ $t("test.finish") }}</span>
      </button>
    </div>

    <div class="footer-controls" v-if="currentSection === 'results'">
      <button @click="exitTest" class="action-btn primary-blue">
        {{ $t("test.backToOverview") }}
      </button>
    </div>
  </div>
</template>
<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useAssessmentStore } from "~/stores/assessmentStore";
import { useChildrenStore } from "~/stores/childrenStore";
import { SBE_DATA } from "~/utils/sbeData";
import { useI18n } from "vue-i18n";

const { t } = useI18n();
const localePath = useLocalePath();
const router = useRouter();
const route = useRoute();
const store = useAssessmentStore();
const childrenStore = useChildrenStore();

/** @type {import('vue').Ref<Object|null>} Raw JSON data structure for the selected SBE/FRAKIS test. */
const testData = ref(null);

/** @type {import('vue').Ref<Set<string>>} Tracks the words the user has clicked on the visual grid. */
const selectedWords = ref(new Set());

/** @type {import('vue').Ref<Record<string, string|boolean>>} Stores answers to the grammar questions. */
const grammarAnswers = ref({});

/** @type {import('vue').Ref<string>} Bound to the textarea for manually added words. */
const manualWordsInput = ref("");

/** @type {import('vue').Ref<string>} Bound to the textarea for manually added sentences/combinations. */
const manualCombosInput = ref("");

/** @type {import('vue').Ref<Object|null>} Holds the evaluated result payload returned from the backend. */
const finalResult = ref(null);

/** @type {import('vue').Ref<boolean>} Toggles the UI between the active test flow and the final results screen. */
const showResults = ref(false);

/** @type {import('vue').Ref<boolean>} Indicates if the test payload is currently being sent to the server. */
const isSubmitting = ref(false);

/** @type {import('vue').Ref<number>} Tracks the current page index within the paginated test flow. */
const currentPage = ref(0);

/** @type {number} Constant defining how many words to show per page on the visual grid. */
const WORDS_PER_PAGE = 16;

onMounted(() => {
  const testId = route.query.id || store.currentTestType;
  if (testId && SBE_DATA[testId]) {
    testData.value = SBE_DATA[testId];
    store.startTest(testId);
  } else {
    router.push(localePath("/progress/assessments"));
  }
});

/** @returns {Array<string>} Full word list for the active test (or empty array). */
const allWords = computed(() => testData.value?.words || []);

/** @returns {boolean} Whether the active test has at least one grammar question. */
const hasGrammar = computed(() => testData.value?.grammarQuestions?.length > 0);

/** @returns {boolean} Whether the active test has more than one grammar question. */
const hasDetailedGrammar = computed(
  () => testData.value?.grammarQuestions?.length > 1
);

/** @returns {number} Number of paginated word-list pages based on WORDS_PER_PAGE. */
const wordListPagesCount = computed(() =>
  Math.ceil(allWords.value.length / WORDS_PER_PAGE)
);

/** @returns {boolean} True if the current test is a FRAKIS assessment. */
const isFRAKIS = computed(() => testData.value?.title?.includes("FRAKIS"));

/** @returns {boolean} True if the combo input flow is enabled based on user's intro grammar answers. */
const usesCombos = computed(() => {
  return (
    grammarAnswers.value["g1_combos"] === true ||
    grammarAnswers.value["word_combos"] === true
  );
});

/** @returns {'words'|'manual_words'|'grammar_intro'|'grammar_part1'|'grammar_part2'|'grammar_frakis'|'manual_combos'|'finish'|'results'} Key representing the current UI section based on page index. */
const currentSection = computed(() => {
  if (showResults.value) return "results";

  if (currentPage.value < wordListPagesCount.value) return "words";
  if (currentPage.value === wordListPagesCount.value) return "manual_words";

  if (isFRAKIS.value) {
    if (currentPage.value === wordListPagesCount.value + 1)
      return "grammar_frakis";
    if (currentPage.value === wordListPagesCount.value + 2)
      return "manual_combos";
    return "finish";
  }

  if (hasGrammar.value && currentPage.value === wordListPagesCount.value + 1)
    return "grammar_intro";

  if (usesCombos.value) {
    if (hasDetailedGrammar.value) {
      if (currentPage.value === wordListPagesCount.value + 2)
        return "grammar_part1";
      if (currentPage.value === wordListPagesCount.value + 3)
        return "grammar_part2";
      if (currentPage.value === wordListPagesCount.value + 4)
        return "manual_combos";
    } else {
      if (currentPage.value === wordListPagesCount.value + 2)
        return "manual_combos";
    }
  }

  return "finish";
});

/** @returns {number} Total number of logical pages/steps in the dynamic test flow. */
const totalPagesCount = computed(() => {
  let count = wordListPagesCount.value;
  count += 1; // For manual words

  if (isFRAKIS.value) {
    count += 1; // Grammar
    count += 1; // Manual combos
    return count;
  }

  if (hasGrammar.value) {
    count += 1; // Intro
    if (usesCombos.value) {
      if (hasDetailedGrammar.value) {
        count += 2; // Part 1 & 2
      }
      count += 1; // Manual combos
    }
  }
  return count;
});

/** @returns {number} 1-based current step number for UI display, clamped to total steps. */
const currentStepDisplay = computed(() => {
  const step = currentPage.value + 1;
  return step > totalPagesCount.value ? totalPagesCount.value : step;
});

/** @returns {number} Total number of steps for UI display. */
const totalStepsDisplay = computed(() => totalPagesCount.value);

/** @returns {number} Progress percentage (0-100) for the top progress bar. */
const progressPercentage = computed(() =>
  Math.min(((currentPage.value + 1) / totalPagesCount.value) * 100, 100)
);

/** @returns {boolean} True if the current page is the final actionable step before submitting. */
const isLastStep = computed(
  () => currentPage.value >= totalPagesCount.value - 1
);

/** @returns {boolean} True if the validation rules for the current section allow the user to move forward. */
const canProceed = computed(() => {
  if (currentSection.value === "finish") return true;
  if (["words", "manual_words", "manual_combos"].includes(currentSection.value))
    return true;

  if (currentSection.value === "grammar_intro") {
    const introQ = testData.value.grammarQuestions[0];
    return grammarAnswers.value[introQ.id] !== undefined;
  }

  if (
    currentSection.value === "grammar_part1" ||
    currentSection.value === "grammar_part2" ||
    currentSection.value === "grammar_frakis"
  ) {
    return visibleGrammarQuestions.value.every(
      (q) => grammarAnswers.value[q.id] !== undefined
    );
  }

  return true;
});

/** @returns {Array<string>} Sliced array of words visible on the current paginated word grid. */
const visibleWords = computed(() => {
  const start = currentPage.value * WORDS_PER_PAGE;
  return allWords.value.slice(start, start + WORDS_PER_PAGE);
});

/** @returns {Array<Object>} Sliced array of grammar questions visible in the current section. */
const visibleGrammarQuestions = computed(() => {
  if (!hasGrammar.value) return [];

  if (currentSection.value === "grammar_frakis") {
    return testData.value.grammarQuestions;
  }

  const allQ = testData.value.grammarQuestions;
  if (currentSection.value === "grammar_part1") return allQ.slice(1, 7);
  if (currentSection.value === "grammar_part2") return allQ.slice(7);
  return [];
});

/**
 * Computes the correct visual question number depending on the active grammar section.
 * @param {number} index - Zero-based index within the visible grammar list.
 * @returns {number} Displayed 1-based question number.
 */
function getQuestionNumber(index) {
  if (currentSection.value === "grammar_part2") return index + 1 + 6;
  return index + 1;
}

/**
 * Toggles the selection state for a word chip in the visual grid.
 * @param {string} word - The text of the word to add or remove.
 * @returns {void}
 */
function toggleWord(word) {
  if (selectedWords.value.has(word)) selectedWords.value.delete(word);
  else selectedWords.value.add(word);
}

/**
 * Stores the user's selected answer for a specific grammar question.
 * @param {string} id - The unique ID of the grammar question.
 * @param {boolean|string} val - The selected answer value.
 * @returns {void}
 */
function setGrammarAnswer(id, val) {
  grammarAnswers.value = {
    ...grammarAnswers.value,
    [id]: val,
  };
}

/**
 * Advances the UI to the next page in the flow and scrolls to the top.
 * @returns {void}
 */
function nextPage() {
  currentPage.value++;
  window.scrollTo(0, 0);
}

/**
 * Handles the back button behavior, navigating backwards in the flow or exiting the test.
 * @returns {void}
 */
function handleBack() {
  if (showResults.value) return;
  if (currentPage.value > 0) {
    currentPage.value--;
    window.scrollTo(0, 0);
  } else {
    router.push(localePath("/progress/assessments"));
  }
}
/**
 * Cleans the input data, checks for duplicates (including multilingual formats), 
 * submits the payload to the backend, and renders the result view.
 * @returns {Promise<void>}
 */
async function finishTest() {
  if (isSubmitting.value) return;

  // 1. Convert Set of visually selected words into a standard Array
  const spokenWordsArray = Array.from(selectedWords.value);
  
  // 2. Create a lowercase version of spoken words for easy duplicate checking
  const lowerCaseSpokenWords = spokenWordsArray.map(w => w.toLowerCase());

  // 3. Process manual words input
  const rawManualWords = manualWordsInput.value
    .split(/[\n,]+/)
    .map((s) => s.trim())
    .filter((s) => s.length > 0);

  // 4. Filter out duplicates, handling multilingual formats like "meo / katze"
  const uniqueManualWordsList = rawManualWords.filter(manualWord => {
    const manualLower = manualWord.toLowerCase();
    
    // Check if the manual word matches any selected word or its translations
    const isDuplicate = lowerCaseSpokenWords.some(spokenWord => {
      // Split "meo / katze" into ["meo", "katze"]
      const parts = spokenWord.split('/').map(p => p.trim());
      
      // It's a duplicate if the manual word matches the whole string OR any of the split parts
      return spokenWord === manualLower || parts.includes(manualLower);
    });

    return !isDuplicate; // Keep it only if it's NOT a duplicate
  });

  // 5. Process manual combinations input
  const manualCombosList = manualCombosInput.value
    .split(/[\n,]+/)
    .map((s) => s.trim())
    .filter((s) => s.length > 0);

  // 6. Calculate Child Age
  const currentChild = childrenStore.activeChild;
  let ageInMonths = 0;
  if (currentChild && currentChild.birthdate) {
    const birth = new Date(currentChild.birthdate);
    const now = new Date();
    ageInMonths = (now.getFullYear() - birth.getFullYear()) * 12;
    ageInMonths -= birth.getMonth();
    ageInMonths += now.getMonth();
    if (now.getDate() < birth.getDate()) ageInMonths--;
    if (ageInMonths < 0) ageInMonths = 0;
  }

  // 7. Calculate total vocabulary score
  const vocabCount = spokenWordsArray.length + uniqueManualWordsList.length;

  const payload = {
    words: spokenWordsArray,
    manualWords: uniqueManualWordsList, // Send the cleaned array without duplicates
    manualCombos: manualCombosList,
    grammar: grammarAnswers.value,
    child_age_months: ageInMonths,
    vocabulary_score: vocabCount,
  };

  try {
    isSubmitting.value = true;
    const calculatedResult = await store.submitAssessment(payload);
    finalResult.value = calculatedResult;
    showResults.value = true;
    window.scrollTo(0, 0);
  } catch (e) {
    isSubmitting.value = false;
    console.error(e);
    alert(`Fehler beim Speichern.`);
  }
}

/**
 * Provides safe fallback norm thresholds for rendering the results chart if the backend fails to provide them.
 * @param {Object} result - The result object returned by the assessment submission.
 * @returns {{minTotal:number, minGrammar:number}}
 */
function getSafeNorms(result) {
  if (result.norms && result.norms.minTotal) return result.norms;
  const age = result.childAge;
  if (result.testType === "SBE-2")
    return { minTotal: age <= 22 ? 13 : 19, minGrammar: 0 };
  if (result.testType === "SBE-3")
    return {
      minTotal: age <= 34 ? 119 : age <= 37 ? 123 : 142,
      minGrammar: age <= 34 ? 10 : age <= 37 ? 11 : 12,
    };
  return { minTotal: 0, minGrammar: 0 };
}

/**
 * Exits the completed test and returns the user to the assessments overview.
 * @returns {void}
 */
function exitTest() {
  router.push(localePath("/progress/assessments"));
}

/**
 * Resolves the appropriate CSS class for a grammar answer badge based on the rarity/correctness of the answer.
 * @param {string} questionId - The ID of the grammar question.
 * @param {string|boolean|undefined} answer - The user's submitted answer.
 * @returns {string} The CSS class name.
 */
function getEvaluationClass(questionId, answer) {
  if (!finalResult.value || !finalResult.value.grammarStats) return "";
  if (answer !== "noch nicht") return "eval-success";
  const stat = finalResult.value.grammarStats[questionId];
  if (stat && stat["noch nicht"] < 15) return "eval-danger";
  return "eval-warning";
}

/**
 * Returns a CSS utility class for text or icon colors based on the overall assessment status.
 * @param {string} status - The result status string (e.g., 'RISK', 'EXCELLENT').
 * @param {boolean} [isText=false] - True to return a text color class, false for an icon color class.
 * @returns {string} The CSS class name.
 */
function getStatusColorClass(status, isText = false) {
  if (status === "RISK") return isText ? "text-risk" : "icon-risk";
  if (status === "LOWER_NORM") return isText ? "text-warn" : "icon-warn";
  if (status === "EXCELLENT") return isText ? "text-star" : "icon-star";
  return isText ? "text-ok" : "icon-ok";
}

/**
 * Returns a compact visual symbol representing the final assessment status.
 * @param {string} status - The result status string.
 * @returns {string} A single character symbol.
 */
function getStatusIcon(status) {
  if (status === "RISK") return "!";
  if (status === "LOWER_NORM") return "~";
  if (status === "EXCELLENT") return "★";
  return "✓";
}
</script>

<style lang="scss" scoped>
@use "~/assets/css/progress.scss";
.page-container {
  display: flex;
  flex-direction: column;
}

/* HEADER */
.test-header {
  max-width: 50rem;
  margin: 0 auto 0.5rem auto;
  text-align: center;
  width: 100%;
}

.test-title {
  font-size: 1.6rem;
  color: var(--primary-blue);
  font-weight: 700;
  margin-bottom: 1.5rem;
  margin-top: 0.5rem;
}

.progress-wrapper {
  background: white;
  padding: 1rem;
  border-radius: 1rem;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.02);
}

.progress-bar {
  height: 0.5rem;
  background: #e2e8f0;
  border-radius: 10px;
  overflow: hidden;
  margin-bottom: 5px;
  .fill {
    height: 100%;
    background: var(--primary-blue);
    transition: width 0.3s ease;
    border-radius: 10px;
  }
}

.step-text {
  font-size: 0.85rem;
  color: var(--text-grey);
  text-align: right;
  margin: 0;
}

/* CONTENT AREA */
.test-content {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* SECTIONS */
.word-section,
.manual-section,
.grammar-intro-section,
.grammar-section,
.results-section {
  width: 100%;
  max-width: 50rem;
}

.instruction {
  text-align: center;
  margin-bottom: 1.5rem;
  color: var(--text-main);
  font-weight: 600;
  font-size: 1.1rem;
}

/* WORD GRID */
.word-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.word-chip {
  background: var(--white);
  border: 2px solid transparent;
  border-radius: 16px;
  padding: 1rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.03);
  font-weight: 500;
  color: var(--text-main);

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.05);
  }

  &.selected {
    background: var(--primary-blue);
    color: white;
    border-color: var(--primary-blue);
    .checkbox-circle {
      background: white;
      border-color: white;
      color: var(--primary-blue);
    }
  }

  .checkbox-circle {
    width: 1.5rem;
    height: 1.5rem;
    border-radius: 50%;
    border: 2px solid #cbd5e1;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #f8fafc;
    transition: all 0.2s;
  }

  .check-icon {
    width: 1rem;
    height: 1rem;
    stroke-width: 3px;
  }
}

/* INPUT CARDS */
.input-card,
.finish-card {
  background: var(--white);
  border-radius: var(--radius);
  padding: 2rem;
  box-shadow: var(--shadow-soft);
  label {
    display: block;
    font-weight: 600;
    margin-bottom: 0.8rem;
    color: var(--text-main);
  }
}

.text-input {
  width: 100%;
  border: 2px solid #e2e8f0;
  border-radius: var(--radius-card-half);
  padding: 1rem;
  font-family: inherit;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.2s;
  &:focus {
    border-color: var(--primary-blue);
  }
}

.finish-card {
  text-align: center;
}
.icon-wrapper {
  font-size: 3rem;
  margin-bottom: 1rem;
}

/* GRAMMAR */
.grammar-card {
  background: var(--white);
  border-radius: var(--radius);
  padding: 1.5rem;
  margin-bottom: 1rem;
  box-shadow: var(--shadow);
}

.intro-card {
  text-align: center;
}

/* Question text spacing */
.q-text {
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 2rem;
  color: var(--text);
  line-height: 1.4;
}

.q-label {
  font-weight: 600;
  margin-bottom: 1rem;
  font-size: 1.05rem;
}

.options-row {
  display: flex;
  gap: 1rem;
  justify-content: center;
}
.options-col {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
}

.option-btn {
  flex: 1;
  padding: 0.8rem 1.5rem;
  border: 2px solid #e2e8f0;
  background: white;
  border-radius: 12px;
  font-weight: 600;
  color: var(--text-grey);
  cursor: pointer;
  transition: all 0.2s;

  &:hover {
    border-color: var(--primary-blue);
    color: var(--primary-blue);
  }
  &.active {
    background: var(--primary-blue);
    color: white;
    border-color: var(--primary-blue);
  }
}

.option-block {
  width: 100%;
  text-align: left;
  padding: 1rem;
  border: 2px solid #e2e8f0;
  border-radius: 12px;
  background: white;
  font-weight: 500;
  cursor: pointer;
  &:hover {
    border-color: var(--primary-blue);
  }
  &.active {
    border-color: var(--primary-blue);
    background: #eff6ff;
    color: var(--primary-blue);
  }
}

/* RESULTS */
.result-header {
  text-align: center;
  margin-bottom: 2rem;
}
.status-badge-container {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  margin: 1rem 0;
}

.age-info {
  margin-top: 0.3rem;
}

.text-ok {
  color: #10b981;
}
.text-warn {
  color: #f59e0b;
}
.text-risk {
  color: #ef4444;
}

.score-card {
  background: var(--white);
  border-radius: var(--radius);
  padding: 1.5rem;
  box-shadow: var(--shadow);
  margin-bottom: 2rem;
}

.range-val{
  min-width:48px;
  text-align: right;
}

/* Updated Headers */
.clean-heading {
    margin-top: 0;
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--primary-blue);
  margin-bottom: 1rem;
}

.achieved-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
  font-weight: 700;
  font-size: 1.1rem;
  color: var(--text);
}

.comparison-sub {
  font-size: 0.85rem;
  color: #64748b;
  margin-bottom: 1rem;
}

.norm-list {
  display: flex;
  flex-direction: column;
}

.clean-norm-row {
  display: flex;
  justify-content: space-between;
  padding: 12px;
  gap: 1.5rem;
  background: transparent;
  color: #64748b;
  font-size: 0.95rem;
  border-radius: 8px;

  &.active {
    font-weight: 700;
    color: #7f1d1d;
    background: #fef2f2;
  }

  &.excellent.active {
    background: #f3e8ff;
    color: #6b21a8;
  }
  &.upper-norm.active {
    background: #ecfdf5;
    color: #047857;
  }
  &.middle-norm.active {
    background: #ecfdf5;
    color: #047857;
  }
  &.lower-norm.active {
    background: #fffbeb;
    color: #b45309;
  }
  &.risk.active {
    background: #fef2f2;
    color: #b91c1c;
  }
}

.mt-large {
  margin-top: 2rem;
}
.g-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
  font-weight: 600;
}
.user-answer {
  font-size: 0.9rem;
  padding: 2px 8px;
  border-radius: 6px;
  background: #f1f5f9;
}
.eval-success {
  color: #10b981;
  background: #ecfdf5;
}
.eval-warning {
  color: #f59e0b;
  background: #fffbeb;
}
.eval-danger {
  color: #ef4444;
  background: #fef2f2;
}

.g-stat-text {
  font-size: 0.85rem;
  color: #64748b;
  margin-bottom: 1.5rem;
}
.g-context {
  margin-top: 4px;
  font-style: italic;
}
.g-context .warn {
  color: #f59e0b;
}
.g-context .success {
  color: #10b981;
}

.result-info {
  text-align: center;
  color: var(--text-grey);
  font-size: 0.95rem;
  line-height: 1.5;
  padding: 0 1rem;
  p {
    margin-bottom: 0.5rem;
  }
  strong {
    color: var(--text);
  }
}

/* FOOTER */
.footer-controls {
  margin-top: 2rem;
  width: 100%;
  display: flex;
  justify-content: center;
  padding-bottom: 1rem;
}

.action-btn {
  width: 100%;
  max-width: 400px;
  padding: 1rem;
  border-radius: 14px;
  border: none;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  color: white;
  transition: opacity 0.2s;

  &.primary-blue {
    background: var(--primary-blue);
  }
  &.success {
    background: var(--primary-dark);
  }
  &:disabled {
    background: #cbd5e1;
    cursor: not-allowed;
  }
}

@media (max-width: 37.5rem) {
  .word-grid {
    gap: 8px;
  }
  .word-chip {
    padding: 0.8rem;
    font-size: 0.9rem;
  }
}
</style>
