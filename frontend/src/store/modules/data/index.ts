import { defineStore } from 'pinia';
import { api } from '@/api';
import type { Advice, CurrentSchedule, Feasibility, Master, Radar, VersionMeta, Warnings } from '@/types';

/**
 * 主数据 store（由旧 stores/data.ts 平移而来，接口不变）。
 *
 * id 保持 `data`（不在 SetupStoreId 枚举里），因此保有 pinia 原生 `$reset`。
 */
export const useDataStore = defineStore('data', {
  state: () => ({
    master: null as Master | null,
    current: null as CurrentSchedule | null,
    versions: [] as VersionMeta[],
    advice: null as Advice | null,
    radar: null as Radar | null,
    warnings: null as Warnings | null,
    feasibility: null as Feasibility | null,
    planStatus: '-' as string,
    loading: false,
    solving: false,
  }),
  actions: {
    async loadAll() {
      this.loading = true;
      try {
        const [master, current, versions, advice, radar, warnings, feasibility] = await Promise.all([
          api.master(),
          api.current(),
          api.versions(),
          api.advice(),
          api.radar(),
          api.warnings(),
          api.feasibility(),
        ]);
        this.master = master.data;
        this.current = current.data;
        this.versions = versions.data;
        this.advice = advice.data;
        this.radar = radar.data;
        this.warnings = warnings.data;
        this.feasibility = feasibility.data;
      } finally {
        this.loading = false;
      }
    },
    async refresh() {
      const [current, versions, advice, radar, warnings] = await Promise.all([
        api.current(),
        api.versions(),
        api.advice(),
        api.radar(),
        api.warnings(),
      ]);
      this.current = current.data;
      this.versions = versions.data;
      this.advice = advice.data;
      this.radar = radar.data;
      this.warnings = warnings.data;
    },
    async refreshPlanStatus() {
      try {
        const { data } = await api.planState();
        this.planStatus = data.version?.status || '-';
      } catch {
        this.planStatus = '-';
      }
    },
    async solve(strategy: string, time_limit = 8) {
      this.solving = true;
      try {
        const { data } = await api.solve(strategy, time_limit);
        await this.refresh();
        await this.refreshPlanStatus();
        return data;
      } finally {
        this.solving = false;
      }
    },
    async report(assignment_id: number, good_qty: number, scrap_qty: number, extra?: Record<string, any>) {
      const { data } = await api.report(assignment_id, good_qty, scrap_qty, extra);
      await this.refresh();
      return data;
    },
    async diff(base: number, target: number) {
      const { data } = await api.diff(base, target);
      return data;
    },
    async planTransition(version_id: number, action: string, note = '') {
      const { data } = await api.planTransition(version_id, action, note);
      await this.refreshPlanStatus();
      return data;
    },
  },
});
