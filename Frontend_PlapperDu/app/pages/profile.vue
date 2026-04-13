<template>
  <div class="profile-page">
    <h1 class="profile-title">{{ t('navigationBar.ProfileIcon') }}</h1>

    <div class="profilee-page">
      <ProfileeProfileCard />

      <div v-if="families && families.length" class="family-toolbar">
        <button class="btn btn--secondary family-add-btn" @click="openCreateFamilyModal">
          + {{ t("profile.family.create") }}
        </button>
        <button class="btn btn--secondary family-add-btn" @click="openJoinFamilyModal">
          + {{ t("profile.family.join") }}
        </button>

        <div class="family-switch">
          <span class="family-switch__label">
            {{ t("profile.family.switch") }}
          </span>
          <select v-model="selectedFamilyId" class="family-select">
            <option v-for="family in families" :key="family.id" :value="family.id">
              {{ family.name }}
            </option>
          </select>
        </div>
      </div>

      <section v-if="families && families.length" class="profile-card family-overview">
        <div class="family-top-row">
          <div>
            <h3 class="family-title">
              {{ t("profile.family.current") }}:
              {{ selectedFamily?.name || '-' }}
            </h3>
            <p class="family-subtitle">
              {{ selectedFamily?.members?.length || 0 }}
              {{ t("profile.family.Member") }}
            </p>
          </div>

        </div>

        <div class="family-actions">
          <button
            v-if="canInvite"
            class="btn btn--secondary family-actions__add"
            :aria-label="t('profile.family.addPersonBtn')"
            @click="openInviteModal"
          >
            <span class="family-actions__add-icon" aria-hidden="true">+</span>
            <span class="family-actions__add-label">{{ t("profile.family.addPersonBtn") }}</span>
          </button>
          <button
            class="btn btn--danger-outline family-actions__leave"
            @click="openLeaveFamilyModal"
          >
            {{ t("profile.family.leaveFamily") }}
          </button>
        </div>

        <div class="family-members">
          <div
            v-for="member in familyMembers"
            :key="member.id"
            class="family-member-row"
          >
            <div class="member-left">
              <div class="member-avatar">
                <img
                  v-if="member.avatar"
                  :src="memberAvatarSrc(member.avatar)"
                  :alt="member.name || 'Profile'"
                />
                <span v-else>{{ (member.name || '?').charAt(0).toUpperCase() }}</span>
              </div>
              <div class="member-info">
                <div class="member-name">{{ member.name }}</div>
                <span v-if="member.role" class="member-role">{{ member.role }}</span>
              </div>
            </div>
            <div v-if="member.canRemove" class="member-actions" @click.stop>
              <button
                class="menu-trigger"
                type="button"
                :aria-label="t('profile.family.memberActions', 'Mitglied Aktionen')"
                aria-haspopup="menu"
                :aria-expanded="activeMemberMenuId === member.id"
                @click.stop="toggleMemberMenu(member.id)"
              >
                <svg class="menu-trigger__icon" viewBox="0 0 24 24" aria-hidden="true">
                  <path
                    d="M3 17.25V21h3.75L17.8 9.95l-3.75-3.75L3 17.25zm2.92 2.33H5v-.92l9.06-9.06.92.92L5.92 19.58zM20.7 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34a.9959.9959 0 0 0-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"
                  />
                </svg>
              </button>
              <div
                v-if="activeMemberMenuId === member.id"
                class="action-menu"
                role="menu"
              >
                <button
                  class="action-menu__item"
                  role="menuitem"
                  @click="openRoleModal(member)"
                >
                  {{ t("profile.family.changeRole") }}
                </button>
                <button
                  class="action-menu__item action-menu__item--danger"
                  role="menuitem"
                  @click="handleMemberRemove(member.id)"
                >
                  {{ t("profile.family.permissions.remove_familymember") }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <ProfileeChildrenCard
        :children="filteredChildren"
        :activeChildId="activeChildId"
        :canDelete="canDeleteChildren"
        :canEdit="canEditChildren"
        @add="handleAddChild"
        @deleteChild="handleDeleteChild"
        @editChild="openEditChildModal"
      />

      <ProfileeSettingsCard />
      <button class="logout" @click="handleLogout">
        {{ t("profile.logout") }}
      </button>
    </div>
  </div>

  <ClientOnly>
    <div
      v-if="showInviteModal"
      class="modal-overlay"
      @click.self="closeInviteModal"
    >
      <div class="add-person-modal">
        <h3 class="modal-title">
          {{ t("profile.family.addPersonModalTitle") }}
        </h3>
        <p class="modal-subtitle" v-if="selectedFamily">{{ selectedFamily.name }}</p>
        <p v-if="inviteError" class="error-message">{{ inviteError }}</p>

        <div v-if="selectedFamily && canInvite">
          <label class="form-label">{{ t("profile.family.role") }}</label>
          <select v-model="inviteRoleId" class="form-input">
            <option v-for="role in roles" :key="role.id" :value="role.id">
              {{ role.name }}
            </option>
          </select>

          <button
            class="search-button icon-button"
            @click="generateInvite"
            :disabled="inviteLoading || !inviteRoleId"
          >
            <span v-if="inviteLoading">{{ t("onboarding.loading") }}</span>
            <span v-else>
              {{ t("profile.family.generateInvite") }}
            </span>
          </button>

          <div v-if="inviteCode" class="share-code-box">
            <div class="code-label">
              {{
                t("profile.family.inviteCodeTitle")
              }}
            </div>
            <button
              class="code-value code-value--clickable"
              type="button"
              :aria-label="t('profile.family.copyInviteCode')"
              @click="copyInviteCode"
            >
              {{ inviteCode }}
            </button>
            <p v-if="inviteCopied" class="code-copied">
              {{ t("profile.family.inviteCopied") }}
            </p>
            <p class="share-hint">
              {{
                t(
                  "profile.family.inviteCodeHint",
                  "Teile den Code mit neuen Mitgliedern."
                )
              }}
            </p>
          </div>
        </div>

        <div v-else-if="!selectedFamily">
          <p class="error-message">
            {{ t("profile.family.noFamily") }}
          </p>
        </div>

        <div v-else-if="!canInvite">
          <p class="error-message">
            {{ t("profile.family.noPermission") }}
          </p>
        </div>

        <button class="close-modal-btn" @click="closeInviteModal">
          {{ t("global.cancel") }}
        </button>
      </div>
    </div>
  </ClientOnly>

  <ClientOnly>
    <div
      v-if="showJoinFamilyModal"
      class="modal-overlay"
      @click.self="closeJoinFamilyModal"
    >
      <div class="add-person-modal">
        <h3 class="modal-title">
          {{ t("profile.family.joinTitle") }}
        </h3>
        <p class="modal-subtitle">
          {{ t("profile.family.joinDescription") }}
        </p>
        <input
          class="form-input"
          v-model="joinFamilyCode"
          :placeholder="t('profile.family.joinPlaceholder')"
        />
        <p v-if="joinFamilyError" class="error-message">{{ joinFamilyError }}</p>
        <button
          class="search-button icon-button"
          @click="handleJoinFamily"
          :disabled="joinFamilyLoading || !joinFamilyCode"
        >
          <span v-if="joinFamilyLoading">{{ t("onboarding.loading") }}</span>
          <span v-else>{{ t("profile.family.joinSubmit") }}</span>
        </button>
        <button class="close-modal-btn" @click="closeJoinFamilyModal">
          {{ t("global.cancel") }}
        </button>
      </div>
    </div>
  </ClientOnly>

  <ClientOnly>
    <div
      v-if="showRoleModal"
      class="modal-overlay"
      @click.self="closeRoleModal"
    >
      <div class="add-person-modal">
        <h3 class="modal-title">
          {{ t("profile.family.changeRole") }}
        </h3>
        <p class="modal-subtitle" v-if="roleTargetMember">
          {{ roleTargetMember.name }}
        </p>
        <p v-if="roleUpdateError" class="error-message">{{ roleUpdateError }}</p>

        <label class="form-label">
          {{ t("profile.family.role") }}
        </label>
        <select v-model="roleUpdateId" class="form-input">
          <option v-for="role in roles" :key="role.id" :value="role.id">
            {{ role.name }}
          </option>
        </select>

        <button
          class="search-button icon-button"
          @click="submitRoleChange"
          :disabled="roleUpdateLoading || !roleUpdateId"
        >
          <span v-if="roleUpdateLoading">{{ t("onboarding.loading") }}</span>
          <span v-else>
            {{ t("profile.family.changeRole") }}
          </span>
        </button>

        <button class="close-modal-btn" @click="closeRoleModal">
          {{ t("global.cancel") }}
        </button>
      </div>
    </div>
  </ClientOnly>

  <ClientOnly>
    <div
      v-if="showEditChildModal"
      class="modal-overlay"
      @click.self="closeEditChildModal"
    >
      <div class="add-person-modal">
        <h3 class="modal-title">
          {{ t("profile.children.editTitle") }}
        </h3>
        <p class="modal-subtitle" v-if="editChildTarget">
          {{ editChildTarget.name }}
        </p>
        <p v-if="editChildError" class="error-message">{{ editChildError }}</p>

        <label class="form-label">
          {{ t("profile.children.editNameLabel") }}
        </label>
        <input
          class="form-input"
          v-model="editChildForm.name"
          :placeholder="t('profile.children.editNamePlaceholder')"
        />
        <p v-if="editChildErrors.name" class="error-message">{{ editChildErrors.name }}</p>

        <label class="form-label">
          {{ t("profile.children.editBirthdateLabel") }}
        </label>
        <input
          class="form-input"
          type="date"
          v-model="editChildForm.birthdate"
        />
        <p v-if="editChildErrors.birthdate" class="error-message">{{ editChildErrors.birthdate }}</p>

        <button
          class="search-button icon-button"
          @click="submitEditChild"
          :disabled="editChildLoading"
        >
          <span v-if="editChildLoading">{{ t("onboarding.loading") }}</span>
          <span v-else>{{ t("profile.children.editSave") }}</span>
        </button>

        <button class="close-modal-btn" @click="closeEditChildModal">
          {{ t("global.cancel") }}
        </button>
      </div>
    </div>
  </ClientOnly>

  <!-- Create Family Modal -->
  <ClientOnly>
    <div
      v-if="showCreateFamilyModal"
      class="modal-overlay"
      @click.self="closeCreateFamilyModal"
    >
      <div class="add-person-modal">
        <h3 class="modal-title">
          {{ t("profile.family.createTitle") }}
        </h3>
        <p class="modal-subtitle">
          {{ t("profile.family.createDescription") }}
        </p>
        <input
          class="form-input"
          v-model="createFamilyName"
          :placeholder="t('profile.family.createPlaceholder')"
        />
        <p v-if="createFamilyError" class="error-message">{{ createFamilyError }}</p>
        <button
          class="search-button icon-button"
          @click="handleCreateFamily"
          :disabled="createFamilyLoading || !createFamilyName.trim()"
        >
          <span v-if="createFamilyLoading">{{ t("onboarding.loading") }}</span>
          <span v-else>{{ t("profile.family.createSubmit") }}</span>
        </button>
        <button class="close-modal-btn" @click="closeCreateFamilyModal">
          {{ t("global.cancel") }}
        </button>
      </div>
    </div>
  </ClientOnly>

  <!-- Leave Family Confirmation Modal -->
  <ClientOnly>
    <div
      v-if="showLeaveFamilyModal"
      class="modal-overlay"
      @click.self="closeLeaveFamilyModal"
    >
      <div class="add-person-modal">
        <h3 class="modal-title">
          {{ t("profile.family.leaveFamily") }}
        </h3>
        <p class="modal-subtitle">
          {{ t("profile.family.leaveConfirm") }}
        </p>
        <p v-if="leaveFamilyError" class="error-message">{{ leaveFamilyError }}</p>
        <button
          class="search-button icon-button btn--danger-solid"
          @click="handleLeaveFamily"
          :disabled="leaveFamilyLoading"
        >
          <span v-if="leaveFamilyLoading">{{ t("onboarding.loading") }}</span>
          <span v-else>{{ t("profile.family.leaveFamily") }}</span>
        </button>
        <button class="close-modal-btn" @click="closeLeaveFamilyModal">
          {{ t("global.cancel") }}
        </button>
      </div>
    </div>
  </ClientOnly>

</template>

/**
 * Profile page – hub for family management, child profiles, and user settings.
 *
 * Features:
 * - Family toolbar: create / join / switch families.
 * - Family overview: member list with role badges, invite code generation,
 *   role changes, member removal, and leave-family action.
 * - Children card: list, edit, delete children; navigate to add-child flow.
 * - Settings card: links to language, notification, and password settings.
 * - Logout with full store cleanup.
 */
<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from "vue";
import { useRouter } from "vue-router";
import { useI18n } from "vue-i18n";
import { useLocalePath } from "#imports";
import { useApiClient } from "~/composables/apiClient";
import { useChildrenStore } from "~/stores/childrenStore";
import { useFamilyStore } from "~/stores/familyStore";
import { useAssessmentStore } from "~/stores/assessmentStore";
import { useAuth } from "~/composables/useAuth";

const { t } = useI18n();
const router = useRouter();
const localePath = useLocalePath();
const config = useRuntimeConfig();
const { removeFamilyMember, updateFamilyMemberRole, leaveFamily: apiFamilyLeave } = useApiClient();
const childrenStore = useChildrenStore();
const familyStore = useFamilyStore();
const assessmentStore = useAssessmentStore();
const { logout, fetchMe, user } = useAuth(); // Removed joinFamily, now in familyStore

// Refs that are now managed by store or computed from store
const inviteRoleId = ref(null);
const inviteLoading = ref(false);
const inviteError = ref("");
const showInviteModal = ref(false);
const showJoinFamilyModal = ref(false);
const joinFamilyCode = ref("");
const joinFamilyLoading = ref(false);
const joinFamilyError = ref("");
const inviteCopied = ref(false);
let inviteCopiedTimeout = null;
const activeMemberMenuId = ref(null);
const showRoleModal = ref(false);
const roleTargetMember = ref(null);
const roleUpdateId = ref(null);
const roleUpdateLoading = ref(false);
const roleUpdateError = ref("");
const showEditChildModal = ref(false);
const editChildTarget = ref(null);
const editChildLoading = ref(false);
const editChildError = ref("");
const editChildForm = ref({
  id: null,
  name: "",
  birthdate: ""
});
const editChildErrors = ref({
  name: "",
  birthdate: ""
});

// Create Family modal state
const showCreateFamilyModal = ref(false);
const createFamilyName = ref("");
const createFamilyLoading = ref(false);
const createFamilyError = ref("");

// Leave Family modal state
const showLeaveFamilyModal = ref(false);
const leaveFamilyLoading = ref(false);
const leaveFamilyError = ref("");

// Computed properties mapped to Family Store
const families = computed(() => familyStore.families);
const selectedFamilyId = computed({
  get: () => familyStore.activeFamilyId,
  set: (val) => familyStore.setActiveFamily(val)
});
const activeFamily = computed(() => familyStore.activeFamily);
const selectedFamily = computed(() => activeFamily.value); // Alias for compatibility with template
const roles = computed(() => familyStore.roles);
const inviteCode = computed(() => familyStore.currentInviteCode); // Read from store
const apiBaseUrl = computed(() => {
  const base = config.public.apiBaseUrl || "http://127.0.0.1:8000";
  const trimmed = base.replace(/\/+$/, "");
  return trimmed.replace(/\/api\/v1\/?$/, "");
});

// Role and Permissions logic (Mostly kept same but using store data)
const myRole = computed(() => {
  if (!selectedFamily.value || !user.value) return "";
  const me =
    (selectedFamily.value.members || []).find(
      (m) => m.user_id == user.value.id
    ) || null;
  return me?.role || "";
});

const normalizedRole = computed(() => {
  const role = selectedFamily.value?.my_role || myRole.value || "";
  return String(role).trim().toLowerCase();
});

const canInvite = computed(() => familyStore.canInvite);

const canRemoveMembers = computed(() => {
  const perms = selectedFamily.value?.my_permissions || [];
  return perms.some((p) =>
    ["remove_familymember", "delete_familymember", "manage_family", "change_family"].includes(p)
  );
});

const canDeleteChildren = computed(() => {
  const perms = selectedFamily.value?.my_permissions || [];
  return perms.some((p) =>
    ["delete_child", "manage_children"].includes(p)
  );
});

const canEditChildren = computed(() => {
  return ["leader", "editor"].includes(normalizedRole.value);
});


const familyMembers = computed(() =>
  (selectedFamily.value?.members || []).map((member) => ({
    id: member.id,
    name:
      member.username ||
      member.name ||
      t("profile.family.defaultMemberName", "Member"),
    avatar: member.avatar || "",
    role: member.role || "",
    canRemove:
      canRemoveMembers.value &&
      member.user_id !== user.value?.id,
  }))
);

const memberAvatarSrc = (avatar) => {
  if (!avatar) return "";
  if (avatar.startsWith("http")) return avatar;
  if (avatar.startsWith("/")) return `${apiBaseUrl.value}${avatar}`;
  return `${apiBaseUrl.value}/${avatar}`;
};

const filteredChildren = computed(() => {
  const list = childrenStore.children;
  if (!selectedFamily.value) return [];
  return list.filter((child) => child.family_id === selectedFamily.value.id);
});

// Update activeChildId to prioritize the active child of the SELECTED family.
// This prevents the "global active child" (from another family) from triggering a mismatch loop.
const activeChildId = computed(() => {
  const fid = selectedFamilyId.value;
  if (fid) {
    const childInFamily = childrenStore.children.find(c => c.family_id === fid && c.isActive);
    if (childInFamily) return childInFamily.id;
  }
  return childrenStore.activeChildId;
});

// Ensure active child belongs to the selected family
const ensureActiveChildInFamily = async (famId) => {
  if (!famId) return;
  const numFamId = Number(famId);

  const familyChildren = childrenStore.children.filter(
    (c) => c.family_id === numFamId
  );

  if (familyChildren.length > 0) {
    const active = childrenStore.children.find(c => c.id === activeChildId.value);
    
    // If no active child, or active child is not in this family
    // Use loose equality for family_id just in case one is string "1" vs 1
    if (!active || active.family_id != numFamId) {
       // Check if we have a child in this family that was previously active (Resume session)
       const previouslyActive = familyChildren.find(c => c.isActive);

       if (previouslyActive) {
           // Resume that child
           await childrenStore.setActiveChild(previouslyActive.id);
       } else {
           // Fallback to first child
           await childrenStore.setActiveChild(familyChildren[0].id);
       }
    }
  }
};

watch(selectedFamilyId, async (newVal) => {
  await ensureActiveChildInFamily(newVal);
});

// Also watch children list logic in case it loads after family
watch(() => childrenStore.children, async () => {
    if (selectedFamilyId.value) {
        await ensureActiveChildInFamily(selectedFamilyId.value);
    }
});

// Fetch functions replaced by store calls in onMounted

const openInviteModal = () => {
  // inviteCode is now computed from store, but we might want to reset the store state if needed
  // familyStore.currentInviteCode = null; // not exposed yet
  inviteError.value = "";
  // Set default role selection
  if (roles.value.length && !inviteRoleId.value) {
     const editor = roles.value.find((r) => r.name === "Editor");
     inviteRoleId.value = editor ? editor.id : roles.value[0].id;
  }
  showInviteModal.value = true;
};

const closeInviteModal = () => {
  showInviteModal.value = false;
};

const openJoinFamilyModal = () => {
  showInviteModal.value = false;
  joinFamilyCode.value = "";
  joinFamilyError.value = "";
  showJoinFamilyModal.value = true;
};

const closeJoinFamilyModal = () => {
  showJoinFamilyModal.value = false;
};

const handleJoinFamily = async () => {
  if (!joinFamilyCode.value.trim()) {
    joinFamilyError.value = t("profile.family.joinPlaceholder", "Bitte Code eingeben.");
    return;
  }
  joinFamilyLoading.value = true;
  joinFamilyError.value = "";
  try {
    // UPDATED: Use store action
    const joined = await familyStore.joinFamily(joinFamilyCode.value.trim());
    await childrenStore.fetchChildren();
    // activeFamily is auto updated in store
    showJoinFamilyModal.value = false;
  } catch (e) {
    joinFamilyError.value = e?.message || t("profile.family.joinError", "Beitritt fehlgeschlagen.");
  } finally {
    joinFamilyLoading.value = false;
  }
};

// --- Create Family Modal ---
const openCreateFamilyModal = () => {
  createFamilyName.value = "";
  createFamilyError.value = "";
  showCreateFamilyModal.value = true;
};

const closeCreateFamilyModal = () => {
  showCreateFamilyModal.value = false;
};

const handleCreateFamily = async () => {
  if (!createFamilyName.value.trim()) return;
  createFamilyLoading.value = true;
  createFamilyError.value = "";
  try {
    await familyStore.createFamily(createFamilyName.value.trim());
    await childrenStore.fetchChildren();
    showCreateFamilyModal.value = false;
  } catch (e) {
    createFamilyError.value = e?.message || t("profile.family.createError");
  } finally {
    createFamilyLoading.value = false;
  }
};

// --- Leave Family Modal ---
const openLeaveFamilyModal = () => {
  leaveFamilyError.value = "";
  showLeaveFamilyModal.value = true;
};

const closeLeaveFamilyModal = () => {
  showLeaveFamilyModal.value = false;
};

const handleLeaveFamily = async () => {
  if (!selectedFamily.value) return;
  leaveFamilyLoading.value = true;
  leaveFamilyError.value = "";
  try {
    await apiFamilyLeave(selectedFamily.value.id);
    await familyStore.fetchFamilies();
    await childrenStore.fetchChildren();
    showLeaveFamilyModal.value = false;
  } catch (e) {
    leaveFamilyError.value =
      e?.response?.data?.detail ||
      e?.message ||
      t("profile.family.leaveError");
  } finally {
    leaveFamilyLoading.value = false;
  }
};

const generateInvite = async () => {
  inviteError.value = "";
  if (!selectedFamily.value || !inviteRoleId.value || !canInvite.value) {
    inviteError.value = t("profile.family.noPermission") || "Keine Berechtigung.";
    return;
  }
  inviteLoading.value = true;
  try {
    // UPDATED: Use store action
    await familyStore.generateInvite(inviteRoleId.value);
    // inviteCode is computed from store
  } catch (e) {
    inviteError.value = e.response?.data?.detail || e.message || "Invite fehlgeschlagen.";
  } finally {
    inviteLoading.value = false;
  }
};

const copyInviteCode = async () => {
  if (!inviteCode.value) return;
  try {
    if (typeof navigator !== "undefined" && navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(inviteCode.value);
    } else if (typeof document !== "undefined") {
      const tempInput = document.createElement("input");
      tempInput.value = inviteCode.value;
      document.body.appendChild(tempInput);
      tempInput.select();
      document.execCommand("copy");
      document.body.removeChild(tempInput);
    }
    inviteCopied.value = true;
    if (inviteCopiedTimeout) clearTimeout(inviteCopiedTimeout);
    inviteCopiedTimeout = setTimeout(() => {
      inviteCopied.value = false;
    }, 1600);
  } catch (error) {
    console.error("Failed to copy invite code", error);
  }
};

const handleRemoveMember = async (memberId) => {
  if (!selectedFamily.value || !canRemoveMembers.value) return;
  const confirmed = confirm(t("profile.family.removeConfirm") || "Mitglied entfernen?");
  if (!confirmed) return;
  try {
    await removeFamilyMember(selectedFamily.value.id, memberId);
    await familyStore.fetchFamilies();
  } catch (e) {
    console.error("Error removing member", e);
    alert(
      e.response?.data?.detail ||
        e.message ||
        t("profile.family.removeError", "Mitglied konnte nicht entfernt werden.")
    );
  }
};

const toggleMemberMenu = (memberId) => {
  activeMemberMenuId.value =
    activeMemberMenuId.value === memberId ? null : memberId;
};

const closeMemberMenu = () => {
  activeMemberMenuId.value = null;
};

const handleMemberRemove = async (memberId) => {
  closeMemberMenu();
  await handleRemoveMember(memberId);
};

const openRoleModal = (member) => {
  closeMemberMenu();
  roleTargetMember.value = member;
  const matchedRole = roles.value.find((role) => role.name === member.role);
  roleUpdateId.value = matchedRole?.id || roles.value[0]?.id || null;
  roleUpdateError.value = "";
  showRoleModal.value = true;
};

const closeRoleModal = () => {
  showRoleModal.value = false;
  roleTargetMember.value = null;
  roleUpdateError.value = "";
};

const submitRoleChange = async () => {
  if (!selectedFamily.value || !roleTargetMember.value || !roleUpdateId.value) return;
  roleUpdateLoading.value = true;
  roleUpdateError.value = "";
  try {
    await updateFamilyMemberRole(
      selectedFamily.value.id,
      roleTargetMember.value.id,
      roleUpdateId.value
    );
    await familyStore.fetchFamilies();
    showRoleModal.value = false;
  } catch (e) {
    roleUpdateError.value =
      e.response?.data?.detail ||
      e.message ||
      t("profile.family.changeRoleError", "Rolle konnte nicht geändert werden.");
  } finally {
    roleUpdateLoading.value = false;
  }
};

const handleDeleteChild = async (childId) => {
  if (!canDeleteChildren.value) return;
  const confirmed = confirm(t("profile.children.deleteConfirm"));
  if (!confirmed) return;
  try {
    await childrenStore.deleteChild(childId);
    await childrenStore.fetchChildren();
  } catch (e) {
    alert(
      e.response?.data?.detail ||
        e.message ||
        t("profile.children.deleteError", "Kind konnte nicht gelöscht werden.")
    );
  }
};

const formatBirthdateInput = (value) => {
  if (!value) return "";
  if (typeof value === "string") {
    if (value.includes("T")) return value.split("T")[0];
    if (/^\d{4}-\d{2}-\d{2}/.test(value)) return value.slice(0, 10);
  }
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return "";
  return parsed.toISOString().slice(0, 10);
};

const resetEditChildErrors = () => {
  editChildErrors.value = { name: "", birthdate: "" };
};

const openEditChildModal = (child) => {
  if (!canEditChildren.value) return;
  editChildTarget.value = child;
  editChildForm.value = {
    id: child?.id ?? null,
    name: child?.name || "",
    birthdate: formatBirthdateInput(child?.birthdate)
  };
  editChildError.value = "";
  resetEditChildErrors();
  showEditChildModal.value = true;
};

const closeEditChildModal = () => {
  showEditChildModal.value = false;
  editChildTarget.value = null;
  editChildError.value = "";
  resetEditChildErrors();
};

const validateEditChild = () => {
  const errors = { name: "", birthdate: "" };
  if (!editChildForm.value.name || !editChildForm.value.name.trim()) {
    errors.name = t("profile.children.editNameRequired");
  }

  if (editChildForm.value.birthdate) {
    const parsed = new Date(editChildForm.value.birthdate);
    if (Number.isNaN(parsed.getTime())) {
      errors.birthdate = t("profile.children.editBirthdateInvalid");
    } else {
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      if (parsed > today) {
        errors.birthdate = t("profile.children.editBirthdateFuture");
      }
    }
  }

  editChildErrors.value = errors;
  return !errors.name && !errors.birthdate;
};

const submitEditChild = async () => {
  if (!editChildForm.value.id || !canEditChildren.value) return;
  if (!validateEditChild()) return;
  editChildLoading.value = true;
  editChildError.value = "";
  try {
    await childrenStore.updateChild(editChildForm.value.id, {
      name: editChildForm.value.name.trim(),
      birthdate: editChildForm.value.birthdate || null
    });
    showEditChildModal.value = false;
  } catch (e) {
    editChildError.value =
      e.response?.data?.detail ||
      e.message ||
      t("profile.children.editError");
  } finally {
    editChildLoading.value = false;
  }
};

const handleAddChild = () => {
  router.push(localePath("/onboarding/addChild"));
};

const handleLogout = async () => {
  try {
    // Reset all stores BEFORE logging out
    // This wipes Admin/Editor permissions and Child data from memory
    childrenStore.$reset();
    familyStore.$reset();
    assessmentStore.$reset();

    await logout();
    
    if (typeof window !== "undefined") {
      localStorage.clear();
    }
    
    router.push(localePath("/login"));
    
  } catch (error) {
    console.error("Logout failed:", error);
  }
};

onMounted(async () => {
  if (!user.value) await fetchMe();
  await familyStore.fetchFamilies();
  await childrenStore.fetchChildren();
  await familyStore.fetchRoles();
  // Role fetching when opening modal is a good optimization, kept logic same but pre-fetching is also fine
});

onMounted(() => {
  document.addEventListener("click", closeMemberMenu);
});

onBeforeUnmount(() => {
  document.removeEventListener("click", closeMemberMenu);
  if (inviteCopiedTimeout) clearTimeout(inviteCopiedTimeout);
});
</script>

<style scoped lang="scss">
@use "~/assets/css/profile.scss" as *;

.profile-page {
  background: var(--bg-color);
  color: var(--text-main);
  min-height: 100vh;
  max-width: 53.125rem;
  margin: 0 auto;
  padding: 4rem 0rem;
}

.profile-title {
  font-size: 2.2rem;
  font-weight: 800;
  margin: 0 0 2rem 0;
}

.profilee-page {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  max-width: 72rem;
  margin: 0 auto;
}

.family-toolbar {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.family-add-btn {
  width: auto;
}

.family-switch {
  position: relative;
  display: inline-flex;
  align-items: center;
  height: 44px;
  padding: 0 1.5rem 0 2.5rem;
  border-radius: var(--radius-btn);
  border: 1px solid var(--brand-blue);
  background: var(--brand-blue);
  color: white;
  font-weight: 600;
  cursor: pointer;
  background-image: url('data:image/svg+xml;utf8,<svg fill="%23ffffff" height="20" viewBox="0 0 24 24" width="20" xmlns="http://www.w3.org/2000/svg"><path d="M7 10l5 5 5-5z"/></svg>');
  background-repeat: no-repeat;
  background-position: left 0.75rem center;
  background-size: 1rem auto;
}

.family-switch__label {
  pointer-events: none;
  white-space: nowrap;
}

.family-select {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
  appearance: none;
}

.family-overview {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  position: relative;
}

.family-top-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

.family-title {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 800;
  color: var(--text-main);
}

.family-subtitle {
  margin: 0.3rem 0 0;
  color: var(--text-grey);
  font-weight: 600;
}

.family-actions {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.family-actions__add {
  display: inline-flex;
  align-items: center;
}

.family-actions__add-icon {
  margin-right: 0.4rem;
  font-size: 1.1rem;
  line-height: 1;
}

.family-members {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.family-member-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.85rem 1.1rem;
  border-radius: 16px;
  border: 1px solid #e1e7f4;
  background: #ffffff;
}

.member-left {
  display: flex;
  align-items: center;
  gap: 0.9rem;
}

.member-avatar {
  width: 3rem;
  height: 3rem;
  min-width: 3rem;
  min-height: 3rem;
  flex: 0 0 3rem;
  border-radius: 50%;
  background: #e8efff;
  border: 1px solid #c9d6ff;
  color: var(--brand-blue);
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}

.member-avatar img {
  width: 100%;
  height: 100%;
  border-radius: inherit;
  object-fit: cover;
}

.member-info {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.member-name {
  font-weight: 700;
  color: var(--text-main);
}

.member-role {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.2rem 0.7rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  background: #e8efff;
  color: var(--brand-blue);
  border: 1px solid #c9d6ff;
}

.member-actions {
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
  min-width: 12rem;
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

.role-badge-inline {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: #e8efff;
  color: var(--brand-blue);
  padding: 0.35rem 0.9rem;
  border-radius: 999px;
  font-weight: 700;
  font-size: 0.85rem;
  border: 1px solid #c9d6ff;
  white-space: nowrap;
}


.btn--danger-outline {
  background: #fff5f5;
  border: 1px solid #fecaca;
  color: #b91c1c;
  padding: 0.5rem 1rem;
  border-radius: var(--radius-btn);
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.btn--danger-outline:hover {
  background: #fee2e2;
}

.btn--danger-solid {
  background: #dc2626 !important;
}

.btn--danger-solid:hover {
  background: #b91c1c !important;
}

.family-actions__leave {
  font-size: 0.85rem;
}

.logout {
  width: 100%;
  padding: 0.85rem;
  border: none;
  border-radius: var(--radius-btn);
  color: white;
  font-size: 1rem;
  font-weight: 700;
  cursor: pointer;
  background-color: var(--brand-blue);
  transition: background-color 0.2s;
}

.logout:hover {
  background-color: var(--brand-blue-hover);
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

.add-person-modal {
  background: white;
  padding: 2rem;
  border-radius: 20px;
  width: 90%;
  max-width: 520px;
  box-shadow: 0 18px 40px rgba(15, 23, 42, 0.2);
}

.modal-title {
  font-size: 1.5rem;
  font-weight: 800;
  color: #1a202c;
  margin-bottom: 0.25rem;
}

.modal-subtitle {
  color: #4b5563;
  margin-bottom: 1rem;
}

.form-input {
  width: 100%;
  padding: 0.85rem 1rem;
  border: 1px solid #d9e0f2;
  border-radius: 12px;
  font-size: 1rem;
  box-sizing: border-box;
  margin-bottom: 1rem;
}

.form-label {
  display: block;
  font-weight: 600;
  margin-bottom: 0.35rem;
  color: #374151;
}

.search-button {
  font-size: 1rem;
  background: var(--brand-blue);
  color: white;
  padding: 0.85rem 1.25rem;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  width: 100%;
}

.search-button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.close-modal-btn {
  margin-top: 1rem;
  width: 100%;
  background: #f4f6fb;
  color: #4a5568;
  border: 1px solid #d9e0f2;
  padding: 0.75rem;
  border-radius: 12px;
  cursor: pointer;
}

.error-message {
  color: #e53e3e;
  margin-bottom: 0.5rem;
}

.share-code-box {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 1.25rem 1.5rem;
  border-radius: 16px;
  background: linear-gradient(
    135deg,
    rgba(90, 135, 233, 0.14) 0%,
    rgba(90, 135, 233, 0.06) 100%
  );
  border: 1px solid rgba(90, 135, 233, 0.25);
  box-shadow: 0 12px 24px rgba(90, 135, 233, 0.15);
  text-align: center;
  margin-top: 1rem;
}

.code-label {
  font-size: 0.9rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #0f172a;
  opacity: 0.75;
  margin-bottom: -0.35rem;
}

.code-value {
  font-family: "SFMono-Regular", "Consolas", "Menlo", monospace;
  font-size: 2.1rem;
  letter-spacing: 0.35rem;
  font-weight: 800;
  color: #0f172a;
  background: white;
  border-radius: 12px;
  padding: 0.85rem 1rem;
  border: 1px solid rgba(15, 23, 42, 0.08);
  box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.05);
  text-align: center;
}

.code-value--clickable {
  width: 100%;
  cursor: pointer;
}

.code-copied {
  margin: -0.2rem 0 0;
  font-weight: 600;
  color: #1f2937;
  font-size: 0.9rem;
}

.share-hint {
  color: #334155;
  font-size: 0.95rem;
  margin: 0;
}

@media (max-width: 55rem) {
  .profile-page {
    padding: 2rem 1rem;
  }

  .profile-title{
    font-size: 1.7rem;
  }

  .family-toolbar {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.5rem;
    align-items: stretch;
  }

  .family-add-btn {
    width: 100%;
    min-width: 0;
    min-height: 40px;
    height: auto;
    padding: 0.45rem 0.9rem;
    font-size: 0.9rem;
    line-height: 1.2;
    text-align: center;
  }

  .family-switch {
    grid-column: 1 / -1;
    width: 100%;
    height: 40px;
    padding: 0 1.2rem 0 2rem;
    font-size: 0.9rem;
    min-width: 0;
    justify-content: center;
  }

  .family-switch__label {
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .code-value {
    font-size: 1.4rem;
    letter-spacing: 0.18rem;
    padding: 0.7rem 0.8rem;
  }
}

@media (max-width: 37.5rem) {
  .family-toolbar {
    grid-template-columns: 1fr;
  }

  .family-switch {
    grid-column: auto;
  }

  .family-actions {
    position: static;
    margin: 0;
    width: 100%;
    display: block;
    order: 3;
  }

  .family-members {
    order: 2;
  }

  .family-top-row {
    padding-right: 5rem;
  }

  .family-actions__leave {
    width: 100%;
    min-width: 0;
    margin-top: 0.75rem;
  }

  .family-actions__add {
    position: absolute;
    top: 1.75rem;
    right: 2rem;
    height: 40px;
    width: 2.5rem;
    min-width: 2.5rem;
    padding: 0;
    border-radius: 999px;
    justify-content: center;
  }

  .family-actions__add-label {
    display: none;
  }

  .family-actions__add-icon {
    margin-right: 0;
    font-size: 1.25rem;
  }
}
</style>
