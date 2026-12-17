import{T as ee,E as Me}from"./Dropdown-EBdEtmXl.js";import{f as Ke,I as Je}from"./Tooltip-OV4LbgpG.js";import{c as o,l as j,a as w,b as S,ck as ve,ap as Ce,d as Q,v as re,o as s,e as h,n as f,f as x,u as se,A as qe,I as Re,bU as Ge,cl as Ze,J as Be,bZ as oe,i as n,m as v,cm as He,aa as D,y as ne,M as Ee,aH as je,B as Fe,j as B,af as $e,t as Te,E as C,p as R,bR as Ie,G as H,cn as Qe,q as Xe,co as Ye,bc as et,z as tt,aR as y,bJ as it,b1 as fe,b0 as P,aL as F,ah as nt,a$ as A,aW as ot,aN as L,r as U,bL as he,bM as K,N as te}from"./index-CwnxS243.js";import{a as rt,S as st}from"./Select-DH04q4aN.js";import{D as lt}from"./DataTable-Dm3TpNMp.js";import{S as at}from"./Space-BsFWHlxO.js";import{g as ct}from"./get-slot-VaplJ9hC.js";import{u as dt}from"./use-houdini-D6eyGn5o.js";import{u as ut}from"./index-BkXTolYb.js";import{t as E}from"./toast-ChzH7RRk.js";import{p as Ne,n as pt,f as ie}from"./utils-BVnFNkcY.js";import{t as be}from"./tone-P_boQFQj.js";import{_ as mt}from"./_plugin-vue_export-helper-DlAUqK2U.js";var vt=o("steps",`
 width: 100%;
 display: flex;
`,[o("step",`
 position: relative;
 display: flex;
 flex: 1;
 `,[j("disabled","cursor: not-allowed"),j("clickable",`
 cursor: pointer;
 `),w("&:last-child",[o("step-splitor","display: none;")])]),o("step-splitor",`
 background-color: var(--n-splitor-color);
 margin-top: calc(var(--n-step-header-font-size) / 2);
 height: 1px;
 flex: 1;
 align-self: flex-start;
 margin-left: 12px;
 margin-right: 12px;
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier);
 `),o("step-content","flex: 1;",[o("step-content-header",`
 color: var(--n-header-text-color);
 margin-top: calc(var(--n-indicator-size) / 2 - var(--n-step-header-font-size) / 2);
 line-height: var(--n-step-header-font-size);
 font-size: var(--n-step-header-font-size);
 position: relative;
 display: flex;
 font-weight: var(--n-step-header-font-weight);
 margin-left: 9px;
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier);
 `,[S("title",`
 white-space: nowrap;
 flex: 0;
 `)]),S("description",`
 color: var(--n-description-text-color);
 margin-top: 12px;
 margin-left: 9px;
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier);
 `)]),o("step-indicator",`
 background-color: var(--n-indicator-color);
 box-shadow: 0 0 0 1px var(--n-indicator-border-color);
 height: var(--n-indicator-size);
 width: var(--n-indicator-size);
 border-radius: 50%;
 display: flex;
 align-items: center;
 justify-content: center;
 transition:
 background-color .3s var(--n-bezier),
 box-shadow .3s var(--n-bezier);
 `,[o("step-indicator-slot",`
 position: relative;
 width: var(--n-indicator-icon-size);
 height: var(--n-indicator-icon-size);
 font-size: var(--n-indicator-icon-size);
 line-height: var(--n-indicator-icon-size);
 `,[S("index",`
 display: inline-block;
 text-align: center;
 position: absolute;
 left: 0;
 top: 0;
 white-space: nowrap;
 font-size: var(--n-indicator-index-font-size);
 width: var(--n-indicator-icon-size);
 height: var(--n-indicator-icon-size);
 line-height: var(--n-indicator-icon-size);
 color: var(--n-indicator-text-color);
 transition: color .3s var(--n-bezier);
 `,[ve()]),o("icon",`
 color: var(--n-indicator-text-color);
 transition: color .3s var(--n-bezier);
 `,[ve()]),o("base-icon",`
 color: var(--n-indicator-text-color);
 transition: color .3s var(--n-bezier);
 `,[ve()])])]),j("vertical","flex-direction: column;",[Ce("show-description",[w(">",[o("step","padding-bottom: 8px;")])]),w(">",[o("step","margin-bottom: 16px;",[w("&:last-child","margin-bottom: 0;"),w(">",[o("step-indicator",[w(">",[o("step-splitor",`
 position: absolute;
 bottom: -8px;
 width: 1px;
 margin: 0 !important;
 left: calc(var(--n-indicator-size) / 2);
 height: calc(100% - var(--n-indicator-size));
 `)])]),o("step-content",[S("description","margin-top: 8px;")])])])])]),j("content-bottom",[Ce("vertical",[w(">",[o("step","flex-direction: column",[w(">",[o("step-line","display: flex;",[w(">",[o("step-splitor",`
 margin-top: 0;
 align-self: center;
 `)])])]),w(">",[o("step-content","margin-top: calc(var(--n-indicator-size) / 2 - var(--n-step-header-font-size) / 2);",[o("step-content-header",`
 margin-left: 0;
 `),o("step-content__description",`
 margin-left: 0;
 `)])])])])])])]);function ft(t,r){return typeof t!="object"||t===null||Array.isArray(t)?null:(t.props||(t.props={}),t.props.internalIndex=r+1,t)}function ht(t){return t.map((r,a)=>ft(r,a))}const bt={...re.props,current:Number,status:{type:String,default:"process"},size:{type:String,default:"medium"},vertical:Boolean,contentPlacement:{type:String,default:"right"},"onUpdate:current":[Function,Array],onUpdateCurrent:[Function,Array]},Ae=Re("n-steps");var gt=Q({name:"Steps",props:bt,slots:Object,setup(t,{slots:r}){const{mergedClsPrefixRef:a,mergedRtlRef:c}=se(t),l=qe("Steps",c,a),m=re("Steps","-steps",vt,Ze,t,a);return Be(Ae,{props:t,mergedThemeRef:m,mergedClsPrefixRef:a,stepsSlots:r}),{mergedClsPrefix:a,rtlEnabled:l}},render(){const{mergedClsPrefix:t}=this;return s(),h("div",{class:x([`${t}-steps`,this.rtlEnabled&&`${t}-steps--rtl`,this.vertical&&`${t}-steps--vertical`,this.contentPlacement==="bottom"&&`${t}-steps--content-bottom`])},[f(()=>ht(Ge(ct(this))))],2)}});const xt=["onClick"],yt={status:String,title:String,description:String,disabled:Boolean,internalIndex:{type:Number,default:0}};var zt=Q({name:"Step",props:yt,slots:Object,setup(t){const r=Ee(Ae,null);r||je("step","`n-step` must be placed inside `n-steps`.");const{inlineThemeDisabled:a}=se(),{props:c,mergedThemeRef:l,mergedClsPrefixRef:m,stepsSlots:T}=r,z=Te(c,"vertical"),_=Te(c,"contentPlacement"),k=B(()=>{const{status:u}=t;if(u)return u;{const{internalIndex:g}=t,{current:I}=c;if(I===void 0)return"process";if(g<I)return"finish";if(g===I)return c.status||"process";if(g>I)return"wait"}return"process"}),b=B(()=>{const{value:u}=k,{size:g}=c,{common:{cubicBezierEaseInOut:I},self:{stepHeaderFontWeight:O,[C("stepHeaderFontSize",g)]:J,[C("indicatorIndexFontSize",g)]:M,[C("indicatorSize",g)]:V,[C("indicatorIconSize",g)]:q,[C("indicatorTextColor",u)]:G,[C("indicatorBorderColor",u)]:le,[C("headerTextColor",u)]:X,[C("splitorColor",u)]:Y,[C("indicatorColor",u)]:ae,[C("descriptionTextColor",u)]:ce}}=l.value;return{"--n-bezier":I,"--n-description-text-color":ce,"--n-header-text-color":X,"--n-indicator-border-color":le,"--n-indicator-color":ae,"--n-indicator-icon-size":q,"--n-indicator-index-font-size":M,"--n-indicator-size":V,"--n-indicator-text-color":G,"--n-splitor-color":Y,"--n-step-header-font-size":J,"--n-step-header-font-weight":O}}),d=a?Fe("step",B(()=>{const{value:u}=k,{size:g}=c;return`${u[0]}${g[0]}`}),b,c):void 0;return{stepsSlots:T,mergedClsPrefix:m,vertical:z,mergedStatus:k,handleStepClick:B(()=>{if(t.disabled)return;const{onUpdateCurrent:u,"onUpdate:current":g}=c;return u||g?()=>{u&&$e(u,t.internalIndex),g&&$e(g,t.internalIndex)}:void 0}),cssVars:a?void 0:b,themeClass:d==null?void 0:d.themeClass,onRender:d==null?void 0:d.onRender,contentPlacement:_}},render(){const{mergedClsPrefix:t,onRender:r,handleStepClick:a,disabled:c,contentPlacement:l,vertical:m}=this,T=oe(this.$slots.default,d=>{const u=d||this.description;return u?(s(),h("div",{key:1,class:x(`${t}-step-content__description`)},[f(()=>u)],2)):null}),z=(s(),h("div",{class:x(`${t}-step-splitor`)},null,2)),_=(s(),h("div",{class:x(`${t}-step-indicator`),key:l},[n("div",{class:x(`${t}-step-indicator-slot`)},[v(He,null,{default:()=>oe(this.$slots.icon,d=>{const{mergedStatus:u,stepsSlots:g}=this;return u==="finish"||u==="error"?u==="finish"?(s(),R(Ie,{clsPrefix:t,key:"finish"},{default:()=>H(g["finish-icon"],()=>[(s(),R(rt))])},1032,["clsPrefix"])):u==="error"?(s(),R(Ie,{clsPrefix:t,key:"error"},{default:()=>H(g["error-icon"],()=>[(s(),R(Qe))])},1032,["clsPrefix"])):null:d||(s(),h("div",{key:this.internalIndex,class:x(`${t}-step-indicator-slot__index`)},[f(()=>this.internalIndex)],2))})},1024)],2),m?(s(),h(D,{key:0},[f(()=>z)],64)):f(()=>null)],2)),k=(s(),h("div",{class:x(`${t}-step-content`)},[n("div",{class:x(`${t}-step-content-header`)},[n("div",{class:x(`${t}-step-content-header__title`)},[f(()=>H(this.$slots.title,()=>[this.title]))],2),!m&&l==="right"?(s(),h(D,{key:0},[f(()=>z)],64)):f(()=>null)],2),f(()=>T)],2));let b;return!m&&l==="bottom"?b=(d=>(s(),h(D,{key:5},[n("div",{class:x(`${t}-step-line`)},[f(()=>_),f(()=>z)],2),f(()=>k)],64)))():b=(d=>(s(),h(D,{key:6},[f(()=>_),f(()=>k)],64)))(),r==null||r(),s(),h("div",{class:x([`${t}-step`,c&&`${t}-step--disabled`,!c&&a&&`${t}-step--clickable`,this.themeClass,T&&`${t}-step--show-description`,`${t}-step--${this.mergedStatus}-status`]),style:ne(this.cssVars),onClick:a},[f(()=>b)],14,xt)}});function _t(t){const{textColor3:r,infoColor:a,errorColor:c,successColor:l,warningColor:m,textColor1:T,textColor2:z,railColor:_,fontWeightStrong:k,fontSize:b}=t;return{...Ye,contentFontSize:b,titleFontWeight:k,circleBorder:`2px solid ${r}`,circleBorderInfo:`2px solid ${a}`,circleBorderError:`2px solid ${c}`,circleBorderSuccess:`2px solid ${l}`,circleBorderWarning:`2px solid ${m}`,iconColor:r,iconColorInfo:a,iconColorError:c,iconColorSuccess:l,iconColorWarning:m,titleTextColor:T,contentTextColor:z,metaTextColor:r,lineColor:_}}const kt={common:Xe,self:_t},Pe=1.25;var St=o("timeline",`
 position: relative;
 width: 100%;
 display: flex;
 flex-direction: column;
 line-height: ${Pe};
`,[j("horizontal",`
 flex-direction: row;
 `,[w(">",[o("timeline-item",`
 flex-shrink: 0;
 padding-right: 40px;
 `,[j("dashed-line-type",[w(">",[o("timeline-item-timeline",[S("line",`
 background-image: linear-gradient(90deg, var(--n-color-start), var(--n-color-start) 50%, transparent 50%, transparent 100%);
 background-size: 10px 1px;
 `)])])]),w(">",[o("timeline-item-content",`
 margin-top: calc(var(--n-icon-size) + 12px);
 `,[w(">",[S("meta",`
 margin-top: 6px;
 margin-bottom: unset;
 `)])]),o("timeline-item-timeline",`
 width: 100%;
 height: calc(var(--n-icon-size) + 12px);
 `,[S("line",`
 left: var(--n-icon-size);
 top: calc(var(--n-icon-size) / 2 - 1px);
 right: 0px;
 width: unset;
 height: 2px;
 `)])])])])]),j("right-placement",[o("timeline-item",[o("timeline-item-content",`
 text-align: right;
 margin-right: calc(var(--n-icon-size) + 12px);
 `),o("timeline-item-timeline",`
 width: var(--n-icon-size);
 right: 0;
 `)])]),j("left-placement",[o("timeline-item",[o("timeline-item-content",`
 margin-left: calc(var(--n-icon-size) + 12px);
 `),o("timeline-item-timeline",`
 left: 0;
 `)])]),o("timeline-item",`
 position: relative;
 `,[w("&:last-child",[o("timeline-item-timeline",[S("line",`
 display: none;
 `)]),o("timeline-item-content",[S("meta",`
 margin-bottom: 0;
 `)])]),o("timeline-item-content",[S("title",`
 margin: var(--n-title-margin);
 font-size: var(--n-title-font-size);
 transition: color .3s var(--n-bezier);
 font-weight: var(--n-title-font-weight);
 color: var(--n-title-text-color);
 `),S("content",`
 transition: color .3s var(--n-bezier);
 font-size: var(--n-content-font-size);
 color: var(--n-content-text-color);
 `),S("meta",`
 transition: color .3s var(--n-bezier);
 font-size: 12px;
 margin-top: 6px;
 margin-bottom: 20px;
 color: var(--n-meta-text-color);
 `)]),j("dashed-line-type",[o("timeline-item-timeline",[S("line",`
 --n-color-start: var(--n-line-color);
 transition: --n-color-start .3s var(--n-bezier);
 background-color: transparent;
 background-image: linear-gradient(180deg, var(--n-color-start), var(--n-color-start) 50%, transparent 50%, transparent 100%);
 background-size: 1px 10px;
 `)])]),o("timeline-item-timeline",`
 width: calc(var(--n-icon-size) + 12px);
 position: absolute;
 top: calc(var(--n-title-font-size) * ${Pe} / 2 - var(--n-icon-size) / 2);
 height: 100%;
 `,[S("circle",`
 border: var(--n-circle-border);
 transition:
 background-color .3s var(--n-bezier),
 border-color .3s var(--n-bezier);
 width: var(--n-icon-size);
 height: var(--n-icon-size);
 border-radius: var(--n-icon-size);
 box-sizing: border-box;
 `),S("icon",`
 color: var(--n-icon-color);
 font-size: var(--n-icon-size);
 height: var(--n-icon-size);
 width: var(--n-icon-size);
 display: flex;
 align-items: center;
 justify-content: center;
 `),S("line",`
 transition: background-color .3s var(--n-bezier);
 position: absolute;
 top: var(--n-icon-size);
 left: calc(var(--n-icon-size) / 2 - 1px);
 bottom: 0px;
 width: 2px;
 background-color: var(--n-line-color);
 `)])])]);const wt={...re.props,horizontal:Boolean,itemPlacement:{type:String,default:"left"},size:{type:String,default:"medium"},iconSize:Number},Ue=Re("n-timeline");var Ct=Q({name:"Timeline",props:wt,setup(t,{slots:r}){const{mergedClsPrefixRef:a}=se(t),c=re("Timeline","-timeline",St,kt,t,a);return Be(Ue,{props:t,mergedThemeRef:c,mergedClsPrefixRef:a}),()=>{const{value:l}=a;return s(),h("div",{class:x([`${l}-timeline`,t.horizontal&&`${l}-timeline--horizontal`,`${l}-timeline--${t.size}-size`,!t.horizontal&&`${l}-timeline--${t.itemPlacement}-placement`])},[f(()=>{var m;return(m=r.default)==null?void 0:m.call(r)})],2)}}});const $t={time:[String,Number],title:String,content:String,color:String,lineType:{type:String,default:"default"},type:{type:String,default:"default"}};var Tt=Q({name:"TimelineItem",props:$t,slots:Object,setup(t){const r=Ee(Ue);r||je("timeline-item","`n-timeline-item` must be placed inside `n-timeline`."),dt();const{inlineThemeDisabled:a}=se(),c=B(()=>{const{props:{size:m,iconSize:T},mergedThemeRef:z}=r,{type:_}=t,{self:{titleTextColor:k,contentTextColor:b,metaTextColor:d,lineColor:u,titleFontWeight:g,contentFontSize:I,[C("iconSize",m)]:O,[C("titleMargin",m)]:J,[C("titleFontSize",m)]:M,[C("circleBorder",_)]:V,[C("iconColor",_)]:q},common:{cubicBezierEaseInOut:G}}=z.value;return{"--n-bezier":G,"--n-circle-border":V,"--n-icon-color":q,"--n-content-font-size":I,"--n-content-text-color":b,"--n-line-color":u,"--n-meta-text-color":d,"--n-title-font-size":M,"--n-title-font-weight":g,"--n-title-margin":J,"--n-title-text-color":k,"--n-icon-size":Ke(T)||O}}),l=a?Fe("timeline-item",B(()=>{const{props:{size:m,iconSize:T}}=r,{type:z}=t;return`${m[0]}${T||"a"}${z[0]}`}),c,r.props):void 0;return{mergedClsPrefix:r.mergedClsPrefixRef,cssVars:a?void 0:c,themeClass:l==null?void 0:l.themeClass,onRender:l==null?void 0:l.onRender}},render(){const{mergedClsPrefix:t,color:r,onRender:a,$slots:c}=this;return a==null||a(),s(),h("div",{class:x([`${t}-timeline-item`,this.themeClass,`${t}-timeline-item--${this.type}-type`,`${t}-timeline-item--${this.lineType}-line-type`]),style:ne(this.cssVars)},[n("div",{class:x(`${t}-timeline-item-timeline`)},[n("div",{class:x(`${t}-timeline-item-timeline__line`)},null,2),f(()=>oe(c.icon,l=>l?(s(),h("div",{key:1,class:x(`${t}-timeline-item-timeline__icon`),style:ne({color:r})},[f(()=>l)],6)):(s(),h("div",{key:2,class:x(`${t}-timeline-item-timeline__circle`),style:ne({borderColor:r})},null,6))))],2),n("div",{class:x(`${t}-timeline-item-content`)},[f(()=>oe(c.header,l=>l||this.title?(s(),h("div",{key:3,class:x(`${t}-timeline-item-content__title`)},[f(()=>l||this.title)],2)):null)),n("div",{class:x(`${t}-timeline-item-content__content`)},[f(()=>H(c.default,()=>[this.content]))],2),n("div",{class:x(`${t}-timeline-item-content__meta`)},[f(()=>H(c.footer,()=>[this.time]))],2)],2)],6)}});const It={class:"pane-head"},Nt={class:"plan-body"},Pt={class:"flow-band"},Rt={class:"plan-meta"},Bt={class:"meta-item"},Et={class:"meta-item"},jt={class:"meta-item"},Ft={class:"meta-item"},At={class:"meta-item"},Ut={class:"actions"},Vt={key:0,class:"no-action"},Wt={class:"rollback"},Lt={key:0,class:"history"},Dt={class:"block-title"},Ot={class:"tl-head"},Mt={class:"tl-status"},Kt={class:"tl-actor"},Jt={class:"tl-time"},qt={key:0,class:"tl-note"},Gt={class:"two-col"},Zt={class:"create-form"},Ht={class:"block-title"},Qt={class:"grid4"},Xt={class:"field"},Yt={class:"field"},ei={class:"field"},ti={class:"field"},ii=Q({__name:"AdminView",setup(t){const r=et(),a=ut(),c=U(null),l=U([]),m=U([]),T=U([]),z=U(null),_=U(""),k=U(!1),b=U({username:"",password:"",full_name:"",role:"planner"}),d=B(()=>{var e;return((e=c.value)==null?void 0:e.version)||{}}),u=B(()=>{var e;return((e=c.value)==null?void 0:e.history)||[]}),g=B(()=>l.value.filter(e=>e.id!==d.value.id)),I={ok:"草稿",submitted:"待审批",approved:"已审批",rejected:"已驳回",published:"已发布",archived:"已归档"},O=[{key:"ok",label:"草稿",icon:"clipboard"},{key:"submitted",label:"待审批",icon:"send"},{key:"approved",label:"已审批",icon:"checkCircle"},{key:"published",label:"已发布",icon:"shield"}],J=B(()=>{const e=d.value.status,i=O.findIndex(N=>N.key===e);return i<0?e==="archived"?3:0:i}),M=B(()=>{const e=d.value.status||"ok",i=r.isAdmin,N=[];return(e==="ok"||e==="rejected")&&N.push({key:"submit",label:"提交审批",icon:"send"}),e==="submitted"&&(N.push({key:"approve",label:"审批通过",icon:"check"},{key:"reject",label:"驳回",icon:"close",danger:!0}),i&&N.push({key:"publish",label:"直接发布",icon:"shield"})),e==="approved"&&N.push({key:"publish",label:"发布计划",icon:"shield"}),N});async function V(){const[e,i,N,de]=await Promise.all([K.planState(),K.versions(),K.users(),K.audits(50)]);c.value=e.data,l.value=i.data,m.value=N.data,T.value=de.data,await a.refreshPlanStatus()}async function q(e){const i=d.value.id;if(!i)return E("当前没有排产版本","error");if(!_.value){_.value=e;try{await a.planTransition(i,e,`${I[e]||e}（${r.role}）`),E(`版本 #${i} ${I[e]||e}成功`,"success"),await V()}catch(N){E(he(N),"error")}finally{_.value=""}}}async function G(){if(!z.value)return E("请选择要回滚到的版本","error");if(!k.value){k.value=!0;try{await a.planTransition(z.value,"rollback",`回滚至版本 #${z.value}`),E("回滚成功（已克隆为新版本）","success"),z.value=null,await V()}catch(e){E(he(e),"error")}finally{k.value=!1}}}async function le(){const e=b.value;if(!e.username||!e.password)return E("账号与口令必填","error");try{await K.createUser(e.username,e.password,e.full_name,e.role),E(`账号 ${e.username} 已创建`,"success"),b.value={username:"",password:"",full_name:"",role:"planner"},m.value=(await K.users()).data}catch(i){E(he(i),"error")}}const X={admin:"管理员",planner:"计划员",operator:"操作工",viewer:"访客"},Y=e=>e==="published"?"success":e==="submitted"?"warning":e==="approved"?"info":e==="rejected"?"error":"default",ae=e=>e==="admin"?"bad":e==="planner"?"info":"mute",ce=[{label:"管理员",value:"admin"},{label:"计划员",value:"planner"},{label:"操作工",value:"operator"},{label:"访客",value:"viewer"}],ge=e=>te("span",{style:{color:"var(--code)",fontWeight:"600"}},e),Ve=[{title:"账号",key:"username",width:130,render:e=>ge(e.username)},{title:"姓名",key:"full_name",render:e=>e.full_name||"—"},{title:"角色",key:"role",width:90,render:e=>te(ee,{type:be(ae(e.role)),size:"small",round:!0,bordered:!1},{default:()=>X[e.role]||e.role})},{title:"状态",key:"active",width:80,render:e=>te(ee,{type:be(e.active?"ok":"mute"),size:"small",round:!0,bordered:!1},{default:()=>e.active?"启用":"停用"})},{title:"最近登录",key:"last_login",render:e=>ie(e.last_login)}],We=[{title:"时间",key:"created_at",width:150,render:e=>ie(e.created_at)},{title:"操作人",key:"actor",width:120,render:e=>e.actor||"—"},{title:"角色",key:"role",width:90,render:e=>te(ee,{type:be("mute"),size:"small",round:!0,bordered:!1},{default:()=>X[e.role]||e.role})},{title:"动作",key:"action",width:140,render:e=>ge(e.action)},{title:"对象",key:"target",render:e=>e.target||"—"}];return tt(V),(e,i)=>{const N=zt,de=gt,W=ot,ue=nt,xe=st,Le=Tt,De=Ct,pe=it,ye=Me,ze=lt,me=Je,Oe=at;return s(),R(Oe,{vertical:"",size:16,class:"admin"},{default:y(()=>[v(pe,{bordered:!1,class:"card-wrapper"},{header:y(()=>[n("div",It,[i[5]||(i[5]=n("h2",null,"计划审批与发布",-1)),v(F(ee),{size:"small",bordered:!1,type:Y(d.value.status)},{default:y(()=>[A(P(I[d.value.status]||d.value.status||"未排产"),1)]),_:1},8,["type"])])]),default:y(()=>{var $,_e,ke,Se;return[n("div",Nt,[n("div",Pt,[v(de,{current:J.value,size:"small"},{default:y(()=>[(s(),h(D,null,fe(O,p=>v(N,{key:p.key,title:p.label},null,8,["title"])),64))]),_:1},8,["current"])]),n("div",Rt,[n("div",Bt,[i[6]||(i[6]=n("span",null,"当前版本",-1)),n("b",null,"#"+P(d.value.id||"-"),1)]),n("div",Et,[i[7]||(i[7]=n("span",null,"策略 / 求解器",-1)),n("b",null,P(d.value.strategy||"-")+" · "+P(d.value.solver||"-"),1)]),n("div",jt,[i[8]||(i[8]=n("span",null,"按期率",-1)),n("b",null,P(F(Ne)((_e=($=d.value.metrics)==null?void 0:$.kpis)==null?void 0:_e.on_time_rate)),1)]),n("div",Ft,[i[9]||(i[9]=n("span",null,"拖期",-1)),n("b",null,P(((Se=(ke=d.value.metrics)==null?void 0:ke.kpis)==null?void 0:Se.orders_late)??"-")+" 单",1)]),n("div",At,[i[10]||(i[10]=n("span",null,"耗时",-1)),n("b",null,P(F(pt)(d.value.solve_seconds,1))+"s",1)])]),n("div",Ut,[(s(!0),h(D,null,fe(M.value,p=>(s(),R(ue,{key:p.key,type:p.danger?"error":"primary",loading:_.value===p.key,disabled:!!_.value,onClick:Z=>q(p.key)},{icon:y(()=>[_.value!==p.key?(s(),R(W,{key:0,icon:p.icon,class:"text-14px"},null,8,["icon"])):L("",!0)]),default:y(()=>[A(" "+P(p.label),1)]),_:2},1032,["type","loading","disabled","onClick"]))),128)),M.value.length?L("",!0):(s(),h("span",Vt,[v(W,{icon:"info",class:"text-14px"}),i[11]||(i[11]=A("当前状态无可执行操作",-1))]))]),n("div",Wt,[v(xe,{value:z.value,"onUpdate:value":i[0]||(i[0]=p=>z.value=p),class:"rollback-select",clearable:"",placeholder:"选择要回滚到的历史版本…",options:g.value.map(p=>{var Z,we;return{label:`#${p.id} · ${F(ie)(p.created_at)} · ${p.strategy} · 按期率 ${F(Ne)((we=(Z=p.metrics)==null?void 0:Z.kpis)==null?void 0:we.on_time_rate)}`,value:p.id}})},null,8,["value","options"]),v(ue,{type:"error",loading:k.value,disabled:!z.value,onClick:G},{icon:y(()=>[k.value?L("",!0):(s(),R(W,{key:0,icon:"history",class:"text-14px"}))]),default:y(()=>[i[12]||(i[12]=A(" 回滚（克隆为新版本） ",-1))]),_:1},8,["loading","disabled"])]),u.value.length?(s(),h("div",Lt,[n("div",Dt,[v(W,{icon:"route",class:"text-13px"}),i[13]||(i[13]=A("审批轨迹",-1))]),v(De,{class:"tl"},{default:y(()=>[(s(!0),h(D,null,fe(u.value,(p,Z)=>(s(),R(Le,{key:Z,type:Y(p.status)},{header:y(()=>[n("div",Ot,[n("span",Mt,P(I[p.status]||p.status),1),n("span",Kt,[v(W,{icon:"user",class:"text-12px"}),A(P(p.actor),1)]),n("span",Jt,P(F(ie)(p.created_at)),1)])]),default:y(()=>[p.note?(s(),h("span",qt,P(p.note),1)):L("",!0)]),_:2},1032,["type"]))),128))]),_:1})])):L("",!0)])]}),_:1}),n("div",Gt,[F(r).isAdmin?(s(),R(pe,{key:0,bordered:!1,class:"card-wrapper"},{header:y(()=>[...i[14]||(i[14]=[n("div",{class:"pane-head"},[n("h2",null,"账号管理"),n("span",{class:"pane-sub"},"仅管理员可见")],-1)])]),default:y(()=>[v(ze,{columns:Ve,data:m.value,"row-key":$=>$.username,size:"small",bordered:!1},{empty:y(()=>[v(ye,{description:"暂无账号"})]),_:1},8,["data","row-key"]),n("div",Zt,[n("div",Ht,[v(W,{icon:"plus",class:"text-13px"}),i[15]||(i[15]=A("新建账号",-1))]),n("div",Qt,[n("div",Xt,[i[16]||(i[16]=n("label",null,"账号",-1)),v(me,{value:b.value.username,"onUpdate:value":i[1]||(i[1]=$=>b.value.username=$),size:"small",placeholder:"如 zhangsan"},null,8,["value"])]),n("div",Yt,[i[17]||(i[17]=n("label",null,"口令",-1)),v(me,{value:b.value.password,"onUpdate:value":i[2]||(i[2]=$=>b.value.password=$),type:"password",size:"small","show-password-on":"click",placeholder:"至少 8 位"},null,8,["value"])]),n("div",ei,[i[18]||(i[18]=n("label",null,"姓名",-1)),v(me,{value:b.value.full_name,"onUpdate:value":i[3]||(i[3]=$=>b.value.full_name=$),size:"small",placeholder:"张三"},null,8,["value"])]),n("div",ti,[i[19]||(i[19]=n("label",null,"角色",-1)),v(xe,{value:b.value.role,"onUpdate:value":i[4]||(i[4]=$=>b.value.role=$),size:"small",options:ce},null,8,["value"])])]),v(ue,{type:"primary",class:"create-btn",onClick:le},{icon:y(()=>[v(W,{icon:"plus",class:"text-14px"})]),default:y(()=>[i[20]||(i[20]=A(" 新建账号 ",-1))]),_:1})])]),_:1})):L("",!0),F(r).isAdmin?(s(),R(pe,{key:1,bordered:!1,class:"card-wrapper"},{header:y(()=>[...i[21]||(i[21]=[n("div",{class:"pane-head"},[n("h2",null,"审计流水"),n("span",{class:"pane-sub"},"最近 50 条")],-1)])]),default:y(()=>[v(ze,{columns:We,data:T.value,"row-key":$=>$.id,size:"small",bordered:!1,"max-height":420},{empty:y(()=>[v(ye,{description:"暂无审计记录"})]),_:1},8,["data","row-key"])]),_:1})):L("",!0)])]),_:1})}}}),hi=mt(ii,[["__scopeId","data-v-3b81d517"]]);export{hi as default};
