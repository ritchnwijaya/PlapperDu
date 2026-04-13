<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useAuthStore } from '~/stores/auth';
import { useApiClient } from '~/composables/apiClient';

const authStore = useAuthStore();
const {
  fetchCurrentUser: fetchCurrentUserApi,
  fetchFamilies: fetchFamiliesApi,
  fetchChildren: fetchChildrenApi,
  createChild: createChildApi,
  deleteChild: deleteChildApi,
  fetchFamilyRoles: fetchFamilyRolesApi,
  createFamilyInvite: createFamilyInviteApi
} = useApiClient();

const currentUser = ref<any>(null);
const families = ref<any[]>([]);
const children = ref<any[]>([]);
const newChild = ref({
  name: '',
  birthdate: '',
  gender: 'M',
  main_language: 'de'
});

const selectedFamily = ref<any>(null);
const roles = ref<any[]>([]);
const inviteRole = ref<number | null>(null);
const inviteCode = ref<string | null>(null);

const fetchUser = async () => {
  try {
    const response = await fetchCurrentUserApi();
    currentUser.value = response;
    // Optionally update store if needed, but for debug let's rely on fresh data
    if (authStore.user) {
        Object.assign(authStore.user, response.data);
    }
  } catch (e) {
    console.error('Error fetching user', e);
  }
};

const fetchFamilies = async () => {
  try {
    const response = await fetchFamiliesApi();
    families.value = response;
    // Auto-select first family if none selected
    if (families.value.length > 0 && !selectedFamily.value) {
      selectedFamily.value = families.value[0];
    }
  } catch (e) {
    console.error('Error fetching families', e);
  }
};

const fetchChildren = async () => {
  try {
    const response = await fetchChildrenApi();
    children.value = response;
  } catch (e) {
    console.error('Error fetching children', e);
  }
};

const addChild = async () => {
  if (!selectedFamily.value) {
    alert('Please select a family first.');
    return;
  }
  
  try {
    await createChildApi({
      ...newChild.value,
      family_id: selectedFamily.value.id
    });
    // Refresh list
    await fetchChildren();
    // Reset form
    newChild.value = { name: '', birthdate: '', gender: 'M', main_language: 'de' };
  } catch (e: any) {
    console.error('Error adding child', e);
    alert('Failed to add child: ' + (e.response?.data?.detail || e.message));
  }
};

const deleteChild = async (childId: number) => {
  if (!confirm('Are you sure you want to delete this child?')) return;
  
  try {
    await deleteChildApi(childId);
    await fetchChildren();
  } catch (e: any) {
    console.error('Error deleting child', e);
    alert('Failed to delete child: ' + (e.response?.data?.detail || e.message));
  }
};

const fetchRoles = async () => {
  try {
    const response = await fetchFamilyRolesApi();
    roles.value = response;
    // Default to 'Editor' or first role
    const editor = roles.value.find((r: any) => r.name === 'Editor');
    if (editor) inviteRole.value = editor.id;
    else if (roles.value.length > 0) inviteRole.value = roles.value[0].id;
  } catch (e) {
    console.error('Error fetching roles', e);
  }
};

const generateInvite = async () => {
  if (!selectedFamily.value || !inviteRole.value) return;
  try {
    const response = await createFamilyInviteApi(selectedFamily.value.id, inviteRole.value);
    inviteCode.value = response.code;
  } catch (e: any) {
    console.error('Error generating invite', e);
    alert('Failed to generate invite: ' + (e.response?.data?.detail || e.message));
  }
};

const getMyRole = (family: any) => {
  // Use currentUser.value if available, otherwise fallback to authStore
  const username = currentUser.value?.username || authStore.user?.username;
  
  if (!username || !family.members) return 'Unknown';
  const me = family.members.find((m: any) => m.username === username);
  return me ? me.role : 'Unknown';
};

const selectFamily = (family: any) => {
  selectedFamily.value = family;
};

// Computed property to filter children for the selected family
const filteredChildren = computed(() => {
  if (!selectedFamily.value) return [];
  return children.value.filter((c: any) => c.family_id === selectedFamily.value.id);
});

onMounted(async () => {
  await fetchUser(); // Fetch user first to ensure we have the username for role matching
  fetchFamilies();
  fetchChildren();
  fetchRoles();
});
</script>

<template>
  <div class="debug-profile">
    <h1>Debug Profile</h1>
    
    <section class="user-info">
      <h2>User Info</h2>
      <p><strong>Username:</strong> {{ currentUser?.username || authStore.user?.username }}</p>
      <p><strong>Email:</strong> {{ currentUser?.email || authStore.user?.email }}</p>
    </section>

    <div class="dashboard-grid">
      <section class="families-list">
        <h2>My Families</h2>
        <ul v-if="families.length" class="family-selection-list">
          <li 
            v-for="family in families" 
            :key="family.id"
            :class="{ active: selectedFamily?.id === family.id }"
            @click="selectFamily(family)"
          >
            <div class="family-header">
              <strong>{{ family.name }}</strong> (ID: {{ family.id }})
              <span class="role-badge">{{ getMyRole(family) }}</span>
            </div>
            
            <div class="family-details" v-if="selectedFamily?.id === family.id">
              <div class="permissions-box">
                <strong>My Permissions:</strong> 
                <span v-if="family.my_permissions?.length">
                  {{ family.my_permissions.join(', ') }}
                </span>
                <span v-else>None</span>
              </div>
              
              <details>
                <summary>Members ({{ family.members?.length }})</summary>
                <ul>
                  <li v-for="member in family.members" :key="member.id">
                    {{ member.username }} - {{ member.role }}
                  </li>
                </ul>
              </details>
            </div>
          </li>
        </ul>
        <p v-else>No families found.</p>
      </section>

      <section class="family-content" v-if="selectedFamily">
        <h2>{{ selectedFamily.name }} - Children</h2>
        
        <ul v-if="filteredChildren.length" class="children-list">
          <li v-for="child in filteredChildren" :key="child.id">
            <div class="child-info">
              <strong>{{ child.name }}</strong> 
              <br>
              Age: {{ child.age_in_months }} months
            </div>
            <button @click="deleteChild(child.id)" class="btn-delete">Delete</button>
          </li>
        </ul>
        <p v-else>No children in this family.</p>

        <div class="add-child-box">
          <h3>Add Child to {{ selectedFamily.name }}</h3>
          <form @submit.prevent="addChild">
            <div class="form-group">
              <label>Name:</label>
              <input v-model="newChild.name" required placeholder="Child Name" />
            </div>
            <div class="form-group">
              <label>Birthdate:</label>
              <input type="date" v-model="newChild.birthdate" required />
            </div>
            <div class="form-group">
              <label>Gender:</label>
              <select v-model="newChild.gender">
                <option value="M">Male</option>
                <option value="F">Female</option>
              </select>
            </div>
            <div class="form-group">
                <label>Main Language:</label>
                <input v-model="newChild.main_language" placeholder="de" />
            </div>
            <button type="submit" class="btn-primary">Add Child</button>
          </form>
        </div>

        <div class="invite-box" v-if="selectedFamily.my_permissions?.includes('add_familyinvite')">
          <h3>Invite to {{ selectedFamily.name }}</h3>
          <div class="form-group">
            <label>Role:</label>
            <select v-model="inviteRole">
              <option v-for="role in roles" :key="role.id" :value="role.id">
                {{ role.name }}
              </option>
            </select>
          </div>
          <button @click="generateInvite" class="btn-primary">Generate Invite Code</button>
          
          <div v-if="inviteCode" class="invite-result">
            <p>Share this code:</p>
            <div class="code-display">{{ inviteCode }}</div>
          </div>
        </div>
      </section>
      <section v-else class="family-content placeholder">
        <p>Select a family to view details and manage children.</p>
      </section>
    </div>
  </div>
</template>

<style scoped>
.debug-profile {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
  font-family: sans-serif;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: 1fr 2fr;
  gap: 20px;
  margin-top: 20px;
}

.family-selection-list {
  list-style: none;
  padding: 0;
}

.family-selection-list li {
  padding: 15px;
  border: 1px solid #ddd;
  margin-bottom: 10px;
  cursor: pointer;
  border-radius: 8px;
  transition: all 0.2s;
}

.family-selection-list li:hover {
  background-color: #f5f5f5;
}

.family-selection-list li.active {
  border-color: #4CAF50;
  background-color: #f0fff0;
  box-shadow: 0 2px 5px rgba(0,0,0,0.1);
}

.family-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.role-badge {
  background: #eee;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 0.8em;
}

.permissions-box {
  margin: 10px 0;
  font-size: 0.9em;
  color: #666;
}

.children-list li {
  background: white;
  padding: 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.btn-delete {
  background: #ff4444;
  color: white;
  border: none;
  padding: 5px 10px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9em;
}

.btn-delete:hover {
  background: #cc0000;
  border: 1px solid #eee;
  margin-bottom: 5px;
  border-radius: 4px;
}

.add-child-box {
  margin-top: 20px;
  padding: 20px;
  background: #f9f9f9;
  border-radius: 8px;
  border: 1px solid #eee;
}

.form-group {
  margin-bottom: 10px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
}

.form-group input, .form-group select {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.btn-primary {
  background: #4CAF50;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 4px;
  cursor: pointer;
}

.btn-primary:hover {
  background: #45a049;
}

.invite-box {
  margin-top: 20px;
  padding: 20px;
  background: #e8f5e9;
  border-radius: 8px;
  border: 1px solid #c8e6c9;
}

.invite-result {
  margin-top: 15px;
  padding: 10px;
  background: white;
  border-radius: 4px;
  border: 1px dashed #4CAF50;
  text-align: center;
}

.code-display {
  font-size: 1.5em;
  font-weight: bold;
  color: #2E7D32;
  letter-spacing: 2px;
  margin-top: 5px;
}
</style>
