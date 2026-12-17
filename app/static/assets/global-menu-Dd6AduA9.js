import{u as we}from"./index.vue_vue_type_script_setup_true_lang-jml-vyLX.js";import{I as ee,a as C,c as p,l as S,b as h,ap as j,c7 as Ze,d as H,M as F,o as v,e as w,f as k,ag as de,i as B,bT as O,n as z,y as ge,aa as M,p as A,bR as Je,j as x,cg as se,ai as D,c3 as le,J as Y,F as Xe,r as T,N as X,al as ne,v as Se,bV as Ye,u as eo,a4 as Ce,B as oo,ci as to,t as ye,dP as ro,af as E,bi as Re,aY as Ae,aZ as Ne,m as _e,aL as P,bf as no,dQ as Pe,aX as ke,w as io,bg as lo,aT as ao}from"./index-CwnxS243.js";import{T as co,b as be,g as so}from"./Tooltip-OV4LbgpG.js";import{D as uo,c as ie}from"./Dropdown-EBdEtmXl.js";import{e as vo}from"./Select-DH04q4aN.js";const mo=ee("n-layout-sider"),q=ee("n-menu"),He=ee("n-submenu"),ue=ee("n-menu-item-group"),ze=[C("&::before","background-color: var(--n-item-color-hover);"),h("arrow",`
 color: var(--n-arrow-color-hover);
 `),h("icon",`
 color: var(--n-item-icon-color-hover);
 `),p("menu-item-content-header",`
 color: var(--n-item-text-color-hover);
 `,[C("a",`
 color: var(--n-item-text-color-hover);
 `),h("extra",`
 color: var(--n-item-text-color-hover);
 `)])],Ie=[h("icon",`
 color: var(--n-item-icon-color-hover-horizontal);
 `),p("menu-item-content-header",`
 color: var(--n-item-text-color-hover-horizontal);
 `,[C("a",`
 color: var(--n-item-text-color-hover-horizontal);
 `),h("extra",`
 color: var(--n-item-text-color-hover-horizontal);
 `)])];var ho=C([p("menu",`
 background-color: var(--n-color);
 color: var(--n-item-text-color);
 overflow: hidden;
 transition: background-color .3s var(--n-bezier);
 box-sizing: border-box;
 font-size: var(--n-font-size);
 padding-bottom: 6px;
 `,[S("horizontal",`
 max-width: 100%;
 width: 100%;
 display: flex;
 overflow: hidden;
 padding-bottom: 0;
 `,[p("submenu","margin: 0;"),p("menu-item","margin: 0;"),p("menu-item-content",`
 padding: 0 20px;
 border-bottom: 2px solid #0000;
 `,[C("&::before","display: none;"),S("selected","border-bottom: 2px solid var(--n-border-color-horizontal)")]),p("menu-item-content",[S("selected",[h("icon","color: var(--n-item-icon-color-active-horizontal);"),p("menu-item-content-header",`
 color: var(--n-item-text-color-active-horizontal);
 `,[C("a","color: var(--n-item-text-color-active-horizontal);"),h("extra","color: var(--n-item-text-color-active-horizontal);")])]),S("child-active",`
 border-bottom: 2px solid var(--n-border-color-horizontal);
 `,[p("menu-item-content-header",`
 color: var(--n-item-text-color-child-active-horizontal);
 `,[C("a",`
 color: var(--n-item-text-color-child-active-horizontal);
 `),h("extra",`
 color: var(--n-item-text-color-child-active-horizontal);
 `)]),h("icon",`
 color: var(--n-item-icon-color-child-active-horizontal);
 `)]),j("disabled",[j("selected, child-active",[C("&:focus-within",Ie)]),S("selected",[K(null,[h("icon","color: var(--n-item-icon-color-active-hover-horizontal);"),p("menu-item-content-header",`
 color: var(--n-item-text-color-active-hover-horizontal);
 `,[C("a","color: var(--n-item-text-color-active-hover-horizontal);"),h("extra","color: var(--n-item-text-color-active-hover-horizontal);")])])]),S("child-active",[K(null,[h("icon","color: var(--n-item-icon-color-child-active-hover-horizontal);"),p("menu-item-content-header",`
 color: var(--n-item-text-color-child-active-hover-horizontal);
 `,[C("a","color: var(--n-item-text-color-child-active-hover-horizontal);"),h("extra","color: var(--n-item-text-color-child-active-hover-horizontal);")])])]),K("border-bottom: 2px solid var(--n-border-color-horizontal);",Ie)]),p("menu-item-content-header",[C("a","color: var(--n-item-text-color-horizontal);")])])]),j("responsive",[p("menu-item-content-header",`
 overflow: hidden;
 text-overflow: ellipsis;
 `)]),S("collapsed",[p("menu-item-content",[S("selected",[C("&::before",`
 background-color: var(--n-item-color-active-collapsed) !important;
 `)]),p("menu-item-content-header","opacity: 0;"),h("arrow","opacity: 0;"),h("icon","color: var(--n-item-icon-color-collapsed);")])]),p("menu-item",`
 height: var(--n-item-height);
 margin-top: 6px;
 position: relative;
 `),p("menu-item-content",`
 box-sizing: border-box;
 line-height: 1.75;
 height: 100%;
 display: grid;
 grid-template-areas: "icon content arrow";
 grid-template-columns: auto 1fr auto;
 align-items: center;
 cursor: pointer;
 position: relative;
 padding-right: 18px;
 transition:
 background-color .3s var(--n-bezier),
 padding-left .3s var(--n-bezier),
 border-color .3s var(--n-bezier);
 `,[C("> *","z-index: 1;"),C("&::before",`
 z-index: auto;
 content: "";
 background-color: #0000;
 position: absolute;
 left: 8px;
 right: 8px;
 top: 0;
 bottom: 0;
 pointer-events: none;
 border-radius: var(--n-border-radius);
 transition: background-color .3s var(--n-bezier);
 `),S("disabled",`
 opacity: .45;
 cursor: not-allowed;
 `),S("collapsed",[h("arrow","transform: rotate(0);")]),S("selected",[C("&::before","background-color: var(--n-item-color-active);"),h("arrow","color: var(--n-arrow-color-active);"),h("icon","color: var(--n-item-icon-color-active);"),p("menu-item-content-header",`
 color: var(--n-item-text-color-active);
 `,[C("a","color: var(--n-item-text-color-active);"),h("extra","color: var(--n-item-text-color-active);")])]),S("child-active",[p("menu-item-content-header",`
 color: var(--n-item-text-color-child-active);
 `,[C("a",`
 color: var(--n-item-text-color-child-active);
 `),h("extra",`
 color: var(--n-item-text-color-child-active);
 `)]),h("arrow",`
 color: var(--n-arrow-color-child-active);
 `),h("icon",`
 color: var(--n-item-icon-color-child-active);
 `)]),j("disabled",[j("selected, child-active",[C("&:focus-within",ze)]),S("selected",[K(null,[h("arrow","color: var(--n-arrow-color-active-hover);"),h("icon","color: var(--n-item-icon-color-active-hover);"),p("menu-item-content-header",`
 color: var(--n-item-text-color-active-hover);
 `,[C("a","color: var(--n-item-text-color-active-hover);"),h("extra","color: var(--n-item-text-color-active-hover);")])])]),S("child-active",[K(null,[h("arrow","color: var(--n-arrow-color-child-active-hover);"),h("icon","color: var(--n-item-icon-color-child-active-hover);"),p("menu-item-content-header",`
 color: var(--n-item-text-color-child-active-hover);
 `,[C("a","color: var(--n-item-text-color-child-active-hover);"),h("extra","color: var(--n-item-text-color-child-active-hover);")])])]),S("selected",[K(null,[C("&::before","background-color: var(--n-item-color-active-hover);")])]),K(null,ze)]),h("icon",`
 grid-area: icon;
 color: var(--n-item-icon-color);
 transition:
 color .3s var(--n-bezier),
 font-size .3s var(--n-bezier),
 margin-right .3s var(--n-bezier);
 box-sizing: content-box;
 display: inline-flex;
 align-items: center;
 justify-content: center;
 `),h("arrow",`
 grid-area: arrow;
 font-size: 16px;
 color: var(--n-arrow-color);
 transform: rotate(180deg);
 opacity: 1;
 transition:
 color .3s var(--n-bezier),
 transform 0.2s var(--n-bezier),
 opacity 0.2s var(--n-bezier);
 `),p("menu-item-content-header",`
 grid-area: content;
 transition:
 color .3s var(--n-bezier),
 opacity .3s var(--n-bezier);
 opacity: 1;
 white-space: nowrap;
 color: var(--n-item-text-color);
 `,[C("a",`
 outline: none;
 text-decoration: none;
 transition: color .3s var(--n-bezier);
 color: var(--n-item-text-color);
 `,[C("&::before",`
 content: "";
 position: absolute;
 left: 0;
 right: 0;
 top: 0;
 bottom: 0;
 `)]),h("extra",`
 font-size: .93em;
 color: var(--n-group-text-color);
 transition: color .3s var(--n-bezier);
 `)])]),p("submenu",`
 cursor: pointer;
 position: relative;
 margin-top: 6px;
 `,[p("menu-item-content",`
 height: var(--n-item-height);
 `),p("submenu-children",`
 overflow: hidden;
 padding: 0;
 `,[Ze({duration:".2s"})])]),p("menu-item-group",[p("menu-item-group-title",`
 margin-top: 6px;
 color: var(--n-group-text-color);
 cursor: default;
 font-size: .93em;
 height: 36px;
 display: flex;
 align-items: center;
 transition:
 padding-left .3s var(--n-bezier),
 color .3s var(--n-bezier);
 `)])]),p("menu-tooltip",[C("a",`
 color: inherit;
 text-decoration: none;
 `)]),p("menu-divider",`
 transition: background-color .3s var(--n-bezier);
 background-color: var(--n-divider-color);
 height: 1px;
 margin: 6px 18px;
 `)]);function K(e,n){return[S("hover",e,n),C("&:hover",e,n)]}var po=H({name:"MenuDivider",setup(){const{mergedClsPrefixRef:e,isHorizontalRef:n}=F(q);return()=>n.value?null:(v(),w("div",{key:1,class:k(`${e.value}-menu-divider`)},null,2))}}),fo=H({name:"ChevronDownFilled",render(){return(()=>{const e=de("f3af82a2aab086a5");return e[0]||(e[0]=B("svg",{viewBox:"0 0 16 16",fill:"none",xmlns:"http://www.w3.org/2000/svg"},[B("path",{d:"M3.20041 5.73966C3.48226 5.43613 3.95681 5.41856 4.26034 5.70041L8 9.22652L11.7397 5.70041C12.0432 5.41856 12.5177 5.43613 12.7996 5.73966C13.0815 6.0432 13.0639 6.51775 12.7603 6.7996L8.51034 10.7996C8.22258 11.0668 7.77743 11.0668 7.48967 10.7996L3.23966 6.7996C2.93613 6.51775 2.91856 6.0432 3.20041 5.73966Z",fill:"currentColor"})],-1))})()}});const xo=["onClick"];var Me=H({name:"MenuOptionContent",props:{collapsed:Boolean,disabled:Boolean,title:[String,Function],icon:Function,extra:[String,Function],showArrow:Boolean,childActive:Boolean,hover:Boolean,paddingLeft:Number,selected:Boolean,maxIconSize:{type:Number,required:!0},activeIconSize:{type:Number,required:!0},iconMarginRight:{type:Number,required:!0},clsPrefix:{type:String,required:!0},onClick:Function,tmNode:{type:Object,required:!0},isEllipsisPlaceholder:Boolean},setup(e){const{props:n}=F(q);return{menuProps:n,style:x(()=>{const{paddingLeft:r}=e;return{paddingLeft:r&&`${r}px`}}),iconStyle:x(()=>{const{maxIconSize:r,activeIconSize:i,iconMarginRight:l}=e;return{width:`${r}px`,height:`${r}px`,fontSize:`${i}px`,marginRight:`${l}px`}})}},render(){const{clsPrefix:e,tmNode:n,menuProps:{renderIcon:r,renderLabel:i,renderExtra:l,expandIcon:a}}=this,d=r?r(n.rawNode):O(this.icon);return(()=>{const f=de("7bb10afc6caf8fa4");return v(),w("div",{onClick:u=>{var m;(m=this.onClick)==null||m.call(this,u)},role:"none",class:k([`${e}-menu-item-content`,{[`${e}-menu-item-content--selected`]:this.selected,[`${e}-menu-item-content--collapsed`]:this.collapsed,[`${e}-menu-item-content--child-active`]:this.childActive,[`${e}-menu-item-content--disabled`]:this.disabled,[`${e}-menu-item-content--hover`]:this.hover}]),style:ge(this.style)},[z(()=>d&&(v(),w("div",{class:k(`${e}-menu-item-content__icon`),style:ge(this.iconStyle),role:"none"},[z(()=>[d])],6))),B("div",{class:k(`${e}-menu-item-content-header`),role:"none"},[this.isEllipsisPlaceholder?(v(),w(M,{key:0},[z(()=>this.title)],64)):(v(),w(M,{key:1},[i?(v(),w(M,{key:0},[z(()=>i(n.rawNode))],64)):(v(),w(M,{key:1},[z(()=>O(this.title))],64))],64)),this.extra||l?(v(),w("span",{key:2,class:k(`${e}-menu-item-content-header__extra`)},[f[0]||(f[0]=z(" ",-1)),l?(v(),w(M,{key:0},[z(()=>l(n.rawNode))],64)):(v(),w(M,{key:1},[z(()=>O(this.extra))],64))],2)):z(()=>null)],2),this.showArrow?(v(),A(Je,{key:0,ariaHidden:!0,class:k(`${e}-menu-item-content__arrow`),clsPrefix:e},{default:()=>a?a(n.rawNode):(v(),A(fo,{key:1}))},1032,["class","clsPrefix"])):z(()=>null)],14,xo)})()}});const J=8;function ve(e){const n=F(q),{props:r,mergedCollapsedRef:i}=n,l=F(He,null),a=F(ue,null),d=x(()=>r.mode==="horizontal"),f=x(()=>d.value?r.dropdownPlacement:"tmNodes"in e?"right-start":"right"),u=x(()=>Math.max(r.collapsedIconSize??r.iconSize,r.iconSize));return{dropdownPlacement:f,activeIconSize:x(()=>!d.value&&e.root&&i.value?r.collapsedIconSize??r.iconSize:r.iconSize),maxIconSize:u,paddingLeft:x(()=>{if(d.value)return;const{collapsedWidth:m,indent:I,rootIndent:b}=r,{root:y,isGroup:N}=e,L=b===void 0?I:b;return y?i.value?m/2-u.value/2:L:a&&typeof a.paddingLeftRef.value=="number"?i.value?m/2-u.value/2:I/2+a.paddingLeftRef.value:l&&typeof l.paddingLeftRef.value=="number"?(N?I/2:I)+l.paddingLeftRef.value:0}),iconMarginRight:x(()=>{const{collapsedWidth:m,indent:I,rootIndent:b}=r,{value:y}=u,{root:N}=e;return d.value||!N||!i.value?J:(b===void 0?I:b)+y+J-(m+y)/2}),NMenu:n,NSubmenu:l,NMenuOptionGroup:a}}const me={internalKey:{type:[String,Number],required:!0},root:Boolean,isGroup:Boolean,level:{type:Number,required:!0},title:[String,Function],extra:[String,Function]},Ee={...me,tmNode:{type:Object,required:!0},disabled:Boolean,icon:Function,onClick:Function},go=se(Ee),Co=H({name:"MenuOption",props:Ee,setup(e){const n=ve(e),{NSubmenu:r,NMenu:i,NMenuOptionGroup:l}=n,{props:a,mergedClsPrefixRef:d,mergedCollapsedRef:f}=i,u=r?r.mergedDisabledRef:l?l.mergedDisabledRef:{value:!1},m=x(()=>u.value||e.disabled);function I(y){const{onClick:N}=e;N&&N(y)}function b(y){m.value||(i.doSelect(e.internalKey,e.tmNode.rawNode),I(y))}return{mergedClsPrefix:d,dropdownPlacement:n.dropdownPlacement,paddingLeft:n.paddingLeft,iconMarginRight:n.iconMarginRight,maxIconSize:n.maxIconSize,activeIconSize:n.activeIconSize,mergedTheme:i.mergedThemeRef,menuProps:a,dropdownEnabled:le(()=>e.root&&f.value&&a.mode!=="horizontal"&&!m.value),selected:le(()=>i.mergedValueRef.value===e.internalKey),mergedDisabled:m,handleClick:b}},render(){const{mergedClsPrefix:e,mergedTheme:n,tmNode:r,menuProps:{renderLabel:i,nodeProps:l}}=this,a=l==null?void 0:l(r.rawNode);return v(),w("div",D(a,{role:"menuitem",class:[`${e}-menu-item`,a==null?void 0:a.class]}),[(v(),A(co,{theme:n.peers.Tooltip,themeOverrides:n.peerOverrides.Tooltip,trigger:"hover",placement:this.dropdownPlacement,disabled:!this.dropdownEnabled||this.title===void 0,internalExtraClass:["menu-tooltip"]},{default:()=>i?i(r.rawNode):O(this.title),trigger:()=>(v(),A(Me,{tmNode:r,clsPrefix:e,paddingLeft:this.paddingLeft,iconMarginRight:this.iconMarginRight,maxIconSize:this.maxIconSize,activeIconSize:this.activeIconSize,selected:this.selected,title:this.title,extra:this.extra,disabled:this.mergedDisabled,icon:this.icon,onClick:this.handleClick},null,8,["tmNode","clsPrefix","paddingLeft","iconMarginRight","maxIconSize","activeIconSize","selected","title","extra","disabled","icon","onClick"]))},1032,["theme","themeOverrides","placement","disabled"]))],16)}}),Ke={...me,tmNode:{type:Object,required:!0},tmNodes:{type:Array,required:!0}},yo=se(Ke),bo=H({name:"MenuOptionGroup",props:Ke,setup(e){const n=ve(e),{NSubmenu:r}=n,i=x(()=>r!=null&&r.mergedDisabledRef.value?!0:e.tmNode.disabled);Y(ue,{paddingLeftRef:n.paddingLeft,mergedDisabledRef:i});const{mergedClsPrefixRef:l,props:a}=F(q);return function(){const{value:d}=l,f=n.paddingLeft.value,{nodeProps:u}=a,m=u==null?void 0:u(e.tmNode.rawNode);return(()=>{const I=de("45eca6a63be5028b");return v(),w("div",{class:k(`${d}-menu-item-group`),role:"group"},[B("div",D(m,{class:[`${d}-menu-item-group-title`,m==null?void 0:m.class],style:[(m==null?void 0:m.style)||"",f!==void 0?`padding-left: ${f}px;`:""]}),[z(()=>O(e.title)),e.extra?(v(),w(M,{key:0},[I[0]||(I[0]=z(" ",-1)),z(()=>O(e.extra))],64)):z(()=>null)],16),B("div",null,[z(()=>e.tmNodes.map(b=>he(b,a)))])],2)})()}}}),zo=["aria-expanded","id"],Io=["aria-expanded","id"],Te={...me,rawNodes:{type:Array,default:()=>[]},tmNodes:{type:Array,default:()=>[]},tmNode:{type:Object,required:!0},disabled:Boolean,icon:Function,onClick:Function,domId:String,virtualChildActive:{type:Boolean,default:void 0},isEllipsisPlaceholder:Boolean},wo=se(Te),ae=H({name:"Submenu",props:Te,setup(e){const n=ve(e),{NMenu:r,NSubmenu:i}=n,{props:l,mergedCollapsedRef:a,mergedThemeRef:d}=r,f=x(()=>{const{disabled:y}=e;return i!=null&&i.mergedDisabledRef.value||l.disabled?!0:y}),u=T(!1);Y(He,{paddingLeftRef:n.paddingLeft,mergedDisabledRef:f}),Y(ue,null);function m(){const{onClick:y}=e;y&&y()}function I(){f.value||(a.value||r.toggleExpand(e.internalKey),m())}function b(y){u.value=y}return{menuProps:l,mergedTheme:d,doSelect:r.doSelect,inverted:r.invertedRef,isHorizontal:r.isHorizontalRef,mergedClsPrefix:r.mergedClsPrefixRef,maxIconSize:n.maxIconSize,activeIconSize:n.activeIconSize,iconMarginRight:n.iconMarginRight,dropdownPlacement:n.dropdownPlacement,dropdownShow:u,paddingLeft:n.paddingLeft,mergedDisabled:f,mergedValue:r.mergedValueRef,childActive:le(()=>e.virtualChildActive??r.activePathRef.value.includes(e.internalKey)),collapsed:x(()=>l.mode==="horizontal"?!1:a.value?!0:!r.mergedExpandedKeysRef.value.includes(e.internalKey)),dropdownEnabled:x(()=>!f.value&&(l.mode==="horizontal"||a.value)),handlePopoverShowChange:b,handleClick:I}},render(){var a;const{mergedClsPrefix:e,menuProps:{renderIcon:n,renderLabel:r}}=this,i=()=>{const{isHorizontal:d,paddingLeft:f,collapsed:u,mergedDisabled:m,maxIconSize:I,activeIconSize:b,title:y,childActive:N,icon:L,handleClick:$,menuProps:{nodeProps:U},dropdownShow:V,iconMarginRight:oe,tmNode:G,mergedClsPrefix:W,isEllipsisPlaceholder:te,extra:Q}=this,_=U==null?void 0:U(G.rawNode);return v(),w("div",D(_,{class:[`${W}-menu-item`,_==null?void 0:_.class],role:"menuitem"}),[(v(),A(Me,{tmNode:G,paddingLeft:f,collapsed:u,disabled:m,iconMarginRight:oe,maxIconSize:I,activeIconSize:b,title:y,extra:Q,showArrow:!d,childActive:N,clsPrefix:W,icon:L,hover:V,onClick:$,isEllipsisPlaceholder:te},null,8,["tmNode","paddingLeft","collapsed","disabled","iconMarginRight","maxIconSize","activeIconSize","title","extra","showArrow","childActive","clsPrefix","icon","hover","onClick","isEllipsisPlaceholder"]))],16)},l=()=>(v(),A(Xe,null,{default:()=>{const{tmNodes:d,collapsed:f}=this;return f?null:(v(),w("div",{key:1,class:k(`${e}-submenu-children`),role:"menu"},[z(()=>d.map(u=>he(u,this.menuProps)))],2))}},1024));return this.root?(v(),A(uo,D({key:2,size:"large",trigger:"hover"},(a=this.menuProps)==null?void 0:a.dropdownProps,{themeOverrides:this.mergedTheme.peerOverrides.Dropdown,theme:this.mergedTheme.peers.Dropdown,builtinThemeOverrides:{fontSizeLarge:"14px",optionIconSizeLarge:"18px"},value:this.mergedValue,disabled:!this.dropdownEnabled,placement:this.dropdownPlacement,keyField:this.menuProps.keyField,labelField:this.menuProps.labelField,childrenField:this.menuProps.childrenField,onUpdateShow:this.handlePopoverShowChange,options:this.rawNodes,onSelect:this.doSelect,inverted:this.inverted,renderIcon:n,renderLabel:r}),{default:()=>(v(),w("div",{class:k(`${e}-submenu`),role:"menu","aria-expanded":!this.collapsed,id:this.domId},[z(()=>i()),this.isHorizontal?z(()=>null):(v(),w(M,{key:1},[z(()=>l())],64))],10,zo))},1040,["themeOverrides","theme","value","disabled","placement","keyField","labelField","childrenField","onUpdateShow","options","onSelect","inverted","renderIcon","renderLabel"])):(v(),w("div",{key:3,class:k(`${e}-submenu`),role:"menu","aria-expanded":!this.collapsed,id:this.domId},[z(()=>i()),z(()=>l())],10,Io))}});function ce(e){return e.type==="divider"||e.type==="render"}function So(e){return e.type==="divider"}function he(e,n){const{rawNode:r}=e,{show:i}=r;if(i===!1)return null;if(ce(r))return So(r)?(v(),A(po,D({key:e.key},r.props),null,16)):null;const{labelField:l}=n,{key:a,level:d,isGroup:f}=e,u={...r,title:r.title||r[l],extra:r.titleExtra||r.extra,key:a,internalKey:a,level:d,root:d===0,isGroup:f};return e.children?e.isGroup?X(bo,ne(u,yo,{tmNode:e,tmNodes:e.children,key:a})):X(ae,ne(u,wo,{key:a,rawNodes:r[n.childrenField],tmNodes:e.children,tmNode:e})):X(Co,ne(u,go,{key:a,tmNode:e}))}const Ro={...Se.props,options:{type:Array,default:()=>[]},collapsed:{type:Boolean,default:void 0},collapsedWidth:{type:Number,default:48},iconSize:{type:Number,default:20},collapsedIconSize:{type:Number,default:24},rootIndent:Number,indent:{type:Number,default:32},labelField:{type:String,default:"label"},keyField:{type:String,default:"key"},childrenField:{type:String,default:"children"},disabledField:{type:String,default:"disabled"},defaultExpandAll:Boolean,defaultExpandedKeys:Array,expandedKeys:Array,value:[String,Number],defaultValue:{type:[String,Number],default:null},mode:{type:String,default:"vertical"},watchProps:{type:Array,default:void 0},disabled:Boolean,show:{type:Boolean,default:!0},inverted:Boolean,"onUpdate:expandedKeys":[Function,Array],onUpdateExpandedKeys:[Function,Array],onUpdateValue:[Function,Array],"onUpdate:value":[Function,Array],expandIcon:Function,renderIcon:Function,renderLabel:Function,renderExtra:Function,dropdownProps:Object,accordion:Boolean,nodeProps:Function,dropdownPlacement:{type:String,default:"bottom"},responsive:Boolean,items:Array,onOpenNamesChange:[Function,Array],onSelect:[Function,Array],onExpandedNamesChange:[Function,Array],expandedNames:Array,defaultExpandedNames:Array};var Fe=H({name:"Menu",inheritAttrs:!1,props:Ro,setup(e){const{mergedClsPrefixRef:n,inlineThemeDisabled:r}=eo(e),i=Se("Menu","-menu",ho,ro,e,n),l=F(mo,null),a=x(()=>{const{collapsed:c}=e;if(c!==void 0)return c;if(l){const{collapseModeRef:g,collapsedRef:o}=l;if(g.value==="width")return o.value??!1}return!1}),d=x(()=>{const{keyField:c,childrenField:g,disabledField:o}=e;return ie(e.items||e.options,{getIgnored(s){return ce(s)},getChildren(s){return s[g]},getDisabled(s){return s[o]},getKey(s){return s[c]??s.name}})}),f=x(()=>new Set(d.value.treeNodes.map(c=>c.key))),{watchProps:u}=e,m=T(null);u!=null&&u.includes("defaultValue")?Ce(()=>{m.value=e.defaultValue}):m.value=e.defaultValue;const I=ye(e,"value"),b=be(I,m),y=T([]),N=()=>{y.value=e.defaultExpandAll?d.value.getNonLeafKeys():e.defaultExpandedNames||e.defaultExpandedKeys||d.value.getPath(b.value,{includeSelf:!1}).keyPath};u!=null&&u.includes("defaultExpandedKeys")?Ce(N):N();const L=so(e,["expandedNames","expandedKeys"]),$=be(L,y),U=x(()=>d.value.treeNodes),V=x(()=>d.value.getPath(b.value).keyPath);Y(q,{props:e,mergedCollapsedRef:a,mergedThemeRef:i,mergedValueRef:b,mergedExpandedKeysRef:$,activePathRef:V,mergedClsPrefixRef:n,isHorizontalRef:x(()=>e.mode==="horizontal"),invertedRef:ye(e,"inverted"),doSelect:oe,toggleExpand:W});function oe(c,g){const{"onUpdate:value":o,onUpdateValue:s,onSelect:R}=e;s&&E(s,c,g),o&&E(o,c,g),R&&E(R,c,g),m.value=c}function G(c){const{"onUpdate:expandedKeys":g,onUpdateExpandedKeys:o,onExpandedNamesChange:s,onOpenNamesChange:R}=e;g&&E(g,c),o&&E(o,c),s&&E(s,c),R&&E(R,c),y.value=c}function W(c){const g=Array.from($.value),o=g.findIndex(s=>s===c);if(~o)g.splice(o,1);else{if(e.accordion&&f.value.has(c)){const s=g.findIndex(R=>f.value.has(R));s>-1&&g.splice(s,1)}g.push(c)}G(g)}const te=c=>{const g=d.value.getPath(c??b.value,{includeSelf:!1}).keyPath;if(!g.length)return;const o=Array.from($.value),s=new Set([...o,...g]);e.accordion&&f.value.forEach(R=>{s.has(R)&&!g.includes(R)&&s.delete(R)}),G(Array.from(s))},Q=x(()=>{const{inverted:c}=e,{common:{cubicBezierEaseInOut:g},self:o}=i.value,{borderRadius:s,borderColorHorizontal:R,fontSize:qe,itemHeight:We,dividerColor:Qe}=o,t={"--n-divider-color":Qe,"--n-bezier":g,"--n-font-size":qe,"--n-border-color-horizontal":R,"--n-border-radius":s,"--n-item-height":We};return c?(t["--n-group-text-color"]=o.groupTextColorInverted,t["--n-color"]=o.colorInverted,t["--n-item-text-color"]=o.itemTextColorInverted,t["--n-item-text-color-hover"]=o.itemTextColorHoverInverted,t["--n-item-text-color-active"]=o.itemTextColorActiveInverted,t["--n-item-text-color-child-active"]=o.itemTextColorChildActiveInverted,t["--n-item-text-color-child-active-hover"]=o.itemTextColorChildActiveInverted,t["--n-item-text-color-active-hover"]=o.itemTextColorActiveHoverInverted,t["--n-item-icon-color"]=o.itemIconColorInverted,t["--n-item-icon-color-hover"]=o.itemIconColorHoverInverted,t["--n-item-icon-color-active"]=o.itemIconColorActiveInverted,t["--n-item-icon-color-active-hover"]=o.itemIconColorActiveHoverInverted,t["--n-item-icon-color-child-active"]=o.itemIconColorChildActiveInverted,t["--n-item-icon-color-child-active-hover"]=o.itemIconColorChildActiveHoverInverted,t["--n-item-icon-color-collapsed"]=o.itemIconColorCollapsedInverted,t["--n-item-text-color-horizontal"]=o.itemTextColorHorizontalInverted,t["--n-item-text-color-hover-horizontal"]=o.itemTextColorHoverHorizontalInverted,t["--n-item-text-color-active-horizontal"]=o.itemTextColorActiveHorizontalInverted,t["--n-item-text-color-child-active-horizontal"]=o.itemTextColorChildActiveHorizontalInverted,t["--n-item-text-color-child-active-hover-horizontal"]=o.itemTextColorChildActiveHoverHorizontalInverted,t["--n-item-text-color-active-hover-horizontal"]=o.itemTextColorActiveHoverHorizontalInverted,t["--n-item-icon-color-horizontal"]=o.itemIconColorHorizontalInverted,t["--n-item-icon-color-hover-horizontal"]=o.itemIconColorHoverHorizontalInverted,t["--n-item-icon-color-active-horizontal"]=o.itemIconColorActiveHorizontalInverted,t["--n-item-icon-color-active-hover-horizontal"]=o.itemIconColorActiveHoverHorizontalInverted,t["--n-item-icon-color-child-active-horizontal"]=o.itemIconColorChildActiveHorizontalInverted,t["--n-item-icon-color-child-active-hover-horizontal"]=o.itemIconColorChildActiveHoverHorizontalInverted,t["--n-arrow-color"]=o.arrowColorInverted,t["--n-arrow-color-hover"]=o.arrowColorHoverInverted,t["--n-arrow-color-active"]=o.arrowColorActiveInverted,t["--n-arrow-color-active-hover"]=o.arrowColorActiveHoverInverted,t["--n-arrow-color-child-active"]=o.arrowColorChildActiveInverted,t["--n-arrow-color-child-active-hover"]=o.arrowColorChildActiveHoverInverted,t["--n-item-color-hover"]=o.itemColorHoverInverted,t["--n-item-color-active"]=o.itemColorActiveInverted,t["--n-item-color-active-hover"]=o.itemColorActiveHoverInverted,t["--n-item-color-active-collapsed"]=o.itemColorActiveCollapsedInverted):(t["--n-group-text-color"]=o.groupTextColor,t["--n-color"]=o.color,t["--n-item-text-color"]=o.itemTextColor,t["--n-item-text-color-hover"]=o.itemTextColorHover,t["--n-item-text-color-active"]=o.itemTextColorActive,t["--n-item-text-color-child-active"]=o.itemTextColorChildActive,t["--n-item-text-color-child-active-hover"]=o.itemTextColorChildActiveHover,t["--n-item-text-color-active-hover"]=o.itemTextColorActiveHover,t["--n-item-icon-color"]=o.itemIconColor,t["--n-item-icon-color-hover"]=o.itemIconColorHover,t["--n-item-icon-color-active"]=o.itemIconColorActive,t["--n-item-icon-color-active-hover"]=o.itemIconColorActiveHover,t["--n-item-icon-color-child-active"]=o.itemIconColorChildActive,t["--n-item-icon-color-child-active-hover"]=o.itemIconColorChildActiveHover,t["--n-item-icon-color-collapsed"]=o.itemIconColorCollapsed,t["--n-item-text-color-horizontal"]=o.itemTextColorHorizontal,t["--n-item-text-color-hover-horizontal"]=o.itemTextColorHoverHorizontal,t["--n-item-text-color-active-horizontal"]=o.itemTextColorActiveHorizontal,t["--n-item-text-color-child-active-horizontal"]=o.itemTextColorChildActiveHorizontal,t["--n-item-text-color-child-active-hover-horizontal"]=o.itemTextColorChildActiveHoverHorizontal,t["--n-item-text-color-active-hover-horizontal"]=o.itemTextColorActiveHoverHorizontal,t["--n-item-icon-color-horizontal"]=o.itemIconColorHorizontal,t["--n-item-icon-color-hover-horizontal"]=o.itemIconColorHoverHorizontal,t["--n-item-icon-color-active-horizontal"]=o.itemIconColorActiveHorizontal,t["--n-item-icon-color-active-hover-horizontal"]=o.itemIconColorActiveHoverHorizontal,t["--n-item-icon-color-child-active-horizontal"]=o.itemIconColorChildActiveHorizontal,t["--n-item-icon-color-child-active-hover-horizontal"]=o.itemIconColorChildActiveHoverHorizontal,t["--n-arrow-color"]=o.arrowColor,t["--n-arrow-color-hover"]=o.arrowColorHover,t["--n-arrow-color-active"]=o.arrowColorActive,t["--n-arrow-color-active-hover"]=o.arrowColorActiveHover,t["--n-arrow-color-child-active"]=o.arrowColorChildActive,t["--n-arrow-color-child-active-hover"]=o.arrowColorChildActiveHover,t["--n-item-color-hover"]=o.itemColorHover,t["--n-item-color-active"]=o.itemColorActive,t["--n-item-color-active-hover"]=o.itemColorActiveHover,t["--n-item-color-active-collapsed"]=o.itemColorActiveCollapsed),t}),_=r?oo("menu",x(()=>e.inverted?"a":"b"),Q,e):void 0,re=to(),pe=T(null),$e=T(null);let fe=!0;const xe=()=>{var c;fe?fe=!1:(c=pe.value)==null||c.sync({showAllItemsBeforeCalculate:!0})};function Oe(){return document.getElementById(re)}const Z=T(-1);function Be(c){Z.value=e.options.length-c}function De(c){c||(Z.value=-1)}const Ue=x(()=>{const c=Z.value;return{children:c===-1?[]:e.options.slice(c)}}),Ve=x(()=>{const{childrenField:c,disabledField:g,keyField:o}=e;return ie([Ue.value],{getIgnored(s){return ce(s)},getChildren(s){return s[c]},getDisabled(s){return s[g]},getKey(s){return s[o]??s.name}})}),Ge=x(()=>ie([{}]).treeNodes[0]);function je(){var s;if(Z.value===-1)return v(),A(ae,{root:!0,level:0,key:"__ellpisisGroupPlaceholder__",internalKey:"__ellpisisGroupPlaceholder__",title:"···",tmNode:Ge.value,domId:re,isEllipsisPlaceholder:!0},null,8,["tmNode","domId"]);const c=Ve.value.treeNodes[0],g=V.value,o=!!((s=c.children)!=null&&s.some(R=>g.includes(R.key)));return v(),A(ae,{level:0,root:!0,key:"__ellpisisGroup__",internalKey:"__ellpisisGroup__",title:"···",virtualChildActive:o,tmNode:c,domId:re,rawNodes:c.rawNode.children||[],tmNodes:c.children||[],isEllipsisPlaceholder:!0},null,8,["virtualChildActive","tmNode","domId","rawNodes","tmNodes"])}return{mergedClsPrefix:n,controlledExpandedKeys:L,uncontrolledExpanededKeys:y,mergedExpandedKeys:$,uncontrolledValue:m,mergedValue:b,activePath:V,tmNodes:U,mergedTheme:i,mergedCollapsed:a,cssVars:r?void 0:Q,themeClass:_==null?void 0:_.themeClass,overflowRef:pe,counterRef:$e,updateCounter:()=>{},onResize:xe,onUpdateOverflow:De,onUpdateCount:Be,renderCounter:je,getCounter:Oe,onRender:_==null?void 0:_.onRender,showOption:te,deriveResponsiveState:xe}},render(){const{mergedClsPrefix:e,mode:n,themeClass:r,onRender:i}=this;i==null||i();const l=()=>this.tmNodes.map(f=>he(f,this.$props)),a=n==="horizontal"&&this.responsive,d=()=>X("div",D(this.$attrs,{role:n==="horizontal"?"menubar":"menu",class:[`${e}-menu`,r,`${e}-menu--${n}`,a&&`${e}-menu--responsive`,this.mergedCollapsed&&`${e}-menu--collapsed`],style:this.cssVars}),a?(v(),A(vo,{key:2,ref:"overflowRef",onUpdateOverflow:this.onUpdateOverflow,getCounter:this.getCounter,onUpdateCount:this.onUpdateCount,updateCounter:this.updateCounter,style:{width:"100%",display:"flex",overflow:"hidden"}},{default:l,counter:this.renderCounter},1032,["onUpdateOverflow","getCounter","onUpdateCount","updateCounter"])):l());return a?(v(),A(Ye,{key:3,onResize:this.onResize},{default:d},1032,["onResize"])):d()}});function Le(){const e=Re();return{selectedKey:x(()=>{const{hideInMenu:r,activeMenu:i}=e.meta,l=e.name;return(r?i:l)||l})}}const Ao=H({name:"HorizontalMenu",__name:"horizontal-menu",setup(e){const n=Ae(),{routerPushByKeyWithMetaQuery:r}=Ne(),{selectedKey:i}=Le();return(l,a)=>{const d=Fe;return v(),A(Pe,{to:`#${P(no)}`},[_e(d,{mode:"horizontal",value:P(i),options:P(n).menus,indent:18,responsive:"","onUpdate:value":P(r)},null,8,["value","options","onUpdate:value"])],8,["to"])}}}),No={class:"h-full overflow-x-hidden overflow-y-auto"},_o=H({name:"VerticalMenu",__name:"vertical-menu",setup(e){const n=Re(),r=we(),i=ke(),l=Ae(),{routerPushByKeyWithMetaQuery:a}=Ne(),{selectedKey:d}=Le(),f=x(()=>!i.darkMode&&i.sider.inverted),u=T([]);function m(){if(r.siderCollapse||!d.value){u.value=[];return}u.value=l.getSelectedMenuKeyPath(d.value)}return io(()=>n.name,()=>{m()},{immediate:!0}),(I,b)=>{const y=Fe;return v(),A(Pe,{to:`#${P(lo)}`},[B("div",No,[_e(y,{"expanded-keys":u.value,"onUpdate:expandedKeys":b[0]||(b[0]=N=>u.value=N),mode:"vertical",value:P(d),collapsed:P(r).siderCollapse,"collapsed-width":P(i).sider.collapsedWidth,"collapsed-icon-size":22,options:P(l).menus,inverted:f.value,indent:18,"onUpdate:value":P(a)},null,8,["expanded-keys","value","collapsed","collapsed-width","options","inverted","onUpdate:value"])])],8,["to"])}}}),Ko=H({name:"GlobalMenu",__name:"index",setup(e){const n=we(),r=ke(),i=x(()=>r.layout.mode==="horizontal"?Ao:_o),l=x(()=>r.layout.mode==="vertical"&&n.isMobile);return(a,d)=>(v(),A(ao(i.value),{key:l.value}))}});export{Ko as default};
