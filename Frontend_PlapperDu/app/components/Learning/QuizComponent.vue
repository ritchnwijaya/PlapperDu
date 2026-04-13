<template>
  <div class="quiz-component-wrapper">
    <div v-if="!quizStarted" class="intro-view">
      <div class="quiz-bordered-box sticky-footer-layout">
        <div class="content-grow">
          <div class="intro-desc" v-if="step.step_type === 'KNOWLEDGE'">
            <p class="left">
              {{ $t("modules.welcomeTo") }}
              <strong>{{ $t("modules.Knowledge") }}</strong>
              {{ $t("modules.theModule") }}
              <strong>{{ moduleTitle }} : {{ step.step_title }}</strong>
            </p>
            <br />
            <p>{{ $t("modules.welcomeCheck") }}</p>
            <br />
            <p>{{ $t("modules.goodLuck") }}</p>
          </div>
          <div class="intro-desc" v-else="step.step_type === 'QUIZ'">
            <p class="left">
              {{ $t("modules.welcomeTo") }}
              <strong>{{ $t("modules.Quiz") }}</strong>
              {{ $t("modules.theModule") }}
              <strong>{{ moduleTitle }} : {{ step.step_title }}</strong>
            </p>
            <br />
            <p>{{ $t("modules.welcomeQuiz") }}</p>
          </div>
        </div>

        <div class="intro-action bottom-spacer">
          <button class="primary-btn" @click="startQuiz">
            {{ $t("modules.startQuiz") }}
          </button>
        </div>
      </div>
    </div>

    <div v-else-if="currentQuestion" class="question-view">
      <div class="quiz-bordered-box sticky-footer-layout">
        <div class="content-grow">
          <div class="quiz-header-stack">
            <div class="back-row">
              <button class="back-link" @click="goBackOneStep">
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
                {{ $t("modules.back") }}
              </button>
            </div>
            <div class="progress-row">
              <span class="progress-text">
                {{
                  $t("modules.questionProgress", {
                    current: currentQuestionIndex,
                    total: totalQuestions,
                  })
                }}
              </span>
            </div>
          </div>

          <h3 class="question-text">{{ currentQuestion.question_text }}</h3>

          <div
            v-if="currentQuestion.question_video_url"
            class="question-video-wrapper"
          >
            <video
              :src="currentQuestion.question_video_url"
              controls
              playsinline
              preload="metadata"
              class="main-video"
            >
              Your browser does not support the video tag.
            </video>
          </div>

          <div class="options-container">
            <div
              v-if="currentQuestion.video_option_a_url"
              class="video-options-grid"
            >
              <div
                v-for="(videoUrl, key) in {
                  A: currentQuestion.video_option_a_url,
                  B: currentQuestion.video_option_b_url,
                  C: currentQuestion.video_option_c_url,
                  D: currentQuestion.video_option_d_url,
                }"
                :key="key"
                class="video-option-card"
                :class="{
                  selected: selectedAnswer === key,
                  correct:
                    answerSubmitted && key === currentQuestion.correct_answer,
                  wrong:
                    answerSubmitted &&
                    selectedAnswer === key &&
                    key !== currentQuestion.correct_answer,
                  disabled:
                    answerSubmitted &&
                    key !== selectedAnswer &&
                    key !== currentQuestion.correct_answer,
                }"
                @click="!answerSubmitted && selectOption(key)"
              >
                <video
                  :src="videoUrl"
                  class="option-video"
                  controls
                  playsinline
                  preload="metadata"
                ></video>
                <div class="option-badge">{{ key }}</div>
              </div>
            </div>

            <div v-else class="text-options-list">
              <button
                v-for="(text, key) in getAvailableOptions(currentQuestion)"
                :key="key"
                class="option-btn"
                :class="{
                  selected: selectedAnswer === key,
                  correct:
                    answerSubmitted && key === currentQuestion.correct_answer,
                  wrong:
                    answerSubmitted &&
                    selectedAnswer === key &&
                    key !== currentQuestion.correct_answer,
                  disabled: answerSubmitted,
                }"
                @click="!answerSubmitted && selectOption(key)"
              >
                <span class="opt-letter">{{ key }}:</span>
                <span>{{ text }}</span>
              </button>
            </div>
          </div>
        </div>

        <div class="footer-action bottom-spacer">
          <div v-if="!answerSubmitted">
            <button
              class="primary-btn"
              :disabled="!selectedAnswer"
              @click="checkAnswer"
              :style="{
                opacity: selectedAnswer ? 1 : 0.5,
                cursor: selectedAnswer ? 'pointer' : 'default',
              }"
            >
              {{ $t("modules.check") || "Überprüfen" }}
            </button>
          </div>

          <div v-else>
            <div
              class="feedback-msg"
              :class="{ 'is-correct': isCorrect, 'is-wrong': !isCorrect }"
            >
              <span v-if="isCorrect">✅ {{ $t("modules.correct") }}</span>
              <span v-else>
                ❌ {{ $t("modules.incorrect") }} <br /><small
                  >{{ $t("modules.correctAnswer") }}
                  {{ currentQuestion.correct_answer }}</small
                >
              </span>
            </div>

            <button class="primary-btn next-btn" @click="goToNextQuestion">
              {{
                currentQuestionIndex < totalQuestions
                  ? $t("modules.next")
                  : $t("modules.summary")
              }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="summary-view">
      <div class="quiz-bordered-box sticky-footer-layout">
        <div class="content-grow">
          <h2 class="summary-title">{{ $t("modules.summary") }}</h2>

          <div class="summary-list">
            <div
              v-for="(item, idx) in quizHistory"
              :key="idx"
              class="summary-card"
            >
              <div class="summary-q-text">
                <strong
                  >{{ idx + 1 }}. {{ item.question.question_text }}</strong
                >
              </div>

              <div class="summary-details">
                <div
                  class="summary-row"
                  :class="item.isCorrect ? 'text-green' : 'text-red'"
                >
                  <span class="icon">{{ item.isCorrect ? "✅" : "❌" }}</span>
                  <span
                    >{{ $t("modules.yourAnswer") }}:
                    <strong>{{
                      getOptionText(item.question, item.selectedAnswer)
                    }}</strong></span
                  >
                </div>
                <div v-if="!item.isCorrect" class="summary-row text-green">
                  <span class="icon">💡</span>
                  <span
                    >{{ $t("modules.correctAnswer") }}:
                    <strong>{{
                      getOptionText(item.question, item.question.correct_answer)
                    }}</strong></span
                  >
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="summary-action bottom-spacer">
          <button class="primary-btn" @click="finishQuiz">
            {{ $t("modules.finishModule") }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue";

const props = defineProps({
  step: { type: Object, required: true },
  moduleTitle: { type: String, default: "" },
});
const emit = defineEmits(["answered"]);

// State
const quizStarted = ref(false);
const currentQuestionIndex = ref(0);
const answerSubmitted = ref(false);
const isCorrect = ref(false);
const selectedAnswer = ref(null);
const quizHistory = ref([]);

const questions = computed(() => props.step.questions || []);
const totalQuestions = computed(() => questions.value.length);

const currentQuestion = computed(() => {
  if (
    currentQuestionIndex.value === 0 ||
    currentQuestionIndex.value > totalQuestions.value
  ) {
    return null;
  }
  return questions.value[currentQuestionIndex.value - 1];
});

// --- ACTIONS ---

function startQuiz() {
  quizStarted.value = true;
  currentQuestionIndex.value = 1;
  quizHistory.value = [];
  resetState();
}

// 1. SELECT PHASE
function selectOption(key) {
  if (answerSubmitted.value) return;
  selectedAnswer.value = key;
}

// 2. CHECK PHASE
function checkAnswer() {
  if (!selectedAnswer.value) return;

  answerSubmitted.value = true;

  const correct = currentQuestion.value.correct_answer;
  const correctBool = selectedAnswer.value === correct;
  isCorrect.value = correctBool;

  const historyIndex = currentQuestionIndex.value - 1;
  quizHistory.value[historyIndex] = {
    question: currentQuestion.value,
    selectedAnswer: selectedAnswer.value,
    isCorrect: correctBool,
  };
}

// 3. NEXT PHASE
function goToNextQuestion() {
  const nextIndex = currentQuestionIndex.value + 1;
  currentQuestionIndex.value = nextIndex;
  resetState();
}

function goBackOneStep() {
  if (currentQuestionIndex.value === 1) {
    quizStarted.value = false;
    currentQuestionIndex.value = 0;
  } else {
    currentQuestionIndex.value--;
  }
  resetState();
}

function resetState() {
  answerSubmitted.value = false;
  selectedAnswer.value = null;
  isCorrect.value = false;
}

function finishQuiz() {
  emit("answered");
}

// --- HELPERS ---

function getAvailableOptions(q) {
  const opts = {};
  if (q.option_a) opts.A = q.option_a;
  if (q.option_b) opts.B = q.option_b;
  if (q.option_c) opts.C = q.option_c;
  if (q.option_d) opts.D = q.option_d;
  return opts;
}

function getOptionText(q, key) {
  if (!key) return "-";
  if (q.video_option_a_url) return `Option ${key}`;
  const map = { A: q.option_a, B: q.option_b, C: q.option_c, D: q.option_d };
  return `${key}: ${map[key] || ""}`;
}
</script>

<style scoped lang="scss">
@use "~/assets/css/content.scss";
.quiz-component-wrapper {
  width: 100%;
}

/* --- QUESTION VIEW STYLES --- */
.quiz-header-stack {
  display: flex;
  flex-direction: column;
  margin-bottom: 1rem;
  .back-row {
    display: flex;
    justify-content: flex-start;
    margin-bottom: 0.5rem;
  }
  .progress-row {
    display: flex;
    justify-content: center;
  }
}

.question-text {
  text-align: center;
  font-size: 1rem;
  font-weight: 700;
  margin-bottom: 2rem;
}

/* Video Wrapper Styles */
.question-video-wrapper {
  margin: 1rem 0;
  text-align: center;
  background-color: #000;
  border-radius: 0.5rem;
  overflow: hidden;
  max-width: 100%;
}

.main-video {
  width: 100%;
  max-height: 25rem;
  object-fit: contain;
  display: block;
}

.text-options-list {
  display: flex;
  flex-direction: column;
  gap: 1.2rem;
}

/* --- OPTION BUTTON STYLING (MINIMALIST) --- */
.option-btn {
  display: flex;
  align-items: center;
  width: 100%;
  padding: 1.5rem 2rem;
  font-size: 0.9rem;
  background: var(--white);
  border: 2px solid #e0e0e0;
  border-radius: 50px;
  cursor: pointer;
  transition: background-color 0.1s ease, border-color 0.1s ease,
    color 0.1s ease;
  color: #333;
  text-align: left;

  .opt-letter {
    font-weight: 800;
    margin-right: 1rem;
    color: #000;
  }

  &:hover:not(.disabled) {
    border-color: var(--brand-blue);
    background-color: var(--bg-primary-blue);
    /* Removed transform: translateY */
  }

  &:active:not(.disabled) {
    background-color: var(--bg-primary-blue);
  }

  &.selected {
    border-color: var(--brand-blue);
    background-color: var(--bg-primary-blue);
    color: var(--brand-blue-dark);
    font-weight: 600;
  }

  &.correct {
    border-color: #4caf50;
    background-color: #e8f5e9;
    color: #2e7d32;
  }

  &.wrong {
    border-color: #d32f2f;
    background-color: #ffebee;
    color: #c62828;
  }

  &.disabled {
    cursor: default;
    opacity: 0.6;
  }
}

/* Footer Action area */
.feedback-msg {
  margin-bottom: 1.5rem;
  font-weight: bold;
  font-size: 0.9rem;
  &.is-correct {
    color: #4caf50;
  }
  &.is-wrong {
    color: #d32f2f;
  }
  small {
    display: block;
    margin-top: 0.5rem;
    color: var(--text-grey-dark);
    font-weight: normal;
  }
}

/* --- SUMMARY VIEW --- */
.summary-view {
  width: 100%;
}

.summary-title {
  text-align: left;
  font-size: 1.1rem;
}
.summary-list {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  margin-bottom: 1rem;
}

.summary-card {
  border-radius: var(--radius-card);
  padding: 1.5rem;
  border: 1px solid #eee;
  box-shadow: var(--shadow-soft)
}

.summary-q-text {
  margin-bottom: 1rem;
  font-size: 0.9rem;
}
.summary-details {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  font-size: 0.9rem;
}
.summary-row {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}
.text-green {
  color: #2e7d32;
}
.text-red {
  color: #c62828;
}

/* Video Grid Styles */
.video-options-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.video-option-card {
  position: relative;
  border: 3px solid #eee;
  border-radius: var(--radius-card-half);
  overflow: hidden;
  cursor: pointer;

  /* Minimalist transition */
  transition: border-color 0.1s ease;

  video {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
  .option-badge {
    position: absolute;
    top: 5px;
    left: 5px;
    background: rgba(0, 0, 0, 0.7);
    color: white;
    padding: 2px 8px;
    border-radius: 4px;
    font-weight: bold;
  }

  &:hover:not(.disabled) {
    border-color: var(--brand-blue-hover);
  }

  &.selected {
    border-color: var(--brand-blue-dark);
  }
  &.correct {
    border-color: #4caf50;
  }
  &.wrong {
    border-color: #d32f2f;
  }
  &.disabled {
    opacity: 0.5;
  }
}

@media (min-width: 37.5rem) {
  .quiz-bordered-box {
    padding: 0 2rem;
  }
  .intro-desc {
    text-align: justify;
  }
  .question-text {
    font-size: 1.4rem;
  }
  .quiz-header-stack{
    margin-bottom: 2rem;
  }
  .summary-title {
    font-size: 1.4rem;
  }
  .option-btn{
    font-size: 1.1rem;
  }
}
</style>
