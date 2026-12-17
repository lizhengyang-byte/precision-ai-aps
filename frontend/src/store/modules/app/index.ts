import { effectScope, onScopeDispose, watch } from 'vue';
import { breakpointsTailwind, useBreakpoints } from '@vueuse/core';
import { defineStore } from 'pinia';
import { useBoolean } from '@/sa/hooks';
import { SetupStoreId } from '@/enum';
import { useRouteStore } from '../route';
import { useThemeStore } from '../theme';

/**
 * 应用级 UI 状态：断点、重载、主题抽屉、全屏内容、侧边栏折叠。
 *
 * 相对官方精简：去掉多语言/dayjs/mixSiderFixed（本项目只有中文、只做竖向+横向两种布局）。
 */
export const useAppStore = defineStore(SetupStoreId.App, () => {
  const themeStore = useThemeStore();
  const routeStore = useRouteStore();
  const scope = effectScope();
  const breakpoints = useBreakpoints(breakpointsTailwind);

  const { bool: themeDrawerVisible, setTrue: openThemeDrawer, setFalse: closeThemeDrawer } = useBoolean();
  const { bool: reloadFlag, setBool: setReloadFlag } = useBoolean(true);
  const { bool: fullContent, toggle: toggleFullContent } = useBoolean();
  const { bool: contentXScrollable, setBool: setContentXScrollable } = useBoolean();
  const { bool: siderCollapse, setBool: setSiderCollapse, toggle: toggleSiderCollapse } = useBoolean();

  /** Is mobile layout */
  const isMobile = breakpoints.smaller('sm');

  /**
   * Reload page
   *
   * @param duration Duration time
   */
  async function reloadPage(duration = 300) {
    setReloadFlag(false);

    const d = themeStore.page.animate ? duration : 40;

    await new Promise(resolve => {
      setTimeout(resolve, d);
    });

    setReloadFlag(true);
    routeStore.resetRouteCache();
  }

  scope.run(() => {
    // 移动端强制竖向布局 + 折叠侧边栏
    watch(
      isMobile,
      newValue => {
        if (newValue) {
          themeStore.setThemeLayout('vertical');
          setSiderCollapse(true);
        } else {
          setSiderCollapse(false);
        }
      },
      { immediate: true },
    );
  });

  onScopeDispose(() => {
    scope.stop();
  });

  return {
    isMobile,
    reloadFlag,
    reloadPage,
    fullContent,
    toggleFullContent,
    contentXScrollable,
    setContentXScrollable,
    themeDrawerVisible,
    openThemeDrawer,
    closeThemeDrawer,
    siderCollapse,
    setSiderCollapse,
    toggleSiderCollapse,
  };
});
