<script setup lang="ts">
import { inject } from 'vue'
import { agentArtifactsKey } from './keys'
import type { CardKey } from './useAgentArtifacts'
import ArtifactShell from './cards/ArtifactShell.vue'
import KpiCard from './cards/KpiCard.vue'
import WarningsCard from './cards/WarningsCard.vue'
import RadarCard from './cards/RadarCard.vue'
import CapacityCard from './cards/CapacityCard.vue'
import OeeCard from './cards/OeeCard.vue'
import DispatchCard from './cards/DispatchCard.vue'
import FeasibilityCard from './cards/FeasibilityCard.vue'
import AdviceCard from './cards/AdviceCard.vue'

const artifacts = inject(agentArtifactsKey)!

// 卡片内容按 key 分发到具体组件；加新卡片只需在这里补一行
const CARD_VIEWS: Record<CardKey, any> = {
  kpi: KpiCard,
  warnings: WarningsCard,
  radar: RadarCard,
  capacity: CapacityCard,
  oee: OeeCard,
  dispatch: DispatchCard,
  feasibility: FeasibilityCard,
  advice: AdviceCard,
}
</script>

<template>
  <section class="artifacts">
    <header class="side-head">
      <div class="side-title">
        <SvgIcon icon="layers" class="text-14px" />
        <span>产出</span>
        <em v-if="artifacts.cards.length" class="side-count wb-num">{{ artifacts.cards.length }}</em>
      </div>
      <span v-if="artifacts.cards.length" class="side-sub">工具跑完后自动生成</span>
    </header>

    <div v-if="!artifacts.cards.length" class="wb-empty">
      <span class="wb-empty-ico"><SvgIcon icon="layers" class="text-17px" /></span>
      <span>它查过的数据会整理成卡片放在这里，<br />不用翻聊天记录。</span>
    </div>

    <div v-else class="cards">
      <ArtifactShell
        v-for="card in artifacts.cards"
        :key="card.key"
        :card="card"
        @refresh="artifacts.refresh(card)"
        @dismiss="artifacts.dismiss(card.key)"
      >
        <component :is="CARD_VIEWS[card.key]" v-if="card.data" :data="card.data" />
      </ArtifactShell>
    </div>
  </section>
</template>

<style scoped>
.artifacts { flex: 1 1 54%; min-height: 180px; display: flex; flex-direction: column; overflow: hidden; border-top: 1px solid var(--line); }

.side-head {
  flex: none; display: flex; align-items: center; justify-content: space-between; gap: 8px;
  height: 40px; padding: 0 14px; border-bottom: 1px solid var(--line-soft);
}
.side-title { display: flex; align-items: center; gap: 7px; font-size: 12px; font-weight: 600; color: var(--text-bright); }
.side-title :deep(svg) { color: var(--text-3); }
.side-count {
  font-style: normal; font-size: 10px; font-weight: 600; color: var(--accent);
  padding: 0 6px; border-radius: 999px; background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.side-sub { font-size: 10.5px; color: var(--text-4); }

.cards { flex: 1; min-height: 0; overflow-y: auto; padding: 12px; display: flex; flex-direction: column; gap: 10px; }
.cards::-webkit-scrollbar { width: 0; }
</style>
