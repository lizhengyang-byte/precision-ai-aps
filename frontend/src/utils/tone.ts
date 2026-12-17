import type { TagProps } from 'naive-ui';

/**
 * 旧 Pill 的 tone → Naive NTag 的 type。
 * ok→success / warn·orange→warning / bad→error / info→info / mute→default
 */
const TONE_TYPE: Record<string, NonNullable<TagProps['type']>> = {
  ok: 'success',
  warn: 'warning',
  bad: 'error',
  info: 'info',
  orange: 'warning',
  mute: 'default'
};

export function toneType(tone: string | undefined | null): NonNullable<TagProps['type']> {
  return (tone && TONE_TYPE[tone]) || 'default';
}
