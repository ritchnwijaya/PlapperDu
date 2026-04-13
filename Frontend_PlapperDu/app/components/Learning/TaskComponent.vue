<template>
  <div class="task-component-wrapper">
    
    <div class="task-bordered-box sticky-footer-layout">
      
      <div class="content-grow">
        <div class="intro-desc" v-if="step.step_type === 'TASK'">
            <p class="left" >
              {{ $t('modules.welcomeTo') }} <strong>{{ $t('modules.Task') }}</strong> {{  $t('modules.theModule') }} 
              <strong>{{ moduleTitle }} : {{ step.step_title }}</strong>
            </p>
            <br>
            <p class="task-instructions-text" v-if="step.task_details">
              {{ step.task_details.intro }}
            </p>
            <p v-else>
              {{ $t('modules.welcomeTask') }}
            </p>
          </div>

          <div class="blocks-list">
          <div v-for="block in step.blocks" :key="block.id" class="content-block-item">
            
            <p v-if="block.block_type === 'text'" class="content-text">
              {{ block.text }}
            </p>

            <div v-else-if="block.block_type === 'image'" class="media-wrapper">
              <img 
                v-if="block.file_url" 
                :src="block.file_url" 
                class="responsive-media" 
                alt="Aufgabe Bild" 
              />
            </div>

            <div v-else-if="block.block_type === 'video'" class="media-wrapper">
              <video 
                v-if="block.file_url" 
                controls 
                :src="block.file_url" 
                class="responsive-media" 
                playsinline
              ></video>
            </div>

            <div v-else-if="block.block_type === 'audio'" class="media-wrapper audio-wrapper">
              <audio v-if="block.file_url" controls :src="block.file_url" class="responsive-audio"></audio>
            </div>

          </div>
        </div>

<!--         <div v-if="step.task_instructions" class="instructions-container">
          <h4 class="instructions-label">{{ $t("modules.taskInstructions") }}:</h4>
          <p class="task-instructions-text">
            {{ step.task_instructions }}
          </p>
        </div> -->

        <div v-if="step.task_sections && step.task_sections.length" class="instructions-container">
          <div v-for="section in step.task_sections" :key="section.id" class="section-block">
            <h4 class="instructions-label">{{ section.header }}</h4>
            <p class="task-instructions-text">{{ section.body }}</p>
          </div>
        </div>

        

      </div>

      <div class="footer-action bottom-spacer">
        <button class="primary-btn" @click="$emit('completed')">
          {{ $t("modules.finishTask") }}
        </button>
      </div>

    </div>

  </div>
</template>

<script setup>
import { useRouter } from 'vue-router';

const props = defineProps({
  step: {
    type: Object,
    required: true
  }
});

const emit = defineEmits(['completed']);
const router = useRouter();

function goBack() {
  router.back();
}
</script>

<style scoped lang="scss">
  @use "~/assets/css/content.scss";
.task-component-wrapper {
  width: 100%;
}


/* --- INSTRUCTIONS CONTENT --- */
.instructions-container {
  padding: 1rem;
  text-align: left;
}

.instructions-label {
  margin: 0 0 0.5rem 0;
  font-size: 0.9rem;
  text-transform: uppercase;
  color: var(--brand-blue);
  font-weight: 700;
  letter-spacing: 0.05em;
}

.task-instructions-text {
  padding: 0.5rem;
  font-size: 0.9rem;
  line-height: 1.6;
  color: var(--text-grey-dark);
  text-align: justify;
  white-space: pre-line; 
  word-wrap: break-word;
  margin: 0;
}


@media (min-width: 37.5rem) {

.intro-desc{
  text-align: justify;
}
.task-instructions-text {
  font-size: 1.1rem;
}

}

</style>