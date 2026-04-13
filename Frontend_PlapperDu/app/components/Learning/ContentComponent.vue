<template>
  <div class="content-component-wrapper">
    <div v-if="!contentStarted" class="intro-view">
      <div class="learning-bordered-box sticky-footer-layout">
        <div class="content-grow">
          <div class="intro-desc">
            <p class="left" v-if="step.step_type === 'CONTENT'">
              {{ $t("modules.welcomeTo") }}
              <strong>{{ $t("modules.Content") }}</strong>
              {{ $t("modules.theModule") }}
              <strong>{{ moduleTitle }} : {{ step.step_title }}</strong>
            </p>
            <br />
            <p>{{ $t("modules.welcomeContent") }}</p>
            <br />
            <p>{{ $t("modules.glContent") }}</p>
          </div>
        </div>

        <div class="intro-action bottom-spacer">
          <button class="primary-btn" @click="startContent">
            {{ $t("modules.startContent") }}
          </button>
        </div>
      </div>
    </div>

    <div v-else-if="!contentFinished" class="content-view">
      <div class="learning-bordered-box sticky-footer-layout">
        <div class="content-grow">
          <div class="header-stack">
            <div class="back-row">
              <button class="back-link" @click="goBackToIntro">
                  <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                  </svg>
                  {{ $t('modules.back')}}
              </button>
            </div>
          </div>

          <div class="blocks-list">
            <div
              v-for="block in step.blocks"
              :key="block.id"
              class="content-block-item"
            >
              <p v-if="block.block_type === 'text'" class="content-text">
                {{ block.text }}
              </p>

              <div
                v-else-if="block.block_type === 'milestone'"
                class="milestone-wrapper"
              >
                <div
                  class="milestone-card"
                  :class="{
                    'is-expanded': expandedMilestones.includes(block.id),
                  }"
                  @click="toggleMilestone(block.id)"
                >
                  <div class="milestone-header">
                    <strong>{{ block.text }}</strong>
                    <span class="plus-icon">{{
                      expandedMilestones.includes(block.id) ? "−" : "+"
                    }}</span>
                  </div>
                  <div
                    v-if="expandedMilestones.includes(block.id)"
                    class="milestone-body"
                  >
                    <p>{{ block.extra_info }}</p>
                  </div>
                </div>
              </div>

              <div
                v-else-if="block.block_type === 'image'"
                class="media-wrapper"
              >
                <img
                  v-if="block.file_url"
                  :src="block.file_url"
                  class="responsive-media"
                  alt="Lerninhalt Bild"
                />
              </div>

              <div
                v-else-if="block.block_type === 'audio'"
                class="media-wrapper audio-wrapper"
              >
                <audio
                  v-if="block.file_url"
                  controls
                  :src="block.file_url"
                  class="responsive-audio"
                ></audio>
              </div>

              <div
                v-else-if="block.block_type === 'video'"
                class="media-wrapper"
              >
                <video
                  v-if="block.file_url"
                  controls
                  :src="block.file_url"
                  class="responsive-media"
                  playsinline
                ></video>
              </div>
            </div>
          </div>
        </div>
        <div class="footer-action bottom-spacer">
          <button class="primary-btn" @click="$emit('done')">
             {{ isLastStep ? $t('modules.finishModule') : $t('modules.continue') }}
          </button>
        </div>
      </div>
    </div>

    <div v-else class="outro-view">
      <div class="learning-bordered-box sticky-footer-layout">
        <div class="content-grow centered-content">
          <div class="completion-icon">🎉</div>
          <h2 class="summary-title">{{ $t("modules.contentFinished") }}</h2>
          <p class="summary-desc">{{ $t("modules.contentFinishedMsg") }}</p>
        </div>
        <div class="footer-action bottom-spacer">
          <button class="primary-btn" @click="$emit('done')">
            {{ $t("modules.finishModule") }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";

const props = defineProps({
  step: Object,
  moduleTitle: String,
  isLastStep: {
    type: Boolean,
    default: false
  }
});

const emit = defineEmits(["done"]);

// STATE
const contentStarted = ref(false);
const contentFinished = ref(false);
const expandedMilestones = ref([]);

// ACTIONS
function startContent() {
  contentStarted.value = true;
  contentFinished.value = false;
  // Scroll to top when starting content
  window.scrollTo(0, 0);
}

function finishContent() {
  contentFinished.value = true;
}

function goBackToIntro() {
  contentStarted.value = false;
  contentFinished.value = false;
}

function toggleMilestone(id) {
  if (expandedMilestones.value.includes(id)) {
    expandedMilestones.value = expandedMilestones.value.filter(
      (itemId) => itemId !== id
    );
  } else {
    expandedMilestones.value.push(id);
  }
}
</script>

<style scoped lang="scss">
@use "~/assets/css/content.scss";
.content-component-wrapper {
  width: 100%;
}

/* --- LAYOUT UTILITIES --- */

.centered-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  min-height: 40vh;
}

/* --- CONTENT BLOCKS --- */
.step-main-title {
  font-size: 1.4rem;
  text-align: center;
  margin-bottom: 2rem;
  font-weight: 800;
  color: var(--text-main);
  line-height: 1.3;
}

/* Milestone (Accordion) */
.milestone-card {
  margin-bottom: 0.5rem;
  background-color: var(--white);
  overflow: hidden;
  cursor: pointer;
  border: 1px solid var(--brand-blue-dark);
  border-radius: 12px;

  .milestone-header {
    padding: 1rem 1.2rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background-color: var(--bg-primary-blue);

    strong {
      color: var(--text-main);
      font-size: 1.1rem;
    }
    .plus-icon {
      color: var(--brand-blue-dark);
      font-size: 1.5rem;
      font-weight: bold;
      line-height: 1;
    }
  }

  &.is-expanded {
    border-color: var(--brand-blue-dark);
    .milestone-header {
      background-color: var(--brand-blue-disabled);
    }
  }

  .milestone-body {
    padding: 1.2rem;
    background-color: var(--white);
    border-top: 1px dashed var(--brand-blue);
    p {
      margin: 0;
      color: var(--text-grey-dark);
      white-space: pre-line;
      word-wrap: break-word;
    }
  }
}

/* --- OUTRO --- */
.completion-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}
.summary-title {
  font-size: 2rem;
  margin-bottom: 1rem;
  color: var(--brand-blue);
}
.summary-desc {
  color: var(--text-grey-dark);
  font-size: 1.1rem;
}
</style>
