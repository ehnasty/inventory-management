<template>
  <aside class="sidebar" :class="{ collapsed, open: drawerOpen }">
    <div class="sidebar-brand">
      <span class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 8l-9-5-9 5 9 5 9-5z" />
          <path d="M3 8v8l9 5 9-5V8" />
          <path d="M12 13v8" />
        </svg>
      </span>
      <div class="brand-text">
        <strong>{{ t('nav.companyName') }}</strong>
        <small>{{ t('nav.subtitle') }}</small>
      </div>
      <!-- Close button only shows inside the mobile drawer -->
      <button
        class="drawer-close"
        type="button"
        :aria-label="t('nav.closeNavigation')"
        @click="$emit('close')"
      >
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
          <path d="M6 6l12 12M18 6L6 18" />
        </svg>
      </button>
    </div>

    <nav class="sidebar-nav" :aria-label="t('nav.primaryNavigation')">
      <div v-for="section in sections" :key="section.labelKey" class="nav-section">
        <p class="nav-section-label">{{ t(section.labelKey) }}</p>
        <router-link
          v-for="item in section.items"
          :key="item.to"
          :to="item.to"
          class="nav-link"
          :title="collapsed ? t(item.labelKey) : null"
          :aria-label="t(item.labelKey)"
        >
          <!-- icon holds trusted static SVG path markup defined in this file, never user input -->
          <svg
            class="nav-icon"
            viewBox="0 0 24 24"
            width="20"
            height="20"
            fill="none"
            stroke="currentColor"
            stroke-width="1.75"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
            v-html="item.icon"
          ></svg>
          <span class="nav-label">{{ t(item.labelKey) }}</span>
        </router-link>
      </div>
    </nav>

    <!-- Footer is position: relative and the sidebar never clips overflow, so the upward dropdowns stay visible -->
    <div class="sidebar-footer">
      <LanguageSwitcher />
      <ProfileMenu
        @show-profile-details="$emit('show-profile-details')"
        @show-tasks="$emit('show-tasks')"
      />
      <button
        class="collapse-toggle"
        type="button"
        :aria-label="collapsed ? t('nav.expandSidebar') : t('nav.collapseSidebar')"
        :title="collapsed ? t('nav.expandSidebar') : t('nav.collapseSidebar')"
        :aria-expanded="!collapsed"
        @click="$emit('update:collapsed', !collapsed)"
      >
        <svg class="collapse-icon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M15 6l-6 6 6 6" />
        </svg>
      </button>
    </div>
  </aside>
</template>

<script setup>
import { useI18n } from '../composables/useI18n'
import LanguageSwitcher from './LanguageSwitcher.vue'
import ProfileMenu from './ProfileMenu.vue'

defineProps({
  collapsed: { type: Boolean, default: false },
  drawerOpen: { type: Boolean, default: false }
})
defineEmits(['update:collapsed', 'close', 'show-profile-details', 'show-tasks'])

const { t } = useI18n()

// Labels are i18n keys. Icons are static SVG child markup (24x24 grid, stroke style).
const sections = [
  {
    labelKey: 'nav.sectionOverview',
    items: [
      {
        to: '/',
        labelKey: 'nav.overview',
        icon: '<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>'
      }
    ]
  },
  {
    labelKey: 'nav.sectionOperations',
    items: [
      {
        to: '/inventory',
        labelKey: 'nav.inventory',
        icon: '<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/>'
      },
      {
        to: '/orders',
        labelKey: 'nav.orders',
        icon: '<path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/><rect x="9" y="3" width="6" height="4" rx="1"/><path d="M9 12h6M9 16h4"/>'
      },
      {
        to: '/demand',
        labelKey: 'nav.demandForecast',
        icon: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>'
      }
    ]
  },
  {
    labelKey: 'nav.sectionFinance',
    items: [
      {
        to: '/spending',
        labelKey: 'nav.finance',
        icon: '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 12h.01M18 12h.01"/>'
      },
      {
        to: '/reports',
        labelKey: 'nav.reports',
        icon: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h6"/>'
      }
    ]
  }
]
</script>

<style scoped>
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--color-ink);
  color: var(--sidebar-text);
  z-index: var(--z-sidebar);
  /* overflow stays visible so footer dropdowns are not clipped; only the nav list scrolls */
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-5) var(--space-4);
  border-bottom: 1px solid var(--color-ink-soft);
  min-height: var(--topbar-h);
}

.brand-mark {
  flex-shrink: 0;
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
  background: var(--color-accent);
  color: var(--sidebar-text-active);
}

.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.brand-text strong {
  color: var(--sidebar-text-active);
  font-size: var(--text-sm);
  font-weight: 700;
  line-height: 1.25;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-text small {
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.drawer-close {
  display: none;
  margin-left: auto;
  padding: var(--space-2);
  background: none;
  border: none;
  border-radius: var(--radius-sm);
  color: var(--sidebar-text);
  cursor: pointer;
}

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-4) var(--space-3);
}

.nav-section + .nav-section {
  margin-top: var(--space-6);
}

.nav-section-label {
  margin: 0 var(--space-3) var(--space-2);
  font-size: var(--text-xs);
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--color-text-muted);
  white-space: nowrap;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-2) var(--space-3);
  margin-bottom: var(--space-1);
  border-radius: var(--radius-md);
  color: var(--sidebar-text);
  text-decoration: none;
  font-size: var(--text-sm);
  font-weight: 500;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.nav-link:hover {
  background: var(--color-ink-soft);
  color: var(--sidebar-text-active);
}

/* Vue Router adds this class for the exact active route, replacing manual $route.path checks */
.nav-link.router-link-exact-active {
  background: var(--sidebar-active-bg);
  color: var(--sidebar-text-active);
}

.nav-link:focus-visible,
.collapse-toggle:focus-visible,
.drawer-close:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 2px;
}

.nav-icon {
  flex-shrink: 0;
}

.nav-label {
  white-space: nowrap;
}

.sidebar-footer {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-3);
  border-top: 1px solid var(--color-ink-soft);
}

.collapse-toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-2);
  background: none;
  border: 1px solid var(--color-ink-soft);
  border-radius: var(--radius-md);
  color: var(--sidebar-text);
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.collapse-toggle:hover {
  background: var(--color-ink-soft);
  color: var(--sidebar-text-active);
}

.collapse-icon {
  transition: transform 0.2s ease;
}

/* Desktop only: collapsed icon rail. On mobile the drawer is always full width. */
@media (min-width: 769px) {
  .sidebar.collapsed .brand-text,
  .sidebar.collapsed .nav-label,
  .sidebar.collapsed .nav-section-label {
    display: none;
  }

  .sidebar.collapsed .sidebar-brand {
    justify-content: center;
    padding-left: var(--space-3);
    padding-right: var(--space-3);
  }

  .sidebar.collapsed .nav-link {
    justify-content: center;
    padding-left: var(--space-2);
    padding-right: var(--space-2);
  }

  /* Section labels vanish in the rail, so a thin gap keeps the groups distinguishable */
  .sidebar.collapsed .nav-section + .nav-section {
    margin-top: var(--space-4);
    padding-top: var(--space-4);
    border-top: 1px solid var(--color-ink-soft);
  }

  /* Footer widgets are child components, so reach into them with :deep to reduce them to icon-only buttons */
  .sidebar.collapsed :deep(.profile-name),
  .sidebar.collapsed :deep(.language-label),
  .sidebar.collapsed :deep(.profile-button .chevron),
  .sidebar.collapsed :deep(.language-button .chevron) {
    display: none;
  }

  .sidebar.collapsed :deep(.profile-button),
  .sidebar.collapsed :deep(.language-button) {
    justify-content: center;
    padding: var(--space-2);
  }

  .sidebar.collapsed .collapse-icon {
    transform: rotate(180deg);
  }
}

@media (max-width: 768px) {
  /* Off-canvas drawer: fixed so it is out of the grid flow and slides over the content */
  .sidebar {
    position: fixed;
    inset: 0 auto 0 0;
    width: min(var(--sidebar-w), 85vw);
    transform: translateX(-100%);
    /* visibility keeps the off-screen drawer links out of the tab order and screen readers */
    transition: transform 0.2s ease, visibility 0.2s;
    z-index: var(--z-drawer);
    visibility: hidden;
  }

  .sidebar.open {
    transform: translateX(0);
    visibility: visible;
  }

  .drawer-close {
    display: block;
  }

  /* Collapsing makes no sense in a drawer */
  .collapse-toggle {
    display: none;
  }
}
</style>
