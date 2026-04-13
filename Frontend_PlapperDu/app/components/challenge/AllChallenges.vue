<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue';
import ChallengeCard from '~/components/challenge/Card.vue';
import { useI18n } from 'vue-i18n';

const { t } = useI18n();

const props = defineProps<{
    challenges: any[];
    currentWeek?: number;
}>();

const emit = defineEmits(['complete', 'favorite', 'scrollToCurrent']);

const root = ref<HTMLElement | null>(null);
const gridContainer = ref<HTMLElement | null>(null);
const flippedCards = ref(new Set<number>());
const expandedChallengeId = ref<number | null>(null);
const activeFilter = ref('all');

// Collapses expanded card when clicking outside the component or outside the expanded card.
const handleClickOutside = (event: MouseEvent) => {
    try {
        if (expandedChallengeId.value === null) return;
        
        const target = event.target as HTMLElement;
        
        const outsideRoot = !!root.value && !root.value.contains(target);
        if (outsideRoot) {
            expandedChallengeId.value = null;
            flippedCards.value.clear();
            return;
        }
        
        if (gridContainer.value) {
            const expandedCard = gridContainer.value.querySelector(`[data-challenge-id="${expandedChallengeId.value}"]`);
            if (expandedCard && !expandedCard.contains(target)) {
                expandedChallengeId.value = null;
                flippedCards.value.clear();
            }
        }
    } catch (err) {
        // swallow errors silently in production
    }
};

// Resets expanded state on filter change and scrolls the grid back to top.
watch(activeFilter, async () => {
    if (expandedChallengeId.value !== null) {
        expandedChallengeId.value = null;
        flippedCards.value.clear();
    }
    await nextTick();
    if (gridContainer.value) {
        gridContainer.value.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    }
});

onMounted(() => {
    document.addEventListener('click', handleClickOutside);
});

onUnmounted(() => {
    document.removeEventListener('click', handleClickOutside);
});

// Returns full list used as base for all downstream computed collections.
const allNonCurrentChallenges = computed(() => [...props.challenges]);

// Returns sortable YYYYWW key; infers a near year when backend year is missing.
const effectiveKey = (c: any) => {
    const now = new Date();
    const currentYear = now.getFullYear();
    const currentWeek = (() => {
        const d = new Date(now.getTime());
        const target = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
        const dayNr = (target.getUTCDay() + 6) % 7;
        target.setUTCDate(target.getUTCDate() - dayNr + 3);
        const firstThursday = target.valueOf();
        target.setUTCMonth(0, 1);
        if (target.getUTCDay() !== 4) {
            target.setUTCMonth(0, 1 + ((4 - target.getUTCDay()) + 7) % 7);
        }
        return 1 + Math.ceil((firstThursday - target.valueOf()) / 604800000);
    })();

    const week = Number(c.calendar_week) || 0;
    if (c.year != null) return c.year * 100 + week;

    const candidates = [currentYear, currentYear - 1, currentYear + 1];
    const currentKey = currentYear * 100 + currentWeek;
    let best = candidates[0];
    let bestDiff = Infinity;
    for (const y of candidates) {
        const key = y * 100 + week;
        const diff = Math.abs(key - currentKey);
        if (diff < bestDiff) {
            bestDiff = diff;
            best = y;
        }
    }
    return best * 100 + week;
};

// Returns next two future locked challenges for the "Coming up" section.
const upcomingChallenges = computed(() => {
    const getStatus = (c: any) => {
        const raw = (c.user_progress?.status || c.status || '') || '';
        const s = raw.toString().toLowerCase();
        if (s === 'unlocked') return 'available';
        return s;
    };

    const now = new Date();
    const currentYear = now.getFullYear();
    const currentWeek = (() => {
        const d = new Date(now.getTime());
        const target = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
        const dayNr = (target.getUTCDay() + 6) % 7;
        target.setUTCDate(target.getUTCDate() - dayNr + 3);
        const firstThursday = target.valueOf();
        target.setUTCMonth(0, 1);
        if (target.getUTCDay() !== 4) {
            target.setUTCMonth(0, 1 + ((4 - target.getUTCDay()) + 7) % 7);
        }
        return 1 + Math.ceil((firstThursday - target.valueOf()) / 604800000);
    })();
    const currentKey = currentYear * 100 + Number(props.currentWeek || currentWeek || 0);

    return allNonCurrentChallenges.value
        .slice()
        .filter(c => getStatus(c) === 'locked')
        .filter(c => effectiveKey(c) > currentKey) // Only future challenges
        .sort((a, b) => effectiveKey(a) - effectiveKey(b)) // Sort ascending (soonest first)
        .slice(0, 2); // Take the next two
});

const mainListSource = computed(() => {
    // Returns all challenges sorted descending by effective year/week.
    return allNonCurrentChallenges.value.slice().sort((a, b) => effectiveKey(b) - effectiveKey(a));
});

// Returns visible list based on active filter and chronology rules.
const displayedChallenges = computed(() => {
    const getStatus = (c: any) => {
        const raw = (c.user_progress?.status || c.status || '') || '';
        const s = raw.toString().toLowerCase();
        if (s === 'unlocked') return 'available';
        return s;
    };

    let result: any[] = [];
    switch (activeFilter.value) {
        case 'available':
            result = mainListSource.value.filter(c => getStatus(c) === 'available');
            break;
        case 'completed':
            result = mainListSource.value.filter(c => getStatus(c) === 'completed');
            break;
        case 'favorites':
            result = mainListSource.value.filter(c => c.user_progress?.is_favorite);
            break;
        case 'all':
        default:
            result = mainListSource.value.filter(c => getStatus(c) !== 'locked');
            break;
    }

            // Library cards should always have persisted progress context.
    result = result.filter(c => !!c.user_progress);

    const now = new Date();
    const currentYear = now.getFullYear();
    const currentWeek = (() => {
        const d = new Date(now.getTime());
        const target = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
        const dayNr = (target.getUTCDay() + 6) % 7;
        target.setUTCDate(target.getUTCDate() - dayNr + 3);
        const firstThursday = target.valueOf();
        target.setUTCMonth(0, 1);
        if (target.getUTCDay() !== 4) {
            target.setUTCMonth(0, 1 + ((4 - target.getUTCDay()) + 7) % 7);
        }
        return 1 + Math.ceil((firstThursday - target.valueOf()) / 604800000);
    })();
    const currentKey = currentYear * 100 + Number(props.currentWeek || currentWeek || 0);

    result = result.slice().sort((a, b) => {
        const aKey = effectiveKey(a);
        const bKey = effectiveKey(b);
        const aPast = aKey <= currentKey;
        const bPast = bKey <= currentKey;
        if (aPast && !bPast) return -1;
        if (!aPast && bPast) return 1;
        return bKey - aKey;
    });

    return result;
});

// Expands, flips, or collapses list cards and keeps expanded card visible in viewport.
const toggleListCard = async (id: number | string) => {
    const nid = Number(id);
    if (expandedChallengeId.value !== nid) {
        expandedChallengeId.value = nid;
        flippedCards.value.clear();
        
        await nextTick();
        if (gridContainer.value) {
            const cardElement = gridContainer.value.querySelector(`[data-challenge-id="${nid}"]`);
            if (cardElement) {
                const containerTop = gridContainer.value.offsetTop;
                const cardTop = (cardElement as HTMLElement).offsetTop;
                gridContainer.value.scrollTo({
                    top: cardTop - containerTop,
                    behavior: 'smooth'
                });
            }
        }
    } else {
        if (!flippedCards.value.has(nid)) {
            flippedCards.value.add(nid);
        } else {
            expandedChallengeId.value = null;
            flippedCards.value.delete(nid);
        }
    }
};

// Routes current-week card interaction back to featured card; toggles others in-place.
const handleToggleFlip = (id: number | string) => {
    const nid = Number(id);
    const chal = mainListSource.value.find(c => Number(c.id) === nid) || props.challenges.find(c => Number(c.id) === nid);
    if (!chal) return;
    if (chal.calendar_week === props.currentWeek) {
        emit('scrollToCurrent');
    } else {
        toggleListCard(nid);
    }
};
</script>

<template>
    <section ref="root" class="all-challenges">
        <div class="header-block">
            <h2 class="category-heading">{{ $t('challenges.yourLibrary') }}</h2>
            <div class="filter-list">
                <button @click="activeFilter = 'all'" :class="{ active: activeFilter === 'all' }">{{ $t('challenges.filters.all') }}</button>
                <button @click="activeFilter = 'available'" :class="{ active: activeFilter === 'available' }">{{ $t('challenges.filters.available') }}</button>
                <button @click="activeFilter = 'completed'" :class="{ active: activeFilter === 'completed' }">{{ $t('challenges.filters.completed') }}</button>
                <button @click="activeFilter = 'favorites'" :class="{ active: activeFilter === 'favorites' }">{{ $t('challenges.filters.favorites') }}</button>
            </div>
        </div>

        <!-- Main filtered list -->
        <div ref="gridContainer" class="wide-grid" :class="{ 'has-expanded': expandedChallengeId !== null }">
            <div
                v-for="challenge in displayedChallenges"
                :key="challenge.id"
                :data-challenge-id="challenge.id"
            >
                <ChallengeCard
                    :exercise="challenge"
                    :flipped="flippedCards.has(Number(challenge.id))"
                    :compact="expandedChallengeId !== Number(challenge.id)"
                    :show-timer="false"
                    :is-current="challenge.calendar_week === currentWeek"
                    @toggleFlip="handleToggleFlip"
                    @complete="$emit('complete', challenge)"
                    @favorite="$emit('favorite', challenge)"
                    :show-progress-count="false"
                    :show-practiced-today="false"
                />
            </div>
        </div>

        <!-- Empty state for the main list -->
        <div v-if="displayedChallenges.length === 0" class="empty-state">
            <p>{{ $t('challenges.noResultsForFilter') }}</p>
        </div>

        <!-- Upcoming Challenges -->
        <div v-if="upcomingChallenges.length > 0" class="category-section upcoming-section">
            <h3 class="label">{{ $t('challenges.comingUpNext') }}</h3>
            <div class="wide-grid">
                <div v-for="c in upcomingChallenges" :key="c.id" class="locked-box">
                    <ChallengeCard 
                        :exercise="c" 
                        :compact="true" 
                        :flipped="false" 
                        class="blurred" 
                        :show-progress-count="false"
                        :show-status="false"
                    />
                    <div class="lock-tag">🔒</div>
                </div>
            </div>
        </div>

    </section>
</template>

<style scoped lang="scss">
/* ===== ALL CHALLENGES SECTION ===== */
.all-challenges {
    margin-top: 2rem;
}

/* ===== HEADER & FILTERS ===== */
.header-block {
    margin-bottom: 2.5rem;
    text-align: left;
    max-width: 550px;
    margin: 0 auto 2.5rem auto;
}

.category-heading {
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--text-main);
    margin: 0 0 1.5rem 0;
}

.filter-list {
    display: flex;
    justify-content: flex-start;
    flex-wrap: wrap;
    gap: 1.5rem;
    border-bottom: 1px solid #E2E8F0;
    max-width: 550px;
    padding-bottom: 0.5rem;
}

.filter-list button {
    padding: 0.5rem 0;
    border: none;
    background: transparent;
    font-weight: 700;
    font-size: 0.95rem;
    color: var(--text-grey);
    cursor: pointer;
    transition: all 0.2s ease;
    position: relative;
    border-bottom: 3px solid transparent;
    white-space: nowrap;
}

.filter-list button.active {
    color: var(--text-main);
    border-bottom-color: var(--primary-blue);
}

.filter-list button:hover:not(.active) {
    color: var(--text-main);
}

/* ===== CHALLENGES GRID ===== */
.wide-grid {
    display: grid;
    grid-template-columns: 1fr;
    grid-auto-rows: auto;
    gap: 1rem;
    max-width: 550px;
    margin: 0 auto;
    max-height: 35rem;
    overflow-y: auto;
    -webkit-overflow-scrolling: touch;
    scroll-snap-type: y mandatory;
    scroll-behavior: smooth;
    padding-bottom: 0.5rem;
}

.wide-grid > * {
    scroll-snap-align: start;
    min-height: 5.5rem;
}

.wide-grid.has-expanded {
    scroll-snap-type: none;
    grid-template-rows: auto;
}

/* ===== CATEGORY SECTIONS ===== */
.category-section {
    margin-top: 3rem;
}

.label {
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--text-main);
    margin-bottom: 1rem;
    max-width: 550px;
    margin-left: auto;
    margin-right: auto;
}

/* ===== LOCKED / UPCOMING CHALLENGES ===== */
.locked-box {
    position: relative;
    cursor: not-allowed;
}

.locked-box :deep(.favorite-btn) {
    display: none !important;
}

.blurred {
    filter: grayscale(1) opacity(0.55) blur(0.5px);
    pointer-events: none;
}

.lock-tag {
    position: absolute;
    top: 1rem;
    left: 1.25rem;
    width: 3.5rem;
    height: 3.5rem;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--primary-blue);
    border-radius: 0.75rem;
    font-size: 1.35rem;
    box-shadow: 0 4px 12px rgba(75, 114, 207, 0.3);
    z-index: 10;
}

/* ===== EMPTY STATE ===== */
.empty-state {
    text-align: center;
    padding: 3rem 2rem;
    color: var(--text-grey);
    background: var(--bg-color);
    border-radius: var(--radius-card);
    border: 2px dashed #E2E8F0;
    margin-top: 1rem;
    max-width: 550px;
    margin-left: auto;
    margin-right: auto;
}

.empty-state p {
    margin: 0;
    font-size: 0.95rem;
}

/* ===== MOBILE ADJUSTMENTS ===== */
@media (max-width: 37.5rem) {
    .wide-grid {
        max-height: 28rem;
    }
    
    .filter-list {
        gap: 1rem;
    }
    
    .filter-list button {
        font-size: 0.875rem;
    }
}

/* ===== TABLET / WIDER SCREENS ===== */
@media (max-width: 950px) {
    .wide-grid,
    .header-block,
    .label,
    .empty-state {
        max-width: 100%;
    }
}
</style>