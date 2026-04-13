<template>
  <div class="page-container">
    
    <button id="milestones-back" class="back-link" @click="router.back()">
          <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
      </button>

    <div class="content-container">

        <div class="header-section">
            <h1 class="page-title">{{$t('dashboard.milestones.all')}}</h1>
            <p class="subtitle">{{$t('dashboard.milestones.subtitle')}}</p>
        </div>

        <div v-if="loading" class="loading-state">
            <div class="spinner"></div>
            <p>{{$t('dashboard.milestones.load')}}</p>
        </div>

        <div v-else>
            
            <div class="badges-section" v-if="earned.length">
                <h2 class="section-title">{{$t('dashboard.milestones.reached')}}</h2>
                
                <div class="milestone-scroll-container">
                    <div class="milestone-flex-row">
                        <div 
                            v-for="b in earned" 
                            :key="b.id" 
                            class="badge-card badge-flex-item"
                        >
                            <div class="check-badge">
                                <svg xmlns="http://www.w3.org/2000/svg" class="check-svg" viewBox="0 0 20 20" fill="currentColor">
                                    <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                                </svg>
                            </div>

                            <div class="badge-icon-box">
                                <img v-if="b.icon" :src="b.icon" class="badge-img" />
                                <div v-else class="svg-badge-icon">
                                    <svg v-if="b.category === 'MODULE'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M12 6.042A8.967 8.967 0 0 0 6 3.75c-1.052 0-2.062.18-3 .512v14.25A8.987 8.987 0 0 1 6 18c2.305 0 4.408.867 6 2.292m0-14.25a8.966 8.966 0 0 1 6-2.292c1.052 0 2.062.18 3 .512v14.25A8.987 8.987 0 0 0 18 18a8.967 8.967 0 0 0-6 2.292m0-14.25v14.25" /></svg>
                                    <svg v-else-if="b.category === 'VOCABULARY'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.129.166 2.27.293 3.423.379.35.026.67.21.865.501L12 21l2.755-4.133a1.14 1.14 0 0 1 .865-.501 48.172 48.172 0 0 0 3.423-.379c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0 0 12 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018Z" /></svg>
                                    <svg v-else-if="b.category === 'SENTENCES'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.129.166 2.27.293 3.423.379.35.026.67.21.865.501L12 21l2.755-4.133a1.14 1.14 0 0 1 .865-.501 48.172 48.172 0 0 0 3.423-.379c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0 0 12 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018Z" /></svg>
                                    <svg v-else-if="b.category === 'DIARY'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L6.832 19.82a4.5 4.5 0 0 1-1.897 1.13l-2.685.8.8-2.685a4.5 4.5 0 0 1 1.13-1.897L16.863 4.487Zm0 0L19.5 7.125" /></svg>
                                    <svg v-else-if="b.category === 'EXERCISE'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M3.75 13.5l10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75z" /></svg>
                                    <svg v-else-if="b.category === 'ASSESSMENT'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.129.166 2.27.293 3.423.379.35.026.67.21.865.501L12 21l2.755-4.133a1.14 1.14 0 0 1 .865-.501 48.172 48.172 0 0 0 3.423-.379c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0 0 12 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018Z" /><path stroke-linecap="round" stroke-linejoin="round" d="m9 12.75 2.25 2.25 5.625-5.625" /></svg>
                                    <svg v-else xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M16.5 18.75h-9m9 0a3 3 0 0 1 3 3h-15a3 3 0 0 1 3-3m9 0v-3.375c0-.621-.503-1.125-1.125-1.125h-.871M7.5 18.75v-3.375c0-.621.504-1.125 1.125-1.125h.872m5.007 0H9.497m5.007 0a7.454 7.454 0 0 1-.982-3.172v-1.384a7.454 7.454 0 0 1-3.042 0v1.384c0 1.115-.353 2.143-.982 3.172" /></svg>
                                </div>
                            </div>
                            
                            <div class="badge-info">
                                <span class="badge-title">{{ b.title }}</span>
                                <span class="badge-lvl" v-if="b.level > 1 && b.category !== 'ASSESSMENT'">Lvl {{ b.level }}</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="categorized-list">
                
                <div class="master-section" v-if="parentSections.some(s => hasCategory(s.key))">
                    <h2 class="master-title">{{$t('dashboard.milestones.yourMilestones')}}</h2>
                    
                    <div 
                        v-for="section in parentSections" 
                        :key="section.key" 
                        class="category-block"
                        v-show="hasCategory(section.key)"
                    >
                        <div class="cat-header">
                            <h3 class="category-title">{{ section.label }}</h3>
                            <div class="cat-line"></div>
                        </div>

                        <div class="milestone-scroll-container">
                            <div class="milestone-flex-row">
                                <MilestoneCard 
                                    v-for="ms in getByCategory(section.key)" 
                                    :key="ms.id" 
                                    :milestone="ms"
                                    class="flex-card-item" 
                                />
                            </div>
                        </div>
                    </div>
                </div>

                <div class="master-section" v-if="childSections.some(s => hasCategory(s.key))">
                    <h2 class="master-title">{{$t('dashboard.milestones.childMilestones')}}</h2>
                    
                    <div 
                        v-for="section in childSections" 
                        :key="section.key" 
                        class="category-block"
                        v-show="hasCategory(section.key)"
                    >
                        <div class="cat-header">
                            <h3 class="category-title">{{ section.label }}</h3>
                            <div class="cat-line"></div>
                        </div>

                        <div class="milestone-scroll-container">
                            <div class="milestone-flex-row">
                                <MilestoneCard 
                                    v-for="ms in getByCategory(section.key)" 
                                    :key="ms.id" 
                                    :milestone="ms"
                                    class="flex-card-item" 
                                />
                            </div>
                        </div>
                    </div>
                </div>

            </div>

        </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue';
import { useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import { useAuth } from '~/composables/useAuth';
import { useApiClient } from '~/composables/apiClient';
import { useChildrenStore } from '~/stores/childrenStore';
import MilestoneCard from '~/components/dashboard/MilestoneCard.vue';

const router = useRouter();
const { user, fetchMe } = useAuth();
const { api } = useApiClient();
const childrenStore = useChildrenStore();
const { t } = useI18n();

/** @type {import('vue').Ref<boolean>} Indicates if the milestones data is currently loading. */
const loading = ref(true);

/** @type {import('vue').Ref<Array<Object>>} Holds all gamification milestones fetched from the API. */
const allData = ref([]);

/** @returns {Array<Object>} Only the milestones that have been fully completed/earned. */
const earned = computed(() => allData.value.filter(x => x.is_completed));

/** @type {Array<{key: string, label: string}>} Static configuration for all available milestone categories. */
const sections = [
    { key: 'VOCABULARY', label: t('dashboard.milestones.vocabulary') },
    { key: 'SENTENCES', label: t('dashboard.milestones.sentences') },
    { key: 'MODULE', label: t('dashboard.milestones.module') },
    { key: 'EXERCISE', label: t('dashboard.milestones.exercise') },
    { key: 'STREAK', label: t('dashboard.milestones.streak') },
    { key: 'DIARY', label: t('dashboard.milestones.diary') },
    { key: 'ASSESSMENT', label: t('dashboard.milestones.assessment') }
];

/** @type {Array<string>} Categories that relate directly to the parent's activity. */
const parentCategoryKeys = ['MODULE', 'DIARY', 'EXERCISE', 'STREAK'];

/** @type {Array<string>} Categories that relate directly to the child's development. */
const childCategoryKeys = ['VOCABULARY', 'SENTENCES', 'ASSESSMENT'];

/** @returns {Array<Object>} The localized section configuration objects specifically for parent milestones. */
const parentSections = computed(() => {
    return sections.filter(section => parentCategoryKeys.includes(section.key));
});

/** @returns {Array<Object>} The localized section configuration objects specifically for child milestones. */
const childSections = computed(() => {
    return sections.filter(section => childCategoryKeys.includes(section.key));
});

/**
 * Filters the master milestone data array to return only items matching a specific category key.
 * @param {string} key - The category key (e.g., 'MODULE', 'VOCABULARY').
 * @returns {Array<Object>} Array of milestone objects belonging to the category.
 */
function getByCategory(key) {
    return allData.value.filter(ms => ms.category === key);
}

/**
 * Checks if there is at least one milestone available in the provided category.
 * @param {string} key - The category key to check.
 * @returns {boolean} True if the category has milestones, otherwise false.
 */
function hasCategory(key) {
    return allData.value.some(ms => ms.category === key);
}

watch(() => childrenStore.activeChildId, () => {
    initPage();
});

/**
 * Initializes the page by verifying authentication, checking the active child, 
 * and fetching the complete list of milestones from the backend.
 * @returns {Promise<void>}
 */
async function initPage() {
    loading.value = true;
    
    if (!user.value) {
        try { await fetchMe(); } catch (e) { console.error(e); }
    }

    if (!childrenStore.activeChildId) {
        await childrenStore.fetchChildren();
    }

    try {
        const childId = childrenStore.activeChildId || '';
        const res = await api.get(`/gamification/progress/?all=true&child_id=${childId}`);
        allData.value = res.data;
    } catch (e) {
        console.error("Failed to load milestones", e);
    } finally {
        loading.value = false;
    }
}

onMounted(() => {
    initPage();
});
</script>

<style scoped lang="scss">
    @use "~/assets/css/learn.scss";

    .content-container {
        max-width: 100%;
        padding: 0;
    }

.subtitle { 
    color: var(--text-grey); 
    margin-top: 0.5rem;
}

.section-title { font-size: 1.4rem; color: var(--primary-blue); margin-bottom: 1rem; font-weight: 700; }

.category-block { margin-bottom: 0.7rem; }
.cat-header { display: flex; align-items: center; margin-bottom: 1rem; gap: 1rem; }
.category-title { font-size: 1.1rem; color: var(--text-dark); font-weight: 700; margin: 0; white-space: nowrap; }

.badges-section { margin-bottom: 1.3rem; }

.badge-card { 
    background: var(--white); 
    border-radius: 20px; 
    padding: 1.5rem 1rem; 
    display: flex; 
    flex-direction: column; 
    align-items: center; 
    justify-content: center; 
    gap: 0.8rem; 
    text-align: center; 
    box-shadow: var(--shadow-soft); 
    border: 1px solid #E2E8F0; 
    transition: transform 0.2s; 
    position: relative; 
    aspect-ratio: 1 / 1; 
    min-height: 10rem; 
}
.badge-card:hover { transform: translateY(-3px); box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1); }

.badge-flex-item {
    width: 140px; 
    flex-shrink: 0; 
}

.badge-icon-box { width: 60px; height: 60px; border-radius: 50%; background: #E0F2FE; color: #0369A1; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-bottom: 0.2rem; }
.badge-img { width: 100%; height: 100%; object-fit: contain; }
.svg-badge-icon { width: 30px; height: 30px; }
.badge-info { display: flex; flex-direction: column; gap: 4px; }
.badge-title { font-weight: 700; color: var(--text-dark); font-size: 0.9rem; line-height: 1.3; }
.badge-lvl { font-size: 0.75rem; color: var(--text-grey); font-weight: 600; text-transform: uppercase; }
.check-badge { position: absolute; top: 10px; right: 10px; width: 24px; height: 24px; background: #DCFCE7; color: #166534; border-radius: 50%; display: flex; align-items: center; justify-content: center; border: 2px solid var(--white); box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
.check-svg { width: 14px; height: 14px; stroke-width: 3; }

.milestone-scroll-container {
    width: 100%;
    overflow-x: auto; 
    padding-bottom: 1rem; 
    padding-left: 2px; 
    scrollbar-width: thin; 
    -webkit-overflow-scrolling: touch; 
}

.milestone-flex-row {
    display: flex;
    gap: 1.5rem;
    width: max-content; /* Ensure container expands to fit cards */
}

/* Force specific width for regular milestone cards */
.flex-card-item {
    width: 320px; 
    flex-shrink: 0; 
}

.loading-state { text-align: center; padding: 3rem; color: var(--text-grey); }
.spinner { margin: 0 auto 1rem; width: 40px; height: 40px; border: 4px solid #E2E8F0; border-top: 4px solid var(--primary-blue); border-radius: 50%; animation: spin 1s linear infinite; }
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

@media (max-width: 37.5rem) {

    .page-title{
    margin: 0;
    padding: 0;
    }

    .page-headline{
        font-size: 1.7rem;
    }

    .content-container {
        padding-top: 1rem;
    }
    
    .card-grid { grid-template-columns: 1fr; }
}

.master-section {
    margin-bottom: 3rem;
}

.master-title {
    font-size: 1.5rem;
    font-weight: 800;
    color: var(--primary-blue); /* Adjust to your variable */
    margin-bottom: 1.5rem;
    padding-bottom: 0.5rem;
    border-bottom: 2px solid #E2E8F0;
}
</style>