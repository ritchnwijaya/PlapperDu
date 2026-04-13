<template>
  <div class="account-container">
    <div class="module-nav-header">
      <button class="back-link" @click="goBack">
        <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
        </svg>
        {{ t('account.backToProfile') }}
      </button>
    </div>
    <div class="account-header">
      <div class="avatar-upload" @click.stop="toggleAvatarMenu">
        <div class="avatar-wrapper">
          <img v-if="hasAvatarImage" :src="avatarSrc" alt="Profile" class="profile-img" />
          <img v-else src="~/assets/images/profile.svg" alt="Profile" class="profile-img" />
          <div class="avatar-overlay">
            <span>{{ tf('account.changePhoto', 'Profilbild ändern') }}</span>
          </div>
        </div>
        <div v-if="showAvatarMenu" class="avatar-menu" @click.stop>
          <p class="avatar-menu__title">{{ tf('account.avatarMenuTitle', 'Profilbild verwalten') }}</p>
          <div class="avatar-menu__actions">
            <button type="button" class="avatar-menu__btn avatar-menu__btn--primary" @click="handleMenuEditProfile">
              {{ tf('account.avatarMenuChange', 'Profilbild ändern') }}
            </button>
            <button
              type="button"
              class="avatar-menu__btn avatar-menu__btn--danger"
              :disabled="avatarDeleting || !hasAvatarImage"
              @click="handleMenuDeleteAvatar"
            >
              {{ tf('account.avatarMenuRemove', 'Profilbild löschen') }}
            </button>
          </div>
          <p v-if="avatarMenuError" class="avatar-menu__error">{{ avatarMenuError }}</p>
        </div>
      </div>

      <input 
        type="file" 
        ref="fileInput" 
        @change="handleFileChange" 
        accept="image/*" 
        hidden 
      />

      <h2 class="username-display">{{ formData.username || 'User' }}</h2>
    </div>

    <form class="account-form" @submit.prevent="saveProfile">
    <div class="form-group">
        <label>{{ tf('account.userName', 'Benutzername') }}</label>
        <input type="text" disabled class="input-disabled" :value="formData.username" :placeholder="tf('account.userName', 'Benutzername')" />
      </div>

      <div class="form-group">
        <label>{{ tf('account.fullName', 'Vollständiger Name') }}</label>
        <input type="text" v-model="formData.fullName" :placeholder="tf('account.fullNamePlaceholder', 'Dein Name')" />
      </div>

      <div class="form-group">
        <label>{{ tf('account.email', 'E-Mail') }}</label>
        <input type="email" disabled class="input-disabled" :value="formData.email" />
      </div>

      <div class="form-group">
        <label>{{ tf('account.role', 'Rolle') }}</label>
        <input type="text" disabled class="input-disabled" :value="roleLabel" />
      </div>

      <div class="form-actions">
        <button type="button" class="btn-delete" @click="openDeleteModal">
          {{ tf('account.deleteProfile', 'Profil löschen') }}
        </button>
        <button type="submit" class="btn-save" :disabled="saving">
          {{ tf('common.saveChanges', 'Änderungen speichern') }}
        </button>
      </div>
      <p v-if="deleteError && !showDeleteModal" class="error-message">{{ deleteError }}</p>
    </form>
  </div>

  <ClientOnly>
    <div
      v-if="showDeleteModal"
      class="modal-overlay"
      @click.self="closeDeleteModal"
    >
      <div class="confirm-modal">
        <h3 class="modal-title">
          {{ tf('account.deleteProfileConfirmTitle', 'Profil löschen?') }}
        </h3>
        <p class="modal-subtitle">
          {{ tf('account.deleteProfileConfirmText', 'Dein Profil wird dauerhaft gelöscht.') }}
        </p>
        <p v-if="deleteError" class="error-message">{{ deleteError }}</p>
        <div class="confirm-actions">
          <button class="btn-secondary" type="button" @click="closeDeleteModal" :disabled="deleteLoading">
            {{ tf('global.cancel', 'Abbrechen') }}
          </button>
          <button class="btn-danger" type="button" @click="confirmDeleteProfile" :disabled="deleteLoading">
            {{ deleteLoading ? tf('common.loading', 'Lädt...') : tf('account.deleteProfileConfirmButton', 'Profil löschen') }}
          </button>
        </div>
      </div>
    </div>
  </ClientOnly>
</template>

/**
 * My Account page – view/edit user profile and delete account.
 *
 * Features:
 * - Avatar upload / removal with preview.
 * - Edit full name (username and email are read-only).
 * - Delete profile with confirmation modal.  The backend enforces Leader
 *   transfer rules and cleans up orphaned families/children on deletion.
 */
<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, computed } from 'vue';
import { useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import { useAuth } from '~/composables/useAuth';
import { useApiClient } from '~/composables/apiClient';
const { t } = useI18n();
const router = useRouter();
const config = useRuntimeConfig();
const fileInput = ref(null);      // Reference to the HTML input
const previewImage = ref(null);   // The temporary URL for the image
const selectedFile = ref(null);   //
const { user, fetchMe, logout } = useAuth();
const { updateUserProfile, deleteUserProfile } = useApiClient();
const saving = ref(false);
const showAvatarMenu = ref(false);
const avatarDeleting = ref(false);
const avatarMenuError = ref('');
const showDeleteModal = ref(false);
const deleteLoading = ref(false);
const deleteError = ref('');

function goBack() {
    router.push('/profile');
}

const triggerFileInput = () => {
  if (fileInput.value) {
    fileInput.value.click();
  }
};

const toggleAvatarMenu = () => {
  showAvatarMenu.value = !showAvatarMenu.value;
};

const closeAvatarMenu = () => {
  showAvatarMenu.value = false;
};

const handleMenuEditProfile = () => {
  closeAvatarMenu();
  triggerFileInput();
};

const handleMenuDeleteAvatar = async () => {
  if (!hasAvatarImage.value || avatarDeleting.value) return;
  avatarDeleting.value = true;
  avatarMenuError.value = '';
  try {
    await updateUserProfile({ avatar: null });
    if (user.value) {
      user.value = { ...(user.value || {}), avatar: null };
    }
    formData.avatar = '';
    previewImage.value = null;
    selectedFile.value = null;
    closeAvatarMenu();
  } catch (err) {
    avatarMenuError.value =
      err?.response?.data?.detail ||
      err?.message ||
      tf('account.avatarDeleteError', 'Profilbild konnte nicht gelöscht werden.');
  } finally {
    avatarDeleting.value = false;
  }
};

const handleFileChange = (event) => {
  const file = event.target.files[0];
  if (file) {
    selectedFile.value = file;

    previewImage.value = URL.createObjectURL(file);
  }
};

// translation helper to avoid leaking raw keys
const tf = (key, fallback) => {
  const translated = t(key);
  if (!translated || translated === key) return fallback;
  return translated;
};

const formData = reactive({
  username: '',
  email: '',
  fullName: '',
  role: '',
  avatar: ''
});

const hydrateFromUser = () => {
  if (!user.value) return;
  formData.username = user.value.username || '';
  formData.email = user.value.email || '';
  formData.fullName = user.value.full_name || user.value.name || '';
  formData.role = user.value.role || '';
  formData.avatar = user.value.avatar || '';
  previewImage.value = null;
  selectedFile.value = null;
};

const roleLabel = computed(() => {
  const roleKey = formData.role ? `roles.${formData.role}` : '';
  if (roleKey) {
    const translated = t(roleKey);
    if (translated && translated !== roleKey) {
      return translated;
    }
  }
  return formData.role || '';
});

const apiBaseUrl = computed(() => {
  const base = config.public.apiBaseUrl || 'http://127.0.0.1:8000';
  const trimmed = base.replace(/\/+$/, '');
  return trimmed.replace(/\/api\/v1\/?$/, '');
});

const avatarSrc = computed(() => {
  if (previewImage.value) {
    return previewImage.value;
  }
  if (formData.avatar) {
    if (formData.avatar.startsWith('http')) {
      return formData.avatar;
    }
    if (formData.avatar.startsWith('/')) {
      return `${apiBaseUrl.value}${formData.avatar}`;
    }
    return `${apiBaseUrl.value}/${formData.avatar}`;
  }
  return '';
});

const hasAvatarImage = computed(() => !!previewImage.value || !!formData.avatar);

const resetForm = () => {
  hydrateFromUser();
};

const openDeleteModal = () => {
  deleteError.value = '';
  showDeleteModal.value = true;
};

const closeDeleteModal = () => {
  if (deleteLoading.value) return;
  showDeleteModal.value = false;
};

const confirmDeleteProfile = async () => {
  deleteLoading.value = true;
  deleteError.value = '';
  try {
    await deleteUserProfile();
    await logout();
  } catch (err) {
    deleteError.value =
      err?.response?.data?.detail ||
      err?.message ||
      tf('account.deleteProfileError', 'Profil konnte nicht gelöscht werden.');
  } finally {
    deleteLoading.value = false;
  }
};

const saveProfile = async () => {
  saving.value = true;
  try {
    let response;
    if (selectedFile.value) {
      const payload = new FormData();
      payload.append('full_name', formData.fullName || '');
      payload.append('avatar', selectedFile.value);
      response = await updateUserProfile(payload);
    } else {
      response = await updateUserProfile({
        full_name: formData.fullName || '',
      });
    }
    if (response && typeof response === 'object') {
      user.value = { ...(user.value || {}), ...response };
    }
    await fetchMe().catch(() => {});
    hydrateFromUser();
    router.push('/profile');
  } catch (err) {
    console.error('Failed to save profile:', err);
  } finally {
    saving.value = false;
  }
};

onMounted(async () => {
  if (!user.value) {
    await fetchMe().catch(() => {});
  }
  hydrateFromUser();
});

onMounted(() => {
  document.addEventListener('click', closeAvatarMenu);
});

onBeforeUnmount(() => {
  document.removeEventListener('click', closeAvatarMenu);
});
</script>

<style lang="scss" scoped>
@use "~/assets/css/profile.scss" as *;

.account-container {
  max-width: 500px;
  margin: 2rem auto;
  padding: 0 1rem;
}

.account-header {
  text-align: center;
  margin-bottom: 2.5rem;

  .avatar-upload {
    display: inline-block;
    cursor: pointer;
    position: relative;

    .avatar-wrapper {
      position: relative;
      width: 120px;
      height: 120px;
      border-radius: 50%;
      overflow: hidden;
      border: 4px solid white;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);

      .profile-img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }

      .avatar-overlay {
        position: absolute;
        inset: 0;
        background: rgba(0, 0, 0, 0.4);
        display: flex;
        align-items: center;
        justify-content: center;
        opacity: 0;
        transition: opacity 0.2s ease;
        
        span {
          color: white;
          font-size: 0.75rem;
          font-weight: 700;
          text-transform: uppercase;
        }
      }

      &:hover .avatar-overlay {
        opacity: 1;
      }
    }
  }

  .avatar-menu {
    position: absolute;
    top: calc(100% + 0.75rem);
    left: 50%;
    transform: translateX(-50%);
    min-width: 220px;
    background: #ffffff;
    border: 1px solid #e1e7f4;
    border-radius: 14px;
    box-shadow: 0 14px 28px rgba(15, 23, 42, 0.15);
    padding: 0.85rem;
    z-index: 10;
  }

  .avatar-menu__title {
    font-size: 0.85rem;
    font-weight: 700;
    color: #475569;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    margin: 0 0 0.75rem;
  }

  .avatar-menu__actions {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .avatar-menu__btn {
    width: 100%;
    padding: 0.6rem 0.75rem;
    border-radius: 10px;
    font-weight: 700;
    border: none;
    cursor: pointer;
    transition: transform 0.1s ease, box-shadow 0.2s ease;
  }

  .avatar-menu__btn:disabled {
    cursor: not-allowed;
    opacity: 0.6;
    box-shadow: none;
  }

  .avatar-menu__btn--primary {
    background: var(--brand-blue);
    color: #ffffff;
    box-shadow: 0 6px 12px rgba(90, 135, 233, 0.2);
  }

  .avatar-menu__btn--primary:hover {
    background: var(--brand-blue-hover);
  }

  .avatar-menu__btn--danger {
    background: #fee2e2;
    color: #b91c1c;
  }

  .avatar-menu__btn--danger:hover {
    background: #fecaca;
  }

  .avatar-menu__error {
    margin: 0.65rem 0 0;
    font-size: 0.85rem;
    color: #b91c1c;
  }

  .username-display {
    margin-top: 1rem;
    font-size: 1.5rem;
    font-weight: 700;
    color: #111827;
  }
}

.account-form {
  background: white;
  padding: 2rem;
  border-radius: 16px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  gap: 1.5rem;

  .form-group {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;

    label {
      font-size: 0.875rem;
      font-weight: 600;
      color: #374151;
    }

    input, .select-input {
      padding: 0.75rem 1rem;
      border: 1px solid #d1d5db;
      border-radius: 10px;
      font-size: 1rem;
      transition: all 0.2s;

      &:focus {
        outline: none;
        border-color: var(--brand-blue);
        box-shadow: 0 0 0 3px rgba(90, 135, 233, 0.18);
      }
    }

    .input-disabled {
      background-color: #f9fafb;
      color: #6b7280;
      cursor: not-allowed;
    }
  }
}

.form-actions {
  display: flex;
  gap: 1rem;
  margin-top: 1rem;

  button {
    flex: 1;
    padding: 0.875rem;
    border-radius: 10px;
    font-weight: 700;
    font-size: 1rem;
    cursor: pointer;
    transition: transform 0.1s active;
  }

  .btn-cancel {
    background: #f3f4f6;
    border: 1px solid #e5e7eb;
    color: #374151;
    &:hover { background: #e5e7eb; }
  }

  .btn-save {
    background: var(--brand-blue);
    border: none;
    color: white;
    &:hover { background: var(--brand-blue-hover); }
  }

  .btn-delete {
    background: #fff5f5;
    border: 1px solid #fecaca;
    color: #b91c1c;
    &:hover { background: #fee2e2; }
  }
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
}

.confirm-modal {
  background: #ffffff;
  border-radius: 16px;
  padding: 2rem;
  width: min(90vw, 420px);
  box-shadow: 0 16px 32px rgba(15, 23, 42, 0.18);
}

.modal-title {
  font-size: 1.4rem;
  font-weight: 700;
  color: #111827;
  margin-bottom: 0.5rem;
}

.modal-subtitle {
  color: #4b5563;
  margin-bottom: 1rem;
}

.confirm-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 1.25rem;
}

.btn-secondary,
.btn-danger {
  flex: 1;
  padding: 0.75rem 1rem;
  border-radius: 10px;
  font-weight: 700;
  cursor: pointer;
}

.btn-secondary {
  background: #f3f4f6;
  border: 1px solid #e5e7eb;
  color: #374151;
}

.btn-danger {
  background: #dc2626;
  border: 1px solid #dc2626;
  color: #ffffff;
}

.error-message {
  color: #b91c1c;
  font-size: 0.9rem;
  margin-top: 0.5rem;
}
</style>
