import { computed, reactive, ref } from 'vue';
import { defineStore } from 'pinia';
import { api, tokenStore } from '@/api';
import type { User } from '@/types';
import { router as globalRouter } from '@/router';
import { useRouterPush } from '@/hooks/common/router';
import { SetupStoreId } from '@/enum';
import { useRouteStore } from '../route';
import { useTabStore } from '../tab';

/**
 * 账号 store：同时暴露官方外壳接口（userInfo/isLogin/initUserInfo/resetStore）与旧页面接口
 * （token/user/ready/isAuthed/role/displayName/isAdmin/canPlan/login/loadMe/changePassword/logout）。
 *
 * token 仍用旧键 `aps_token`（见 src/api.ts 的 tokenStore），保证既有登录态不失效。
 */
export const useAuthStore = defineStore(SetupStoreId.Auth, () => {
  const routeStore = useRouteStore();
  const tabStore = useTabStore();
  const { toLogin } = useRouterPush(false);

  /** 官方接口：token */
  const token = ref(tokenStore.get());

  /** 官方接口：userInfo（用于菜单/水印/角色过滤） */
  const userInfo = reactive<{
    userId: string;
    userName: string;
    roles: string[];
    buttons: string[];
  }>({
    userId: '',
    userName: '',
    roles: [],
    buttons: [],
  });

  /** 旧接口：User 实体 */
  const user = ref<User | null>(null);
  const ready = ref(false);

  /** 静态路由模式下的超管角色（本项目不使用 R_SUPER，恒为 false） */
  const isStaticSuper = computed(() => {
    const { VITE_AUTH_ROUTE_MODE, VITE_STATIC_SUPER_ROLE } = import.meta.env;
    return VITE_AUTH_ROUTE_MODE === 'static' && userInfo.roles.includes(VITE_STATIC_SUPER_ROLE);
  });

  /** 官方接口：是否登录 */
  const isLogin = computed(() => Boolean(token.value));

  // ---- 旧 getter ----
  const isAuthed = computed(() => Boolean(token.value));
  const role = computed(() => user.value?.role || '');
  const displayName = computed(() => user.value?.full_name || user.value?.username || '未登录');
  const isAdmin = computed(() => user.value?.role === 'admin');
  const canPlan = computed(() => ['admin', 'planner'].includes(user.value?.role || ''));

  /** 把后端 User 同步到官方 userInfo 结构 */
  function syncUserFromApi(u: User) {
    user.value = u;
    userInfo.userId = String(u.id ?? u.username);
    userInfo.userName = u.full_name || u.username;
    userInfo.roles = u.role ? [u.role] : [];
  }

  /** 旧接口：登录（不发通知、不跳转，由登录页负责跳转） */
  async function login(username: string, password: string) {
    const { data } = await api.login(username, password);
    tokenStore.set(data.token);
    token.value = data.token;
    if (data.user) {
      syncUserFromApi(data.user);
    }
    return data;
  }

  /** 旧接口：拉取当前用户 */
  async function loadMe() {
    const { data } = await api.me();
    syncUserFromApi(data);
    ready.value = true;
    return data as User;
  }

  async function getUserInfo() {
    try {
      const { data } = await api.me();
      syncUserFromApi(data);
      return true;
    } catch {
      return false;
    }
  }

  /** 官方接口：有 token 时拉取用户信息 */
  async function initUserInfo() {
    const t = tokenStore.get();
    if (t) {
      token.value = t;
      const pass = await getUserInfo();
      if (!pass) {
        await resetStore();
      }
    }
  }

  /** 旧接口：改密 */
  async function changePassword(old_password: string, new_password: string) {
    await api.changePassword(old_password, new_password);
    if (user.value) user.value.must_change_password = false;
  }

  /** 清空本地认证状态（不跳转） */
  function resetAuthStore() {
    tokenStore.clear();
    token.value = '';
    user.value = null;
    ready.value = false;
    userInfo.userId = '';
    userInfo.userName = '';
    userInfo.roles = [];
    userInfo.buttons = [];
  }

  /** 旧接口：退出登录 */
  function logout() {
    resetAuthStore();
  }

  /** 官方接口：退出登录并回到登录页 */
  async function resetStore() {
    resetAuthStore();

    if (!globalRouter.currentRoute.value.meta.constant) {
      await toLogin();
    }

    tabStore.cacheTabs();
    await routeStore.resetStore();
  }

  return {
    token,
    user,
    ready,
    userInfo,
    isStaticSuper,
    isLogin,
    isAuthed,
    role,
    displayName,
    isAdmin,
    canPlan,
    login,
    loadMe,
    initUserInfo,
    changePassword,
    logout,
    resetStore,
  };
});
