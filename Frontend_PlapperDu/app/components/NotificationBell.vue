<template>
  <div class="notification-wrapper">
    <button @click="toggleDrawer" class="bell-button">
      <img class="bell" src="~/assets/images/bell.svg" alt="NotificationBell">
      <span v-if="unreadCount > 0" class="badge">{{ unreadCount }}</span>
    </button>

    <div v-if="isOpen" class="notification-drawer">
      <div class="drawer-header">{{ $t("profile.settings.notifications")}}</div>
      <div class="drawer-content">
        
        <div v-if="notifications && notifications.length > 0">
          <div v-for="n in notifications" :key="n.id" 
               @click="handleExpand(n)"
               class="notification-item"
               :class="{ 'is-unread': !n.is_read, 'is-expanded': expandedId === n.id }">
            
            <div class="item-header">
              <p class="item-title">{{ n.title }}</p>
              <span class="chevron">{{ expandedId === n.id ? '▲' : '▼' }}</span>
            </div>

            <div v-if="expandedId === n.id" class="item-body">
              <p class="item-message">{{ n.message }}</p>
              <p class="item-date">{{ new Date(n.created_at).toLocaleString() }}</p>
            </div>
          </div>
        </div>

        <div v-else class="empty-state">{{ $t("profile.settings.noNotif")}}</div>
        </div>
    </div>
  </div>
</template>

<script setup>
import { useNotificationStore } from "~/stores/notificationStore";

const notificationStore = useNotificationStore();
const { notifications, unreadCount } = storeToRefs(notificationStore);

const isOpen = ref(false);
const expandedId = ref(null);

// Fetch once when the app starts or when the bell is mounted
onMounted(() => {
  if (notificationStore.notifications.length === 0) {
    notificationStore.loadNotifications();
  }
});

const toggleDrawer = () => {
  isOpen.value = !isOpen.value;
  expandedId.value = null;
};

const handleExpand = async (notification) => {
  if (expandedId.value === notification.id) {
    expandedId.value = null;
    return;
  }

  expandedId.value = notification.id;

  if (!notification.is_read) {
    // This updates the store, which automatically updates BOTH bells
    await notificationStore.markAsRead(notification.id);
  }
};
</script>

<style lang="scss" scoped>
.notification-wrapper {
  position: relative;

  .bell-button {
    width: 3rem;
    height: 3rem;
    background-color: var(--primary-blue); 
    border-radius: 50%;
    border: none;
    display: flex;
    justify-content: center;
    align-items: center;
    cursor: pointer;
    transition: transform 0.2s;
    overflow: hidden;
    position: relative;

    .bell{
        width: 1.5rem;
        height: 1.5rem;
        filter: invert(1); 
    }

    &:hover {
    transform: scale(1.05);
  }

    .bell-icon {
      font-size: 1.5rem;
    }

    .badge {
      position: absolute;
      top: 0.55rem;
      right: 0.28rem;
      background-color: red;
      color: white;
      font-size: 10px;
      padding: 0 4px;
      border-radius: 9999px;
      min-width: 18px;
      text-align: center;
    }
  }

  .notification-drawer {
    position: absolute;
    right: 0;
    margin-top: 0.5rem;
    
    width: 90vw;    
    max-width: 28rem;
    background-color: white;
    border-radius: 0.5rem;
    border: 1px solid #e5e7eb;
    z-index: 50;
    overflow: hidden;

    .drawer-header {
      padding: 0.75rem;
      border-bottom: 1px solid #e5e7eb;
      font-weight: bold;
      font-size: 1rem;
    }

    .drawer-content {
      max-height: 25rem; 
      overflow-y: auto;

      .empty-state {
        padding: 2.5rem;
        text-align: center;
        color: #9ca3af;
        font-size: 0.875rem;
      }

      .notification-item {
        padding: 0 1rem;
        border-bottom: 1px solid #e5e7eb;
        cursor: pointer;
        transition: background-color 0.2s;

        &:hover {
          background-color: #f9fafb;
        }

        &.is-unread {
          background-color: var(--brand-blue-disabled);
        }

        .item-title {
          font-size: 0.875rem;
          font-weight: 500;
        }

        .item-header{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
        }

        .chevron{
            font-size: 0.5rem;
        }

        .item-message {
          font-size: 0.75rem;
          color: #6b7280;
          margin-top: 0.25rem;
          white-space: pre-line; 
          word-wrap: break-word;
        }

        .item-date {
          font-size: 0.625rem;
          color: #9ca3af;
          margin-top: 0.5rem;
        }
      }
    }
  }
}
</style>