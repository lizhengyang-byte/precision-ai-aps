import{q as D,c4 as G,c5 as g,c6 as h,c as z,b as i,l as $,c7 as K,a as X,d as Z,v as W,o as s,p as m,F as J,u as Q,A as U,B as Y,j as A,bX as ee,E as c,r as oe,e as _,n as C,aI as re,f as y,G as ne,bR as te,c8 as le,c9 as se,ca as ie,cb as ae,i as ce,bZ as de,ai as B}from"./index-CwnxS243.js";function fe(r){const{lineHeight:e,borderRadius:d,fontWeightStrong:p,baseColor:l,dividerColor:v,actionColor:E,textColor1:f,textColor2:n,closeColorHover:u,closeColorPressed:b,closeIconColor:x,closeIconColorHover:I,closeIconColorPressed:t,infoColor:o,successColor:P,warningColor:S,errorColor:T,fontSize:R}=r;return{...G,fontSize:R,lineHeight:e,titleFontWeight:p,borderRadius:d,border:`1px solid ${v}`,color:E,titleTextColor:f,iconColor:n,contentTextColor:n,closeBorderRadius:d,closeColorHover:u,closeColorPressed:b,closeIconColor:x,closeIconColorHover:I,closeIconColorPressed:t,borderInfo:`1px solid ${g(l,h(o,{alpha:.25}))}`,colorInfo:g(l,h(o,{alpha:.08})),titleTextColorInfo:f,iconColorInfo:o,contentTextColorInfo:n,closeColorHoverInfo:u,closeColorPressedInfo:b,closeIconColorInfo:x,closeIconColorHoverInfo:I,closeIconColorPressedInfo:t,borderSuccess:`1px solid ${g(l,h(P,{alpha:.25}))}`,colorSuccess:g(l,h(P,{alpha:.08})),titleTextColorSuccess:f,iconColorSuccess:P,contentTextColorSuccess:n,closeColorHoverSuccess:u,closeColorPressedSuccess:b,closeIconColorSuccess:x,closeIconColorHoverSuccess:I,closeIconColorPressedSuccess:t,borderWarning:`1px solid ${g(l,h(S,{alpha:.33}))}`,colorWarning:g(l,h(S,{alpha:.08})),titleTextColorWarning:f,iconColorWarning:S,contentTextColorWarning:n,closeColorHoverWarning:u,closeColorPressedWarning:b,closeIconColorWarning:x,closeIconColorHoverWarning:I,closeIconColorPressedWarning:t,borderError:`1px solid ${g(l,h(T,{alpha:.25}))}`,colorError:g(l,h(T,{alpha:.08})),titleTextColorError:f,iconColorError:T,contentTextColorError:n,closeColorHoverError:u,closeColorPressedError:b,closeIconColorError:x,closeIconColorHoverError:I,closeIconColorPressedError:t}}const ue={common:D,self:fe};var ge=z("alert",`
 line-height: var(--n-line-height);
 border-radius: var(--n-border-radius);
 position: relative;
 transition: background-color .3s var(--n-bezier);
 background-color: var(--n-color);
 text-align: start;
 word-break: break-word;
`,[i("border",`
 border-radius: inherit;
 position: absolute;
 left: 0;
 right: 0;
 top: 0;
 bottom: 0;
 transition: border-color .3s var(--n-bezier);
 border: var(--n-border);
 pointer-events: none;
 `),$("closable",[z("alert-body",[i("title",`
 padding-right: 24px;
 `)])]),i("icon",{color:"var(--n-icon-color)"}),z("alert-body",{padding:"var(--n-padding)"},[i("title",{color:"var(--n-title-text-color)"}),i("content",{color:"var(--n-content-text-color)"})]),K({originalTransition:"transform .3s var(--n-bezier)",enterToProps:{transform:"scale(1)"},leaveToProps:{transform:"scale(0.9)"}}),i("icon",`
 position: absolute;
 left: 0;
 top: 0;
 align-items: center;
 justify-content: center;
 display: flex;
 width: var(--n-icon-size);
 height: var(--n-icon-size);
 font-size: var(--n-icon-size);
 margin: var(--n-icon-margin);
 `),i("close",`
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier);
 position: absolute;
 right: 0;
 top: 0;
 margin: var(--n-close-margin);
 `),$("show-icon",[z("alert-body",{paddingLeft:"calc(var(--n-icon-margin-left) + var(--n-icon-size) + var(--n-icon-margin-right))"})]),$("right-adjust",[z("alert-body",{paddingRight:"calc(var(--n-close-size) + var(--n-padding) + 2px)"})]),z("alert-body",`
 border-radius: var(--n-border-radius);
 transition: border-color .3s var(--n-bezier);
 `,[i("title",`
 transition: color .3s var(--n-bezier);
 font-size: 16px;
 line-height: 19px;
 font-weight: var(--n-title-font-weight);
 `,[X("& +",[i("content",{marginTop:"9px"})])]),i("content",{transition:"color .3s var(--n-bezier)",fontSize:"var(--n-font-size)"})]),i("icon",{transition:"color .3s var(--n-bezier)"})]);const he={...W.props,title:String,showIcon:{type:Boolean,default:!0},type:{type:String,default:"default"},bordered:{type:Boolean,default:!0},closable:Boolean,onClose:Function,onAfterLeave:Function,onAfterHide:Function};var ve=Z({name:"Alert",inheritAttrs:!1,props:he,slots:Object,setup(r){const{mergedClsPrefixRef:e,mergedBorderedRef:d,inlineThemeDisabled:p,mergedRtlRef:l}=Q(r),v=W("Alert","-alert",ge,ue,r,e),E=U("Alert",l,e),f=A(()=>{const{common:{cubicBezierEaseInOut:t},self:o}=v.value,{fontSize:P,borderRadius:S,titleFontWeight:T,lineHeight:R,iconSize:w,iconMargin:k,iconMarginRtl:H,closeIconSize:L,closeBorderRadius:F,closeSize:M,closeMargin:j,closeMarginRtl:V,padding:N}=o,{type:a}=r,{left:O,right:q}=ee(k);return{"--n-bezier":t,"--n-color":o[c("color",a)],"--n-close-icon-size":L,"--n-close-border-radius":F,"--n-close-color-hover":o[c("closeColorHover",a)],"--n-close-color-pressed":o[c("closeColorPressed",a)],"--n-close-icon-color":o[c("closeIconColor",a)],"--n-close-icon-color-hover":o[c("closeIconColorHover",a)],"--n-close-icon-color-pressed":o[c("closeIconColorPressed",a)],"--n-icon-color":o[c("iconColor",a)],"--n-border":o[c("border",a)],"--n-title-text-color":o[c("titleTextColor",a)],"--n-content-text-color":o[c("contentTextColor",a)],"--n-line-height":R,"--n-border-radius":S,"--n-font-size":P,"--n-title-font-weight":T,"--n-icon-size":w,"--n-icon-margin":k,"--n-icon-margin-rtl":H,"--n-close-size":M,"--n-close-margin":j,"--n-close-margin-rtl":V,"--n-padding":N,"--n-icon-margin-left":O,"--n-icon-margin-right":q}}),n=p?Y("alert",A(()=>r.type[0]),f,r):void 0,u=oe(!0),b=()=>{const{onAfterLeave:t,onAfterHide:o}=r;t&&t(),o&&o()};return{rtlEnabled:E,mergedClsPrefix:e,mergedBordered:d,visible:u,handleCloseClick:()=>{var t;Promise.resolve((t=r.onClose)==null?void 0:t.call(r)).then(o=>{o!==!1&&(u.value=!1)})},handleAfterLeave:()=>{b()},mergedTheme:v,cssVars:p?void 0:f,themeClass:n==null?void 0:n.themeClass,onRender:n==null?void 0:n.onRender}},render(){var r;return(r=this.onRender)==null||r.call(this),s(),m(J,{onAfterLeave:this.handleAfterLeave},{default:()=>{const{mergedClsPrefix:e,$slots:d}=this,p={class:[`${e}-alert`,this.themeClass,this.closable&&`${e}-alert--closable`,this.showIcon&&`${e}-alert--show-icon`,!this.title&&this.closable&&`${e}-alert--right-adjust`,this.rtlEnabled&&`${e}-alert--rtl`],style:this.cssVars,role:"alert"};return this.visible?(s(),_("div",B({key:1},B(this.$attrs,p)),[C(()=>this.closable&&(s(),m(re,{clsPrefix:e,class:y(`${e}-alert__close`),onClick:this.handleCloseClick},null,8,["clsPrefix","class","onClick"]))),C(()=>this.bordered&&(s(),_("div",{class:y(`${e}-alert__border`)},null,2))),C(()=>this.showIcon&&(s(),_("div",{class:y(`${e}-alert__icon`),"aria-hidden":"true"},[C(()=>ne(d.icon,()=>[(s(),m(te,{clsPrefix:e},{default:()=>{switch(this.type){case"success":return s(),m(ae,{key:3});case"info":return s(),m(ie,{key:4});case"warning":return s(),m(se,{key:5});case"error":return s(),m(le,{key:6});default:return null}}},1032,["clsPrefix"]))]))],2))),ce("div",{class:y([`${e}-alert-body`,this.mergedBordered&&`${e}-alert-body--bordered`])},[C(()=>de(d.header,l=>{const v=l||this.title;return v?(s(),_("div",{key:2,class:y(`${e}-alert-body__title`)},[C(()=>v)],2)):null})),C(()=>d.default&&(s(),_("div",{class:y(`${e}-alert-body__content`)},[C(()=>d.default())],2)))],2)],16)):null}},1032,["onAfterLeave"])}});export{ve as A};
