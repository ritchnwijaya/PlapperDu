<template>
  <div class="app-container">
    <!-- <header>
      <h2 class="logo">Logo</h2>
      <nav class="navigation">
        <NuxtLink class="link">Home</NuxtLink>
        <NuxtLink class="link">About</NuxtLink>
        <NuxtLink class="link">Services</NuxtLink>
        <NuxtLink class="link">Contact</NuxtLink>
        <NuxtLink class="login" :to="localePath('/login')">Login</NuxtLink>
      </nav>
    </header> -->
    <main class="content">
      <slot />
    </main>
  </div>
</template>

<script setup>
</script>

<style scoped lang="scss">
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}


.logo {
  font-size: 2rem;
  color: #fff;
  user-select: none;
}

.content {
  flex: 1;
  display: flex;
  justify-content: center; 
  align-items: center;
  padding: 1rem; 
  overflow-y: auto;
  background-color: #fff;;
}

@media (min-width: 37.5rem) {

  .content {
    background-color: var(--bg-primary);
  }

}
</style>
