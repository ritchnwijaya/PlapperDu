<template>
  <div class="page-container">

      <button class="back-link" @click="router.back()">
          <svg xmlns="http://www.w3.org/2000/svg" class="back-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
      </button>

    <div class="content-container">

        <div class="header-section">
            <div class="header-content">
                <h1 class="page-title">{{ $t('progress.diary.title') }}</h1>
                <p class="subtitle">{{ $t('progress.diary.subtitle') }}</p>
            </div>
        </div>

        <div class="calendar-wrapper">
            <div class="calendar-header">
                <span class="cal-title">
                    {{ isCalendarExpanded ? formatMonthYear(viewDate) : $t('progress.diary.thisWeek') }}
                </span>
                <button class="toggle-cal-btn" @click="toggleCalendar">
                    <svg xmlns="http://www.w3.org/2000/svg" class="icon-cal" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clip-rule="evenodd" />
                    </svg>
                </button>
            </div>
            <div v-if="!isCalendarExpanded" class="calendar-strip">
                <div v-for="day in weekDays" :key="day.dateStr" class="day-card" :class="{ 'is-selected': day.dateStr === selectedDateStr, 'is-today': day.isToday, 'is-disabled': isFuture(day.dateStr) }" @click="!isFuture(day.dateStr) && selectDate(day.dateStr)">
                    <span class="day-name">{{ day.name }}</span>
                    <span class="day-num">{{ day.num }}</span>
                    <div v-if="day.isToday" class="today-dot"></div>
                </div>
            </div>
            <div v-else class="calendar-grid-view">
                 <div class="month-nav">
                    <button @click="changeMonth(-1)">&lt;</button>
                    <span>{{ formatMonthYear(viewDate) }}</span>
                    <button @click="changeMonth(1)" :disabled="isCurrentMonthView">&gt;</button>
                </div>
                <div class="grid-days-header"><span v-for="dayName in weekdaysHeader" :key="dayName">{{ dayName }}</span></div>
                <div class="days-grid">
                    <div v-for="n in startOfMonthOffset" :key="'space-'+n" class="day-spacer"></div>
                    <div v-for="day in daysInViewMonth" :key="day.dateStr" class="grid-day" :class="{ 'is-selected': day.dateStr === selectedDateStr, 'is-today': day.isToday, 'is-disabled': isFuture(day.dateStr) }" @click="!isFuture(day.dateStr) && selectDate(day.dateStr)">{{ day.num }}</div>
                </div>
            </div>
        </div>

        <div class="input-card" :class="{ 'editing-mode': editingEntryId }">
            <div class="card-header">
                <span class="date-label">{{ formatDateLong(selectedDateStr) }}</span>
                <span v-if="editingEntryId" class="editing-badge">{{ $t('progress.diary.editMode') }}</span>
            </div>
            
            <textarea 
                v-model="newEntryText" 
                :placeholder="$t('progress.diary.placeholder')"
                class="diary-input"
                rows="3"
            ></textarea>

            <div v-if="previewImage" class="image-preview-container">
                <img :src="previewImage" class="preview-img" />
                <button class="remove-img-btn" @click="removeImage" :title="$t('progress.diary.removePhoto')">
                    <svg xmlns="http://www.w3.org/2000/svg" class="icon-close" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
                    </svg>
                </button>
            </div>
            
            <div class="action-row">
                <input 
                    type="file" 
                    ref="fileInput" 
                    accept="image/*" 
                    style="display: none" 
                    @change="handleFileSelect"
                >

                <button class="btn-add-photo" @click="triggerFileSelect">
                    <svg xmlns="http://www.w3.org/2000/svg" class="icon-camera" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" />
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 13a3 3 0 11-6 0 3 3 0 016 0z" />
                    </svg>
                    <span class="photo-text">{{ $t('progress.diary.addPhoto') }}</span>
                </button>

                <div class="spacer"></div>

                <transition name="fade">
                    <span v-if="showSuccess" class="success-message">
                        ✓ {{ successText || $t('progress.diary.saved') }}
                    </span>
                </transition>
                
                <button v-if="editingEntryId" class="btn-delete" @click="openDeleteModal">
                    <svg xmlns="http://www.w3.org/2000/svg" class="icon-trash" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                </button>

                <button v-if="editingEntryId" class="btn-cancel" @click="cancelEdit">
                    {{ $t('progress.diary.cancel') }}
                </button>
                <button 
                    id="diary-entry-btn"
                    class="btn-save" 
                    :disabled="(!newEntryText.trim() && !selectedFile) || isSubmitting"
                    @click="saveEntry"
                >
                    {{ isSubmitting ? $t('progress.diary.saving') : (editingEntryId ? $t('progress.diary.saveChanges') : $t('progress.diary.save')) }}
                </button>
            </div>
        </div>

        <div class="history-feed">
            <h3 class="feed-title">{{ $t('progress.diary.history') }}</h3>
            
            <div class="filter-bar">
               <div class="search-box">
                    <svg xmlns="http://www.w3.org/2000/svg" class="search-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                    </svg>
                    <input v-model="searchKeyword" type="text" :placeholder="$t('progress.diary.searchPlaceholder')" />
                </div>
                
                <div class="date-filter-group">
                    <div class="select-wrapper">
                        <select v-model="filterMonth" @change="updateDateFilter" :class="{ 'has-value': filterMonth }">
                            <option value="" disabled selected>{{ $t('progress.diary.monthPlaceholder') }}</option>
                            <option v-for="m in monthsList" :key="m.val" :value="m.val">
                                {{ m.label }}
                            </option>
                        </select>
                        <svg xmlns="http://www.w3.org/2000/svg" class="chevron-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                        </svg>
                    </div>

                    <div class="select-wrapper year-wrapper">
                        <select v-model="filterYear" @change="updateDateFilter" :class="{ 'has-value': filterYear }">
                            <option value="" disabled selected>{{ $t('progress.diary.yearPlaceholder') }}</option>
                            <option v-for="y in availableYears" :key="y" :value="y">
                                {{ y }}
                            </option>
                        </select>
                        <svg xmlns="http://www.w3.org/2000/svg" class="chevron-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                        </svg>
                    </div>

                    <button v-if="searchMonth" class="clear-date-btn" @click="clearDateFilter">✕</button>
                </div>
            </div>

            <div v-if="diaryStore.loading" class="loading-state">{{ $t('progress.diary.loading') }}</div>
            
            <div v-else-if="filteredEntries.length === 0" class="empty-state">
                <span>{{ $t('progress.diary.empty') }}</span>
            </div>

            <div v-else class="entries-list">
                <div v-for="entry in filteredEntries" :key="entry.id" class="history-item">
                    <div class="entry-date-col">
                        <span class="d-day">{{ getDay(entry.date) }}</span>
                        <span class="d-month">{{ getMonth(entry.date) }}</span>
                        <span class="d-year">{{ getYear(entry.date) }}</span>
                    </div>
                    
                    <div class="entry-content">
                        <p class="text">{{ entry.content }}</p>
                        
                        <div v-if="entry.image" class="entry-image-container">
                            <img :src="entry.image" class="entry-img" alt="Diary Image" />
                        </div>

                        <div class="meta-row">
                            <span class="meta">
                              {{ $t('progress.diary.createdBy', { name: entry.author_name || $t('progress.diary.defaultAuthor') }) }}
                            </span>
                        </div>
                    </div>

                    <button 
                        v-if="isAuthor(entry)" 
                        class="edit-btn" 
                        @click="editEntry(entry)" 
                        :title="$t('progress.diary.editEntry')"
                    >
                        <svg xmlns="http://www.w3.org/2000/svg" class="icon-edit" viewBox="0 0 20 20" fill="currentColor">
                            <path d="M13.586 3.586a2 2 0 112.828 2.828l-.793.793-2.828-2.828.793-.793zM11.379 5.793L3 14.172V17h2.828l8.38-8.379-2.83-2.828z" />
                        </svg>
                    </button>
                </div>
            </div>
        </div>

        <transition name="fade">
            <div v-if="showDeleteModal" class="modal-overlay">
                <div class="modal-content">
                    <div class="modal-icon-wrapper"><svg xmlns="http://www.w3.org/2000/svg" class="modal-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" /></svg></div>
                    <h3 class="modal-title">{{ $t('progress.diary.deleteTitle') }}</h3>
                    <p class="modal-desc">{{ $t('progress.diary.deleteDesc') }}</p>
                    <div class="modal-actions">
                        <button class="btn-modal-cancel" @click="showDeleteModal = false">{{ $t('progress.diary.deleteCancel') }}</button>
                        <button class="btn-modal-delete" @click="confirmDelete">{{ $t('progress.diary.deleteConfirm') }}</button>
                    </div>
                </div>
            </div>
        </transition>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import { useDiaryStore } from '~/stores/diaryStore';
import { useChildrenStore } from '~/stores/childrenStore';
import { useAuth } from '~/composables/useAuth'; 
import { useI18n } from 'vue-i18n';
import { useTutorialStore } from '~/stores/tutorialStore';

const { t, locale } = useI18n();
const router = useRouter();
const diaryStore = useDiaryStore();
const childrenStore = useChildrenStore();
const tutorialStore = useTutorialStore();
const { user, fetchMe } = useAuth(); 

// --- DATE & BASICS ---
/** @type {Date} Current date object. */
const today = new Date();

/** @type {string} Current date string formatted as YYYY-MM-DD. */
const todayStr = today.toISOString().split('T')[0];

/** @type {import('vue').Ref<string>} The currently selected date string for entries. */
const selectedDateStr = ref(todayStr); 

/** @type {import('vue').Ref<string>} Content of the new or currently edited diary entry. */
const newEntryText = ref('');

/** @type {import('vue').Ref<boolean>} Indicates if an entry is currently being saved. */
const isSubmitting = ref(false);

/** @type {import('vue').Ref<number|null>} ID of the entry being edited, or null if creating a new one. */
const editingEntryId = ref(null); 

// --- IMAGE UPLOAD LOGIC ---
/** @type {import('vue').Ref<HTMLInputElement|null>} Reference to the hidden file input element. */
const fileInput = ref(null);

/** @type {import('vue').Ref<File|null>} The currently selected image file. */
const selectedFile = ref(null);

/** @type {import('vue').Ref<string|null>} Object URL for the local image preview. */
const previewImage = ref(null);

/** @type {import('vue').Ref<boolean>} Tracks whether an existing image was removed during editing. */
const imageDeleted = ref(false);

/**
 * Programmatically clicks the hidden file input to trigger the file picker.
 * @returns {void}
 */
const triggerFileSelect = () => {
    fileInput.value.click();
};

/**
 * Handles the file selection event and sets the image preview.
 * @param {Event} event - The file input change event.
 * @returns {void}
 */
const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
        selectedFile.value = file;
        previewImage.value = URL.createObjectURL(file);
    }
};

/**
 * Clears the selected image and preview, and marks it for deletion.
 * @returns {void}
 */
const removeImage = () => {
    selectedFile.value = null;
    previewImage.value = null;
    imageDeleted.value = true;
};

// --- REST OF LOGIC (Filters, Calendar, etc.) ---
/** @type {import('vue').Ref<string>} Keyword used to search diary entries. */
const searchKeyword = ref('');

/** @type {import('vue').Ref<string>} Formatted month string (YYYY-MM) used for date filtering. */
const searchMonth = ref(''); 

/** @type {import('vue').Ref<string>} Month selected in the dropdown filter. */
const filterMonth = ref('');

/** @type {import('vue').Ref<string>} Year selected in the dropdown filter. */
const filterYear = ref('');

/** @type {import('vue').Ref<boolean>} Controls visibility of the success message. */
const showSuccess = ref(false);

/** @type {import('vue').Ref<string>} Custom success message text. */
const successText = ref('');

/** @type {import('vue').Ref<boolean>} Controls whether the calendar shows a week or a full month. */
const isCalendarExpanded = ref(false);

/** @type {import('vue').Ref<Date>} The base date currently viewed in the calendar. */
const viewDate = ref(new Date()); 

/** @type {import('vue').Ref<boolean>} Controls visibility of the delete confirmation modal. */
const showDeleteModal = ref(false);

/** @returns {Array<Object>} Diary entries filtered by search keyword and selected month. */
const filteredEntries = computed(() => {
    return diaryStore.entries.filter(entry => {
        const keyword = searchKeyword.value.toLowerCase();
        const matchesKeyword = !keyword || entry.content.toLowerCase().includes(keyword);
        const matchesDate = !searchMonth.value || entry.date.startsWith(searchMonth.value);
        return matchesKeyword && matchesDate;
    });
});

/** @returns {Array<number>} List of available years for the dropdown filter. */
const availableYears = computed(() => {
    const currentYear = new Date().getFullYear();
    const startYear = 2025; 
    const years = [];
    for (let y = currentYear; y >= startYear; y--) {
        years.push(y);
    }
    return years;
});

/** @returns {Array<{val: string, label: string}>} Localized list of months for the dropdown. */
const monthsList = computed(() => [
    { val: '01', label: t('progress.diary.months.jan') },
    { val: '02', label: t('progress.diary.months.feb') },
    { val: '03', label: t('progress.diary.months.mar') },
    { val: '04', label: t('progress.diary.months.apr') },
    { val: '05', label: t('progress.diary.months.may') },
    { val: '06', label: t('progress.diary.months.jun') },
    { val: '07', label: t('progress.diary.months.jul') },
    { val: '08', label: t('progress.diary.months.aug') },
    { val: '09', label: t('progress.diary.months.sep') },
    { val: '10', label: t('progress.diary.months.oct') },
    { val: '11', label: t('progress.diary.months.nov') },
    { val: '12', label: t('progress.diary.months.dec') }
]);

/**
 * Updates the combined searchMonth string when year or month dropdowns change.
 * @returns {void}
 */
const updateDateFilter = () => {
    if (filterYear.value && filterMonth.value) {
        searchMonth.value = `${filterYear.value}-${filterMonth.value}`;
    } else {
        searchMonth.value = '';
    }
};

/**
 * Resets all date filters to empty states.
 * @returns {void}
 */
const clearDateFilter = () => {
    searchMonth.value = '';
    filterMonth.value = '';
    filterYear.value = '';
};

/**
 * Checks if the currently authenticated user is the author of the given entry.
 * @param {Object} entry - The diary entry to check.
 * @returns {boolean} True if the user is the author.
 */
const isAuthor = (entry) => {
    if (!user.value) return false;
    const currentUserId = user.value.id || user.value.pk;
    let entryAuthorId = entry.created_by || (entry.author ? entry.author.id : null) || entry.author;
    return entryAuthorId == currentUserId;
};

// Calendar Helpers

/**
 * Checks if a given date string represents a date in the future.
 * @param {string} dateStr - Date string to evaluate.
 * @returns {boolean}
 */
const isFuture = (dateStr) => dateStr > todayStr;

/** @returns {boolean} True if the viewed calendar month matches the current real-world month. */
const isCurrentMonthView = computed(() => viewDate.value.getMonth() === today.getMonth() && viewDate.value.getFullYear() === today.getFullYear());

/** @returns {Array<Object>} 7 days centered around the selected date for the week-strip view. */
const weekDays = computed(() => {
    const days = [];
    const baseDate = new Date(selectedDateStr.value);
    for (let i = -3; i <= 3; i++) {
        const d = new Date(baseDate);
        d.setDate(baseDate.getDate() + i);
        const iso = d.toISOString().split('T')[0];
        days.push({ dateStr: iso, name: d.toLocaleDateString(locale.value, { weekday: 'short' }), num: d.getDate(), isToday: iso === todayStr });
    }
    return days;
});

/** @returns {number} Blank offset blocks needed before the first day of the viewed month. */
const startOfMonthOffset = computed(() => { const y = viewDate.value.getFullYear(); const m = viewDate.value.getMonth(); const firstDay = new Date(y, m, 1).getDay(); return firstDay === 0 ? 6 : firstDay - 1; });

/** @returns {Array<Object>} All days in the currently viewed month for the grid calendar. */
const daysInViewMonth = computed(() => { const y = viewDate.value.getFullYear(); const m = viewDate.value.getMonth(); const daysInMonth = new Date(y, m + 1, 0).getDate(); const days = []; for (let i = 1; i <= daysInMonth; i++) { const localIso = `${y}-${String(m+1).padStart(2,'0')}-${String(i).padStart(2,'0')}`; days.push({ dateStr: localIso, num: i, isToday: localIso === todayStr }); } return days; });

/**
 * Selects a date in the calendar and updates view instances.
 * @param {string} date - Date string to select.
 * @returns {void}
 */
const selectDate = (date) => { if (isFuture(date)) return; selectedDateStr.value = date; viewDate.value = new Date(date); };

/**
 * Toggles between the single-row week view and the full month grid view.
 * @returns {void}
 */
const toggleCalendar = () => { isCalendarExpanded.value = !isCalendarExpanded.value; if(isCalendarExpanded.value) viewDate.value = new Date(selectedDateStr.value); };

/**
 * Shifts the currently viewed calendar month forward or backward.
 * @param {number} delta - Number of months to shift (e.g., 1 or -1).
 * @returns {void}
 */
const changeMonth = (delta) => { const d = new Date(viewDate.value); d.setMonth(d.getMonth() + delta); viewDate.value = d; };

/**
 * Populates the input form with an existing entry's data for editing.
 * @param {Object} entry - The diary entry to edit.
 * @returns {void}
 */
const editEntry = (entry) => {
    if (!isAuthor(entry)) {
        alert(t('progress.diary.alerts.editOwnOnly'));
        return;
    }
    editingEntryId.value = entry.id;
    newEntryText.value = entry.content;
    selectedDateStr.value = entry.date; 
    viewDate.value = new Date(entry.date);
    
    previewImage.value = entry.image; 
    selectedFile.value = null;
    imageDeleted.value = false;

    showSuccess.value = false;
    window.scrollTo({ top: 0, behavior: 'smooth' });
};

/**
 * Clears the input form and exits edit mode.
 * @returns {void}
 */
const cancelEdit = () => {
    editingEntryId.value = null;
    newEntryText.value = '';
    selectedDateStr.value = todayStr; 
    previewImage.value = null;
    selectedFile.value = null;
    imageDeleted.value = false;
};

/**
 * Opens the deletion confirmation modal for the active entry.
 * @returns {void}
 */
const openDeleteModal = () => { if (!editingEntryId.value) return; showDeleteModal.value = true; };

/**
 * Submits the deletion request to the store and cleans up state.
 * @returns {Promise<void>}
 */
const confirmDelete = async () => {
    if (!editingEntryId.value) { showDeleteModal.value = false; return; }
    try {
        await diaryStore.deleteEntry(editingEntryId.value);
        editingEntryId.value = null; newEntryText.value = ''; selectedDateStr.value = todayStr; previewImage.value = null; selectedFile.value = null;
        showDeleteModal.value = false;
    } catch (e) {
        console.error("Delete failed", e); showDeleteModal.value = false;
        if (e.response && e.response.status === 403) alert(t('progress.diary.alerts.noPermission'));
        else alert(t('progress.diary.alerts.deleteError'));
    }
};

/**
 * Submits a new or edited diary entry (with optional image) to the backend.
 * @returns {Promise<void>}
 */
const saveEntry = async () => {
    if (!newEntryText.value.trim() && !selectedFile.value && !editingEntryId.value) return;
    
    const activeId = childrenStore.activeChildId;
    if (!activeId) { alert(t('progress.diary.alerts.selectChild')); return; }

    isSubmitting.value = true;
    try {
        const formData = new FormData();
        formData.append('child', activeId);
        formData.append('date', selectedDateStr.value);
        formData.append('content', newEntryText.value);
        formData.append('author', user.value.id);

        if (selectedFile.value) {
            formData.append('image', selectedFile.value);
        } else if (imageDeleted.value) {
            formData.append('image', ''); 
        }

        if (editingEntryId.value) {
            await diaryStore.updateEntry(editingEntryId.value, formData);
            successText.value = t('progress.diary.savedChanges');
        } else {
            await diaryStore.addEntry(formData);
            successText.value = t('progress.diary.saved');
        }
        
        newEntryText.value = '';
        editingEntryId.value = null;
        selectedFile.value = null;
        previewImage.value = null;
        imageDeleted.value = false;
        if(fileInput.value) fileInput.value.value = '';

        showSuccess.value = true;
        setTimeout(() => { showSuccess.value = false; }, 3000);

    } catch (e) {
        console.error("Save Error:", e);
        alert(t('progress.diary.alerts.saveError'));
    } finally {
        isSubmitting.value = false;
    }
};

// --- Formatters ---

/**
 * Formats a date string to a long localized format (e.g., Monday, Jan 1, 2024).
 * @param {string} iso - ISO date string.
 * @returns {string}
 */
const formatDateLong = (iso) => { if (!iso) return ''; const d = new Date(iso); return d.toLocaleDateString(locale.value, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }); };

/**
 * Formats a date object to display month and year.
 * @param {Date} dateObj - Date object to format.
 * @returns {string}
 */
const formatMonthYear = (dateObj) => { return dateObj.toLocaleDateString(locale.value, { month: 'long', year: 'numeric' }); };

/**
 * Extracts the numerical day from an ISO date string.
 * @param {string} iso - ISO date string.
 * @returns {number}
 */
const getDay = (iso) => new Date(iso).getDate();

/**
 * Extracts the short localized month name from an ISO date string.
 * @param {string} iso - ISO date string.
 * @returns {string}
 */
const getMonth = (iso) => new Date(iso).toLocaleDateString(locale.value, { month: 'short' });

/**
 * Extracts the full year from an ISO date string.
 * @param {string} iso - ISO date string.
 * @returns {number}
 */
const getYear = (iso) => new Date(iso).getFullYear();

/** @returns {Array<string>} Array of short localized weekday names (Mon - Sun). */
const weekdaysHeader = computed(() => { const baseDate = new Date(2024, 0, 1); return Array.from({ length: 7 }, (_, i) => { const d = new Date(baseDate); d.setDate(baseDate.getDate() + i); return d.toLocaleDateString(locale.value, { weekday: 'short' }); }); });

watch(() => childrenStore.activeChildId, async (newId) => { if (newId) await diaryStore.fetchEntries(newId); });
onMounted(async () => {
    if (!user.value) { try { await fetchMe(); } catch(e) { console.error("User fetch error", e); } }

    if (childrenStore.children.length === 0) await childrenStore.fetchChildren();
    if (childrenStore.activeChildId) await diaryStore.fetchEntries(childrenStore.activeChildId);

    // --- TUTORIAL TRIGGER ---
    if (tutorialStore.allScreens.length === 0) await tutorialStore.initTutorial();
    tutorialStore.startGroup('diary');
});
</script>

<style scoped lang="scss">
      @use "~/assets/css/progress.scss";

.subtitle { color: var(--text-grey); margin-top: 0.5rem; }

/* CALENDAR */
.calendar-wrapper { margin-bottom: 2rem; }
.calendar-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; .cal-title { font-weight: 700; color: var(--text-dark); font-size: 1.1rem; } .toggle-cal-btn { background: none; border: none; color: var(--primary-blue); cursor: pointer; padding: 5px; border-radius: 50%; &:hover { background: #E0F2FE; } .icon-cal { width: 24px; height: 24px; } } }
.calendar-strip { display: flex; justify-content: space-between; overflow-x: auto; gap: 0.5rem; }
.day-card { flex: 1; min-width: 45px; height: 70px; background: var(--white); border-radius: 16px; display: flex; flex-direction: column; align-items: center; justify-content: center; cursor: pointer; transition: all 0.2s; box-shadow: 0 2px 5px rgba(0,0,0,0.03); border: 1px solid #E2E8F0; .day-name { font-size: 0.75rem; color: var(--text-grey); text-transform: uppercase; font-weight: 700; } .day-num { font-size: 1.1rem; font-weight: 800; color: var(--text-dark); margin-top: 2px; } .today-dot { width: 4px; height: 4px; background: var(--primary-blue); border-radius: 50%; margin-top: 4px; } &.is-selected { background: var(--primary-blue); border-color: var(--primary-blue); transform: translateY(-2px); .day-name, .day-num { color: white; } .today-dot { background: white; } } &.is-disabled { opacity: 0.4; cursor: not-allowed; background: #F9FAFB; &:hover { transform: none; box-shadow: none; border-color: #E2E8F0; } } }
.calendar-grid-view { background: var(--white); border-radius: var(--radius); padding: 1rem; border: 1px solid #E2E8F0; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); max-width: 700px; margin: 0 auto; }
.month-nav { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.8rem; font-weight: 700; color: var(--text-dark); font-size: 0.9rem; button { background: none; border: 1px solid #E2E8F0; border-radius: 50%; width: 28px; height: 28px; cursor: pointer; color: var(--primary-blue); font-weight: bold; display: flex; align-items: center; justify-content: center; &:hover:not(:disabled) { background: #F1F5F9; } &:disabled { color: #CBD5E1; cursor: default; border-color: #F1F5F9; } } }
.grid-days-header { display: grid; grid-template-columns: repeat(7, 1fr); text-align: center; margin-bottom: 0.3rem; font-size: 0.75rem; color: var(--text-grey); font-weight: 600; }
.days-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 4px; }
.grid-day { aspect-ratio: 1; display: flex; align-items: center; justify-content: center; border-radius: 50%; cursor: pointer; font-size: 0.85rem; color: var(--text-dark); &:hover { background: #F1F5F9; } &.is-today { font-weight: 800; color: var(--primary-blue); border: 1px solid #E2E8F0; } &.is-selected { background: var(--primary-blue); color: white; font-weight: 700; } &.is-disabled { color: #CBD5E1; cursor: default; &:hover { background: none; } } }

/* INPUT CARD */
.input-card { background: var(--white); border-radius: var(--radius); padding: 1.5rem; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); margin-bottom: 2rem; border: 1px solid #E2E8F0; transition: border-color 0.3s; &.editing-mode { border: 2px solid var(--primary-blue); } .card-header { margin-bottom: 1rem; display: flex; justify-content: space-between; align-items: center; } .date-label { font-weight: 800; color: var(--primary-blue); text-transform: uppercase; font-size: 0.9rem; letter-spacing: 0.05em; } .editing-badge { font-size: 0.7rem; background: #FEF3C7; color: #B45309; padding: 2px 8px; border-radius: 8px; font-weight: 700; } .diary-input { width: 100%; border: 2px solid #E2E8F0; border-radius: 16px; padding: 1rem; font-family: inherit; line-height: 1.5; resize: none; outline: none; transition: border-color 0.2s; &:focus { border-color: var(--primary-blue); } } 
.action-row { display: flex; justify-content: flex-end; align-items: center; margin-top: 1rem; gap: 0.5rem; flex-wrap: wrap; 
    .spacer { margin-left: auto; } 
    .success-message { margin-right: 1rem; color: #10B981; font-weight: 600; font-size: 0.9rem; } 
    .btn-delete { background: #FEE2E2; color: #DC2626; border: none; padding: 0.8rem 1.2rem; border-radius: 50px; font-weight: 600; cursor: pointer; transition: background 0.2s; display: flex; align-items: center; gap: 4px; .icon-trash { width: 18px; height: 18px; } &:hover { background: #FECACA; } } 
    .btn-cancel { background: #F1F5F9; color: var(--text-dark); border: none; padding: 0.8rem 1.5rem; border-radius: 50px; font-weight: 600; cursor: pointer; transition: background 0.2s; &:hover { background: #E2E8F0; } } 
    .btn-save { background: var(--primary-blue); color: white; border: none; padding: 0.8rem 2rem; border-radius: 50px; font-weight: 700; cursor: pointer; transition: opacity 0.2s; &:disabled { background: #CBD5E1; cursor: not-allowed; } &:hover:not(:disabled) { background: var(--primary-blue-dark); } } 
    
    .btn-add-photo {
        background: #F0F9FF; color: #0284C7; border: 1px solid #BAE6FD;
        padding: 0.8rem 1.2rem; border-radius: 50px; font-weight: 600;
        cursor: pointer; display: flex; align-items: center; gap: 6px; font-size: 0.9rem;
        transition: all 0.2s;
        .icon-camera { width: 20px; height: 20px; }
        &:hover { background: #E0F2FE; }
        
        /* HIDE TEXT ON MOBILE */
        .photo-text { display: inline; }
        @media (max-width: 480px) {
            .photo-text { display: none; }
            padding: 0.8rem; /* Make button square-ish on mobile */
        }
    }
} 
}

/* IMAGE PREVIEW STYLES */
.image-preview-container {
    margin-top: 1rem; position: relative; display: inline-block;
    border-radius: 12px; overflow: hidden; border: 1px solid #E2E8F0;
    max-width: 100%; max-height: 200px;
    
    .preview-img { display: block; max-width: 100%; max-height: 200px; object-fit: cover; }
    
    .remove-img-btn {
        position: absolute; top: 5px; right: 5px;
        background: rgba(0,0,0,0.6); color: white;
        border: none; border-radius: 50%;
        width: 24px; height: 24px; display: flex; align-items: center; justify-content: center;
        cursor: pointer;
        &:hover { background: rgba(0,0,0,0.8); }
        .icon-close { width: 14px; height: 14px; }
    }
}

/* HISTORY FEED & FILTERS */
.history-feed {
    .feed-title {
        color: var(--text-dark);
        margin-bottom: 1rem;
        margin-left: 0.5rem;
        font-size: 1.3rem;
    }

    .filter-bar {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
        flex-wrap: wrap;

        .search-box {
            flex: 2;
            min-width: 150px;
            position: relative;
            .search-icon {
                position: absolute;
                left: 12px;
                top: 50%;
                transform: translateY(-50%);
                width: 18px;
                height: 18px;
                color: #94A3B8;
            }
            input {
                width: 100%;
                padding: 0.8rem 1rem 0.8rem 2.5rem;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                outline: none;
                font-family: inherit;
                font-size: 0.95rem;
                &:focus { border-color: var(--primary-blue); }
            }
        }

        /* --- NEW DROPDOWN STYLES --- */
        .date-filter-group {
            display: flex;
            gap: 0.5rem;
            align-items: center;
            position: relative;
            flex: 1; 
            min-width: 200px; /* Needs a bit more space for 2 dropdowns */

            .select-wrapper {
                position: relative;
                flex: 1;

                select {
                    width: 100%;
                    appearance: none; /* Removes default browser arrow */
                    -webkit-appearance: none;
                    background: var(--white);
                    border: 1px solid #E2E8F0;
                    border-radius: 12px;
                    padding: 0.8rem 2rem 0.8rem 1rem; /* Space for arrow on right */
                    font-size: 0.9rem;
                    color: var(--text-grey);
                    font-family: inherit;
                    cursor: pointer;
                    outline: none;
                    transition: border-color 0.2s;

                    /* When a value is selected, make text darker */
                    &.has-value {
                        color: var(--text-dark);
                        border-color: #CBD5E1;
                    }

                    &:focus {
                        border-color: var(--primary-blue);
                    }
                }

                /* Custom Arrow Icon */
                .chevron-icon {
                    position: absolute;
                    right: 10px;
                    top: 50%;
                    transform: translateY(-50%);
                    width: 14px;
                    height: 14px;
                    color: #94A3B8;
                    pointer-events: none;
                }

                &.year-wrapper {
                    flex: 0.7; /* Make year slightly smaller than month */
                }
            }

            .clear-date-btn {
                background: #F1F5F9;
                border: none;
                border-radius: 50%;
                width: 24px;
                height: 24px;
                font-size: 0.75rem;
                cursor: pointer;
                color: #64748B;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: background 0.2s;
                flex-shrink: 0;

                &:hover {
                    background: #E2E8F0;
                    color: #DC2626;
                }
            }
        }
    }

    .loading-state, .empty-state {
        text-align: center;
        color: var(--text-grey);
        padding: 2rem;
        font-style: italic;
    }
}

.entries-list { display: flex; flex-direction: column; gap: 1rem; }
.history-item { 
    background: var(--white); 
    border-radius: 20px; 
    padding: 1rem; 
    display: flex; 
    gap: 1rem; 
    box-shadow: var(--shadow-soft); 
    border: 1px solid #E2E8F0; 
    align-items: stretch; 
    transition: transform 0.2s, box-shadow 0.2s; 
    &:hover { 
        transform: translateY(-2px); 
    } 
    
    .entry-date-col { 
        display: flex; flex-direction: column; align-items: center; justify-content: center; 
        background: #F0F9FF; border-radius: 14px; width: 65px; height: 75px; flex-shrink: 0; 
        align-self: flex-start; 
        
        .d-day { font-size: 1.3rem; font-weight: 800; color: var(--primary-blue); line-height: 1; } 
        .d-month { font-size: 0.7rem; text-transform: uppercase; font-weight: 700; color: var(--primary-blue); margin-top: 2px; } 
        .d-year { font-size: 0.65rem; color: var(--text-grey); margin-top: 2px; } 
    } 
    
    .entry-content { 
        flex: 1; 
        display: flex; 
        flex-direction: column; 
        padding-top: 0.3rem; 
        
        .text { 
            margin: 0 0 0.4rem 0; 
            color: var(--text-dark); 
            line-height: 1.5; 
            font-size: 0.95rem; 
        } 
        
        .meta-row { 
            margin-top: auto; 
            padding-top: 0.5rem; 
            .meta { font-size: 0.75rem; color: var(--text-grey); } 
        }
    } 
    
    .edit-btn { 
        background: none; border: none; color: var(--text-grey); cursor: pointer; padding: 5px; transition: color 0.2s; 
        align-self: flex-start; 
        &:hover { color: var(--primary-blue); } 
        .icon-edit { width: 18px; height: 18px; } 
    } 
}
.entry-image-container {
    margin: 0.5rem 0;
    .entry-img { max-width: 100%; border-radius: 8px; max-height: 250px; object-fit: cover; border: 1px solid #E2E8F0; }
}

/* MODAL */
.modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0, 0, 0, 0.5); backdrop-filter: blur(2px); display: flex; justify-content: center; align-items: center; z-index: 999; }
.modal-content { background: white; width: 90%; max-width: 400px; padding: 2rem; border-radius: 20px; text-align: center; box-shadow: 0 10px 25px rgba(0,0,0,0.1); }
.modal-icon-wrapper { background: #FEE2E2; width: 50px; height: 50px; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 1rem auto; color: #DC2626; .modal-icon { width: 30px; height: 30px; } }
.modal-title { margin: 0 0 0.5rem 0; font-size: 1.3rem; color: var(--text-dark); font-weight: 800; }
.modal-desc { margin: 0 0 2rem 0; color: var(--text-grey); line-height: 1.5; font-size: 0.95rem; }
.modal-actions { display: flex; gap: 1rem; justify-content: center; button { padding: 0.8rem 1.5rem; border-radius: 50px; border: none; font-weight: 700; cursor: pointer; flex: 1; transition: transform 0.1s; &:active { transform: scale(0.98); } } .btn-modal-cancel { background: #F1F5F9; color: var(--text-dark); &:hover { background: #E2E8F0; } } .btn-modal-delete { background: #DC2626; color: white; &:hover { background: #B91C1C; } } }
.fade-enter-active, .fade-leave-active { transition: opacity 0.3s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

@media (max-width: 37.5rem) {
    .page-container {
        padding: 2rem;
    }

    .page-title{
    margin: 0;
    padding: 0;
    font-size: 1.7rem;
    }

    .content-container {
        padding-top: 1rem;
        border-radius: 20px;
    }

    .back-btn { 
        position: sticky;
        top: 7rem; 
        left: 2rem;
        margin-bottom: 0;
    }
    
    .card-grid { grid-template-columns: 1fr; }
}
</style>