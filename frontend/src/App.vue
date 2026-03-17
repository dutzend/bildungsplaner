<!-- frontend/src/App.vue -->

<template>
  <div class="app" :class="{ 'sidebar-open': sidebarOpen }">

    <!-- Navigation -->
    <nav class="sidebar" v-if="auth.isLoggedIn">
      <div class="sidebar-header">
        <h1>📋 Bildungsplaner</h1>
        <span class="user-info">
          {{ auth.userName }}
          <span class="rolle-badge">{{ auth.rolle }}</span>
        </span>
      </div>

      <ul class="nav-links">
        <li>
          <router-link to="/">🏠 Dashboard</router-link>
        </li>
        <li v-if="auth.darfPlanen">
          <router-link to="/planung">📅 Planung</router-link>
        </li>
        <li>
          <router-link to="/stundenplan">📊 Stundenplan</router-link>
        </li>
        <li>
          <router-link to="/konflikte">
            ⚠️ Konflikte
            <span class="badge" v-if="konflikteStore.offeneAnzahl">
              {{ konflikteStore.offeneAnzahl }}
            </span>
          </router-link>
        </li>
        <li v-if="auth.rolle === 'admin' || auth.rolle === 'teamleiter'">
          <router-link to="/stammdaten">⚙️ Stammdaten</router-link>
        </li>
      </ul>

      <button class="logout-btn" @click="auth.logout()">
        🚪 Abmelden
      </button>
    </nav>

    <!-- Hauptinhalt -->
    <main class="content">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useKonflikteStore } from '@/stores/konflikte'

const auth = useAuthStore()
const konflikteStore = useKonflikteStore()
const sidebarOpen = ref(true)
</script>