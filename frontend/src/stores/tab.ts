import { defineStore } from 'pinia'
import type { RouteLocationNormalizedLoaded } from 'vue-router'

export interface TabItem {
  name: string
  title: string
  path: string
  icon: string
  affix: boolean
}

const HOME = { name: 'dashboard', title: '排产看板', path: '/', icon: 'dashboard', affix: true }

export const useTabStore = defineStore('tab', {
  state: () => ({
    tabs: [HOME] as TabItem[],
    keepAliveNames: ['dashboard'] as string[],
  }),
  actions: {
    sync(route: RouteLocationNormalizedLoaded) {
      const name = route.name as string
      if (!name || !route.meta?.title) return
      const existed = this.tabs.find((t) => t.name === name)
      if (!existed) {
        this.tabs.push({
          name,
          title: route.meta.title as string,
          path: route.fullPath,
          icon: (route.meta.icon as string) || 'dot',
          affix: false,
        })
      } else {
        existed.path = route.fullPath
      }
    },
    remove(name: string): string | null {
      const idx = this.tabs.findIndex((t) => t.name === name)
      if (idx < 0 || this.tabs[idx].affix) return null
      const wasActive = name === this.tabs[idx].name
      this.tabs.splice(idx, 1)
      if (wasActive) {
        const next = this.tabs[idx - 1] || this.tabs[idx]
        return next ? next.path : '/'
      }
      return null
    },
    closeOthers(name: string) {
      this.tabs = this.tabs.filter((t) => t.affix || t.name === name)
    },
    closeAll(): string {
      this.tabs = this.tabs.filter((t) => t.affix)
      return '/'
    },
    reset() {
      this.tabs = [HOME]
      this.keepAliveNames = ['dashboard']
    },
  },
})
