import zhCN from './langs/zh-cn';

/**
 * 极简 i18n 替代：本项目界面只有中文，不引入 vue-i18n。
 *
 * `$t(key)` 做点路径查找；找不到时原样返回 key（保证模板字符串拼出来的动态 key 也能安全落地）。
 * 支持 `{name}` 占位符插值（如 `$t('page.login.common.welcomeBack', { userName })`）。
 */
const messages: Record<string, Record<string, unknown>> = {
  'zh-CN': zhCN as unknown as Record<string, unknown>,
};

function getValue(source: Record<string, unknown>, key: string): unknown {
  const segments = key.split('.');
  let current: unknown = source;
  for (const segment of segments) {
    if (current && typeof current === 'object') {
      current = (current as Record<string, unknown>)[segment];
    } else {
      return undefined;
    }
  }
  return current;
}

function interpolate(template: string, args: unknown[]): string {
  if (args.length === 0) {
    return template;
  }
  const named = args[0];
  if (named && typeof named === 'object') {
    let result = template;
    for (const [k, v] of Object.entries(named as Record<string, unknown>)) {
      result = result.replaceAll(`{${k}}`, String(v));
    }
    return result;
  }
  return template;
}

export type LocaleType = 'zh-CN';

let currentLocale: LocaleType = 'zh-CN';

export function getLocale(): LocaleType {
  return currentLocale;
}

export function setLocale(_locale: LocaleType): void {
  // 只有中文，切换为 no-op，保留接口以兼容官方外壳调用
  currentLocale = 'zh-CN';
}

export function $t(key: string, ...args: unknown[]): string {
  const msg = getValue(messages[currentLocale], key);
  if (typeof msg !== 'string') {
    return key;
  }
  return interpolate(msg, args);
}
