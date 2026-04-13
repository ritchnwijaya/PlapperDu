<template>
  <div v-if="filteredChildren.length > 1" class="combined-child-button">
    <div class="icon-section">
      <img class="child-icon" src="~/assets/images/kid.svg" alt="childswitch">
    </div>
    
    <div class="select-section">
      <select
        :value="selectedId"
        @change="handleChildChange"
        class="nav-child-select"
      >
        <option
          v-for="child in filteredChildren"
          :key="child.id"
          :value="child.id"
        >
          {{ child.name }}
        </option>
      </select>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { useChildrenStore } from "~/stores/childrenStore";
import { useFamilyStore } from "~/stores/familyStore";

const childrenStore = useChildrenStore();
const familyStore = useFamilyStore();

const filteredChildren = computed(() => {
  const activeFamilyId = familyStore.activeFamilyId;
  if (!activeFamilyId) return []; 
  return childrenStore.children.filter(c => c.family_id === activeFamilyId);
});

const currentActiveId = computed(() => {
  const active = childrenStore.children.find(c => c.isActive);
  if (active) return active.id;
  
  if (filteredChildren.value.length > 0) return filteredChildren.value[0].id;
  return null;
});

const selectedId = ref(childrenStore.activeChildId);

watch(() => childrenStore.activeChildId, (newId) => {
  selectedId.value = newId;
}, { immediate: true });

async function handleChildChange(event) {
  const newId = Number(event.target.value);
  selectedId.value = newId; // Update UI instantly
  await childrenStore.setActiveChild(newId);
}

</script>
<style lang="scss" scoped>
.combined-child-button {
  position: relative; 
  display: flex;
  align-items: center;
  background-color: var(--primary-blue);
  border: 1px solid var(--primary-blue);
  border-radius: 999px;
  height: 3rem;
  width: 3rem; 
  justify-content: center;
  transition: transform 0.2s ease;
  cursor: pointer;

  &:hover {
    transform: scale(1.05);
  }

  

  .icon-section {
    pointer-events: none; // Let clicks pass through to the select
    display: flex;
    align-items: center;
    flex-shrink: 0;
    z-index: 1; 

    .child-icon {
      width: 1.8rem;
      height: 1.8rem;
      filter: invert(1);
    }
  }

  .select-section {
    position: absolute; // Cover the whole button on mobile
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    
    .nav-child-select {
      width: 100%;
      height: 100%;
      opacity: 0; // Invisible on mobile but clickable
      cursor: pointer;
    }
  }
}

@media (min-width: 37.5rem) {
  .combined-child-button {
    width: 10rem; 
    padding: 0 0.5rem 0 1rem;
    justify-content: flex-start;

    &:focus-within {
    outline: none;
    box-shadow: 0 0 0 3px rgba(90, 135, 233, 0.5); 
    border-color: white; 
  }

    .select-section {
      position: relative; // Reset position for desktop pill look
      display: block;
      width: auto;
      
      .nav-child-select {
        opacity: 1; // Show the text on desktop
        min-width: 6rem;
        padding-left: 0.5rem;
        padding-right: 2rem;
      }
    }
  }
}

.nav-child-select {
  background: transparent;
  border: none;
  color: white; 
  font-weight: 700;
  appearance: none;
  background-image: url('data:image/svg+xml;utf8,<svg fill="white" height="16" viewBox="0 0 24 24" width="16" xmlns="http://www.w3.org/2000/svg"><path d="M7 10l5 5 5-5z"/></svg>');
  background-repeat: no-repeat;
  background-position: right 0.25rem center;

  &:focus {
    outline: none;
  }
}

option {
  color: #1E293B;
  background-color: white;
}
</style>