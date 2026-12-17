import type { Component } from 'vue';
import IconLineMdMenuFoldLeft from '~icons/line-md/menu-fold-left';
import IconLineMdMenuFoldRight from '~icons/line-md/menu-fold-right';
import IconMajesticonsColorSwatchLine from '~icons/majesticons/color-swatch-line';
import IconMdiClipboardTextOutline from '~icons/mdi/clipboard-text-outline';
import IconMdiCogOutline from '~icons/mdi/cog-outline';
import IconMdiFormatHorizontalAlignLeft from '~icons/mdi/format-horizontal-align-left';
import IconMdiFormatHorizontalAlignRight from '~icons/mdi/format-horizontal-align-right';
import IconMdiMonitorDashboard from '~icons/mdi/monitor-dashboard';
import IconMdiPinOffOutline from '~icons/mdi/pin-off-outline';
import IconMdiPinOutline from '~icons/mdi/pin-outline';
import IconMdiRobotOutline from '~icons/mdi/robot-outline';
import IconMdiShieldAccountOutline from '~icons/mdi/shield-account-outline';
import IconMdiViewDashboardOutline from '~icons/mdi/view-dashboard-outline';
import IconMdiMenu from '~icons/mdi/menu';
import IconMdiMagnify from '~icons/mdi/magnify';
import IconMdiHelpCircle from '~icons/mdi/help-circle';
import IconMdiPin from '~icons/mdi/pin';
import IconMdiPinOff from '~icons/mdi/pin-off';
import IconPhSignOut from '~icons/ph/sign-out';
import IconPhUserCircle from '~icons/ph/user-circle';
import IconPhCaretDoubleLeftBold from '~icons/ph/caret-double-left-bold';
import IconPhCaretDoubleRightBold from '~icons/ph/caret-double-right-bold';
import IconMaterialSymbolsSunny from '~icons/material-symbols/sunny';
import IconMaterialSymbolsNightlightRounded from '~icons/material-symbols/nightlight-rounded';
import IconMaterialSymbolsHdrAuto from '~icons/material-symbols/hdr-auto';
// —— 旧 AppIcon 线性图标 → iconify（编译期内联）——
import IconPhSquaresFour from '~icons/ph/squares-four';
import IconPhClipboardText from '~icons/ph/clipboard-text';
import IconPhMonitor from '~icons/ph/monitor';
import IconPhShieldCheck from '~icons/ph/shield-check';
import IconPhRobot from '~icons/ph/robot';
import IconPhSun from '~icons/ph/sun';
import IconPhMoon from '~icons/ph/moon';
import IconPhArrowsOut from '~icons/ph/arrows-out';
import IconPhArrowsIn from '~icons/ph/arrows-in';
import IconPhArrowClockwise from '~icons/ph/arrow-clockwise';
import IconPhCaretDown from '~icons/ph/caret-down';
import IconPhCaretRight from '~icons/ph/caret-right';
import IconPhCaretUp from '~icons/ph/caret-up';
import IconPhCaretLeft from '~icons/ph/caret-left';
import IconPhList from '~icons/ph/list';
import IconPhX from '~icons/ph/x';
import IconPhPlus from '~icons/ph/plus';
import IconPhHouse from '~icons/ph/house';
import IconPhUser from '~icons/ph/user';
import IconPhSparkle from '~icons/ph/sparkle';
import IconPhChatCircleText from '~icons/ph/chat-circle-text';
import IconPhWarning from '~icons/ph/warning';
import IconPhGearSix from '~icons/ph/gear-six';
import IconMdiCircleMedium from '~icons/mdi/circle-medium';
import IconPhSidebarSimple from '~icons/ph/sidebar-simple';
import IconPhClock from '~icons/ph/clock';
import IconPhLightning from '~icons/ph/lightning';
import IconPhCheck from '~icons/ph/check';
import IconPhCheckCircle from '~icons/ph/check-circle';
import IconPhTrendUp from '~icons/ph/trend-up';
import IconPhTrendDown from '~icons/ph/trend-down';
import IconPhGauge from '~icons/ph/gauge';
import IconPhFactory from '~icons/ph/factory';
import IconPhWrench from '~icons/ph/wrench';
import IconPhCube from '~icons/ph/cube';
import IconPhCalendar from '~icons/ph/calendar';
import IconPhTarget from '~icons/ph/target';
import IconPhShield from '~icons/ph/shield';
import IconPhMagnifyingGlass from '~icons/ph/magnifying-glass';
import IconPhFunnel from '~icons/ph/funnel';
import IconPhPaperPlaneTilt from '~icons/ph/paper-plane-tilt';
import IconPhDownloadSimple from '~icons/ph/download-simple';
import IconPhKey from '~icons/ph/key';
import IconPhCpu from '~icons/ph/cpu';
import IconPhUsers from '~icons/ph/users';
import IconPhStack from '~icons/ph/stack';
import IconPhPackage from '~icons/ph/package';
import IconPhChartLine from '~icons/ph/chart-line';
import IconPhPulse from '~icons/ph/pulse';
import IconPhPlay from '~icons/ph/play';
import IconPhLock from '~icons/ph/lock';
import IconPhEye from '~icons/ph/eye';
import IconPhEyeSlash from '~icons/ph/eye-slash';
import IconMdiInbox from '~icons/mdi/inbox';
import IconPhPath from '~icons/ph/path';
import IconPhTable from '~icons/ph/table';
import IconPhClockCounterClockwise from '~icons/ph/clock-counter-clockwise';
import IconPhInfo from '~icons/ph/info';
import IconPhArrowRight from '~icons/ph/arrow-right';
import IconPhArrowLeft from '~icons/ph/arrow-left';
import IconPhArrowUp from '~icons/ph/arrow-up';
import IconPhPushPin from '~icons/ph/push-pin';
import IconPhDatabase from '~icons/ph/database';
import IconPhStop from '~icons/ph/stop';
import IconPhCopy from '~icons/ph/copy';
import IconPhSidebar from '~icons/ph/sidebar';
import IconPhPencilSimple from '~icons/ph/pencil-simple';
import IconPhTrash from '~icons/ph/trash';
import IconPhDotsThree from '~icons/ph/dots-three';
import IconPhPlayCircle from '~icons/ph/play-circle';
import IconPhPencilSimpleLine from '~icons/ph/pencil-simple-line';
import IconMdiFormatListBulleted from '~icons/mdi/format-list-bulleted';
import IconPhCheckSquare from '~icons/ph/check-square';
import IconPhSquare from '~icons/ph/square';
import IconPhAt from '~icons/ph/at';
import IconPhFileText from '~icons/ph/file-text';
import IconPhFlag from '~icons/ph/flag';
import IconPhBell from '~icons/ph/bell';
import IconPhArrowsClockwise from '~icons/ph/arrows-clockwise';
import IconPhLockOpen from '~icons/ph/lock-open';

/**
 * 图标名 → 组件 的静态映射（编译期内联，车间断网也能显示）。
 *
 * 菜单/页签/面包屑的图标名写在路由 meta 里，SvgIcon 按名字查这张表。
 * 连字符写法（如官方 pin-toggler 的 `mdi-pin`）与冒号写法（`mdi:pin`）都指向同一组件。
 * 短名（如 `sun` / `plus` / `gear-six`）对应旧 AppIcon 的业务图标，迁到 Phosphor/MDI 后保留短名调用。
 */
export const icons: Record<string, Component> = {
  'line-md:menu-fold-left': IconLineMdMenuFoldLeft,
  'line-md:menu-fold-right': IconLineMdMenuFoldRight,
  'majesticons:color-swatch-line': IconMajesticonsColorSwatchLine,
  'mdi:clipboard-text-outline': IconMdiClipboardTextOutline,
  'mdi:cog-outline': IconMdiCogOutline,
  'mdi:format-horizontal-align-left': IconMdiFormatHorizontalAlignLeft,
  'mdi:format-horizontal-align-right': IconMdiFormatHorizontalAlignRight,
  'mdi:monitor-dashboard': IconMdiMonitorDashboard,
  'mdi:pin-off-outline': IconMdiPinOffOutline,
  'mdi:pin-outline': IconMdiPinOutline,
  'mdi:robot-outline': IconMdiRobotOutline,
  'mdi:shield-account-outline': IconMdiShieldAccountOutline,
  'mdi:view-dashboard-outline': IconMdiViewDashboardOutline,
  'mdi:menu': IconMdiMenu,
  'mdi:magnify': IconMdiMagnify,
  'mdi:help-circle': IconMdiHelpCircle,
  'mdi:pin': IconMdiPin,
  'mdi:pin-off': IconMdiPinOff,
  'ph:sign-out': IconPhSignOut,
  'ph:user-circle': IconPhUserCircle,
  'ph:caret-double-left-bold': IconPhCaretDoubleLeftBold,
  'ph:caret-double-right-bold': IconPhCaretDoubleRightBold,
  'material-symbols:sunny': IconMaterialSymbolsSunny,
  'material-symbols:nightlight-rounded': IconMaterialSymbolsNightlightRounded,
  'material-symbols:hdr-auto': IconMaterialSymbolsHdrAuto,
  // 连字符写法
  'mdi-pin': IconMdiPin,
  'mdi-pin-off': IconMdiPinOff,

  // —— 旧 AppIcon 短名（业务图标）——
  dashboard: IconPhSquaresFour,
  dispatch: IconPhClipboardText,
  kiosk: IconPhMonitor,
  admin: IconPhShieldCheck,
  ai: IconPhRobot,
  sun: IconPhSun,
  moon: IconPhMoon,
  fullscreen: IconPhArrowsOut,
  fullscreenExit: IconPhArrowsIn,
  refresh: IconPhArrowClockwise,
  logout: IconPhSignOut,
  chevronDown: IconPhCaretDown,
  chevronRight: IconPhCaretRight,
  chevronUp: IconPhCaretUp,
  chevronLeft: IconPhCaretLeft,
  menu: IconPhList,
  close: IconPhX,
  plus: IconPhPlus,
  home: IconPhHouse,
  user: IconPhUser,
  sparkles: IconPhSparkle,
  chat: IconPhChatCircleText,
  alert: IconPhWarning,
  settings: IconPhGearSix,
  dot: IconMdiCircleMedium,
  collapse: IconPhSidebarSimple,
  clock: IconPhClock,
  bolt: IconPhLightning,
  check: IconPhCheck,
  checkCircle: IconPhCheckCircle,
  trendUp: IconPhTrendUp,
  trendDown: IconPhTrendDown,
  gauge: IconPhGauge,
  factory: IconPhFactory,
  wrench: IconPhWrench,
  box: IconPhCube,
  calendar: IconPhCalendar,
  target: IconPhTarget,
  shield: IconPhShield,
  search: IconPhMagnifyingGlass,
  filter: IconPhFunnel,
  send: IconPhPaperPlaneTilt,
  download: IconPhDownloadSimple,
  key: IconPhKey,
  cpu: IconPhCpu,
  users: IconPhUsers,
  layers: IconPhStack,
  package: IconPhPackage,
  chart: IconPhChartLine,
  activity: IconPhPulse,
  play: IconPhPlay,
  lock: IconPhLock,
  eye: IconPhEye,
  eyeOff: IconPhEyeSlash,
  inbox: IconMdiInbox,
  clipboard: IconPhClipboardText,
  route: IconPhPath,
  table: IconPhTable,
  history: IconPhClockCounterClockwise,
  info: IconPhInfo,
  arrowRight: IconPhArrowRight,
  arrowLeft: IconPhArrowLeft,
  arrowUp: IconPhArrowUp,
  pin: IconPhPushPin,
  database: IconPhDatabase,
  stop: IconPhStop,
  copy: IconPhCopy,
  tool: IconPhWrench,
  panelLeft: IconPhSidebar,
  panelRight: IconPhSidebar,
  panelLeftClose: IconPhSidebarSimple,
  panelRightClose: IconPhSidebarSimple,
  pen: IconPhPencilSimple,
  trash: IconPhTrash,
  more: IconPhDotsThree,
  clock2: IconPhClock,
  play2: IconPhPlayCircle,
  shieldCheck: IconPhShieldCheck,
  penLine: IconPhPencilSimpleLine,
  listTree: IconMdiFormatListBulleted,
  squareCheck: IconPhCheckSquare,
  square: IconPhSquare,
  at: IconPhAt,
  fileText: IconPhFileText,
  flag: IconPhFlag,
  bell: IconPhBell,
  repeat: IconPhArrowsClockwise,
  lockOpen: IconPhLockOpen,
};
