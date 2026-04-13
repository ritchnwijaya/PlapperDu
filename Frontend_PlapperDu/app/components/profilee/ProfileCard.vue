<template>
  <div class="profile-card">
    <div class="profile-card__header">
      <h2 class="profile-card__title">{{ t("profile.main.title") }}</h2>
    </div>

    <div class="profile-card__content">
      <div class="profile-card__main">
        <NuxtLink
          :to="localePath('/myAccount')"
          class="member-link"
        >
          <div class="member-row">
          <div class="member-row__avatar" :class="{ 'has-image': hasAvatar }">
            <img v-if="hasAvatar" :src="avatarSrc" alt="Profile" />
            <span v-else>{{ getInitial }}</span>
          </div>
            <div class="member-row__details">
              <div class="member-row__name">{{ user?.username }}</div>
              <div class="member-row__email">{{ user?.email }}</div>
            </div>
          </div>
        </NuxtLink>

        <NuxtLink :to="localePath('/myAccount')" class="btn btn--secondary profile-edit-btn">
          {{ t('profile.details.edit') }}
        </NuxtLink>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useI18n } from "vue-i18n";
const { t } = useI18n();
const { user, fetchMe } = useAuth();
const localePath = useLocalePath();
import { computed, onMounted } from "vue";
const config = useRuntimeConfig();

const apiBaseUrl = computed(() => {
  const base = config.public.apiBaseUrl || "http://127.0.0.1:8000";
  const trimmed = base.replace(/\/+$/, "");
  return trimmed.replace(/\/api\/v1\/?$/, "");
});

const getInitial = computed(() => {
  return user.value?.username
    ? user.value.username.charAt(0).toUpperCase()
    : "?";
});

const hasAvatar = computed(() => !!user.value?.avatar);

const avatarSrc = computed(() => {
  const avatar = user.value?.avatar;
  if (!avatar) return "";
  if (avatar.startsWith("http")) return avatar;
  if (avatar.startsWith("/")) return `${apiBaseUrl.value}${avatar}`;
  return `${apiBaseUrl.value}/${avatar}`;
});

onMounted(async () => {
  if (!user.value) {
    await fetchMe();
  }
});
</script>

<style lang="scss" scoped>
@use "~/assets/css/profile.scss" as *;

.member-row {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.5rem 0;
  border-radius: 0.75rem;
  cursor: pointer;

  &__avatar {
    width: 3.25rem;
    height: 3.25rem;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #e8efff;
    border: 1px solid #c9d6ff;
    border-radius: 999px;
    color: var(--brand-blue);
    font-weight: 700;
    flex-shrink: 0;
  }

  &__avatar img {
    width: 100%;
    height: 100%;
    border-radius: inherit;
    object-fit: cover;
  }

  &__details {
    display: flex;
    flex-direction: column;
    line-height: 1.4;
    word-break: break-all;
    overflow-wrap: break-word;
  }

  &__name {
    font-weight: 700;
    color: $color-text-main;
  }

  &__email {
    font-size: 0.9rem;
    color: $color-text-muted;
  }
}

.profile-card__header {
  margin-bottom: 1rem;
}

.profile-card__main {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.5rem;
  flex-wrap: wrap;
}

.profile-edit-btn {
  height: 40px;
  padding: 0 1.5rem;
  white-space: nowrap;
  text-decoration: none;
}

.member-link {
  text-decoration: none;
  color: inherit;
  flex: 1;
}

@media (max-width: 37.5rem) {
  .profile-card__main {
    flex-direction: column;
    align-items: stretch;
  }

  .profile-edit-btn {
    width: 100%;
    justify-content: center;
  }
}
</style>
