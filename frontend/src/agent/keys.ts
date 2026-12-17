import type { InjectionKey } from 'vue'
import type { AgentChat } from './useAgentChat'
import type { AgentArtifacts } from './useAgentArtifacts'

// 工作台只实例化一次对话与产出状态，由 AgentWorkbench provide、各子组件 inject
export const agentChatKey: InjectionKey<AgentChat> = Symbol('agentChat')
export const agentArtifactsKey: InjectionKey<AgentArtifacts> = Symbol('agentArtifacts')
