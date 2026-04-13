<template>
  <div class="app-layout">
    
    <DesktopNavigation class="desktop-only" />

    <header class="mobile-header mobile-only">
      <!-- <h1 class="brand-logo">PlapperDu</h1> -->
      <div class="logo">
        <img src="~/assets/images/PlapperDu.svg" alt="Logo" />
        <h1 class="brand-logo">PlapperDu</h1>
      </div>
      <div class="buttons">
        <ChildButton />
        <NotificationBell />
      </div>
    </header>

    <main class="main-content">
      <slot />
    </main>

    <BottomNavigation class="mobile-only" />
    
    <InteractiveTutorial />
    
  </div>
</template>

<script setup>
// No imports needed for components in components/ directory!
</script>

<style scoped lang="scss">
.desktop-only { display: none; }
.mobile-only { display: flex; }

.main-content {
  min-height: 100vh;
  padding-bottom: 6.25rem; 
}

.mobile-header {
  position: sticky;
  top: 0;
  z-index: 100;
  background-color: var(--bg-color);
  backdrop-filter: blur(0.5rem);
  border-bottom: 1px solid rgba(0,0,0,0.05);
  width: 100%;
  padding: 1rem 1.5rem;
  display: flex;
  align-items: center;
  justify-content: space-between; 
}

.brand-logo {
  font-family: sans-serif;
  font-weight: 800;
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

.buttons{
  display: flex;
  flex-direction: row;
  gap: 1rem;
}

@media (min-width: 65rem) {
  .desktop-only { display: flex; }
  .mobile-only { display: none; }
  .main-content { padding-bottom: 0; }
  .brand-logo{display: none;}
}

@media (max-width: 37.5rem) {
  .brand-logo {
    display: none;
  }
}
</style>