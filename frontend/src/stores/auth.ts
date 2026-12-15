import { defineStore } from 'pinia'
import { api, tokenStore } from '../api'
import type { User } from '../types'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: tokenStore.get(),
    user: null as User | null,
    ready: false,
  }),
  getters: {
    isAuthed: (s) => !!s.token,
    role: (s) => s.user?.role || '',
    displayName: (s) => s.user?.full_name || s.user?.username || '未登录',
    isAdmin: (s) => s.user?.role === 'admin',
    canPlan: (s) => ['admin', 'planner'].includes(s.user?.role || ''),
  },
  actions: {
    async login(username: string, password: string) {
      const { data } = await api.login(username, password)
      tokenStore.set(data.token)
      this.token = data.token
      this.user = data.user
    },
    async loadMe() {
      const { data } = await api.me()
      this.user = data
      this.ready = true
      return data as User
    },
    async changePassword(old_password: string, new_password: string) {
      await api.changePassword(old_password, new_password)
      if (this.user) this.user.must_change_password = false
    },
    logout() {
      tokenStore.clear()
      this.token = ''
      this.user = null
      this.ready = false
    },
  },
})
