<template>
  <div class="profile-card">
    <div class="profile-card__header">
      <h2 class="profile-card__title">{{ t('profile.children.title') }}</h2>
    </div>

    <div class="children-card__actions">
      <button
        class="btn btn--secondary children-card__add"
        :aria-label="t('profile.children.addChild')"
        @click="$emit('add')"
      >
        <span class="children-card__add-icon" aria-hidden="true">+</span>
        <span class="children-card__add-label">{{ t('profile.children.addChild') }}</span>
      </button>
    </div>

    <hr class="profile-card__divider" />

    <div class="children-stack">
      <div
        v-for="child in displayChildren"
        :key="child.id"
        class="profile-card--active-row"
        :class="{ 'is-active': child.isActive }"
        @click="handleEditProfile(child)"
      >
        <div class="profile-info">
          <div class="profile-info__avatar">
            {{ (child.name || '?').charAt(0).toUpperCase() }}
          </div>
          <div class="profile-info__details">
            <span class="profile-info__name">{{ child.name || 'Unknown' }}</span>
            <span v-if="child.isActive" class="badge badge--active">{{ activeLabel }}</span>
          </div>
        </div>

        <div class="row-actions">
          <div v-if="props.canEdit || props.canDelete" class="row-actions__menu" @click.stop>
            <button
              class="menu-trigger"
              type="button"
              :aria-label="menuLabel"
              aria-haspopup="menu"
              :aria-expanded="activeChildMenuId === child.id"
              @click.stop="toggleChildMenu(child.id)"
            >
              <svg class="menu-trigger__icon" viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M3 17.25V21h3.75L17.8 9.95l-3.75-3.75L3 17.25zm2.92 2.33H5v-.92l9.06-9.06.92.92L5.92 19.58zM20.7 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34a.9959.9959 0 0 0-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"
                />
              </svg>
            </button>
            <div
              v-if="activeChildMenuId === child.id"
              class="action-menu"
              role="menu"
            >
              <button
                v-if="props.canEdit"
                class="action-menu__item"
                role="menuitem"
                @click.stop="handleChildEdit(child)"
              >
                {{ editLabel }}
              </button>
              <button
                v-if="props.canDelete"
                class="action-menu__item action-menu__item--danger"
                role="menuitem"
                @click.stop="handleChildDelete(child.id)"
              >
                {{ deleteLabel }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { computed, onMounted, onBeforeUnmount, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import { useChildrenStore } from '~/stores/childrenStore';

const props = defineProps({
  children: { type: Array, default: null },
  activeChildId: { type: [Number, String, null], default: null },
  canDelete: { type: Boolean, default: false },
  canEdit: { type: Boolean, default: false }
});

const { t } = useI18n();
const childrenStore = useChildrenStore();
const emit = defineEmits(['add', 'deleteChild', 'editChild']);
const activeChildMenuId = ref(null);

const displayChildren = computed(() => {
  if (props.children !== null && Array.isArray(props.children)) return props.children;
  return childrenStore.children;
});

const handleEditProfile = (_child) => {};

const toggleChildMenu = (childId) => {
  activeChildMenuId.value =
    activeChildMenuId.value === childId ? null : childId;
};

const closeChildMenu = () => {
  activeChildMenuId.value = null;
};

const handleChildDelete = (childId) => {
  closeChildMenu();
  emit('deleteChild', childId);
};

const handleChildEdit = (child) => {
  closeChildMenu();
  emit('editChild', child);
};

const deleteLabel = computed(() => {
  const translated = t('global.delete');
  return translated === 'global.delete' ? 'Löschen' : translated || 'Löschen';
});

const editLabel = computed(() => {
  const translated = t('profile.children.editAction');
  return translated === 'profile.children.editAction' ? 'Bearbeiten' : translated || 'Bearbeiten';
});

const menuLabel = computed(() => {
  const translated = t('profile.children.menuLabel');
  return translated === 'profile.children.menuLabel' ? 'Aktionen' : translated || 'Aktionen';
});

const activeLabel = computed(() => {
  const translated = t('profile.children.activeStatus');
  return translated === 'profile.children.activeStatus' ? 'AKTIV' : translated || 'AKTIV';
});

onMounted(async () => {
  if (childrenStore.children.length === 0) {
    await childrenStore.fetchChildren();
  }
});

onMounted(() => {
  document.addEventListener('click', closeChildMenu);
});

onBeforeUnmount(() => {
  document.removeEventListener('click', closeChildMenu);
});
</script>

<style lang="scss" scoped>
@use "~/assets/css/profile.scss" as *;

.profile-card {
  position: relative;

  &__header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  &__title {
    margin-bottom: 0;
  }
}

.children-card__actions {
  margin: 0.5rem 0 1rem;
}

.children-card__add-icon {
  margin-right: 0.4rem;
  font-size: 1.1rem;
  line-height: 1;
}

@media (max-width: 37.5rem) {
  .children-card__actions {
    position: absolute;
    top: 1.75rem;
    right: 2rem;
    margin: 0;
  }

  .children-card__add {
    width: 2.5rem;
    min-width: 2.5rem;
    height: 2.5rem;
    padding: 0;
    border-radius: 999px;
  }

  .children-card__add-label {
    display: none;
  }

  .children-card__add-icon {
    margin-right: 0;
    font-size: 1.25rem;
  }

  .profile-card__title {
    padding-right: 5rem;
  }
}

.children-stack {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  cursor: pointer;
}

.profile-card--active-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.9rem 1.25rem;
  background-color: #ffffff;
  border: 1px solid #e1e7f4;
  border-radius: 16px;
  transition: all 0.2s ease;

  &.is-active {
    background-color: #eef3ff;
    border: 2px solid #8fb0ff;

    .profile-info__avatar {
      background-color: var(--brand-blue);
      color: white;
      box-shadow: 0 4px 10px rgba(90, 135, 233, 0.2);
    }
  }

  .profile-info {
    display: flex;
    align-items: center;
    gap: 1rem;
    flex: 1 1 auto;
    min-width: 0;

    &__avatar {
      width: 3.1rem;
      height: 3.1rem;
      min-width: 3.1rem;
      min-height: 3.1rem;
      flex: 0 0 3.1rem;
      border-radius: 50%;
      background-color: #e8efff;
      color: var(--brand-blue);
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 1.1rem;
      border: 1px solid #c9d6ff;
    }

    &__details {
      display: flex;
      align-items: center;
      gap: 0.75rem;
      flex: 1 1 auto;
      min-width: 0;
      flex-wrap: wrap;
    }

    &__name {
      font-weight: 700;
      color: var(--text-main);
      min-width: 0;
      overflow-wrap: break-word;
    }
  }
}

.row-actions {
  display: flex;
  gap: 0.5rem;
  position: relative;
  flex: 0 0 auto;
}

.btn-outline {
  border: 1px solid var(--brand-blue);
  background: white;
  color: var(--brand-blue);
  border-radius: 999px;
  padding: 0.35rem 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s ease;
}

.btn-outline:hover {
  background: #eef3ff;
}

.row-actions__menu {
  position: relative;
}

.menu-trigger {
  width: 2.25rem;
  height: 2.25rem;
  border-radius: 999px;
  border: 1px solid #d9e0f2;
  background: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.15s ease;
}

.menu-trigger:hover {
  background: #eef3ff;
  border-color: #c9d6ff;
}

.menu-trigger__icon {
  width: 1.1rem;
  height: 1.1rem;
  fill: var(--brand-blue);
}

.action-menu {
  position: absolute;
  top: calc(100% + 0.4rem);
  right: 0;
  min-width: 10rem;
  background: #ffffff;
  border: 1px solid #e1e7f4;
  border-radius: 12px;
  box-shadow: 0 12px 24px rgba(15, 23, 42, 0.15);
  padding: 0.35rem;
  z-index: 20;
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
}

.action-menu__item {
  border: none;
  background: transparent;
  text-align: left;
  padding: 0.55rem 0.75rem;
  border-radius: 8px;
  font-weight: 600;
  color: #1f2937;
  cursor: pointer;
}

.action-menu__item:hover {
  background: #f1f5ff;
}

.action-menu__item--danger {
  color: #b91c1c;
}

.action-menu__item--danger:hover {
  background: #fff1f2;
}

.badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.35rem 0.9rem;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  letter-spacing: 0;
}

.badge--active {
  background: #f0fdf4;
  color: #16a34a;
  border: 1px solid #86efac;
  padding: 0.35rem 0.9rem;
  font-size: 0.8rem;
  font-weight: 600;
  line-height: 1.1;
}

</style>
