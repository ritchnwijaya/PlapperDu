<template>
  <div class="dashboard-page">
    
    <div class="content-container">
    
        <div class="header-section">
            <h1 class="page-headline">{{ $t('dashboard.greeting3')}}, {{user?.username}}!</h1>
        </div>

        <div class="section-block">
            <h2 class="section-title">{{ $t('dashboard.forYou')}}</h2>
            
            <div v-if="loading" class="loading-state">
                <div class="spinner"></div>
                <p>{{ $t('dashboard.Loading')}}</p>
            </div>
            
            <div v-else class="card-grid">
                <div v-if="currentModule" class="dashboard-card white-card">
                    <div class="card-top">
                        <h3 class="card-headline">{{ currentModule.title }}</h3>
                        <span class="tag tag-learn">{{$t('navigationBar.LearnIcon')}}</span>
                    </div>
                    <p class="card-sub">{{ currentModule.description }}</p>
                    <div class="progress-bar-container">
                        <div class="progress-label">
                            <span>{{$t('dashboard.milestones.progress')}}</span>
                            <span>{{ currentModuleStep }} / {{ currentModuleTotal }}</span>
                        </div>
                        <div class="progress-track">
                            <div class="progress-fill" :style="{ width: moduleProgressPercent + '%' }"></div>
                        </div>
                    </div>
                    <button class="action-btn btn-blue" @click="continueModule">
                        {{ moduleBtnLabel }}
                    </button>
                </div>

                <div v-if="waitingForUnlock" class="dashboard-card white-card">
                    <div class="card-top">
                        <h3 class="card-headline">{{$t('dashboard.apply.title')}}</h3>
                        <span class="tag tag-apply">{{$t('dashboard.apply.tag')}}</span>
                    </div>
                    <p class="card-sub">{{$t('dashboard.apply.subtitle')}}</p>
                    <div class="timer-display">
                        <span>{{$t('dashboard.apply.unlockIn')}}</span>
                        <span class="time-val">{{ unlockCountdown }}</span>
                    </div>
                    <button class="action-btn btn-outline" @click="goToTask">{{$t('dashboard.apply.action')}}</button>
                </div>

                <div v-if="currentPractice" class="dashboard-card white-card" :class="{ 'challenge-complete-card': currentChallengeDoneToday }">
                    <div class="card-top">
                        <h3 class="card-headline">{{ currentChallengeTitle }}</h3>
                        <span class="tag" :class="currentChallengeDoneToday ? 'tag-practice-done' : 'tag-practice'">{{$t('dashboard.practice.tag')}}</span>
                    </div>
                    <p class="card-sub">{{ currentChallengeDoneToday ? ($t('dashboard.practice.doneMessage') || 'Good work, come back tomorrow.') : $t('dashboard.practice.subtitle') }}</p>
                    <button class="action-btn btn-blue" @click="goToPractice(currentPractice.id)">{{ currentChallengeDoneToday ? ($t('dashboard.practice.reviewAction') || 'View Challenge') : $t('dashboard.practice.action') }}</button>
                </div>

                <div v-if="dueAssessment && canDoTests" class="dashboard-card white-card">
                    <div class="card-top">
                        <h3 class="card-headline">{{ dueAssessment.title }}</h3>
                        <span class="tag tag-test">{{$t('dashboard.assessment.tag')}}</span>
                    </div>
                    <p class="card-sub">{{$t('dashboard.assessment.subtitle')}}</p>
                    <div class="timer-display red-text">
                        {{$t('dashboard.assessment.endsIn')}} <span class="time-val">{{ dueAssessment.timeString }}</span>
                    </div>
                    <button class="action-btn btn-blue" @click="startTest(dueAssessment.id)">{{$t('dashboard.assessment.action')}}</button>
                </div>

                <div v-if="showVocabCard && canEditVocab" class="dashboard-card white-card">
                    <div class="card-top">
                        <h3 class="card-headline">{{$t('dashboard.vocab.title')}}</h3>
                        <span class="tag tag-daily">{{$t('dashboard.vocab.tag')}}</span>
                    </div>
                    <p class="card-sub">{{$t('dashboard.vocab.subtitle')}}</p>
                    <div class="spacer"></div>
                    <button class="action-btn btn-blue" @click="goToVocab">{{$t('dashboard.vocab.action')}}</button>
                </div>

                <div v-if="showDiaryCard && canAddDiary" class="dashboard-card white-card">
                    <div class="card-top">
                        <h3 class="card-headline">{{$t('dashboard.diary.title')}}</h3>
                        <span class="tag tag-daily">{{$t('dashboard.diary.tag')}}</span>
                    </div>
                    <p class="card-sub">{{$t('dashboard.diary.subtitle')}}</p>
                    <div class="spacer"></div>
                    <button class="action-btn btn-blue" @click="goToDiary">{{$t('dashboard.diary.action')}}</button>
                </div>
            </div>
        </div>

        <div class="section-block" v-if="milestones.length > 0">
            <div class="section-header-row">
                <h2 class="section-title">{{$t('dashboard.milestones.milestones')}}</h2>
            </div>
            
            <div class="milestone-container-box">
                <div class="milestone-grid">
                    <MilestoneCard 
                        v-for="ms in milestones" 
                        :key="ms.id" 
                        :milestone="ms" 
                    />
                </div>

                <div class="box-footer">
                    <button id="milestone-container" class="link-btn btn-blue" @click="router.push(localePath('/milestones'))">
                        {{$t('dashboard.milestones.all')}} →
                    </button>
                </div>
            </div>
        </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import { useAuth } from '~/composables/useAuth';
import { useApiClient } from '~/composables/apiClient';
import { useChallengesApi } from '~/composables/useChallengesApi';
import { useChildrenStore } from '~/stores/childrenStore';
import { useAssessmentStore } from '~/stores/assessmentStore';
import { useFamilyStore } from '~/stores/familyStore';
import MilestoneCard from '~/components/dashboard/MilestoneCard.vue';

const router = useRouter();
const { user, fetchMe } = useAuth();
const { api } = useApiClient();
const { getDashboard: getChallengesDashboard } = useChallengesApi();
const { t, locale } = useI18n();
const childrenStore = useChildrenStore();
const assessmentStore = useAssessmentStore();
const familyStore = useFamilyStore();
const localePath = useLocalePath();

/** @type {import('vue').Ref<boolean>} Indicates if the dashboard data is currently loading. */
const loading = ref(true);

/** @type {import('vue').Ref<Array<Object>>} Holds all available learning modules (required and optional). */
const modulesData = ref([]);

/** @type {import('vue').Ref<Object|null>} Holds the fetched gamification challenges dashboard data. */
const challengesData = ref(null);

/** @type {import('vue').Ref<Array<Object>>} Holds the collected milestones for the active child. */
const milestones = ref([]);

/** @type {import('vue').Ref<Array<Object>>} Holds the historical assessment results for the active child. */
const assessmentHistory = ref([]);

/** @type {import('vue').Ref<boolean>} Controls visibility of the daily vocabulary reminder card. */
const showVocabCard = ref(true);

/** @type {import('vue').Ref<boolean>} Controls visibility of the daily diary reminder card. */
const showDiaryCard = ref(true);

/** @returns {boolean} True if the active user has permissions to conduct assessments. */
const canDoTests = computed(() => familyStore.canDoTests);

/** @returns {boolean} True if the active user has permissions to edit the vocabulary list. */
const canEditVocab = computed(() => familyStore.canEditVocab);

/** @returns {boolean} True if the active user has permissions to add diary entries. */
const canAddDiary = computed(() => familyStore.canAddDiary);

/** @returns {Object|null} The currently active child profile. */
const currentChild = computed(() => childrenStore.activeChild);

/** @returns {Array<Object>} List of all children belonging to the currently active family. */
const familyChildren = computed(() => {
    if (!familyStore.activeFamilyId) return childrenStore.children;
    return childrenStore.children.filter(c => c.family_id === familyStore.activeFamilyId);
});

/** @returns {number} The active child's age in months. */
const currentAge = computed(() => {
    if (!currentChild.value?.birthdate) return 0;
    return calculateAgeInMonths(currentChild.value.birthdate);
});

/**
 * Translates a language code into its localized display name.
 * @param {string} code - Language code (e.g., 'de', 'en').
 * @returns {string} Localized language name.
 */
function getLanguageLabel(code) {
    const map = { 'de': 'Deutsch', 'en': 'Englisch', 'tr': 'Türkisch', 'ru': 'Russisch' };
    return map[code] || code.toUpperCase();
}

/**
 * Updates the globally active child ID in the store.
 * @param {number|string} childId - The ID of the selected child.
 * @returns {Promise<void>}
 */
async function changeChild(childId) {
    if (!childId) return;
    await childrenStore.setActiveChild(childId);
}

watch(() => childrenStore.activeChildId, async (newId) => {
    if (newId) {
        await fetchChildSpecificData(newId);
    }
});

watch(user, async (newUser, oldUser) => {
    if (newUser?.username !== oldUser?.username) {
        familyStore.$reset();
        childrenStore.$reset();
        assessmentStore.$reset();
        await initDashboard();
    }
});

/**
 * Fetches assessment history and gamification milestones for a specific child.
 * @param {number|string} childId - The ID of the child to fetch data for.
 * @returns {Promise<void>}
 */
async function fetchChildSpecificData(childId) {
    try {
        const history = await assessmentStore.fetchHistory(childId);
        assessmentHistory.value = history; 
    } catch (e) { console.warn("History fetch fail", e); }

    try {
        const res = await api.get(`/gamification/progress/?child_id=${childId}`);
        milestones.value = res.data;
    } catch (e) { console.error("Milestones Fetch Error:", e); }
}

/**
 * Initializes the dashboard by fetching user profile, family, children, modules, and challenges.
 * Also checks local storage to hide already-clicked daily reminder cards.
 * @returns {Promise<void>}
 */
async function initDashboard() {
    loading.value = true;

    if (!user.value) { try { await fetchMe(); } catch (e) { return; } }
    if (!familyStore.activeFamily) await familyStore.fetchFamilies();
    if (!childrenStore.activeChildId) await childrenStore.fetchChildren();

    try {
        const modRes = await api.get('/content/modules/available/');
        modulesData.value = [...modRes.data.Required, ...modRes.data.Optional];
        
        const challengeRes = await getChallengesDashboard();
        challengesData.value = challengeRes;
    } catch (e) { console.error("Global Data Error", e); }

    if (childrenStore.activeChildId) {
        await fetchChildSpecificData(childrenStore.activeChildId);
    }

    const today = new Date().toISOString().split('T')[0];
    if (localStorage.getItem('daily_vocab_clicked') === today) showVocabCard.value = false;
    if (localStorage.getItem('daily_diary_clicked') === today) showDiaryCard.value = false;

    loading.value = false;
}

/** @returns {Object|null} The next required learning module that has not yet been completed. */
const nextModuleInSequence = computed(() => 
    modulesData.value.find(m => m.is_required && !m.is_completed) || null
);

/** @returns {Object|null} The active module object, but only if it is unlocked and ready to play. */
const currentModule = computed(() => {
    const mod = nextModuleInSequence.value;
    return (mod && mod.is_unlocked) ? mod : null;
});

/** @returns {Object|null} The next module object, but only if it is currently locked due to a time gate. */
const waitingForUnlock = computed(() => {
    const mod = nextModuleInSequence.value;
    return (mod && !mod.is_unlocked && mod.lock_reason === 'wait_7_days') ? mod : null;
});

/** @returns {string} Dynamic countdown text indicating days left until the next module unlocks. */
const unlockCountdown = computed(() => {
    const mod = waitingForUnlock.value;
    if (!mod || !mod.unlock_date) return `7 ${t('dashboard.days')}`;
    
    const target = new Date(mod.unlock_date);
    const now = new Date();
    const diff = target - now;
    const days = Math.ceil(diff / (1000 * 60 * 60 * 24));
    
    return days > 0 ? `${days} ${t('dashboard.days')}` : t('modules.available_soon');
});

/** @returns {number} The number of steps completed in the current module. */
const currentModuleStep = computed(() => currentModule.value?.completed_steps_count || 0);

/** @returns {number} The total number of steps in the current module. */
const currentModuleTotal = computed(() => currentModule.value?.total_steps_count || 4);

/** @returns {number} The completion percentage of the current module. */
const moduleProgressPercent = computed(() => (currentModuleTotal.value === 0 ? 0 : (currentModuleStep.value / currentModuleTotal.value) * 100));

/** @returns {string} The localized label for the module action button (Start vs. Continue). */
const moduleBtnLabel = computed(() => currentModuleStep.value === 0 ? t('modules.start')  : t('modules.continue') );

/** @returns {Object|null} The active practice challenge for the current week, if challenges are unlocked. */
const currentPractice = computed(() => {
    if (!challengesData.value || challengesData.value.is_locked) return null;
    const currentWeek = challengesData.value.current_week;
    if (!currentWeek || !challengesData.value.challenges) return null;
    return challengesData.value.challenges.find(c => c.calendar_week === currentWeek);
});

/** @returns {string} The localized title of the current practice challenge. */
const currentChallengeTitle = computed(() => {
    if (!currentPractice.value) return '';
    const suffix = locale.value === 'de' ? '_de' : '_en';
    return currentPractice.value[`title${suffix}`] || currentPractice.value.title || '';
});

/** @returns {string} The localized description of the current practice challenge. */
const currentChallengeDescription = computed(() => {
    if (!currentPractice.value) return '';
    const suffix = locale.value === 'de' ? '_de' : '_en';
    return currentPractice.value[`description${suffix}`] || currentPractice.value.description || '';
});

/** @returns {boolean} True when today's challenge day has already been completed by the user. */
const currentChallengeDoneToday = computed(() => {
    const days = currentPractice.value?.user_progress?.completed_days;
    if (!Array.isArray(days)) return false;

    const now = new Date();
    const jsDay = now.getDay();
    const backendDayIndex = jsDay === 0 ? 6 : jsDay - 1;

    return days.includes(backendDayIndex);
});

/** @returns {Object|null} The assessment test currently due based on the child's age in months. */
const dueAssessment = computed(() => {
    const child = childrenStore.activeChild;
    if (!child || !child.birthdate) return null;

    const age = calculateAgeInMonths(child.birthdate);
    const getTime = (limit) => getDeadlineInfo(child.birthdate, limit);

    let kt2Id = 'kt2';
    const lang = child.main_language || ''; 

    if (lang && lang.toLowerCase() !== 'de') {
        kt2Id = `kt2_${lang.toLowerCase()}`; 
    }

    if (age >= 21 && age <= 24 && !isTestDone('KT2')) {
        return { 
            id: kt2Id, 
            title: 'SBE-2-KT', 
            timeString: getTime(25) 
        }; 
    }
    
    if (age >= 27 && age <= 30 && !isTestDone('FRAKIS_K')) {
        return { id: 'frakis_k', title: 'FRAKIS-K', timeString: getTime(31) };
    }
    
    if (age >= 32 && age <= 40 && !isTestDone('KT3')) {
        return { id: 'kt3', title: 'SBE-3-KT', timeString: getTime(41) };
    }
    
    return null;
});

/**
 * Calculates a child's exact age in months.
 * @param {string|Date} birthdate - The child's date of birth.
 * @returns {number} Age in months.
 */
function calculateAgeInMonths(birthdate) {
    const birth = new Date(birthdate);
    const now = new Date();
    let months = (now.getFullYear() - birth.getFullYear()) * 12;
    months -= birth.getMonth();
    months += now.getMonth();
    return months <= 0 ? 0 : months;
}

/**
 * Calculates the remaining days until an assessment deadline is reached.
 * @param {string|Date} birthdate - The child's date of birth.
 * @param {number} limitMonth - The month milestone deadline.
 * @returns {string} Localized string indicating days remaining.
 */
function getDeadlineInfo(birthdate, limitMonth) {
    const birth = new Date(birthdate);
    const deadline = new Date(birth);
    deadline.setMonth(birth.getMonth() + limitMonth);
    const diff = deadline - new Date();
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    return days <= 0 ? `0 ${t('dashboard.days')}` : `${days} ${t('dashboard.days')}`;
}

/**
 * Checks if a specific assessment type has already been completed by the active child.
 * @param {string} type - The assessment type code (e.g., 'KT2', 'FRAKIS').
 * @returns {boolean} True if the test is found in the child's history.
 */
function isTestDone(type) {
    return assessmentHistory.value.some(h => 
        h.assessment_type.toLowerCase().startsWith(type.toLowerCase())
    );
}

/** Routes the user to the currently active learning module. */
function continueModule() { if(currentModule.value) router.push(localePath(`/modules/${currentModule.value.id}`)); }

/** Routes the user to the modules overview page. */
function goToTask() { router.push(localePath('/modules')); }

/**
 * Initializes the selected test in the store and routes the user to the test view.
 * @param {string} id - The ID of the test to start.
 */
function startTest(id) { assessmentStore.startTest(id); router.push(localePath('/progress/test')); }

/** Routes the user to the vocabulary lists view. */
function goToVocab() { router.push(localePath('/progress/lists')); }

/** Routes the user to the diary view. */
function goToDiary() { router.push(localePath('/progress/diary')); }

/**
 * Routes the user to the active practice challenge view.
 * @param {string|number} id - The ID of the challenge.
 */
function goToPractice(id) { router.push(localePath(`/challenges`)); }

onMounted(() => initDashboard());
</script>

<style scoped lang="scss">
.dashboard-page { 

    background-color:  #f5f7fA;
    min-height: 100vh; 
    padding: 2rem; 
    color: #333; 
}

.content-container {
    max-width: 68.75rem;
    max-width:850px;
    margin: 0 auto;
    padding: 2rem 0rem;
}

.header-section { margin-bottom: 2rem; }
.page-headline { color: var(--text-main); font-weight: 800; font-size: 2.2rem; margin: 0 0 1rem 0; }

.section-block { margin-bottom: 3rem; }
.section-title { font-size: 1.4rem; font-weight: 700; color: var(--text-main); margin-bottom: 1rem; }

.card-grid, .milestone-grid { 
    display: grid; 
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); 
    gap: 1.5rem; 
}

.dashboard-card { background: white; border-radius: 20px; padding: 1.5rem; display: flex; flex-direction: column; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); border: 1px solid #E2E8F0; transition: transform 0.2s; min-height: 220px; &:hover { transform: translateY(-3px); box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1); } }
.challenge-complete-card { border-color: #86efac; background: #f0fdf4; }
.card-top { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem; }
.card-headline { font-size: 1.1rem; font-weight: 700; margin: 0; max-width: 70%; line-height: 1.3; }
.tag { font-size: 0.7rem; font-weight: 700; padding: 4px 10px; border-radius: 8px; text-transform: uppercase; &.tag-learn { background: #DCFCE7; color: #166534; } &.tag-apply { background: #FEF3C7; color: #B45309; } &.tag-test { background: #F3E8FF; color: #6B21A8; } &.tag-daily { background: #E0F2FE; color: #0369A1; } &.tag-practice { background: #FCE7F3; color: #9D174D; } &.tag-practice-done { background: #DCFCE7; color: #166534; } }
.card-sub { font-size: 0.9rem; color: #64748B; margin-bottom: 1.5rem; flex-grow: 1; 
    display: -webkit-box;
    -webkit-line-clamp: 2; 
    -webkit-box-orient: vertical;  
    overflow: hidden;
    text-overflow: ellipsis;}
.progress-bar-container { margin-bottom: 1.5rem; }
.progress-label { display: flex; justify-content: space-between; font-size: 0.8rem; font-weight: 600; margin-bottom: 5px; }
.progress-track { height: 6px; background: #F1F5F9; border-radius: 3px; overflow: hidden; }
.progress-fill { height: 100%; background: #4B72CF; border-radius: 3px; }
.timer-display { font-size: 0.85rem; color: #64748B; margin-bottom: 1rem; font-weight: 600; }
.time-val { color: #ff8080; font-weight: 700; }
.red-text { color: #4B72CF; }
.action-btn { width: 100%; padding: 0.8rem; border-radius: 12px; border: none; font-weight: 700; cursor: pointer; transition: opacity 0.2s; &.btn-blue { background: #4B72CF; color: white; &:hover { background: #3F60AF; } } &.btn-outline { background: white; border: 2px solid #E2E8F0; color: #1E293B; &:hover { border-color: #4B72CF; color: #4B72CF; } } }

.box-footer { text-align: left; margin-top: 1.5rem; }
.link-btn { min-width: 280px; padding: 0.8rem; margin-left: 0rem; border-radius: 12px; border: none; font-weight: 700; cursor: pointer; transition: opacity 0.2s; &.btn-blue { background: #4B72CF; color: white; &:hover { background: #3F60AF; } } &.btn-outline { background: white; border: 2px solid #E2E8F0; color: #1E293B; &:hover { border-color: #4B72CF; color: #4B72CF; } } }
.loading-state { text-align: center; padding: 3rem; color: #64748B; display: flex; flex-direction: column; align-items: center; }
.spinner { width: 40px; height: 40px; border: 4px solid #E2E8F0; border-top: 4px solid #4B72CF; border-radius: 50%; animation: spin 1s linear infinite; margin-bottom: 1rem; }
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

@media (max-width: 768px) { 
    .page-headline { color: var(--text-main); font-weight: 800; font-size: 1.7rem; margin: 0 0 1rem 0; }
    .card-grid, .milestone-grid { grid-template-columns: 1fr; } 
    .link-btn { width: 100%; }
    .content-container { padding: 0rem;}
}
</style>