<template>
  <div class="profile-card">
    <div class="profile-card__header">
      <h2 class="profile-card__title">{{ t("profile.settings.title") }}</h2>
    </div>

    <div class="settings">
      <ul class="list">
        <li>
          <NuxtLink class="list-item-link" :to="localePath('/profile-settings/notification')">
            <span>{{ t("profile.settings.notifications") }}</span>
            <span class="settings-arrow">›</span>
          </NuxtLink>
        </li>
        <li>
          <NuxtLink class="list-item-link" :to="localePath('/profile-settings/language')">
            <span>{{ t("profile.settings.appLanguage") }}</span>
            <span class="settings-arrow">›</span>
          </NuxtLink>
        </li>
        <li>
          <NuxtLink class="list-item-link" :to="localePath('/profile-settings/passwordReset')">
            <span>{{t('profile.settings.changePassword')}}</span>
            <span class="settings-arrow">›</span>
          </NuxtLink>
        </li>
      </ul>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useApiClient } from "~/composables/apiClient";
import { useChildrenStore } from "~/stores/childrenStore";
import { useFamilyStore } from "~/stores/familyStore";
const { t } = useI18n();
const localePath = useLocalePath();
const router = useRouter();
const { leaveFamily } = useApiClient();
const familyStore = useFamilyStore();
const childrenStore = useChildrenStore();

const hasFamily = computed(() => familyStore.families.length > 0);
const isLeader = computed(() => familyStore.activeFamily?.my_role === "Leader");
const leaderCount = computed(() => {
  const members = familyStore.activeFamily?.members || [];
  return members.filter((member) => member.role === "Leader").length;
});
const isLastLeader = computed(() => isLeader.value && leaderCount.value <= 1);
const showLeaveConfirm = ref(false);
const showLeaderBlocked = ref(false);
const leaveLoading = ref(false);
const leaveError = ref("");

const translateWithFallback = (key, fallback) => {
  const translated = t(key);
  if (!translated || translated === key) return fallback;
  return translated;
};

const leaveFamilyLabel = computed(() =>
  translateWithFallback("profile.settings.leaveFamily", "Familie verlassen")
);

const openLeaveModal = () => {
  const activeFamily = familyStore.activeFamily;
  if (!activeFamily) return;
  if (isLastLeader.value) {
    showLeaderBlocked.value = true;
    return;
  }
  leaveError.value = "";
  showLeaveConfirm.value = true;
};

const closeLeaveModal = () => {
  showLeaveConfirm.value = false;
  leaveError.value = "";
};

const closeLeaderBlocked = () => {
  showLeaderBlocked.value = false;
};

const confirmLeaveFamily = async () => {
  const activeFamily = familyStore.activeFamily;
  if (!activeFamily) return;
  leaveLoading.value = true;
  leaveError.value = "";
  try {
    const response = await leaveFamily(activeFamily.id);
    await familyStore.fetchFamilies();

    if (!response?.has_family) {
      familyStore.$reset();
      childrenStore.clearData();
      closeLeaveModal();
      router.push(localePath("/onboarding/parent"));
      return;
    }

    await childrenStore.fetchChildren();
    closeLeaveModal();
  } catch (error) {
    const message =
      error?.response?.data?.detail ||
      error?.message ||
      translateWithFallback(
        "profile.settings.leaveFamilyError",
        "Familie konnte nicht verlassen werden."
      );
    if (typeof message === "string" && message.toLowerCase().includes("leader")) {
      closeLeaveModal();
      showLeaderBlocked.value = true;
      return;
    }
    leaveError.value = message;
  } finally {
    leaveLoading.value = false;
  }
};
</script>

<style lang="scss" scoped>
@use "~/assets/css/profile.scss" as *;

.profile-card {
  &__header {
    margin-bottom: 1rem;
    border-bottom: 1px solid #e1e7f4;
    padding-bottom: 0.75rem;
  }

  .list {
    list-style: none;
    padding: 0;
    margin: 0;

    li {
      margin-bottom: 0.5rem;
    }

    .list-item-link,
    .list-item-button {
      display: flex; 
      justify-content: space-between;
      align-items: center;
      padding: 0.85rem 1rem; 
      border-radius: 16px;
      text-decoration: none;
      color: #1f2a44;
      border: 1px solid #e1e7f4;
      background: #f8faff;
      transition: all 0.2s ease;

      &:hover {
        background: #eef3ff;
      }
    }

    .list-item-button {
      width: 100%;
      font-size: inherit;
      font-family: inherit;
      text-decoration: none;
      cursor: pointer;
      border: 1px solid #f2c7c7;
      background: #fff5f5;
      color: #b91c1c;

      .settings-arrow{
        color: #b91c1c
      }

      &:hover{
        background: #fee2e2;

      }
    }
  }

  .settings-arrow {
    color: var(--brand-blue);
    font-size: 1.4rem; 
    line-height: 1;
  }
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.45);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 3000;
  padding: 1rem;
}

.modal-card {
  background: #ffffff;
  padding: 1.75rem;
  border-radius: 20px;
  width: 100%;
  max-width: 420px;
  box-shadow: 0 18px 40px rgba(15, 23, 42, 0.2);
  text-align: left;
}

.modal-title {
  font-size: 1.35rem;
  font-weight: 800;
  color: #1a202c;
  margin-bottom: 0.5rem;
}

.modal-text {
  color: #4b5563;
  margin-bottom: 1rem;
}

.modal-error {
  color: #e53e3e;
  margin-bottom: 0.75rem;
  font-weight: 600;
}

.modal-actions {
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
}

.modal-btn {
  border: none;
  border-radius: 999px;
  padding: 0.6rem 1.2rem;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s ease;
}

.modal-btn--ghost {
  background: #f4f6fb;
  color: #4a5568;
  border: 1px solid #d9e0f2;
}

.modal-btn--danger {
  background: #dc2626;
  color: #ffffff;
}

.modal-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}
</style>
