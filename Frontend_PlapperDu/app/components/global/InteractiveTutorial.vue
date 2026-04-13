<template>
  <div> 
    
    <div 
        v-if="tutorialStore.isActive && showOverlay && !waitingForUserAction && hasMessages" 
        class="tutorial-layer"
    >
        <transition name="pop">
            <div class="tutorial-card-centered">
                <button 
                    v-if="!isLastStep" 
                    class="btn-skip-corner" 
                    @click="skipTutorial"
                >
                    {{ locale === 'de' ? 'Überspringen' : 'Skip' }}
                </button>

                <div class="card-header">
                    <div class="avatar-circle">
                        <div v-if="getHeaderIcon !== 'wave'" class="project-icon" :class="getHeaderIcon + '-icon'"></div>
                        <span v-else style="font-size: 1.8rem;">👋</span>
                    </div>
                </div>

                <div class="chat-content">
                    <div v-for="msg in visibleMessages" :key="msg.id" class="message-row">
                        <span v-html="getLocText(msg.content, msg.content_en)"></span>
                    </div>
                </div>

                <div class="card-footer">
                    <button class="btn-primary" @click="onNextClick">
                        {{ isLastStep 
                            ? (locale === 'de' ? 'Los geht\'s!' : 'Let\'s go!') 
                            : (locale === 'de' ? 'Weiter' : 'Next') 
                        }}
                    </button>
                </div>
            </div>
        </transition>
    </div>

    <Teleport to="body">
        <transition name="fade">
            <div 
                v-if="tutorialStore.isActive && waitingForUserAction && activeTargetId" 
                class="floating-hint-wrapper"
                :class="{ 'is-visible': isHintVisible, 'arrow-up': arrowDirection === 'up' }"
                :style="hintPositionStyle"
            >
                <div class="floating-hint-bubble">
                    <span class="hint-text">
                        {{ 
                           getLocText(
                             tutorialStore.currentScreen?.action_hint, 
                             tutorialStore.currentScreen?.action_hint_en
                           ) || (locale === 'de' ? 'Klicke hier' : 'Click here')
                        }}
                    </span>
                    
                    <div class="icon-box">
                        <svg v-if="arrowDirection === 'up'" xmlns="http://www.w3.org/2000/svg" class="hint-svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 10l7-7m0 0l7 7m-7-7v18" />
                        </svg>
                        <svg v-else xmlns="http://www.w3.org/2000/svg" class="hint-svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 14l-7 7m0 0l-7-7m7 7V3" />
                        </svg>
                    </div>
                </div>
            </div>
        </transition>
    </Teleport>

  </div>
</template>

<script setup>
import { ref, computed, watch, onUnmounted, nextTick } from 'vue';
import { useRoute, useRouter } from 'vue-router'; 
import { useTutorialStore } from '~/stores/tutorialStore';
import { useLocalePath } from '#imports';
import { useI18n } from 'vue-i18n'; 

const tutorialStore = useTutorialStore();
const route = useRoute();
const router = useRouter(); 
const localePath = useLocalePath();
const { locale } = useI18n(); 

const showOverlay = ref(false);
const visibleMessages = ref([]);

// STATE
const hintPosition = ref({ top: 0, left: 0 });
const arrowDirection = ref('down'); 
const isHintVisible = ref(false);
const activeTargetId = ref(null); 
const waitingForUserAction = ref(false); 

// Getters
const getHeaderIcon = computed(() => tutorialStore.currentScreen?.header_icon || 'wave');
const getPreferredDirection = computed(() => tutorialStore.currentScreen?.hint_emoji || 'auto');
const isLastStep = computed(() => tutorialStore.isLastScreen);
const hasMessages = computed(() => tutorialStore.currentScreen?.messages?.length > 0);

// --- HELPER FOR TRANSLATION ---
function getLocText(deText, enText) {
    if (locale.value === 'en' && enText) {
        return enText;
    }
    return deText || '';
}

// --- WATCHERS ---

watch(
    [() => route.path, () => tutorialStore.activeQueue.length, () => tutorialStore.isActive], 
    () => { handleStateChange(); }, 
    { immediate: true } 
);

watch(
    () => tutorialStore.currentScreenIndex,
    () => {
        resetUI();
        nextTick(() => handleStateChange());
    }
);

if (import.meta.client) {
    window.addEventListener('resize', updateHintPosition);
    window.addEventListener('scroll', updateHintPosition, true);
}
onUnmounted(() => {
    if (import.meta.client) {
        window.removeEventListener('resize', updateHintPosition);
        window.removeEventListener('scroll', updateHintPosition, true);
    }
    resetUI();
});

/* --- CORE LOGIC --- */

function onNextClick() {
    const current = tutorialStore.currentScreen;
    if (current && current.target_element_id) {
        waitingForUserAction.value = true;
        highlightTarget(current.target_element_id);
    } 
    else {
        tutorialStore.advanceStep();
    }
}

async function handleStateChange() {
    if (!tutorialStore.isActive || tutorialStore.activeQueue.length === 0) {
        showOverlay.value = false;
        waitingForUserAction.value = false;
        return;
    }

    if (waitingForUserAction.value) {
        const nextIdx = tutorialStore.currentScreenIndex + 1;
        const nextScreen = tutorialStore.activeQueue[nextIdx];
        if (nextScreen && checkRouteMatch(nextScreen.route_path)) {
            tutorialStore.advanceStep(); 
            waitingForUserAction.value = false; 
        }
    }

    const current = tutorialStore.currentScreen;
    const isOnCorrectRoute = checkRouteMatch(current?.route_path);

    if (isOnCorrectRoute) {
        showOverlay.value = true;
        
        if (!waitingForUserAction.value && hasMessages.value) {
            const currentContent = current.messages.map(m => getLocText(m.content, m.content_en)).join();
            const visibleContent = visibleMessages.value.map(m => getLocText(m.content, m.content_en)).join();
            
            if (visibleContent !== currentContent) {
                playSequence(current);
            }
        } 
        else if (!hasMessages.value && current.target_element_id) {
             waitingForUserAction.value = true;
             highlightTarget(current.target_element_id);
        }
    } else {
        showOverlay.value = false;
        resetUI();
    }
}

function checkRouteMatch(targetPath) {
    if (!targetPath) return true;
    const current = route.path.replace(/\/$/, '');
    const target = targetPath.replace(/\/$/, '');
    return current === target || current.endsWith(target); 
}

function playSequence(screenData) {
    // Show all messages immediately, no loops, no delays
    visibleMessages.value = screenData.messages;
}

function skipTutorial() {
    tutorialStore.endTutorial();
    showOverlay.value = false;
    resetUI();
    router.push(localePath('/dashboard'));
}

/* --- HIGHLIGHT LOGIC --- */

function highlightTarget(elementId) {
    if (!elementId) return;
    activeTargetId.value = elementId; 
    isHintVisible.value = false; 

    setTimeout(() => {
        const el = findVisibleElement(elementId);
        if (el) {
            el.classList.add('tutorial-highlight');
            const parent = el.closest('.mobile-nav-container, nav, header, .action-grid, .sidebar');
            if(parent) parent.classList.add('tutorial-parent-boost');
            el.scrollIntoView({ behavior: 'smooth', block: 'center' });
            setTimeout(() => { updateHintPosition(); isHintVisible.value = true; }, 350);
        } else {
            hintPosition.value = { top: window.innerHeight / 2, left: window.innerWidth / 2 - 80 };
            isHintVisible.value = true;
        }
    }, 200);
}

function resetUI() {
    activeTargetId.value = null; 
    isHintVisible.value = false;
    waitingForUserAction.value = false;
    if (import.meta.client) {
        document.querySelectorAll('.tutorial-highlight').forEach(el => el.classList.remove('tutorial-highlight'));
        document.querySelectorAll('.tutorial-parent-boost').forEach(el => el.classList.remove('tutorial-parent-boost'));
    }
}

function findVisibleElement(id) {
    const all = document.querySelectorAll(`[id="${id}"]`);
    for (const el of all) {
        const style = window.getComputedStyle(el);
        if (style.display !== 'none' && style.visibility !== 'hidden' && el.offsetParent !== null) return el;
    }
    return null;
}

function updateHintPosition() {
    if (!activeTargetId.value) return;
    const targetEl = findVisibleElement(activeTargetId.value);
    if (!targetEl) return;

    const rect = targetEl.getBoundingClientRect();
    const hintWidth = 160; const hintHeight = 80; const gap = 15;
    let topPos = 0;
    
    const isAtTop = rect.top < (window.innerHeight * 0.3);
    
    if (isAtTop) {
        topPos = rect.bottom + gap;
        arrowDirection.value = 'up';
    } else {
        topPos = rect.top - hintHeight - gap;
        arrowDirection.value = 'down';
    }

    let leftPos = rect.left + (rect.width / 2) - (hintWidth / 2);
    leftPos = Math.max(10, Math.min(window.innerWidth - hintWidth - 10, leftPos));

    hintPosition.value = { top: topPos, left: leftPos };
}

const hintPositionStyle = computed(() => ({
    top: `${hintPosition.value.top}px`,
    left: `${hintPosition.value.left}px`,
}));
</script>

<style lang="scss">
/* Same styles as before */
.tutorial-highlight { position: relative; z-index: 10002 !important; background: white; border-radius: 16px; box-shadow: 0 0 0 4px #4B72CF, 0 0 30px rgba(75, 114, 207, 0.4); animation: pulse-ring 2s infinite; transform: translateY(-5px); pointer-events: auto !important; }
.tutorial-parent-boost { z-index: 10001 !important; position: relative; }
.floating-hint-wrapper { position: fixed; z-index: 2147483647 !important; pointer-events: none; opacity: 0; transition: opacity 0.3s ease-in-out; }
.floating-hint-wrapper.is-visible { opacity: 1; }
@keyframes pulse-ring { 0% { box-shadow: 0 0 0 0px rgba(75, 114, 207, 0.7); } 100% { box-shadow: 0 0 0 15px rgba(75, 114, 207, 0); } }
</style>

<style scoped lang="scss">
/* Same styles as before */
.tutorial-layer { position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; z-index: 10000; pointer-events: none; }
.tutorial-card-centered { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -60%); pointer-events: auto; background: white; width: 90%; max-width: 400px; border-radius: 24px; box-shadow: 0 20px 50px rgba(0,0,0,0.15); padding: 2rem; display: flex; flex-direction: column; gap: 1.5rem; text-align: center; border: 1px solid #F1F5F9; }
.card-header { display: flex; justify-content: center; margin-top: -3.5rem; }
.avatar-circle { width: 60px; height: 60px; background: #4B72CF; color: white; font-size: 1.8rem; border-radius: 50%; display: flex; align-items: center; justify-content: center; border: 4px solid white; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
.project-icon { width: 32px; height: 32px; background-color: white; -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat; -webkit-mask-position: center; mask-position: center; -webkit-mask-size: contain; mask-size: contain; }
.home-icon { -webkit-mask-image: url('~/assets/images/home.svg'); mask-image: url('~/assets/images/home.svg'); }
.learn-icon { -webkit-mask-image: url('~/assets/images/book.svg'); mask-image: url('~/assets/images/book.svg'); }
.train-icon { -webkit-mask-image: url('~/assets/images/training.svg'); mask-image: url('~/assets/images/training.svg'); }
.progress-icon { -webkit-mask-image: url('~/assets/images/1.svg'); mask-image: url('~/assets/images/1.svg'); }
.profile-icon { -webkit-mask-image: url('~/assets/images/profile.svg'); mask-image: url('~/assets/images/profile.svg'); }
.chat-content { display: flex; flex-direction: column; gap: 0.8rem; min-height: 80px; justify-content: center; }
.message-row { font-size: 1.1rem; line-height: 1.5; color: #1E293B; }
.card-footer { margin-top: 0.5rem; }
.btn-primary { background: #4B72CF; color: white; border: none; padding: 0.9rem 2.5rem; border-radius: 50px; font-size: 1rem; font-weight: 700; cursor: pointer; box-shadow: 0 10px 20px -5px rgba(75, 114, 207, 0.4); width: 100%; transition: transform 0.2s; }
.btn-skip-corner { position: absolute; top: 1rem; right: 1rem; background: transparent; border: none; color: #94A3B8; font-size: 0.85rem; font-weight: 700; cursor: pointer; padding: 0.5rem; transition: color 0.2s, transform 0.2s; z-index: 10; }
.btn-skip-corner:hover { color: #64748B; transform: scale(1.05); }
.floating-hint-bubble { background: #1E293B; color: white; padding: 0.8rem 1.4rem; border-radius: 30px; width: 160px; display: flex; flex-direction: column; align-items: center; gap: 0.5rem; font-weight: 600; font-size: 0.95rem; box-shadow: 0 4px 15px rgba(0,0,0,0.2); animation: bounce 2s infinite; }
.floating-hint-wrapper.arrow-up .floating-hint-bubble { flex-direction: column-reverse; align-items: center}
.hint-svg { width: 24px; height: 24px; color: white; }
.pop-enter-active { transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275); }
.pop-enter-from { opacity: 0; transform: translate(-50%, -40%) scale(0.9); }
.fade-enter-active, .fade-leave-active { transition: opacity 0.5s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
@keyframes bounce { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
</style>