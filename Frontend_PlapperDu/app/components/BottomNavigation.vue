<template>
  <nav class="mobile-nav-container">
    <div class="nav-content">
      
      <NuxtLink 
        id="mobile-nav-dashboard"
        class="nav-item" 
        :to="localePath('/dashboard')"
      >
        <div class="icon-box home-icon"></div>
        <span class="label">{{ $t('navigationBar.HomeIcon')}}</span>
      </NuxtLink>

      <NuxtLink 
        id="mobile-nav-learn"
        class="nav-item" 
        :to="localePath('/modules')" 
        :class="{ active: $route.path.startsWith('/modules') }"
      >
        <div class="icon-box learn-icon"></div>
        <span class="label">{{ $t('navigationBar.LearnIcon') }}</span>
      </NuxtLink>

      <NuxtLink id="mobile-nav-challenges" class="nav-item" :to="localePath('/challenges')">
        <div class="icon-box train-icon"></div>
        <span class="label">{{ $t('navigationBar.TrainIcon') }}</span>
      </NuxtLink>

      <NuxtLink 
        id="mobile-nav-progress"
        class="nav-item" 
        :to="localePath('/progress')"
      >
        <div class="icon-box progress-icon"></div>
        <span class="label">{{ $t('navigationBar.ProgressIcon')  }}</span>
      </NuxtLink>

      <NuxtLink 
        id="mobile-nav-profile"
        class="nav-item" 
        :to="localePath('/profile')"
      >
        <div class="icon-box profile-icon"></div>
        <span class="label">{{ $t('navigationBar.ProfileIcon') }}</span>
      </NuxtLink>

    </div>
  </nav>
</template>

<script setup>
const localePath = useLocalePath()
</script>

<style scoped lang="scss">
.home-icon { -webkit-mask-image: url('~/assets/images/home.svg'); mask-image: url('~/assets/images/home.svg'); }
.learn-icon { -webkit-mask-image: url('~/assets/images/book.svg'); mask-image: url('~/assets/images/book.svg'); }
.train-icon { -webkit-mask-image: url('~/assets/images/training.svg'); mask-image: url('~/assets/images/training.svg'); }
.progress-icon { -webkit-mask-image: url('~/assets/images/1.svg'); mask-image: url('~/assets/images/1.svg'); }
.profile-icon { -webkit-mask-image: url('~/assets/images/profile.svg'); mask-image: url('~/assets/images/profile.svg'); }

.mobile-nav-container {
  position: fixed;
  bottom: 20px;
  left: 0;
  right: 0;
  display: flex;
  justify-content: center;
  z-index: 1000;
  pointer-events: none;
}

.nav-content {
  pointer-events: auto;
  background: var(--white);
  padding: 0.8rem 1rem;
  border-radius: 50px;
  box-shadow: 0 4px 25px rgba(0,0,0,0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: clamp(0.8rem, 2vw, 1.5rem);
  width: 90%;
  max-width: 400px;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-decoration: none;
  gap: 4px;
  flex: 1;
  transition: transform 0.2s;

  .icon-box {
    width: 24px;
    height: 24px;
    background-color: #bfbfbf;
    -webkit-mask-repeat: no-repeat;
    mask-repeat: no-repeat;
    -webkit-mask-position: center;
    mask-position: center;
    -webkit-mask-size: contain;
    mask-size: contain;
  }

  .label {
    font-size: 0.7rem;
    font-weight: 600;
    color: #bfbfbf;
  }

  &.router-link-active, &.active {
    transform: translateY(-2px);
    
    .icon-box {
      background-color: var(--brand-blue-hover);
    }
    
    .label {
      color: var(--brand-blue-hover);
    }
  }
}
</style>