// frontend/src/stores/auth.ts

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api/client'
import router from '@/router'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref<any>(JSON.parse(localStorage.getItem('user') || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const rolle = computed(() => user.value?.rolle || '')
  const userName = computed(() => user.value?.name || '')
  const fachabteilungId = computed(() => user.value?.fachabteilung_id)
  const ausbilderId = computed(() => user.value?.ausbilder_id)

  const darfPlanen = computed(() =>
    ['teamleiter', 'zentrale_planung', 'admin'].includes(rolle.value)
  )
  const istZentrale = computed(() =>
    ['zentrale_planung', 'admin'].includes(rolle.value)
  )

  async function login(username: string, password: string) {
    const form = new FormData()
    form.append('username', username)
    form.append('password', password)

    const { data } = await api.post('/api/auth/login', form)

    token.value = data.access_token
    user.value = data.user

    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user', JSON.stringify(data.user))

    router.push('/')
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    router.push('/login')
  }

  return {
    token, user, isLoggedIn, rolle, userName,
    fachabteilungId, ausbilderId, darfPlanen, istZentrale,
    login, logout,
  }
})