<template>
  <nav class="desktop-nav-bar">
    <div class="nav-content"> 
    <div class="logo">
      <img src="~/assets/images/PlapperDu.svg" alt="Logo" />
      <h1>PlapperDu</h1>
    </div>

    <div v-if="!isOnboarding" class="nav-links">
      <NuxtLink 
        id="mobile-nav-dashboard"
        :to="localePath('/dashboard')" 
        class="nav-item"
      >
        {{ $t("navigationBar.HomeIcon") }}
      </NuxtLink>

      <NuxtLink 
        v-if="!isOnboarding"
        id="mobile-nav-learn"
        :to="localePath('/modules')" 
        class="nav-item" 
        :class="{ active: $route.path.startsWith('/modules') }"
      >
        {{ $t("navigationBar.LearnIcon") }}
      </NuxtLink>

      <NuxtLink 
        id="mobile-nav-challenges"
        :to="localePath('/challenges')" 
        class="nav-item"
        v-if="!isOnboarding"
      >
        {{ $t("navigationBar.TrainIcon") }}
      </NuxtLink>

      <NuxtLink 
        id="mobile-nav-progress"
        :to="localePath('/progress')" 
        class="nav-item"
        v-if="!isOnboarding"
      >
        {{ $t("navigationBar.ProgressIcon") }}
      </NuxtLink>
    </div>

    <div v-if="!isOnboarding" class="profile-section">
      <ChildButton />
      <NotificationBell />
      <NuxtLink :to="localePath('/profile')" class="profile-icon">
        <div class="avatar-circle" :class="{ 'has-image': hasAvatar }">
          <img v-if="hasAvatar" :src="avatarSrc" alt="Profile" />
          <img v-else src="~/assets/images/profile.svg" alt="Profile" />
        </div>
      </NuxtLink>
    </div>
    </div>
  </nav>
</template>

<script setup>
import { computed, onMounted, watch } from 'vue';
import { useAuth } from '~/composables/useAuth';
import { useChildrenStore } from '~/stores/childrenStore';
import { useRoute } from 'vue-router'; // Ensure useRoute is available


const localePath = useLocalePath();
const config = useRuntimeConfig();
const { user, fetchMe } = useAuth();
const childrenStore = useChildrenStore();
const route = useRoute();

const apiBaseUrl = computed(() => {
  const base = config.public.apiBaseUrl || 'http://127.0.0.1:8000';
  const trimmed = base.replace(/\/+$/, '');
  return trimmed.replace(/\/api\/v1\/?$/, '');
});

const isOnboardingFlow = computed(() => {
  const restrictedPaths = [
    '/onboarding/parent',
    '/onboarding/child'
  ];
  
  return restrictedPaths.some(path => route.path.includes(path));
});

const isOnboarding = computed(() => route.meta.hideNav === true);

const hasAvatar = computed(() => !!user.value?.avatar);

const avatarSrc = computed(() => {
  const avatar = user.value?.avatar;
  if (avatar) {
    if (avatar.startsWith('http')) {
      return avatar;
    }
    if (avatar.startsWith('/')) {
      return `${apiBaseUrl.value}${avatar}`;
    }
    return `${apiBaseUrl.value}/${avatar}`;
  }
  return '/assets/images/profile.svg';
});

onMounted(async () => {
  if (!user.value) {
    await fetchMe().catch(() => {});
  }
});

</script>

<style scoped lang="scss">

.desktop-nav-bar {
  width: 100%;
  background-color: #f5f7fA;
  position: sticky;
  top: 0;
  z-index: 1000;
  box-shadow: var(--shadow-soft); 
}

.nav-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 90%;
  margin: 0 auto;
  height: 5rem;
}

.logo h1 {
  font-family: sans-serif;
  font-weight: 800;
  font-size: 2.3rem;
  color: #415eb3; 
  margin: 0;

  
}

.logo{
  display: flex;
  justify-content: center;
  align-items: center;
  flex-direction: row;
  gap: 0.5rem;
  img {
    width: 3.5rem;
    height: 3.5rem;
    object-fit: contain; 
  }
}

.nav-links {
  display: flex;
  gap: 1rem;
}

@media(min-width: 55rem){
  .nav-links{
    gap: 2.5rem;
  }
}

.nav-item {
  text-decoration: none;
  font-weight: 600;
  font-size: 1.1rem;
  color: var(--text-main);
  position: relative;
  padding: 1.5rem 0; /* Increased padding for larger clickable area */
  transition: color 0.2s;

  &:hover {
    color: var(--brand-blue-dark);
  }

  &.router-link-active, &.active {
    color: var(--text-main); 
    
    &::after {
      content: '';
      position: absolute;
      bottom: 1rem; /* Adjusted for new padding */
      left: 0;
      width: 100%;
      height: 3px; 
      background-color: var(--brand-blue-hover);
      border-radius: 2px;
    }
  }
}

.profile-section {
  display: flex;
  align-items: center;
  gap: 1rem;
}


.avatar-circle {
  width: 3rem;
  height: 3rem;
  background-color: var(--primary-blue); 
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
  transition: transform 0.2s;
  overflow: hidden;

  &:hover {
    transform: scale(1.05);
  }

  img {
    width: 1.5rem;
    height: 1.5rem;
    filter: invert(1); 
  }
}

.avatar-circle.has-image {
  background-color: transparent;
}

.avatar-circle.has-image img {
  width: 100%;
  height: 100%;
  filter: none;
  object-fit: cover;
}
</style>
