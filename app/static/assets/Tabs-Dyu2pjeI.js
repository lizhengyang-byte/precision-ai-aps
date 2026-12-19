import{bN as Wt,bO as ve,bP as _t,d as se,N as At,bQ as Et,r as I,ag as It,i as J,I as Ot,o as s,e as v,f as S,n as g,ai as he,aa as M,p as A,bR as Xe,aI as jt,M as Ht,j as re,bS as Ft,bT as Mt,c as r,a as y,l,b as k,ap as Dt,ah as Nt,y as ne,v as Ge,bU as we,bV as Se,u as Vt,A as Ut,w as oe,h as ie,z as Xt,bW as Gt,a4 as Yt,B as qt,E as G,bX as ue,bY as Kt,bZ as Ie,an as Jt,ar as Zt,T as Qt,at as Oe,J as ea,b_ as ta,t as Y,af as pe}from"./index-Da8zNXmY.js";import{A as aa}from"./Add-ZYZtd9jW.js";import{C as ra}from"./Dropdown-CRECousd.js";import{d as na,e as je,b as oa,g as He}from"./Tooltip-D1mv4dfB.js";var ia=/\s/;function sa(e){for(var o=e.length;o--&&ia.test(e.charAt(o)););return o}var la=/^\s+/;function da(e){return e&&e.slice(0,sa(e)+1).replace(la,"")}var Fe=NaN,ca=/^[-+]0x[0-9a-f]+$/i,ba=/^0b[01]+$/i,fa=/^0o[0-7]+$/i,ua=parseInt;function Me(e){if(typeof e=="number")return e;if(Wt(e))return Fe;if(ve(e)){var o=typeof e.valueOf=="function"?e.valueOf():e;e=ve(o)?o+"":o}if(typeof e!="string")return e===0?e:+e;e=da(e);var i=ba.test(e);return i||fa.test(e)?ua(e.slice(2),i?2:8):ca.test(e)?Fe:+e}var Te=function(){return _t.Date.now()},pa="Expected a function",va=Math.max,ha=Math.min;function ga(e,o,i){var u,c,T,f,b,h,m=0,O=!1,P=!1,E=!0;if(typeof e!="function")throw new TypeError(pa);o=Me(o)||0,ve(i)&&(O=!!i.leading,P="maxWait"in i,T=P?va(Me(i.maxWait)||0,o):T,E="trailing"in i?!!i.trailing:E);function j(p){var $=u,V=c;return u=c=void 0,m=p,f=e.apply(V,$),f}function B(p){return m=p,b=setTimeout(L,o),O?j(p):f}function z(p){var $=p-h,V=p-m,H=o-$;return P?ha(H,T-V):H}function D(p){var $=p-h,V=p-m;return h===void 0||$>=o||$<0||P&&V>=T}function L(){var p=Te();if(D(p))return q(p);b=setTimeout(L,z(p))}function q(p){return b=void 0,E&&u?j(p):(u=c=void 0,f)}function Z(){b!==void 0&&clearTimeout(b),m=0,u=h=c=b=void 0}function X(){return b===void 0?f:q(Te())}function N(){var p=Te(),$=D(p);if(u=arguments,c=this,h=p,$){if(b===void 0)return B(h);if(P)return clearTimeout(b),b=setTimeout(L,o),j(h)}return b===void 0&&(b=setTimeout(L,o)),f}return N.cancel=Z,N.flush=X,N}var ma="Expected a function";function xa(e,o,i){var u=!0,c=!0;if(typeof e!="function")throw new TypeError(ma);return ve(i)&&(u="leading"in i?!!i.leading:u,c="trailing"in i?!!i.trailing:c),ga(e,o,{leading:u,maxWait:o,trailing:c})}const ya=je(".v-x-scroll",{overflow:"auto",scrollbarWidth:"none"},[je("&::-webkit-scrollbar",{width:0,height:0})]),Ca=se({name:"XScroll",props:{disabled:Boolean,onScroll:Function},setup(){const e=I(null);function o(c){!(c.currentTarget.offsetWidth<c.currentTarget.scrollWidth)||c.deltaY===0||(c.currentTarget.scrollLeft+=c.deltaY+c.deltaX,c.preventDefault())}const i=Et();return ya.mount({id:"vueuc/x-scroll",head:!0,anchorMetaName:na,ssr:i}),Object.assign({selfRef:e,handleWheel:o},{scrollTo(...c){var T;(T=e.value)===null||T===void 0||T.scrollTo(...c)}})},render(){return At("div",{ref:"selfRef",onScroll:this.onScroll,onWheel:this.disabled?void 0:this.handleWheel,class:"v-x-scroll"},this.$slots)}});var wa=se({name:"ChevronLeft",render(){return(()=>{const e=It("dfe229c2639b2082");return e[0]||(e[0]=J("svg",{viewBox:"0 0 16 16",fill:"none",xmlns:"http://www.w3.org/2000/svg"},[J("path",{d:"M10.3536 3.14645C10.5488 3.34171 10.5488 3.65829 10.3536 3.85355L6.20711 8L10.3536 12.1464C10.5488 12.3417 10.5488 12.6583 10.3536 12.8536C10.1583 13.0488 9.84171 13.0488 9.64645 12.8536L5.14645 8.35355C4.95118 8.15829 4.95118 7.84171 5.14645 7.64645L9.64645 3.14645C9.84171 2.95118 10.1583 2.95118 10.3536 3.14645Z",fill:"currentColor"})],-1))})()}});const Ye=Ot("n-tabs"),Sa={tab:[String,Number,Object,Function],name:{type:[String,Number],required:!0},disabled:Boolean,displayDirective:{type:String,default:"if"},closable:{type:Boolean,default:void 0},tabProps:Object,label:[String,Number,Object,Function]},Ta=["data-name","data-disabled"],Ra={internalLeftPadded:Boolean,internalAddable:Boolean,internalCreatedByPane:Boolean,...Ft(Sa,["displayDirective"])};var $e=se({__TAB__:!0,inheritAttrs:!1,name:"Tab",props:Ra,setup(e){const{mergedClsPrefixRef:o,valueRef:i,typeRef:u,closableRef:c,tabStyleRef:T,addTabStyleRef:f,tabClassRef:b,addTabClassRef:h,tabChangeIdRef:m,onBeforeLeaveRef:O,triggerRef:P,handleAdd:E,activateTab:j,handleClose:B}=Ht(Ye);return{trigger:P,mergedClosable:re(()=>{if(e.internalAddable)return!1;const{closable:z}=e;return z===void 0?c.value:z}),style:T,addStyle:f,tabClass:b,addTabClass:h,clsPrefix:o,value:i,type:u,handleClose(z){z.stopPropagation(),!e.disabled&&B(e.name)},activateTab(){if(e.disabled)return;if(e.internalAddable){E();return}const{name:z}=e,D=++m.id;if(z!==i.value){const{value:L}=O;L?Promise.resolve(L(e.name,i.value)).then(q=>{q&&m.id===D&&j(z)}):j(z)}}}},render(){const{internalAddable:e,clsPrefix:o,name:i,disabled:u,label:c,tab:T,value:f,mergedClosable:b,trigger:h,$slots:{default:m}}=this,O=c??T;return s(),v("div",{class:S(`${o}-tabs-tab-wrapper`)},[this.internalLeftPadded?(s(),v("div",{key:0,class:S(`${o}-tabs-tab-pad`)},null,2)):g(()=>null),(s(),v("div",he({key:i,"data-name":i,"data-disabled":u?!0:void 0},he({class:[`${o}-tabs-tab`,f===i&&`${o}-tabs-tab--active`,u&&`${o}-tabs-tab--disabled`,b&&`${o}-tabs-tab--closable`,e&&`${o}-tabs-tab--addable`,e?this.addTabClass:this.tabClass],onClick:h==="click"?this.activateTab:void 0,onMouseenter:h==="hover"?this.activateTab:void 0,style:e?this.addStyle:this.style},this.internalCreatedByPane?this.tabProps||{}:this.$attrs)),[J("span",{class:S(`${o}-tabs-tab__label`)},[e?(s(),v(M,{key:0},[J("div",{class:S(`${o}-tabs-tab__height-placeholder`)}," ",2),(s(),A(Xe,{clsPrefix:o},{default:()=>(s(),A(aa))},1032,["clsPrefix"]))],64)):(s(),v(M,{key:1},[m?(s(),v(M,{key:0},[g(()=>m())],64)):(s(),v(M,{key:1},[typeof O=="object"?(s(),v(M,{key:0},[g(()=>O)],64)):(s(),v(M,{key:1},[g(()=>Mt(O??i))],64))],64))],64))],2),b&&this.type==="card"?(s(),A(jt,{key:0,clsPrefix:o,class:S(`${o}-tabs-tab__close`),onClick:this.handleClose,disabled:u},null,8,["clsPrefix","class","onClick","disabled"])):g(()=>null)],16,Ta))],2)}}),za=r("tabs",`
 box-sizing: border-box;
 width: 100%;
 display: flex;
 flex-direction: column;
 transition:
 background-color .3s var(--n-bezier),
 border-color .3s var(--n-bezier);
`,[y("&.transition-disabled",[r("tabs-tab",`
 transition: none !important;
 `),r("tabs-nav-scroll-content",`
 transition: none !important;
 `),r("tabs-tab-pad",`
 transition: none !important;
 `)]),l("segment-type",[r("tabs-rail",[y("&.transition-disabled",[r("tabs-capsule",`
 transition: none;
 `)])])]),l("top",[r("tab-pane",`
 padding: var(--n-pane-padding-top) var(--n-pane-padding-right) var(--n-pane-padding-bottom) var(--n-pane-padding-left);
 `)]),l("left",[r("tab-pane",`
 padding: var(--n-pane-padding-right) var(--n-pane-padding-bottom) var(--n-pane-padding-left) var(--n-pane-padding-top);
 `)]),l("left, right",`
 flex-direction: row;
 `,[r("tabs-bar",`
 width: 2px;
 right: 0;
 transition:
 top .2s var(--n-bezier),
 max-height .2s var(--n-bezier),
 background-color .3s var(--n-bezier);
 `),r("tabs-tab",`
 padding: var(--n-tab-padding-vertical); 
 `)]),l("right",`
 flex-direction: row-reverse;
 `,[r("tab-pane",`
 padding: var(--n-pane-padding-left) var(--n-pane-padding-top) var(--n-pane-padding-right) var(--n-pane-padding-bottom);
 `),r("tabs-bar",`
 left: 0;
 `)]),l("bottom",`
 flex-direction: column-reverse;
 justify-content: flex-end;
 `,[r("tab-pane",`
 padding: var(--n-pane-padding-bottom) var(--n-pane-padding-right) var(--n-pane-padding-top) var(--n-pane-padding-left);
 `),r("tabs-bar",`
 top: 0;
 `)]),r("tabs-rail",`
 position: relative;
 padding: 3px;
 border-radius: var(--n-tab-border-radius);
 width: 100%;
 background-color: var(--n-color-segment);
 transition: background-color .3s var(--n-bezier);
 display: flex;
 align-items: center;
 `,[r("tabs-capsule",`
 border-radius: var(--n-tab-border-radius);
 position: absolute;
 left: 0;
 top: 0;
 pointer-events: none;
 background-color: var(--n-tab-color-segment);
 box-shadow: 0 1px 3px 0 rgba(0, 0, 0, .08);
 transition: transform 0.3s var(--n-bezier);
 `),r("tabs-tab-wrapper",`
 flex-basis: 0;
 flex-grow: 1;
 display: flex;
 align-items: center;
 justify-content: center;
 `,[r("tabs-tab",`
 overflow: hidden;
 border-radius: var(--n-tab-border-radius);
 width: 100%;
 display: flex;
 align-items: center;
 justify-content: center;
 `,[l("active",`
 font-weight: var(--n-font-weight-strong);
 color: var(--n-tab-text-color-active);
 `),y("&:hover",`
 color: var(--n-tab-text-color-hover);
 `)])])]),l("flex",[r("tabs-nav",`
 width: 100%;
 position: relative;
 `,[r("tabs-wrapper",`
 width: 100%;
 `,[r("tabs-tab",`
 margin-right: 0;
 `)])])]),r("tabs-nav",`
 box-sizing: border-box;
 line-height: 1.5;
 display: flex;
 transition: border-color .3s var(--n-bezier);
 `,[k("prefix, suffix",`
 display: flex;
 align-items: center;
 `),k("prefix","padding-right: 16px;"),k("suffix","padding-left: 16px;")]),l("top, bottom",[y(">",[r("tabs-nav",[r("tabs-nav-scroll-wrapper",[y("&::before",`
 top: 0;
 bottom: 0;
 left: 0;
 width: 20px;
 `),y("&::after",`
 top: 0;
 bottom: 0;
 right: 0;
 width: 20px;
 `),l("shadow-start",[y("&::before",`
 box-shadow: inset 10px 0 8px -8px rgba(0, 0, 0, .12);
 `)]),l("shadow-end",[y("&::after",`
 box-shadow: inset -10px 0 8px -8px rgba(0, 0, 0, .12);
 `)])])])])]),l("left, right",[r("tabs-nav-scroll-content",`
 flex-direction: column;
 `),y(">",[r("tabs-nav",[r("tabs-nav-scroll-wrapper",[y("&::before",`
 top: 0;
 left: 0;
 right: 0;
 height: 20px;
 `),y("&::after",`
 bottom: 0;
 left: 0;
 right: 0;
 height: 20px;
 `),l("shadow-start",[y("&::before",`
 box-shadow: inset 0 10px 8px -8px rgba(0, 0, 0, .12);
 `)]),l("shadow-end",[y("&::after",`
 box-shadow: inset 0 -10px 8px -8px rgba(0, 0, 0, .12);
 `)])])])])]),r("tabs-nav-scroll-wrapper",`
 flex: 1;
 position: relative;
 overflow: hidden;
 `,[r("tabs-nav-y-scroll",`
 height: 100%;
 width: 100%;
 overflow-y: auto; 
 scrollbar-width: none;
 `,[y("&::-webkit-scrollbar, &::-webkit-scrollbar-track-piece, &::-webkit-scrollbar-thumb",`
 width: 0;
 height: 0;
 display: none;
 `)]),y("&::before, &::after",`
 transition: box-shadow .3s var(--n-bezier);
 pointer-events: none;
 content: "";
 position: absolute;
 z-index: 1;
 `),y("&.transition-disabled",[y("&::before, &::after",`
 transition: none;
 `)])]),r("tabs-nav-scroll-content",`
 display: flex;
 position: relative;
 min-width: 100%;
 min-height: 100%;
 width: fit-content;
 box-sizing: border-box;
 `),r("tabs-wrapper",`
 display: inline-flex;
 flex-wrap: nowrap;
 position: relative;
 `),r("tabs-tab-wrapper",`
 display: flex;
 flex-wrap: nowrap;
 flex-shrink: 0;
 flex-grow: 0;
 `),r("tabs-tab",`
 cursor: pointer;
 white-space: nowrap;
 flex-wrap: nowrap;
 display: inline-flex;
 align-items: center;
 color: var(--n-tab-text-color);
 font-size: var(--n-tab-font-size);
 background-clip: padding-box;
 padding: var(--n-tab-padding);
 transition:
 box-shadow .3s var(--n-bezier),
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier),
 border-color .3s var(--n-bezier);
 `,[l("disabled",{cursor:"not-allowed"}),k("close",`
 margin-inline-start: 6px;
 transition:
 background-color .3s var(--n-bezier),
 color .3s var(--n-bezier);
 `),k("label",`
 display: flex;
 align-items: center;
 z-index: 1;
 `)]),r("tabs-bar",`
 position: absolute;
 bottom: 0;
 height: 2px;
 border-radius: 1px;
 background-color: var(--n-bar-color);
 transition:
 left .2s var(--n-bezier),
 max-width .2s var(--n-bezier),
 opacity .3s var(--n-bezier),
 background-color .3s var(--n-bezier);
 `,[y("&.transition-disabled",`
 transition: none;
 `),l("disabled",`
 background-color: var(--n-tab-text-color-disabled)
 `)]),r("tabs-pane-wrapper",`
 position: relative;
 overflow: hidden;
 transition: max-height .2s var(--n-bezier);
 `),r("tab-pane",`
 color: var(--n-pane-text-color);
 width: 100%;
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier),
 opacity .2s var(--n-bezier);
 left: 0;
 right: 0;
 top: 0;
 `,[y("&.next-transition-leave-active, &.prev-transition-leave-active, &.next-transition-enter-active, &.prev-transition-enter-active",`
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier),
 transform .2s var(--n-bezier),
 opacity .2s var(--n-bezier);
 `),y("&.next-transition-leave-active, &.prev-transition-leave-active",`
 position: absolute;
 `),y("&.next-transition-enter-from, &.prev-transition-leave-to",`
 transform: translateX(32px);
 opacity: 0;
 `),y("&.next-transition-leave-to, &.prev-transition-enter-from",`
 transform: translateX(-32px);
 opacity: 0;
 `),y("&.next-transition-leave-from, &.next-transition-enter-to, &.prev-transition-leave-from, &.prev-transition-enter-to",`
 transform: translateX(0);
 opacity: 1;
 `)]),r("tabs-tab-pad",`
 box-sizing: border-box;
 width: var(--n-tab-gap);
 flex-grow: 0;
 flex-shrink: 0;
 `),l("line-type, bar-type",[r("tabs-tab",`
 font-weight: var(--n-tab-font-weight);
 box-sizing: border-box;
 vertical-align: bottom;
 `,[y("&:hover",{color:"var(--n-tab-text-color-hover)"}),l("active",`
 color: var(--n-tab-text-color-active);
 font-weight: var(--n-tab-font-weight-active);
 `),l("disabled",{color:"var(--n-tab-text-color-disabled)"})])]),r("tabs-nav",[k("prefix, suffix",`
 border-color: var(--n-tab-border-color);
 `),r("tabs-nav-scroll-content",`
 border-color: var(--n-tab-border-color);
 `),l("line-type",[l("top",[k("prefix, suffix",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),r("tabs-nav-scroll-content",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),r("tabs-bar",`
 bottom: -1px;
 `)]),l("left",[k("prefix, suffix",`
 border-right: 1px solid var(--n-tab-border-color);
 `),r("tabs-nav-scroll-content",`
 border-right: 1px solid var(--n-tab-border-color);
 `),r("tabs-bar",`
 right: -1px;
 `)]),l("right",[k("prefix, suffix",`
 border-left: 1px solid var(--n-tab-border-color);
 `),r("tabs-nav-scroll-content",`
 border-left: 1px solid var(--n-tab-border-color);
 `),r("tabs-bar",`
 left: -1px;
 `)]),l("bottom",[k("prefix, suffix",`
 border-top: 1px solid var(--n-tab-border-color);
 `),r("tabs-nav-scroll-content",`
 border-top: 1px solid var(--n-tab-border-color);
 `),r("tabs-bar",`
 top: -1px;
 `)]),k("prefix, suffix",`
 transition: border-color .3s var(--n-bezier);
 `),r("tabs-nav-scroll-content",`
 transition: border-color .3s var(--n-bezier);
 `),r("tabs-bar",`
 border-radius: 0;
 `)]),l("card-type",[k("prefix, suffix",`
 transition: border-color .3s var(--n-bezier);
 `),r("tabs-pad",`
 flex-grow: 1;
 transition: border-color .3s var(--n-bezier);
 `),r("tabs-tab-pad",`
 transition: border-color .3s var(--n-bezier);
 `),r("tabs-tab",`
 font-weight: var(--n-tab-font-weight);
 border: 1px solid var(--n-tab-border-color);
 background-color: var(--n-tab-color);
 box-sizing: border-box;
 position: relative;
 vertical-align: bottom;
 display: flex;
 justify-content: space-between;
 font-size: var(--n-tab-font-size);
 color: var(--n-tab-text-color);
 `,[l("addable",`
 padding-left: 8px;
 padding-right: 8px;
 font-size: 16px;
 justify-content: center;
 `,[k("height-placeholder",`
 width: 0;
 font-size: var(--n-tab-font-size);
 `),Dt("disabled",[y("&:hover",`
 color: var(--n-tab-text-color-hover);
 `)])]),l("closable","padding-inline-end: 8px;"),l("active",`
 background-color: #0000;
 font-weight: var(--n-tab-font-weight-active);
 color: var(--n-tab-text-color-active);
 `),l("disabled","color: var(--n-tab-text-color-disabled);")])]),l("left, right",`
 flex-direction: column; 
 `,[k("prefix, suffix",`
 padding: var(--n-tab-padding-vertical);
 `),r("tabs-wrapper",`
 flex-direction: column;
 `),r("tabs-tab-wrapper",`
 flex-direction: column;
 `,[r("tabs-tab-pad",`
 height: var(--n-tab-gap-vertical);
 width: 100%;
 `)])]),l("top",[l("card-type",[r("tabs-scroll-padding","border-bottom: 1px solid var(--n-tab-border-color);"),k("prefix, suffix",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),r("tabs-tab",`
 border-top-left-radius: var(--n-tab-border-radius);
 border-top-right-radius: var(--n-tab-border-radius);
 `,[l("active",`
 border-bottom: 1px solid #0000;
 `)]),r("tabs-tab-pad",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),r("tabs-pad",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `)])]),l("left",[l("card-type",[r("tabs-scroll-padding","border-right: 1px solid var(--n-tab-border-color);"),k("prefix, suffix",`
 border-right: 1px solid var(--n-tab-border-color);
 `),r("tabs-tab",`
 border-top-left-radius: var(--n-tab-border-radius);
 border-bottom-left-radius: var(--n-tab-border-radius);
 `,[l("active",`
 border-right: 1px solid #0000;
 `)]),r("tabs-tab-pad",`
 border-right: 1px solid var(--n-tab-border-color);
 `),r("tabs-pad",`
 border-right: 1px solid var(--n-tab-border-color);
 `)])]),l("right",[l("card-type",[r("tabs-scroll-padding","border-left: 1px solid var(--n-tab-border-color);"),k("prefix, suffix",`
 border-left: 1px solid var(--n-tab-border-color);
 `),r("tabs-tab",`
 border-top-right-radius: var(--n-tab-border-radius);
 border-bottom-right-radius: var(--n-tab-border-radius);
 `,[l("active",`
 border-left: 1px solid #0000;
 `)]),r("tabs-tab-pad",`
 border-left: 1px solid var(--n-tab-border-color);
 `),r("tabs-pad",`
 border-left: 1px solid var(--n-tab-border-color);
 `)])]),l("bottom",[l("card-type",[r("tabs-scroll-padding","border-top: 1px solid var(--n-tab-border-color);"),k("prefix, suffix",`
 border-top: 1px solid var(--n-tab-border-color);
 `),r("tabs-tab",`
 border-bottom-left-radius: var(--n-tab-border-radius);
 border-bottom-right-radius: var(--n-tab-border-radius);
 `,[l("active",`
 border-top: 1px solid #0000;
 `)]),r("tabs-tab-pad",`
 border-top: 1px solid var(--n-tab-border-color);
 `),r("tabs-pad",`
 border-top: 1px solid var(--n-tab-border-color);
 `)])])]),r("tabs-scroll-button",[l("start",`
 padding-left: 10px;
 padding-right: 6px;
 `),l("end",`
 padding-right: 10px;
 padding-left: 6px;
 `),l("up",`
 padding-bottom: 10px;
 `),l("down",`
 padding-top: 10px;
 `)])]),De=se({name:"TabsButton",props:{type:{type:String,default:"next"},mergedClsPrefix:{type:String,required:!0},vertical:Boolean,disabled:Boolean,rtl:Boolean,theme:Object,themeOverrides:Object,onClick:Function},setup(e){return{handleClick:()=>{var i;e.disabled||(i=e.onClick)==null||i.call(e,e.type)}}},render(){const{mergedClsPrefix:e,disabled:o,type:i,vertical:u,rtl:c,theme:T,themeOverrides:f,handleClick:b}=this,h=i==="next",m=u?h:c?!h:h;return s(),A(Nt,{text:!0,disabled:o,size:"small",theme:T,themeOverrides:f,onClick:b,class:S([`${e}-tabs-scroll-button`,!u&&i==="prev"&&`${e}-tabs-scroll-button--start`,!u&&i==="next"&&`${e}-tabs-scroll-button--end`,u&&i==="prev"&&`${e}-tabs-scroll-button--up`,u&&i==="next"&&`${e}-tabs-scroll-button--down`])},{icon:()=>(s(),A(Xe,{clsPrefix:e,style:ne(u?{transform:"rotate(90deg)"}:void 0)},{default:()=>m?(s(),A(ra,{key:1})):(s(),A(wa,{key:2}))},1032,["clsPrefix","style"]))},1032,["disabled","theme","themeOverrides","onClick","class"])}});const Re=xa,$a={...Ge.props,value:[String,Number],defaultValue:[String,Number],trigger:{type:String,default:"click"},type:{type:String,default:"bar"},closable:Boolean,justifyContent:String,size:String,placement:{type:String,default:"top"},tabStyle:[String,Object],tabClass:String,addTabStyle:[String,Object],addTabClass:String,barWidth:Number,paneClass:String,paneStyle:[String,Object],paneWrapperClass:String,paneWrapperStyle:[String,Object],addable:[Boolean,Object],tabsPadding:{type:Number,default:0},animated:Boolean,onBeforeLeave:Function,onAdd:Function,"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onClose:[Function,Array],labelSize:String,activeName:[String,Number],onActiveNameChange:[Function,Array],showScrollButton:Boolean,centerActiveTab:Boolean};var Wa=se({name:"Tabs",props:$a,slots:Object,setup(e,{slots:o}){var Ae,Ee;const{mergedClsPrefixRef:i,inlineThemeDisabled:u,mergedComponentPropsRef:c,mergedRtlRef:T}=Vt(e),f=Ut("Tabs",T,i),b=re(()=>{const{placement:t}=e;return t==="start"?f!=null&&f.value?"right":"left":t==="end"?f!=null&&f.value?"left":"right":t}),h=Ge("Tabs","-tabs",za,Kt,e,i),m=I(null),O=I(null),P=I(null),E=I(null),j=I(null),B=I(null),z=I(null),D=I(!0),L=I(!0),q=He(e,["labelSize","size"]),Z=re(()=>{var a,n;if(q.value)return q.value;const t=(n=(a=c==null?void 0:c.value)==null?void 0:a.Tabs)==null?void 0:n.size;return t||"medium"}),X=He(e,["activeName","value"]),N=I(X.value??e.defaultValue??(o.default?(Ee=(Ae=we(o.default())[0])==null?void 0:Ae.props)==null?void 0:Ee.name:null)),p=oa(X,N),$={id:0},V=re(()=>{if(!(!e.justifyContent||e.type==="card"))return{display:"flex",justifyContent:e.justifyContent}});oe(p,()=>{$.id=0,W(),ie(()=>{ge()})});function H(){var a;const{value:t}=p;return t===null?null:(a=m.value)==null?void 0:a.querySelector(`[data-name="${t}"]`)}function le(t){if(e.type==="card")return;const{value:a}=P;if(!a)return;const n=a.style.opacity==="0";if(t){const d=`${i.value}-tabs-bar--disabled`,{barWidth:x}=e,R=b.value;if(t.dataset.disabled==="true"?a.classList.add(d):a.classList.remove(d),["top","bottom"].includes(R)){if(C(["top","maxHeight","height"]),typeof x=="number"&&t.offsetWidth>=x){const w=Math.floor((t.offsetWidth-x)/2)+t.offsetLeft;a.style.left=`${w}px`,a.style.maxWidth=`${x}px`}else a.style.left=`${t.offsetLeft}px`,a.style.maxWidth=`${t.offsetWidth}px`;a.style.width="8192px",n&&(a.style.transition="none"),a.offsetWidth,n&&(a.style.transition="",a.style.opacity="1")}else{if(C(["left","maxWidth","width"]),typeof x=="number"&&t.offsetHeight>=x){const w=Math.floor((t.offsetHeight-x)/2)+t.offsetTop;a.style.top=`${w}px`,a.style.maxHeight=`${x}px`}else a.style.top=`${t.offsetTop}px`,a.style.maxHeight=`${t.offsetHeight}px`;a.style.height="8192px",n&&(a.style.transition="none"),a.offsetHeight,n&&(a.style.transition="",a.style.opacity="1")}}}function U(){if(e.type==="card")return;const{value:t}=P;t&&(t.style.opacity="0")}function C(t){const{value:a}=P;if(a)for(const n of t)a.style[n]=""}function W(){if(e.type==="card")return;const t=H();t?le(t):U()}function Q(t,a,n,d){const x=t.getBoundingClientRect(),R=a.getBoundingClientRect(),w=n?"left":"top",_=n?"right":"bottom";let F=0;d?F=(R[w]+R[_])/2-(x[w]+x[_])/2:R[w]<x[w]?F=R[w]-x[w]:R[_]>x[_]&&(F=R[_]-x[_]),F!==0&&t.scrollBy({[w]:F,behavior:"smooth"})}function ge(){var n;const t=["top","bottom"].includes(b.value),a=H();if(a)if(t){const d=(n=B.value)==null?void 0:n.$el;if(!d)return;Q(d,a,t,e.centerActiveTab)}else{const{value:d}=z;if(!d)return;Q(d,a,t,e.centerActiveTab)}}const de=I(null);let me=0,K=null;function qe(t){const a=de.value;if(a){me=t.getBoundingClientRect().height;const n=`${me}px`,d=()=>{a.style.height=n,a.style.maxHeight=n};K?(d(),K(),K=null):K=d}}function Ke(t){const a=de.value;if(a){const n=t.getBoundingClientRect().height,d=()=>{document.body.offsetHeight,a.style.maxHeight=`${n}px`,a.style.height=`${Math.max(me,n)}px`};K?(K(),K=null,d()):K=d}}function Je(){const t=de.value;if(t){t.style.maxHeight="",t.style.height="";const{paneWrapperStyle:a}=e;if(typeof a=="string")t.style.cssText=a;else if(a){const{maxHeight:n,height:d}=a;n!==void 0&&(t.style.maxHeight=n),d!==void 0&&(t.style.height=d)}}}const ke={value:[]},Pe=I("next");function Ze(t){const a=p.value;let n="next";for(const d of ke.value){if(d===a)break;if(d===t){n="prev";break}}Pe.value=n,Qe(t)}function Qe(t){const{onActiveNameChange:a,onUpdateValue:n,"onUpdate:value":d}=e;a&&pe(a,t),n&&pe(n,t),d&&pe(d,t),N.value=t}function et(t){const{onClose:a}=e;a&&pe(a,t)}function tt(t){if(["top","bottom"].includes(b.value)){const{value:a}=B;if(!a)return;const n=a.$el;if(!n)return;const d=n.offsetWidth,x=!!(f!=null&&f.value),R=t==="next"?d:-d;n.scrollBy({left:x?-R:R,behavior:"smooth"})}else{const{value:a}=z;if(!a)return;const n=a.offsetHeight,d=t==="next"?a.scrollTop+n:a.scrollTop-n;a.scrollTo({top:d,left:0,behavior:"smooth"})}}let xe=!0;function ye(){const{value:t}=P;if(!t)return;xe&&(xe=!1);const a="transition-disabled";t.classList.add(a),W(),t.classList.remove(a)}const ee=I(null);function ce({transitionDisabled:t}){const a=m.value;if(!a)return;t&&a.classList.add("transition-disabled");const n=H();n&&ee.value&&(ee.value.style.width=`${n.offsetWidth}px`,ee.value.style.height=`${n.offsetHeight}px`,ee.value.style.transform=`translate(${n.offsetLeft}px, ${n.offsetTop}px)`,t&&ee.value.offsetWidth),t&&a.classList.remove("transition-disabled")}oe([p],()=>{e.type==="segment"&&ie(()=>{ce({transitionDisabled:!1})})}),Xt(()=>{e.type==="segment"&&ce({transitionDisabled:!0})});let Be=0;function at(t){var n;if(t.contentRect.width===0&&t.contentRect.height===0||Be===t.contentRect.width)return;Be=t.contentRect.width;const{type:a}=e;(a==="line"||a==="bar")&&(xe||(n=e.justifyContent)!=null&&n.startsWith("space"))&&ye(),a!=="segment"&&be(We())}const rt=Re(at,64);function Le(){const{type:t}=e;t==="line"||t==="bar"?ye():t==="segment"&&ce({transitionDisabled:!0})}oe([()=>e.justifyContent,()=>e.size],()=>{ie(()=>{(e.type==="line"||e.type==="bar")&&ye()})}),oe([b,()=>f==null?void 0:f.value],()=>{ie(()=>{Le(),be(We(),{instantly:!0})})}),oe(()=>e.type,()=>{ie(()=>{const t=O.value;t&&(t.classList.add("transition-disabled"),Le(),t.offsetWidth,t.classList.remove("transition-disabled"))})});const te=I(!1);function nt(t){var _;const{target:a,contentRect:{width:n,height:d}}=t,x=a.parentElement.parentElement.offsetWidth,R=a.parentElement.parentElement.offsetHeight,w=b.value;if(!te.value)w==="top"||w==="bottom"?x<n&&(te.value=!0):R<d&&(te.value=!0);else{const{value:F}=j;if(!F)return;w==="top"||w==="bottom"?x-n>F.$el.offsetWidth&&(te.value=!1):R-d>F.$el.offsetHeight&&(te.value=!1)}be(((_=B.value)==null?void 0:_.$el)||null)}const ot=Re(nt,64);function it(){const{onAdd:t}=e;t&&t()}const Ce=I(!1);function We(){var a;const t=b.value;return(t==="top"||t==="bottom"?(a=B.value)==null?void 0:a.$el:z.value)||null}function be(t,a={instantly:!1}){if(!t)return;const n=a.instantly?E.value:null;n&&n.classList.add("transition-disabled");const d=1,x=b.value;if(x==="top"||x==="bottom"){const{scrollLeft:R,scrollWidth:w,offsetWidth:_}=t,F=Math.abs(R);D.value=F<=d,L.value=F+_>=w-d,Ce.value=_<w-d}else{const{scrollTop:R,scrollHeight:w,offsetHeight:_}=t;D.value=R<=d,L.value=R+_>=w-d,Ce.value=_<w-d}n&&(n.offsetWidth,n.classList.remove("transition-disabled"))}const st=Re(t=>{be(t.target)},64);ea(Ye,{triggerRef:Y(e,"trigger"),tabStyleRef:Y(e,"tabStyle"),tabClassRef:Y(e,"tabClass"),addTabStyleRef:Y(e,"addTabStyle"),addTabClassRef:Y(e,"addTabClass"),paneClassRef:Y(e,"paneClass"),paneStyleRef:Y(e,"paneStyle"),mergedClsPrefixRef:i,typeRef:Y(e,"type"),closableRef:Y(e,"closable"),valueRef:p,tabChangeIdRef:$,onBeforeLeaveRef:Y(e,"onBeforeLeave"),activateTab:Ze,handleClose:et,handleAdd:it}),Gt(()=>{W(),ge()}),Yt(()=>{const{value:t}=E;if(!t)return;const{value:a}=i,n=`${a}-tabs-nav-scroll-wrapper--shadow-start`,d=`${a}-tabs-nav-scroll-wrapper--shadow-end`;D.value?t.classList.remove(n):t.classList.add(n),L.value?t.classList.remove(d):t.classList.add(d)});const lt={syncBarPosition:()=>{W()},scrollToCurrentTab:()=>{ge()}},dt=()=>{ce({transitionDisabled:!0})},_e=re(()=>{const{value:t}=Z,{type:a}=e,n=`${t}${{card:"Card",bar:"Bar",line:"Line",segment:"Segment"}[a]}`,{self:{barColor:d,closeIconColor:x,closeIconColorHover:R,closeIconColorPressed:w,tabColor:_,tabBorderColor:F,paneTextColor:ct,tabFontWeight:bt,tabBorderRadius:ft,tabFontWeightActive:ut,colorSegment:pt,fontWeightStrong:vt,tabColorSegment:ht,closeSize:gt,closeIconSize:mt,closeColorHover:xt,closeColorPressed:yt,closeBorderRadius:Ct,[G("panePadding",t)]:fe,[G("tabPadding",n)]:wt,[G("tabPaddingVertical",n)]:St,[G("tabGap",n)]:Tt,[G("tabGap",`${n}Vertical`)]:Rt,[G("tabTextColor",a)]:zt,[G("tabTextColorActive",a)]:$t,[G("tabTextColorHover",a)]:kt,[G("tabTextColorDisabled",a)]:Pt,[G("tabFontSize",t)]:Bt},common:{cubicBezierEaseInOut:Lt}}=h.value;return{"--n-bezier":Lt,"--n-color-segment":pt,"--n-bar-color":d,"--n-tab-font-size":Bt,"--n-tab-text-color":zt,"--n-tab-text-color-active":$t,"--n-tab-text-color-disabled":Pt,"--n-tab-text-color-hover":kt,"--n-pane-text-color":ct,"--n-tab-border-color":F,"--n-tab-border-radius":ft,"--n-close-size":gt,"--n-close-icon-size":mt,"--n-close-color-hover":xt,"--n-close-color-pressed":yt,"--n-close-border-radius":Ct,"--n-close-icon-color":x,"--n-close-icon-color-hover":R,"--n-close-icon-color-pressed":w,"--n-tab-color":_,"--n-tab-font-weight":bt,"--n-tab-font-weight-active":ut,"--n-tab-padding":wt,"--n-tab-padding-vertical":St,"--n-tab-gap":Tt,"--n-tab-gap-vertical":Rt,"--n-pane-padding-left":ue(fe,"left"),"--n-pane-padding-right":ue(fe,"right"),"--n-pane-padding-top":ue(fe,"top"),"--n-pane-padding-bottom":ue(fe,"bottom"),"--n-font-weight-strong":vt,"--n-tab-color-segment":ht}}),ae=u?qt("tabs",re(()=>`${Z.value[0]}${e.type[0]}`),_e,e):void 0;return{mergedClsPrefix:i,mergedValue:p,renderedNames:new Set,segmentCapsuleElRef:ee,tabsPaneWrapperRef:de,tabsElRef:m,selfElRef:O,barElRef:P,addTabInstRef:j,xScrollInstRef:B,scrollWrapperElRef:E,addTabFixed:te,tabWrapperStyle:V,handleNavResize:rt,mergedSize:Z,handleScroll:st,handleTabsResize:ot,cssVars:u?void 0:_e,themeClass:ae==null?void 0:ae.themeClass,animationDirection:Pe,renderNameListRef:ke,yScrollElRef:z,handleSegmentResize:dt,onAnimationBeforeLeave:qe,onAnimationEnter:Ke,onAnimationAfterEnter:Je,onRender:ae==null?void 0:ae.onRender,startReachedRef:D,endReachedRef:L,isOverflow:Ce,handleButtonClick:tt,mergedTheme:h,rtlEnabled:f,mergedPlacement:b,...lt}},render(){const{mergedClsPrefix:e,type:o,mergedPlacement:i,addTabFixed:u,addable:c,mergedSize:T,renderNameListRef:f,onRender:b,paneWrapperClass:h,paneWrapperStyle:m,startReachedRef:O,endReachedRef:P,isOverflow:E,showScrollButton:j,handleButtonClick:B,mergedTheme:z,rtlEnabled:D,$slots:{default:L,prefix:q,suffix:Z}}=this;b==null||b();const X=L?we(L()).filter(C=>C.type.__TAB_PANE__===!0):[],N=L?we(L()).filter(C=>C.type.__TAB__===!0):[],p=!N.length,$=o==="card",V=o==="segment",H=!$&&!V&&this.justifyContent;f.value=[];const le=()=>{const C=(s(),v("div",{style:ne(this.tabWrapperStyle),class:S(`${e}-tabs-wrapper`)},[H?g(()=>null):(s(),v("div",{key:1,class:S(`${e}-tabs-scroll-padding`),style:ne(i==="top"||i==="bottom"?{width:`${this.tabsPadding}px`}:{height:`${this.tabsPadding}px`})},null,6)),p?(s(),v(M,{key:2},[g(()=>X.map((W,Q)=>(f.value.push(W.props.name),ze((s(),A($e,he(W.props,{internalCreatedByPane:!0,internalLeftPadded:Q!==0&&(!H||H==="center"||H==="start"||H==="end")}),Oe(W.children?{default:W.children.tab}:void 0),1040,["internalLeftPadded"]))))))],64)):(s(),v(M,{key:3},[g(()=>N.map((W,Q)=>(f.value.push(W.props.name),ze(Q!==0&&!H?Ue(W):W))))],64)),!u&&c&&$?(s(),v(M,{key:4},[g(()=>Ve(c,(p?X.length:N.length)!==0))],64)):g(()=>null),H?g(()=>null):(s(),v("div",{key:7,class:S(`${e}-tabs-scroll-padding`),style:ne({width:`${this.tabsPadding}px`})},null,6)),$?g(()=>null):(s(),v("div",{key:9,ref:"barElRef",class:S(`${e}-tabs-bar`)},null,2))],6));return s(),v("div",{ref:"tabsElRef",class:S(`${e}-tabs-nav-scroll-content`)},[$&&c?(s(),A(Se,{key:0,onResize:this.handleTabsResize},{default:()=>C},1032,["onResize"])):(s(),v(M,{key:1},[g(()=>C)],64)),$?(s(),v("div",{key:2,class:S(`${e}-tabs-pad`)},null,2)):g(()=>null)],2)},U=V?"top":i;return s(),v("div",{ref:"selfElRef",class:S([`${e}-tabs`,this.themeClass,`${e}-tabs--${o}-type`,`${e}-tabs--${T}-size`,H&&`${e}-tabs--flex`,`${e}-tabs--${U}`,D&&`${e}-tabs--rtl`]),style:ne(this.cssVars)},[J("div",{class:S([`${e}-tabs-nav--${o}-type`,`${e}-tabs-nav--${U}`,`${e}-tabs-nav`])},[g(()=>Ie(q,C=>C&&(s(),v("div",{class:S(`${e}-tabs-nav__prefix`)},[g(()=>C)],2)))),V?(s(),A(Se,{key:0,onResize:this.handleSegmentResize},{default:()=>(s(),v("div",{class:S(`${e}-tabs-rail`),ref:"tabsElRef"},[J("div",{class:S(`${e}-tabs-capsule`),ref:"segmentCapsuleElRef"},[J("div",{class:S(`${e}-tabs-wrapper`)},[J("div",{class:S(`${e}-tabs-tab`)},null,2)],2)],2),p?(s(),v(M,{key:0},[g(()=>X.map((C,W)=>(f.value.push(C.props.name),s(),A($e,he(C.props,{internalCreatedByPane:!0,internalLeftPadded:W!==0}),Oe(C.children?{default:C.children.tab}:void 0),1040,["internalLeftPadded"]))))],64)):(s(),v(M,{key:1},[g(()=>N.map((C,W)=>(f.value.push(C.props.name),W===0?C:Ue(C))))],64))],2))},1032,["onResize"])):(s(),v(M,{key:1},[g(()=>j&&E&&(s(),A(De,{mergedClsPrefix:e,type:"prev",vertical:U==="left"||U==="right",disabled:O,rtl:!!D,theme:z.peers.Button,themeOverrides:z.peerOverrides.Button,onClick:B},null,8,["mergedClsPrefix","vertical","disabled","rtl","theme","themeOverrides","onClick"]))),(s(),A(Se,{onResize:this.handleNavResize},{default:()=>(s(),v("div",{class:S(`${e}-tabs-nav-scroll-wrapper`),ref:"scrollWrapperElRef"},[["top","bottom"].includes(U)?(s(),A(Ca,{key:0,ref:"xScrollInstRef",onScroll:this.handleScroll},{default:le},1032,["onScroll"])):(s(),v("div",{key:1,class:S(`${e}-tabs-nav-y-scroll`),onScroll:this.handleScroll,ref:"yScrollElRef"},[g(()=>le())],42,["onScroll"]))],2))},1032,["onResize"])),g(()=>j&&E&&(s(),A(De,{mergedClsPrefix:e,type:"next",vertical:U==="left"||U==="right",disabled:P,rtl:!!D,theme:z.peers.Button,themeOverrides:z.peerOverrides.Button,onClick:B},null,8,["mergedClsPrefix","vertical","disabled","rtl","theme","themeOverrides","onClick"])))],64)),u&&c&&$?(s(),v(M,{key:2},[g(()=>Ve(c,!0))],64)):g(()=>null),g(()=>Ie(Z,C=>C&&(s(),v("div",{class:S(`${e}-tabs-nav__suffix`)},[g(()=>C)],2))))],2),g(()=>p&&(this.animated&&(U==="top"||U==="bottom")?(s(),v("div",{key:1,ref:"tabsPaneWrapperRef",style:ne(m),class:S([`${e}-tabs-pane-wrapper`,h])},[g(()=>Ne(X,this.mergedValue,this.renderedNames,this.onAnimationBeforeLeave,this.onAnimationEnter,this.onAnimationAfterEnter,this.animationDirection))],6)):Ne(X,this.mergedValue,this.renderedNames)))],6)}});function Ne(e,o,i,u,c,T,f){const b=[];return e.forEach(h=>{const{name:m,displayDirective:O,"display-directive":P}=h.props,E=B=>O===B||P===B,j=o===m;if(h.key!==void 0&&(h.key=m),j||E("show")||E("show:lazy")&&i.has(m)){i.has(m)||i.add(m);const B=!E("if");b.push(B?Jt(h,[[Zt,j]]):h)}}),f?(s(),A(Qt,{name:`${f}-transition`,onBeforeLeave:u,onEnter:c,onAfterEnter:T},{default:()=>b},1032,["name","onBeforeLeave","onEnter","onAfterEnter"])):b}function Ve(e,o){return s(),A($e,{ref:"addTabInstRef",key:"__addable",name:"__addable",internalCreatedByPane:!0,internalAddable:!0,internalLeftPadded:o,disabled:typeof e=="object"&&e.disabled},null,8,["internalLeftPadded","disabled"])}function Ue(e){const o=ta(e);return o.props?o.props.internalLeftPadded=!0:o.props={internalLeftPadded:!0},o}function ze(e){return Array.isArray(e.dynamicProps)?e.dynamicProps.includes("internalLeftPadded")||e.dynamicProps.push("internalLeftPadded"):e.dynamicProps=["internalLeftPadded"],e}export{Wa as T,$e as a};
