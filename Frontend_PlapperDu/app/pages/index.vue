<template>
  <div class="page">
  </div>
</template>

<script setup>
definePageMeta({
  middleware: [
    function (to, from) {
      return navigateTo('/login')
    },
  ],
});
</script>
