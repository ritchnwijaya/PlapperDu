<template>
  <div class="tutorial-start-page">
     </div>
</template>

<script setup>
import { onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useTutorialStore } from '~/stores/tutorialStore';
import { useLocalePath } from '#imports';

const store = useTutorialStore();
const router = useRouter();
const localePath = useLocalePath();

onMounted(async () => {
    // 1. Safety Timeout: If data takes too long (>2s), skip to dashboard
    const safetyTimer = setTimeout(() => {
        router.push(localePath('/dashboard'));
    }, 2000);

    // 2. Initialize (FIXED FUNCTION NAME)
    await store.initTutorial(); // Was 'store.init()' which caused the error
    clearTimeout(safetyTimer);

    // 3. Start Onboarding Group
    // We force this ('true') because if they land here, they usually WANT to see it.
    // Or leave false if you want strict "once only" behavior.
    store.startGroup('onboarding', true);

    // 4. Safety Check: If for some reason it didn't start, go to dashboard
    if (!store.isActive) {
        router.push(localePath('/dashboard'));
    }
});
</script>

<style scoped>
.tutorial-start-page {
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    background-color: #F5F7FA;
    flex-direction: column;
}

.loading-state p {
    margin-top: 1rem;
    color: #64748B;
    font-weight: 600;
}

.spinner {
    width: 40px; 
    height: 40px; 
    border: 4px solid #E2E8F0; 
    border-top: 4px solid #4B72CF; 
    border-radius: 50%; 
    animation: spin 1s linear infinite;
}

@keyframes spin { 
    0% { transform: rotate(0deg); } 
    100% { transform: rotate(360deg); } 
}
</style>