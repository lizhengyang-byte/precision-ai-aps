import { computed } from 'vue';
import { useRoute } from 'vue-router';

/**
 * 菜单选中态：取当前路由名（`useRoute()` 返回最深匹配的路由，名字即菜单 key）。
 */
export function useMenu() {
  const route = useRoute();

  const selectedKey = computed(() => {
    const { hideInMenu, activeMenu } = route.meta;
    const name = route.name as string;

    const routeName = (hideInMenu ? activeMenu : name) || name;

    return routeName;
  });

  return {
    selectedKey,
  };
}
