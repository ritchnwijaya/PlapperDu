<template>
    <div class="child-settings-page">
        <div class="page-container">
            <button class="back-button" @click="$router.back()">
                <span class="icon-symbol">←</span> {{ t('childSettings.back') || 'Zurück' }}
            </button>

            <h1 class="page-title">{{ t('childSettings.title') || 'Profil bearbeiten' }} - {{ formData.name }}</h1>

            <div class="details-card">
                <div class="avatar-section">
                    <h2 class="section-title">{{ t('childSettings.avatarTitle') || 'Profilbild' }}</h2>
                    <div class="avatar-edit-wrapper">
                        <div 
                            class="large-avatar"
                            :style="childImage ? `background-image: url(${childImage})` : ''"
                            @click="openAvatarModal"
                        >
                             <span v-if="!childImage">{{ formData.name.charAt(0) }}</span> 
                        </div>
                        <button class="edit-avatar-button" @click="openAvatarModal" aria-label="Profilbild bearbeiten">
                            <span class="icon-symbol edit-icon">✏️</span>
                        </button>
                    </div>
                </div>

                <div class="form-group">
                    <label for ="name"> {{ t('childSettings.nameLabel')}}</label>
                    <input
                        id="name"
                        v-model="formData.name"
                        type="text"
                        class="form-input"
                        :placeholder="t('childSettings.namePlaceholder')"
                    />
                </div> 

                <h2 class="section-title password-title" style="margin-top: 3rem;">
                    {{ t('childSettings.languageTitle')}}
                </h2>

                <div class="form-group">
                    <label for="child-language">{{ t('childSettings.languageLabel')}}</label>
                    <select id="child-language" v-model="formData.language" class="form-input">
                        <option
                            v-for="lang in availableLanguages"
                            :key="lang.code"
                            :value="lang.code"
                        >
                        {{ lang.name}}
                        </option>
                    </select>
                </div>
                <button
                    class="save-button"
                    @click="saveChanges"
                    :disabled="!hasChanges"
                    >
                    {{ t('childSettings.saveButton')}}
                </button>
                
                <div class="divider"></div>

                <button class="delete-account-button" @click="confirmDelete">
                    {{ t('childSettings.deleteButton')}}
                </button>
            </div>
        </div>
<ClientOnly>
        <div v-if="showAvatarModal" class="modal-overlay" @click.self="closeAvatarModal">
            <div class="avatar-modal">
                <h3 class="modal-title"> {{ t('avatar.title') || 'Profilbild wählen'}}</h3>

                <div class="avatar-suggestions">
                    <h4> {{ t('avatar.suggestions') || 'Vorschläge'}} </h4>
                    <div class="suggestion-list">
                        <div
                            v-for="avatar in suggestedAvatars"
                            :key="avatar.id"
                            class="suggestion-item"
                            @click="selectSuggestedAvatar(avatar)"
                            :style="{ backgroundColor: avatar.color}"
                        ></div>
                    </div>
                </div>

                <div class="upload-section">
                    <h4> {{ t('avatar.upload') || 'Eigenes Bild hochladen'}}</h4>
                    <input
                        type="file"
                        ref="imageFileInput"
                        @change="handleImageUpload"
                        accept="image/*"
                        style="display: none;"
                    />
                    <button class="upload-button" @click="$refs.imageFileInput.click()">
                        {{ t('avatar.uploadButton') || 'Datei auswählen'}}
                    </button>
                </div>

                <button class="close-modal-btn" @click="closeAvatarModal">
                    {{ t('avatar.closeButton') || 'Schließen'}}
                </button>
            </div>
        </div>
        </ClientOnly>
    </div> 
    </template>
       

<script setup>

import { useRoute, useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import { ref, reactive, computed } from 'vue';

const { t } = useI18n();
const route = useRoute();
const router = useRouter();

const childId = route.params.id; 


const showAvatarModal = ref(false);
const imageFileInput = ref(null); 
const suggestedAvatars = ref([
    { id: 1, color: '#1abc9c' },
    { id: 2, color: '#3498db' },
    { id: 3, color: '#f39c12' },
    { id: 4, color: '#9b59b6' },
    { id: 5, color: '#e74c3c' },
    { id: 6, color: '#2ecc71' }
]);



const initialData = {
    name: childId == 1 ? 'Leo' : 'Mia', 
    language: 'de',
    image: null
};

const formData = reactive({
    name: initialData.name,
    language: initialData.language,
});

const childImage = ref(initialData.image); 

const availableLanguages = ref([
    { code: 'de', name: 'Deutsch' },
    { code: 'en', name: 'Englisch' },
    { code: 'viet', name: 'Vietnamesisch' },
]);



const hasChanges = computed(() => {
    return formData.name !== initialData.name ||
           formData.language !== initialData.language;
});

const openAvatarModal = () => {
    showAvatarModal.value = true;
};

const closeAvatarModal = () => {
    showAvatarModal.value = false;
};

const selectSuggestedAvatar = (avatar) => {
    childImage.value = avatar.color; 
    closeAvatarModal();
}; 

const handleImageUpload = (event) => {
    const file = event.target.files[0];
    if (file) {
        const localUrl = URL.createObjectURL(file);
        childImage.value = localUrl;
        closeAvatarModal();
    }
};

const saveChanges = () => {
    router.back();
};

const confirmDelete = () => {
    if (confirm(t('childSettings.deleteConfirm', { name: formData.name }) || `Möchtest du ${formData.name} wirklich löschen?`)) {
        router.push('/profile');
    }
};



</script>

<style scoped>

.modal-overlay {
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0, 0, 0, 0.6);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 2000;
}

.avatar-modal {
    background: white;
    padding: 2rem;
    border-radius: 12px;
    width: 90%;
    max-width: 400px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
    text-align: center;
}

.modal-title {
    font-size: 1.5rem;
    font-weight: 700;
    margin-bottom: 1.5rem;
    color: #1a202c;
}

.avatar-suggestions h4, .upload-section h4 {
    font-size: 1rem;
    color: #4a5568;
    margin-top: 1.5rem;
    margin-bottom: 1rem;
    font-weight: 600;
    text-align: left;
}

.suggestion-list {
    display: flex;
    gap: 15px;
    justify-content: flex-start;
    margin-bottom: 2rem;
    flex-wrap: wrap;
}

.suggestion-item {
    width: 50px;
    height: 50px;
    border-radius: 50%;
    background: #e2e8f0; 
    cursor: pointer;
    transition: transform 0.2s, box-shadow 0.2s;
    border: 3px solid transparent;
}

.suggestion-item:hover {
    transform: scale(1.1);
    box-shadow: 0 0 0 4px #b2f5ea; 
    border-color: #1abc9c;
}

.upload-button {
    background: #1abc9c;
    color: white;
    padding: 0.75rem 1.5rem;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    font-weight: 600;
    width: 100%;
    transition: background 0.2s;
}

.upload-button:hover {
    background: #16a085;
}

.close-modal-btn {
    margin-top: 2rem;
    width: 100%;
    background: #f7fafc;
    color: #4a5568;
    border: 1px solid #e2e8f0;
    padding: 0.75rem;
    border-radius: 8px;
    cursor: pointer;
    font-weight: 600;
}

.details-card {
    background: white;
    border-radius: 12px;
    padding: 2rem;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08); /* Feiner Schatten */
    margin-bottom: 2rem;
}

.page-title {
    font-size: 2rem;
    font-weight: 700;
    color: #1a202c;
    margin-bottom: 2rem;
}

.section-title { 
    font-size: 1.1rem;
    font-weight: 600;
    color: #1a202c;
    margin-top: 1rem;
    margin-bottom: 1rem;
}



.back-button {
    background: none;
    border: none;
    color: #1abc9c;
    font-weight: 600;
    cursor: pointer;
    padding: 0;
    margin-bottom: 1.5rem;
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
}


.avatar-section { 
    text-align: center; 
    margin-bottom: 2.5rem; 
}
.avatar-edit-wrapper { 
    position: relative; 
    display: inline-block; 
}
.large-avatar {
    width: 120px;
    height: 120px;
    border-radius: 50%; 
    background: #1abc9c;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 3rem;
    color: white;
    font-weight: 600;
    border: 4px solid white; 
    box-shadow: 0 4px 12px rgba(0,0,0,0.1); 
    cursor: pointer;
    background-size: cover;
    background-position: center;
}
.edit-avatar-button {
    position: absolute;
    bottom: 0;
    right: 0;
    background: #1abc9c;
    border: none;
    border-radius: 50%;
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}
.edit-icon { 
    font-size: 1.2rem;
}


.form-group { 
    margin-bottom: 1.5rem; 
}
.form-group label { 
    display: block; 
    font-weight: 600; 
    color: #2d3748; 
    margin-bottom: 0.5rem; 
    font-size: 0.95rem; 
}
.form-input {
    width: 100%; 
    padding: 0.85rem; 
    border: 2px solid #e2e8f0; 
    border-radius: 8px; 
    font-size: 1rem; 
    box-sizing: border-box;
    transition: border-color 0.2s;
    -webkit-appearance: none;
    -moz-appearance: none;
    appearance: none;
}
.form-input:focus {
    border-color: #1abc9c;
    outline: none;
}



.save-button {
    width: 100%;
    padding: 1rem;
    background: #1abc9c;
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    margin-bottom: 1.5rem;
    transition: background-color 0.2s;
}
.save-button:disabled { 
    background: #cbd5e0; 
    cursor: not-allowed; 
}
.save-button:hover:not(:disabled) {
    background: #16a085;
}

.divider { 
    height: 1px; 
    background: #e2e8f0; 
    margin: 2rem 0; 
}
.delete-account-button { 
    width: 100%; 
    padding: 1rem; 
    background: white; 
    color: #e53e3e; 
    border: 2px solid #e53e3e; 
    border-radius: 8px; 
    font-size: 1rem; 
    font-weight: 600; 
    cursor: pointer;
    transition: background-color 0.2s;
}
.delete-account-button:hover {
    background: #fff5f5;
}
</style>