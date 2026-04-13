<template>
  <div class="milestone-card" :class="{ 'completed': milestone.is_completed, 'expired': milestone.is_expired }">
    <div class="icon-wrapper">
        <img v-if="milestone.icon" :src="milestone.icon" class="ms-icon" />
        <div v-else class="svg-icon">
            <svg v-if="milestone.category === 'MODULE'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M12 6.042A8.967 8.967 0 0 0 6 3.75c-1.052 0-2.062.18-3 .512v14.25A8.987 8.987 0 0 1 6 18c2.305 0 4.408.867 6 2.292m0-14.25a8.966 8.966 0 0 1 6-2.292c1.052 0 2.062.18 3 .512v14.25A8.987 8.987 0 0 0 18 18a8.967 8.967 0 0 0-6 2.292m0-14.25v14.25" /></svg>
            <svg v-else-if="milestone.category === 'VOCABULARY'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.129.166 2.27.293 3.423.379.35.026.67.21.865.501L12 21l2.755-4.133a1.14 1.14 0 0 1 .865-.501 48.172 48.172 0 0 0 3.423-.379c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0 0 12 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018Z" /></svg>
            <svg v-else-if="milestone.category === 'SENTENCES'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.129.166 2.27.293 3.423.379.35.026.67.21.865.501L12 21l2.755-4.133a1.14 1.14 0 0 1 .865-.501 48.172 48.172 0 0 0 3.423-.379c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0 0 12 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018Z" /></svg>
            <svg v-else-if="milestone.category === 'DIARY'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L6.832 19.82a4.5 4.5 0 0 1-1.897 1.13l-2.685.8.8-2.685a4.5 4.5 0 0 1 1.13-1.897L16.863 4.487Zm0 0L19.5 7.125" /></svg>
            <svg v-else-if="milestone.category === 'EXERCISE'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M3.75 13.5l10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75z" /></svg>
             <svg v-else-if="milestone.category === 'ASSESSMENT'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.129.166 2.27.293 3.423.379.35.026.67.21.865.501L12 21l2.755-4.133a1.14 1.14 0 0 1 .865-.501 48.172 48.172 0 0 0 3.423-.379c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0 0 12 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018Z" /><path stroke-linecap="round" stroke-linejoin="round" d="m9 12.75 2.25 2.25 5.625-5.625" /></svg>
            <svg v-else xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M16.5 18.75h-9m9 0a3 3 0 0 1 3 3h-15a3 3 0 0 1 3-3m9 0v-3.375c0-.621-.503-1.125-1.125-1.125h-.871M7.5 18.75v-3.375c0-.621.504-1.125 1.125-1.125h.872m5.007 0H9.497m5.007 0a7.454 7.454 0 0 1-.982-3.172v-1.384a7.454 7.454 0 0 1-3.042 0v1.384c0 1.115-.353 2.143-.982 3.172" /></svg>
        </div>
    </div>
    
    <div class="ms-content">
        <h4 class="ms-title">
            {{ milestone.title }} 
            
            <span v-if="(milestone.is_completed || milestone.level > 1) && milestone.category !== 'ASSESSMENT'" class="lvl-badge">
                (Lvl {{ milestone.level }})
            </span>

            <span v-if="milestone.is_expired" class="tag-expired">
                {{$t('dashboard.milestones.expired')}}
            </span>
        </h4>
        <p class="ms-desc">{{ milestone.description }}</p>
        
        <div class="progress-area">
            <div class="ms-labels">
                <span class="lbl">{{ milestone.is_expired ? $t('dashboard.milestones.notAvailable') : $t('dashboard.milestones.progress') }}</span>
                <span class="val">{{ milestone.current_value }} / {{ milestone.target_value }}</span>
            </div>
            <div class="ms-track">
                <div class="ms-fill" :style="{ width: milestone.progress_percent + '%' }"></div>
            </div>
        </div>
    </div>
  </div>
</template>

<script setup>
defineProps(['milestone']);
</script>

<style scoped>
.milestone-card {
    background: white; 
    border: 1px solid #E2E8F0; 
    border-radius: 16px;
    padding: 1.5rem 2rem 1.5rem 1.5rem; 
    display: flex; 
    gap: 1.5rem; 
    align-items: stretch; /* Stretch children vertically */
    transition: all 0.2s; 
    position: relative; 
}
.milestone-card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.05); }

/* EXPIRED STATE */
.milestone-card.expired {
    background: #F8FAFC; border-color: #E2E8F0; opacity: 0.8;
}
.milestone-card.expired .ms-title { color: #94A3B8; }
.milestone-card.expired .ms-icon, .milestone-card.expired .svg-icon { opacity: 0.5; color: #94A3B8; }
.milestone-card.expired .ms-fill { background: #CBD5E1; }

.tag-expired {
    font-size: 0.7rem; background: #FEE2E2; color: #EF4444; 
    padding: 2px 8px; border-radius: 6px; margin-left: 8px; font-weight: 700; 
    text-transform: uppercase; border: 1px solid #FECACA;
}

.icon-wrapper {
    width: 50px; height: 50px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    background: #F1F5F9; border-radius: 12px;
}
.ms-icon { width: 100%; height: 100%; object-fit: contain; }
.svg-icon { width: 28px; height: 28px; color: #4B72CF; }

.ms-content { 
    flex-grow: 1; 
    width: 100%; 
    display: flex; 
    flex-direction: column; /* Ensure vertical stacking */
}

.ms-title { font-size: 1.1rem; font-weight: 700; color: #1E293B; margin: 0 0 0.5rem 0; display: flex; align-items: center; flex-wrap: wrap; gap: 5px; }
.lvl-badge { font-weight: 400; color: #64748B; font-size: 0.9rem; }
.ms-desc { font-size: 0.9rem; color: #64748B; margin: 0 0 1.5rem 0; line-height: 1.4; }

/* PUSH PROGRESS TO BOTTOM */
.progress-area {
    margin-top: auto; /* Pushes this container to the bottom */
}

.ms-labels { display: flex; justify-content: space-between; font-size: 0.8rem; font-weight: 600; margin-bottom: 6px; color: #4B72CF; }
.ms-track { height: 8px; background: #F1F5F9; border-radius: 4px; overflow: hidden; }
.ms-fill { height: 100%; background: #4B72CF; border-radius: 4px; transition: width 0.5s ease; }

.milestone-card.completed .ms-fill { background: #10B981; }
.milestone-card.completed .ms-labels { color: #10B981; }
</style>