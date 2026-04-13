<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useChallengesApi } from '~/composables/useChallengesApi';
import ChallengeCard from '~/components/challenge/Card.vue';
import AllChallenges from '~/components/challenge/AllChallenges.vue';
import { useI18n } from 'vue-i18n';
import { useTutorialStore } from '~/stores/tutorialStore';

const router = useRouter();
const { getDashboard, completeChallenge, toggleFavorite, createProgress } = useChallengesApi();
const tutorialStore = useTutorialStore();
const loading = ref(true);
const dashboardData = ref<any>(null);

const { t } = useI18n();
const localePath = useLocalePath();

const flippedCards = ref(new Set<number>());
const showCalendar = ref(false);

// Toggles front/back state for a single card id in the current-week section.
const toggleFlip = (id: number) => {
    if (flippedCards.value.has(id)) {
        flippedCards.value.delete(id);
    } else {
        flippedCards.value.add(id);
    }
};

// Loads fresh dashboard payload and updates loading UI state.
const fetchData = async () => {
    loading.value = true;
    try {
        dashboardData.value = await getDashboard();
    } catch (e) {
        console.error("Failed to load dashboard", e);
    } finally {
        loading.value = false;
    }
};

onMounted(async () => {
    await fetchData();

    try {
        // Ensure tutorial data exists when opening /challenges directly.
        if (tutorialStore.allScreens.length === 0) {
            await tutorialStore.initTutorial();
        }
        tutorialStore.startGroup('challenges');
    } catch (e) {
        console.error('Failed to initialize tutorial on challenges page', e);
    }
});

// Returns the challenge for the backend-provided current week, or null when unavailable.
const currentWeekChallenge = computed(() => {
    if (!dashboardData.value?.challenges || !dashboardData.value?.current_week) return null;
    return dashboardData.value.challenges.find((c: any) => c.calendar_week === dashboardData.value.current_week);
});

// Returns all challenges from dashboard payload as list input for child components.
const allChallenges = computed(() => {
    if (!dashboardData.value?.challenges) return [];
    return dashboardData.value.challenges;
});

// Returns Monday-first calendar cells for the current week (Mon=0..Sun=6).
const weekDays = computed(() => {
    const now = new Date();
    // Build a Monday-first week strip that matches backend day indexing (Mon=0..Sun=6).
    const currentDay = now.getDay();
    const daysToMonday = currentDay === 0 ? 6 : currentDay - 1;
    const monday = new Date(now);
    monday.setDate(now.getDate() - daysToMonday);
    
    const dayKeys = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'];
    
    return dayKeys.map((key, index) => {
        const d = new Date(monday);
        d.setDate(monday.getDate() + index);
        return {
            name: t(`challenges.days.${key}`),
            num: d.getDate(),
            index: index,
            isToday: d.toDateString() === now.toDateString()
        };
    });
});

const lockedDescription = computed(() => {
    return dashboardData.value?.message || t('challenges.locked.description');
});

const lockedProgressPercent = computed(() => {
    const required = Number(dashboardData.value?.required || 0);
    const completed = Number(dashboardData.value?.completed || 0);
    if (required <= 0) return 0;
    return Math.min((completed / required) * 100, 100);
});

// Scrolls to the current-week section when a child requests focus.
const scrollToCurrent = () => {
    const el = document.getElementById('this-week-section');
    if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
};

// Marks a challenge as practiced today, creating progress first if needed.
const handleComplete = async (exercise: any) => {
    try {
        let progressId = exercise.user_progress?.id;

        // Ensure a progress row exists before calling complete.
        if (!progressId) {
             const progressObj = await createProgress(exercise.id);
             progressId = progressObj.id;
             exercise.user_progress = progressObj;
        }

        const result = await completeChallenge(progressId);

        // Replace the object so dependent children re-render immediately.
        if (exercise.user_progress && result) {
            exercise.user_progress = { 
                ...exercise.user_progress, 
                ...result,
                last_interaction_at: new Date().toISOString()
            };
        }
    } catch (e) {
        console.error("Failed to complete challenge", e);
    }
};

// Toggles favorite flag for a challenge, creating progress first if needed.
const handleFavorite = async (exercise: any) => {
    try {
        let progressId = exercise.user_progress?.id;
        
           // Marking favorite also requires an existing progress row.
        if (!progressId) {
             const newProgress = await createProgress(exercise.id);
               exercise.user_progress = newProgress;
             progressId = newProgress.id;
        }

        const newState = !exercise.user_progress.is_favorite;
        await toggleFavorite(progressId, newState);
        exercise.user_progress.is_favorite = newState;
    } catch (e) {
        console.error("Failed to toggle favorite", e);
    }
};

</script>

<template>
    <div class="page-container">
        <div class="content-container">
            <div class="header-section">
                <h1 class="page-headline">Challenges</h1>
            </div>

        <div v-if="loading" class="loading-state">
            <div class="spinner"></div>
            <p>{{ $t('challenges.loading') }}</p>
        </div>

        <div v-else-if="dashboardData?.is_locked" class="locked-container">
            <div class="locked-content">
                <div class="icon-circle">
                    <div class="lock-icon">🔒</div>
                </div>
                
                <h2>{{ $t('challenges.locked.title') || 'Journey Locked' }}</h2>
                <p class="locked-description">
                    {{ lockedDescription }}
                </p>

                <div class="progress-card">
                    <div class="progress-header">
                        <span class="progress-title">{{ $t('challenges.locked.modules') }}</span>
                        <span class="progress-count">{{ dashboardData.completed }} / {{ dashboardData.required }}</span>
                    </div>
                    
                    <div class="custom-progress-track">
                        <div 
                            class="custom-progress-fill" 
                            :style="{ width: lockedProgressPercent + '%' }"
                        ></div>
                    </div>
                </div>
                
                <NuxtLink :to="localePath('/modules')" class="unlock-btn">
                    {{ $t('challenges.locked.button') || 'Go to Learning' }}
                </NuxtLink>
            </div>
        </div>

        <div v-else>
            <section id="this-week-section" class="section-this-week">
                <div class="section-header-row">
                    <h2 class="section-title">{{ $t('navigationBar.sectionCurrent') || 'This Week' }}</h2>
                    <button class="calendar-btn" :title="$t('challenges.weeklyProgress')" @click="showCalendar = !showCalendar" :aria-expanded="showCalendar">
                        <svg xmlns="http://www.w3.org/2000/svg" class="icon-cal" viewBox="0 0 20 20" fill="currentColor">
                            <path fill-rule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clip-rule="evenodd" />
                        </svg>
                    </button>
                </div>

                <transition name="slide-fade">
                <div v-if="showCalendar" class="weekly-inline-progress">
                    <p class="progress-subtitle">{{ $t('challenges.weeklyProgressSubtitle') || 'Your activity this week' }}</p>
                    
                    <div class="calendar-strip">
                        <div 
                            v-for="day in weekDays" 
                            :key="day.index" 
                            class="day-card"
                            :class="{ 
                                'is-selected': currentWeekChallenge?.user_progress?.completed_days?.includes(day.index), 
                                'is-today': day.isToday 
                            }"
                        >
                            <span class="day-name">{{ day.name }}</span>
                            <span class="day-num">{{ day.num }}</span>
                            
                            <div v-if="currentWeekChallenge?.user_progress?.completed_days?.includes(day.index)" class="status-check">✓</div>
                            <div v-else class="status-dot"></div>
                        </div>
                    </div>
                </div>
                </transition>

                <div v-if="currentWeekChallenge" class="current-challenge-container">
                    <ChallengeCard 
                        :exercise="currentWeekChallenge"
                        :flipped="flippedCards.has(currentWeekChallenge.id)"
                        @toggleFlip="toggleFlip(currentWeekChallenge.id)"
                        @complete="handleComplete(currentWeekChallenge)"
                        @favorite="handleFavorite(currentWeekChallenge)"
                        :show-status="false"
                        class="featured-card"
                    />
                </div>
                <div v-else class="empty-week-state">
                    <p>{{ $t('challenges.noChallengeThisWeek') || 'No challenge available for this week.' }}</p>
                </div>
            </section>

            <AllChallenges
              :challenges="allChallenges"
              :current-week="dashboardData?.current_week"
              @complete="handleComplete"
              @favorite="handleFavorite"
              @scroll-to-current="scrollToCurrent"
            />
            </div>
        </div>
    </div>
</template>

<style scoped lang="scss">
@use "~/assets/css/learn.scss";

/* ===== PAGE HEADLINE ===== */
.page-headline { 
    color: var(--text-main); 
    font-weight: 800; 
    font-size: 2.2rem; 
    margin: 0 0 1rem 0; 
}

/* ===== SECTION TITLES ===== */
.section-title {
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--text-main);
    margin: 0;
}

/* ===== THIS WEEK SECTION ===== */
.section-this-week {
    margin-bottom: 3rem;
}

.section-header-row {
    display: flex;
    justify-content: flex-start;
    align-items: center;
    gap: 1rem;
    margin-bottom: 1.5rem;
}

.calendar-btn {
    background: var(--bg-primary-blue);
    border: 1px solid #dbeafe;
    color: var(--primary-blue);
    cursor: pointer;
    padding: 0.5rem;
    border-radius: 0.75rem;
    transition: all 0.2s;
    display: flex;
    align-items: center;
    justify-content: center;
    line-height: 1;
}

.calendar-btn:hover {
    background: var(--primary-blue);
    color: var(--white);
}

.icon-cal { 
    width: 1.5rem; 
    height: 1.5rem; 
}

/* ===== WEEKLY CALENDAR STRIP ===== */
.weekly-inline-progress {
    margin-bottom: 2rem;
}

.progress-subtitle {
    text-align: center;
    color: var(--text-grey);
    margin-bottom: 1rem;
    font-size: 0.875rem;
}

.calendar-strip {
    display: flex;
    gap: 0.5rem;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    padding-bottom: 0.25rem;
    scroll-snap-type: x proximity;
}

.day-card {
    flex: 1 0 0;
    min-width: 2.75rem;
    max-width: 6rem;
    height: 5rem;
    background: var(--white);
    border-radius: 0.75rem;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 0.125rem;
    border: 1px solid #E2E8F0;
    transition: all 0.2s;
    scroll-snap-align: start;
}

.day-name {
    font-size: 0.625rem;
    color: var(--text-grey);
    text-transform: uppercase;
    font-weight: 700;
    letter-spacing: 0.025em;
}

.day-num {
    font-size: 1rem;
    font-weight: 800;
    color: var(--text-main);
}

.status-dot {
    width: 4px;
    height: 4px;
    background: transparent;
    border-radius: 50%;
}

.status-check {
    font-size: 0.75rem;
    color: #22c55e;
    font-weight: 900;
}

.day-card.is-selected {
    border-color: #22c55e;
    border-width: 2px;
}

.day-card.is-today {
    border: 2px solid var(--primary-blue);
    box-shadow: 0 2px 8px rgba(75, 114, 207, 0.15);
}

.day-card.is-today .day-name {
    color: var(--primary-blue);
}

.day-card.is-today .status-dot {
    background: var(--primary-blue);
}

/* ===== FEATURED CARD ===== */
.current-challenge-container {
    display: flex;
    justify-content: center;
    width: 100%;
}

.featured-card {
    width: 100%;
    max-width: 550px;
}

/* ===== LOCKED STATE ===== */
.locked-container {
    display: flex;
    justify-content: center;
    padding: 2rem 1rem;
}

.locked-content {
    background: var(--white);
    border-radius: var(--radius-card);
    padding: 2.5rem;
    max-width: 500px;
    width: 100%;
    text-align: center;
    box-shadow: var(--shadow-soft);
    border: 1px solid #E2E8F0;
}

.icon-circle {
    background: var(--bg-color);
    width: 5rem;
    height: 5rem;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 1.5rem;
}

.lock-icon {
    font-size: 2rem;
}

.locked-content h2 {
    color: var(--text-main);
    margin-bottom: 0.75rem;
    font-size: 1.5rem;
    font-weight: 700;
}

.locked-description {
    color: var(--text-grey);
    line-height: 1.6;
    margin-bottom: 1.5rem;
    font-size: 0.95rem;
}

.progress-card {
    background: var(--bg-color);
    padding: 1.25rem;
    border-radius: var(--radius-card-half);
    margin-bottom: 1.5rem;
    text-align: left;
}

.progress-header {
    display: flex;
    justify-content: space-between;
    margin-bottom: 0.5rem;
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--text-main);
}

.custom-progress-track {
    height: 8px;
    background: #E2E8F0;
    border-radius: 99px;
    overflow: hidden;
}

.custom-progress-fill {
    height: 100%;
    background: #22c55e;
    border-radius: 99px;
    transition: width 0.4s ease-out;
}

.unlock-btn {
    display: inline-block;
    background: var(--primary-blue);
    color: var(--white);
    padding: 0.875rem 2rem;
    border-radius: var(--radius-btn);
    text-decoration: none;
    font-weight: 700;
    transition: all 0.2s;
    box-shadow: 0 4px 12px rgba(75, 114, 207, 0.25);
}

.unlock-btn:hover {
    background: var(--primary-dark);
    transform: translateY(-2px);
}

/* ===== EMPTY/LOADING STATES ===== */
.loading-state {
    text-align: center;
    padding: 3rem;
    color: var(--text-grey);
}

.empty-week-state {
    background: var(--white);
    padding: 2rem;
    border-radius: var(--radius-card-half);
    text-align: center;
    color: var(--text-grey);
    font-size: 0.9rem;
    border: 1px dashed #E2E8F0;
}

/* ===== TRANSITIONS ===== */
.slide-fade-enter-active, 
.slide-fade-leave-active {
    transition: all 200ms ease;
}

.slide-fade-enter-from, 
.slide-fade-leave-to {
    opacity: 0;
    transform: translateY(-4px);
}

/* ===== DESKTOP ADJUSTMENTS ===== */
@media (min-width: 37.5rem) {
    .section-header-row,
    .calendar-strip,
    .featured-card {
        max-width: 550px;
        margin-left: auto;
        margin-right: auto;
    }
    
    .calendar-strip {
        margin-bottom: 1.5rem;
    }
    
    .day-card {
        min-width: 3.5rem;
        height: 5.5rem;
    }
    
    .day-name {
        font-size: 0.7rem;
    }
    
    .day-num {
        font-size: 1.1rem;
    }
}

/* ===== MOBILE ADJUSTMENTS ===== */
@media (max-width: 37.5rem) {
    .page-headline {
        font-size: 1.7rem;
    }
    
    .content-container { 
        padding: 0; 
    }
    
    .icon-cal {
        width: 1.25rem;
        height: 1.25rem;
    }
}
</style>
