<script setup lang="ts">
import { computed, ref, watch, onMounted, onBeforeUnmount, nextTick } from 'vue';
import { useI18n } from 'vue-i18n';

interface UserProgress {
    id: number;
    weekly_completions: number;
    is_favorite: boolean;
    completed_days: number[];
    status: string;
    last_interaction_at: string | null;
}

interface Exercise {
    id: number;
    title: string;
    title_de?: string;
    title_en?: string;
    description?: string;
    description_de?: string;
    description_en?: string;
    icon?: string;
    instructions?: string;
    instructions_de?: string;
    instructions_en?: string;
    tips?: string;
    tips_de?: string;
    tips_en?: string;
    calendar_week?: number;
    year?: number;
    connected_module?: number;
    user_progress?: UserProgress;
    status?: string;
    [key: string]: any;
}

const props = withDefaults(defineProps<{
    exercise: Exercise;
    flipped: boolean;
    compact?: boolean;
    showTimer?: boolean;
    showProgressCount?: boolean;
    showStatus?: boolean;
    showPracticedToday?: boolean;
    isCurrent?: boolean;
}>(), { 
    compact: false, 
    showTimer: true, 
    showProgressCount: true, 
    showStatus: true,
    showPracticedToday: true,
    isCurrent: false 
});

const emit = defineEmits(['toggleFlip', 'complete', 'favorite']);
const { locale, t } = useI18n();

// Returns normalized UI status key, forcing current-week badge when not completed.
const status = computed(() => {
    // Pin current-week challenge as "current" unless it is already completed.
    if (props.isCurrent && props.exercise.user_progress?.status !== 'COMPLETED' && props.exercise.status !== 'COMPLETED') {
        return 'current';
    }
    const s = props.exercise.status || props.exercise.user_progress?.status;
    if (!s) return null;
    const key = s.toLowerCase();
    // Map older/alternate backend statuses to our i18n keys
    if (key === 'unlocked') return 'available';
    return key;
});

// Returns localized field text with fallback to default value.
const getLocalizedField = (field: string) => {
    const ex = props.exercise;
    if (!ex) return '';
    const suffix = locale.value === 'de' ? '_de' : '_en';
    return ex[`${field}${suffix}`] || ex[field] || '';
};

// Returns a short localized description for compact/full card body.
const shortDescription = computed(() => getLocalizedField('description') || '');

const descScrollRef = ref<HTMLElement | null>(null);

onMounted(() => {
});
onBeforeUnmount(() => {
});

// Returns weekly completion count for badge rendering.
const weeklyCompletions = computed(() => props.exercise.user_progress?.weekly_completions || 0);
// Returns server-backed favorite state.
const isFavorite = computed(() => props.exercise.user_progress?.is_favorite || false);
// Keep UI responsive by toggling favorite immediately before API roundtrip completes.
const localFavorite = ref(isFavorite.value);
watch(isFavorite, (v) => { localFavorite.value = v; });

// Optimistically toggles local favorite state and notifies parent to persist.
const toggleFavorite = (event?: Event) => {
    if (event && event.stopPropagation) event.stopPropagation();
    localFavorite.value = !localFavorite.value;
    emit('favorite');
};

// Returns whether this challenge is already completed for today's backend weekday index.
const isCompletedToday = computed(() => {
    if (!props.exercise.user_progress?.completed_days) return false;
    const now = new Date();
    // Convert JS weekday to backend convention (Mon=0..Sun=6).
    const jsDay = now.getDay();
    const backendDay = jsDay === 0 ? 6 : jsDay - 1;
    return props.exercise.user_progress.completed_days.includes(backendDay);
});

// Returns remaining time until Sunday 23:59 for timer badge display.
const timeRemaining = computed(() => {
    const now = new Date();
    const day = now.getDay(); // 0 = Sunday, 1 = Monday, ..., 6 = Saturday
    
    const daysUntilSunday = day === 0 ? 0 : 7 - day;
    const endOfWeek = new Date(now);
    endOfWeek.setDate(now.getDate() + daysUntilSunday);
    endOfWeek.setHours(23, 59, 59, 999);
    
    const msRemaining = endOfWeek.getTime() - now.getTime();

    const totalHours = Math.floor(msRemaining / (1000 * 60 * 60));
    const days = Math.floor(totalHours / 24);
    const hours = totalHours % 24;
    
    return { days, hours };
});

const showConfirmation = ref(false);

// First click arms confirmation, second click emits completion.
const handleCompleteClick = () => {
    if (isCompletedToday.value) return;

    // Two-tap confirm avoids accidental completion on mobile.
    if (!showConfirmation.value) {
        showConfirmation.value = true;
    } else {
        emit('complete');
        showConfirmation.value = false;
    }
};

// Emits flip intent for front/back view.
const handleMainClick = () => {
    emit('toggleFlip', props.exercise.id);
};

// Triggers flip only when keyboard interaction targets the card itself.
const handleKeyFlip = (event: KeyboardEvent) => {
    if (event.target === event.currentTarget) {
        handleMainClick();
    }
};
</script>

<template>
    <div class="card-wrapper" :class="{ 'compact-mode': compact }">
        <div 
            class="card-face front" 
            :class="{ flipped: flipped }" 
            @click.stop="handleMainClick"
            @keydown.enter.prevent="handleKeyFlip"
            @keydown.space.prevent="handleKeyFlip"
            tabindex="0"
            role="button"
            :aria-label="compact ? 'Expand challenge' : 'Flip card for details'"
        >
            <!-- Compact List Layout -->
            <div v-if="compact" class="compact-layout">
                <div class="compact-icon-area">
                    <img v-if="exercise.icon" :src="exercise.icon" class="compact-icon" />
                    <span v-else class="compact-placeholder">🏆</span>
                </div>
                <div class="compact-info">
                    <h3 class="compact-title">{{ getLocalizedField('title') }}</h3>
                    <div v-if="status && showStatus" class="challenge-status" :class="`status-${status.replace('_', '-')}`">
                        {{ $t(`challenges.status.${status}`, status) }}
                    </div>
                    <div class="compact-status">
                        <span v-if="showProgressCount" class="status-pill" :class="{ 'pill-complete': weeklyCompletions >= 7 }">
                            {{ weeklyCompletions }}/7 Days
                        </span>
                        <span v-if="isCompletedToday && showPracticedToday" class="today-check">✓ {{ $t('navigationBar.challenge.practicedToday') }}</span>
                    </div>
                </div>
                <button class="favorite-btn" @click="toggleFavorite" :class="{ active: localFavorite }" aria-label="Add to favorites">
                    <svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                        <path class="heart-fill" d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41 1.01 4.5 2.09C13.09 4.01 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
                    </svg>
                </button>
            </div>

            <!-- Full Card Layout -->
            <div v-else class="full-layout">
                <div class="card-header">
                    <div class="header-text">
                        <h3 class="card-title">{{ getLocalizedField('title') }}</h3>
                        <div v-if="status && showStatus" class="challenge-status" :class="`status-${status.replace('_', '-')}`">
                            {{ $t(`challenges.status.${status}`, status) }}
                        </div>
                        <div v-if="showTimer" class="timer-badge">
                            <span class="sand-clock">⏳</span>
                            <span>{{ timeRemaining.days }}{{ $t('navigationBar.challenge.daysLeft') }} {{ timeRemaining.hours }}{{ $t('navigationBar.challenge.hoursLeft') }}</span>
                        </div>
                    </div>
                </div>
                <div class="large-icon-area">
                    <img v-if="exercise.icon" :src="exercise.icon" class="large-icon" />
                    <span v-else class="large-placeholder">🏆</span>
                </div>
                <div class="card-body">
                    <div class="short-desc">
                        <div ref="descScrollRef" class="desc-scroll desc-auto" tabindex="-1">
                            <p>{{ getLocalizedField('description') }}</p>
                        </div>
                    </div>
                </div>
                <div class="card-footer">
                    <div class="footer-actions">
                        <button 
                            v-if="showPracticedToday"
                            class="complete-btn" 
                            :class="{ 'is-done': isCompletedToday, 'is-confirming': showConfirmation }"
                            @click.stop="handleCompleteClick"
                            @mouseleave="showConfirmation = false"
                            :disabled="isCompletedToday"
                        >
                            <span v-if="isCompletedToday">{{ $t('navigationBar.challenge.greatJob') }}</span>
                            <span v-else-if="showConfirmation">{{ $t('navigationBar.challenge.confirm') }}? ({{ $t('navigationBar.challenge.yes') }})</span>
                            <span v-else>{{ $t('navigationBar.challenge.practicedQuestion') }}</span>
                        </button>
                    </div>
                    <div class="footer-row">
                        <button class="favorite-btn large" @click="toggleFavorite" :class="{ active: localFavorite }" aria-label="Add to favorites">
                            <svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                                <path class="heart-fill" d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41 1.01 4.5 2.09C13.09 4.01 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
                            </svg>
                        </button>
                        <div class="click-hint">{{ $t('navigationBar.challenge.viewDetails') }} ↻</div>
                    </div>
                </div>
            </div>
        </div>

        <div 
            v-if="!compact"
            class="card-face back" 
            :class="{ flipped: flipped }" 
            @click.stop="handleMainClick"
            @keydown.enter.prevent="handleKeyFlip"
            @keydown.space.prevent="handleKeyFlip"
            tabindex="0"
            role="button"
            aria-label="Flip card back to front"
        >
            <div class="card-header">
                <div class="header-text">
                    <h3 class="card-title">{{ getLocalizedField('title') }}</h3>
                    <div v-if="showTimer" class="timer-badge">
                        <span class="sand-clock">⏳</span>
                        <span>{{ timeRemaining.days }}{{ $t('navigationBar.challenge.daysLeft') }} {{ timeRemaining.hours }}{{ $t('navigationBar.challenge.hoursLeft') }}</span>
                    </div>
                </div>
            </div>
            <div class="scroll-content">
                <div class="content-section task-box">
                    <h4>{{ $t('navigationBar.challenge.instructions') || 'Your Task' }}</h4>
                    <p>{{ getLocalizedField('instructions') }}</p>
                </div>
                <div v-if="getLocalizedField('tips') || exercise.connected_module" class="content-section tips-box">
                    <h4>{{ $t('navigationBar.challenge.tips') || 'Tips & Tricks' }}</h4>
                    <p v-if="getLocalizedField('tips')">{{ getLocalizedField('tips') }}</p>
                    <div v-if="exercise.connected_module" class="inner-module-link">
                        <p class="module-hint">💡 {{ $t('navigationBar.challenge.moduleRecommendation') }}</p>
                        <NuxtLink :to="`/modules/${exercise.connected_module}`" class="module-link">
                            {{ getLocalizedField('connected_module_title') || $t('navigationBar.challenge.goToModule') || 'Go to Module' }} →
                        </NuxtLink>
                    </div>
                </div>
            </div>
            <div class="card-footer">
                <div class="click-hint">{{ $t('navigationBar.challenge.back') }} ↻</div>
            </div>
        </div>
    </div>
</template>

<style scoped lang="scss">
/* ===== CARD WRAPPER ===== */
.card-wrapper {
    perspective: 1000px;
    display: grid;
    grid-template-columns: 1fr;
    width: 100%;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.card-wrapper:not(.compact-mode) {
    min-height: 24rem;
    max-height: 85vh;
    margin: 1rem 0;
}

.card-wrapper.compact-mode {
    min-height: 5rem;
}

/* ===== CARD FACE (SHARED) ===== */
.card-face {
    grid-row: 1;
    grid-column: 1;
    width: 100%; 
    height: 100%;
    backface-visibility: hidden;
    background: var(--white);
    border-radius: var(--radius-card-half);
    border: 2px solid transparent;
    position: relative;
    overflow: hidden;
    cursor: pointer;
    transition: transform 0.5s ease, box-shadow 0.2s ease, border-color 0.2s ease, background-color 0.2s ease;
    -webkit-font-smoothing: antialiased;
    transform: translateZ(0);
}

.card-wrapper:not(.compact-mode) .card-face {
    border-radius: var(--radius-card);
    box-shadow: var(--shadow-soft);
    border-color: #E2E8F0;
}

.card-wrapper:not(.compact-mode) .card-face:hover {
    box-shadow: 0 8px 24px rgba(0,0,0,0.08);
}

.card-wrapper.compact-mode .card-face {
    border-color: #E2E8F0;
}

.card-wrapper.compact-mode .card-face:hover {
    border-color: var(--primary-blue);
    background: rgba(241, 245, 254, 0.5);
}

/* ===== FLIP STATES ===== */
.card-face.front.flipped { transform: rotateY(180deg); }
.card-face.back { transform: rotateY(-180deg); display: flex; flex-direction: column; }
.card-face.back.flipped { transform: rotateY(0deg); }

/* ===== COMPACT LAYOUT ===== */
.compact-layout { 
    display: flex; 
    align-items: center; 
    padding: 1rem 1.25rem; 
    min-height: 5rem; 
    gap: 1rem; 
}

.compact-icon-area { 
    width: 3.5rem; 
    height: 3.5rem; 
    display: flex; 
    align-items: center; 
    justify-content: center; 
    flex-shrink: 0; 
}

.compact-icon { 
    width: 3.5rem; 
    height: 3.5rem; 
    border-radius: 0.75rem;
    object-fit: cover;
}

.compact-info { 
    flex: 1; 
    min-width: 0; 
}

.compact-title { 
    margin: 0; 
    font-size: 1rem; 
    font-weight: 700; 
    color: var(--text-main);
    line-height: 1.3;
}

.compact-status {
    margin-top: 0.25rem;
}

/* ===== FULL LAYOUT ===== */
.full-layout { 
    display: flex; 
    flex-direction: column; 
    height: 100%; 
    animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}

.card-header { 
    padding: 1.25rem 1.5rem; 
    background: var(--bg-color); 
    border-bottom: 1px solid #E2E8F0; 
}

.header-text { 
    display: flex; 
    flex-direction: column; 
    align-items: flex-start; 
    gap: 0.25rem;
}

.card-title { 
    font-size: 1.2rem; 
    margin: 0; 
    color: var(--text-main); 
    line-height: 1.3; 
    font-weight: 700; 
}

/* ===== TIMER BADGE ===== */
.timer-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.375rem;
    margin-top: 0.25rem;
    padding: 0.25rem 0.75rem;
    background: var(--bg-primary-blue);
    color: var(--text-main);
    border-radius: 2rem;
    font-size: 0.8rem;
    font-weight: 700;
    border: 1px solid #dbeafe;
}

/* ===== CARD BODY ===== */
.card-body { 
    flex: 1; 
    padding: 1.25rem; 
    display: flex; 
    flex-direction: column; 
    gap: 1rem;
    overflow: hidden;
    min-height: 0;
}

.large-icon-area { 
    height: 12rem; 
    display: flex; 
    align-items: center; 
    justify-content: center; 
    width: 100%; 
    background: var(--bg-color);
    overflow: hidden;
    flex-shrink: 0;
}

.large-icon { 
    width: 100%; 
    height: 100%; 
    object-fit: cover; 
}

.large-placeholder { 
    font-size: 5rem; 
    line-height: 1; 
}

.short-desc { 
    font-size: 0.95rem; 
    color: var(--text-main); 
    line-height: 1.5; 
    margin: 0;
    padding: 1rem;
    background: var(--bg-primary-blue);
    border: 1px solid var(--primary-blue);
    border-radius: var(--radius-card-half);
    flex: 1 1 auto;
    min-height: 0;
    display: flex;
    flex-direction: column;
}

.desc-scroll { 
    max-height: 12rem; 
    overflow-y: auto; 
    padding-right: 0.5rem; 
    -webkit-overflow-scrolling: touch; 
    flex: 1; 
    min-height: 0; 
}

/* ===== CARD FOOTER ===== */
.card-footer { 
    padding: 1rem 1.25rem; 
    background: var(--bg-color); 
    display: flex; 
    flex-direction: column; 
    gap: 0.5rem; 
}

.footer-actions { 
    display: flex; 
    align-items: center; 
    gap: 0.75rem; 
}

.complete-btn {
    flex: 1;
    padding: 0.75rem;
    background: var(--primary-blue);
    color: var(--white);
    font-weight: 700;
    border: none;
    border-radius: var(--radius-card-half);
    cursor: pointer;
    font-size: 0.95rem;
    transition: background 0.2s, transform 0.2s;
}

.complete-btn:hover:not(.is-done) {
    background: var(--primary-dark);
}

.complete-btn.is-done { 
    background: #22c55e; 
    cursor: default; 
}

.complete-btn.is-confirming { 
    animation: shake 0.4s cubic-bezier(.36,.07,.19,.97) both;
}

.click-hint {
    text-align: center;
    font-size: 0.8rem;
    color: var(--text-grey);
}

.footer-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
}

/* ===== BACK CARD CONTENT ===== */
.scroll-content { 
    padding: 1.25rem; 
    overflow-y: auto; 
    flex: 1; 
    display: flex;
    flex-direction: column;
    gap: 1rem;
}

.content-section { 
    padding: 1rem; 
    border-radius: var(--radius-card-half);
    border: 1px solid var(--primary-blue);
}

.content-section h4 { 
    font-size: 0.85rem; 
    color: var(--text-main); 
    text-transform: uppercase; 
    letter-spacing: 0.05em; 
    margin: 0 0 0.5rem 0; 
    font-weight: 700; 
}

.content-section p { 
    font-size: 0.95rem; 
    color: var(--text-main); 
    line-height: 1.6; 
    margin: 0; 
}

.task-box {
    background: var(--bg-primary-blue);
    border-color: var(--primary-blue);
}

.tips-box {
    background: var(--bg-primary-blue);
    border-color: var(--primary-blue);
}

.inner-module-link { 
    margin-top: 0.75rem; 
    padding-top: 0.75rem; 
    border-top: 1px dashed #fcd34d; 
}

.module-hint { 
    font-size: 0.85rem; 
    color: #92400e; 
    margin-bottom: 0.375rem; 
    font-weight: 600; 
}

.module-link {
    display: inline-flex;
    align-items: center;
    font-weight: 700;
    color: #d97706;
    text-decoration: none;
    transition: transform 0.2s;
    font-size: 0.9rem;
}

.module-link:hover { 
    transform: translateX(4px); 
}

/* ===== STATUS BADGES ===== */
.challenge-status {
    font-size: 0.65rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.025em;
    padding: 0.125rem 0.5rem;
    border-radius: 0.5rem;
    display: inline-block;
}

.challenge-status.status-completed {
    color: #166534;
    background: #dcfce7;
}

.challenge-status.status-available {
    color: var(--primary-blue);
    background: var(--bg-primary-blue);
}

.challenge-status.status-locked {
    color: var(--text-grey);
    background: var(--bg-color);
}

.challenge-status.status-in-progress {
    color: #92400e;
    background: #fef3c7;
}

.challenge-status.status-current {
    color: var(--primary-blue);
    background: var(--bg-primary-blue);
}

/* ===== FAVORITE BUTTON ===== */
.favorite-btn {
    background: none;
    border: none;
    padding: 0;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 2.5rem;
    height: 2.5rem;
    color: #e11d48;
    transition: transform 0.15s ease;
    flex-shrink: 0;
}

.favorite-btn:hover { 
    transform: scale(1.1); 
}

.favorite-btn svg { 
    width: 1.25rem; 
    height: 1.25rem; 
}

.favorite-btn.large { 
    width: 2.75rem; 
    height: 2.75rem; 
}

.favorite-btn.large svg { 
    width: 1.5rem; 
    height: 1.5rem; 
}

.favorite-btn .heart-fill { 
    fill: transparent; 
    stroke: #e11d48; 
    stroke-width: 1.8; 
    transition: fill 0.15s ease; 
}

.favorite-btn.active .heart-fill { 
    fill: #e11d48; 
}

/* ===== DESKTOP ADJUSTMENTS ===== */
@media (min-width: 37.5rem) {
    .card-wrapper:not(.compact-mode) {
        min-height: 28rem;
    }
    
    .large-icon-area {
        height: 11rem;
    }
    
    .large-placeholder {
        font-size: 6rem;
    }
    
    .card-title {
        font-size: 1.35rem;
    }
    
    .compact-title {
        font-size: 1.05rem;
    }
}

/* ===== ANIMATIONS ===== */
@keyframes shake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-3px) rotate(-1deg); }
    75% { transform: translateX(3px) rotate(1deg); }
}
</style>