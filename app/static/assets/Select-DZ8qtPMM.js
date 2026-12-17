import{cc as Me,j as N,r as B,J as ot,d as ye,M as at,N as ke,ai as Oe,c3 as zt,b$ as Et,z as Ge,cB as wn,ct as xn,cu as wt,c7 as Ue,t as ae,h as St,aM as kn,w as _e,cC as vt,aw as Dt,c1 as Ee,o as u,e as M,n as I,ag as st,i as de,f as P,aj as gt,p as te,bM as Cn,x as Lt,c as T,b as U,l as se,a as ie,ap as xt,s as Nt,v as Ie,bR as kt,cv as Sn,aa as he,as as Rn,G as Tn,y as lt,u as qe,A as Rt,cD as Fn,B as ct,E as Se,bL as je,cj as zn,cy as Mn,cz as On,m as Vt,cl as In,a2 as Pn,ab as Tt,cE as Bn,ch as _n,af as ee,I as $n,cF as An,cG as En,a4 as Dn,am as ze,ae as Ln,ad as Nn,cH as Vn,cI as Wn,an as Kn,ar as Un,ao as Mt}from"./index-CPy2NHi9.js";import{d as Wt,i as jn,e as nt,j as Ft,k as Hn,b as rt,P as Gn,S as qn,u as Ct,B as Yn,a as Xn,g as Jn,V as Qn,c as Zn}from"./Tooltip-Del9Sej-.js";import{E as eo,f as to,b as no,h as He,T as mt,c as oo}from"./Dropdown-DlEw435B.js";function Ot(e){return e&-e}class Kt{constructor(n,o){this.l=n,this.min=o;const l=new Array(n+1);for(let i=0;i<n+1;++i)l[i]=0;this.ft=l}add(n,o){if(o===0)return;const{l,ft:i}=this;for(n+=1;n<=l;)i[n]+=o,n+=Ot(n)}get(n){return this.sum(n+1)-this.sum(n)}sum(n){if(n===void 0&&(n=this.l),n<=0)return 0;const{ft:o,min:l,l:i}=this;if(n>i)throw new Error("[FinweckTree.sum]: `i` is larger than length.");let c=n*l;for(;n>0;)c+=o[n],n-=Ot(n);return c}getBound(n){let o=0,l=this.l;for(;l>o;){const i=Math.floor((o+l)/2),c=this.sum(i);if(c>n){l=i;continue}else if(c<n){if(o===i)return this.sum(o+1)<=n?o+1:i;o=i}else return i}return o}}let tt;function lo(){return typeof document>"u"?!1:(tt===void 0&&("matchMedia"in window?tt=window.matchMedia("(pointer:coarse)").matches:tt=!1),tt)}let pt;function It(){return typeof document>"u"?1:(pt===void 0&&(pt="chrome"in window?window.devicePixelRatio:1),pt)}const Ut="VVirtualListXScroll";function ro({columnsRef:e,renderColRef:n,renderItemWithColsRef:o}){const l=B(0),i=B(0),c=N(()=>{const m=e.value;if(m.length===0)return null;const y=new Kt(m.length,0);return m.forEach((w,x)=>{y.add(x,w.width)}),y}),f=Me(()=>{const m=c.value;return m!==null?Math.max(m.getBound(i.value)-1,0):0}),r=m=>{const y=c.value;return y!==null?y.sum(m):0},v=Me(()=>{const m=c.value;return m!==null?Math.min(m.getBound(i.value+l.value)+1,e.value.length-1):0});return ot(Ut,{startIndexRef:f,endIndexRef:v,columnsRef:e,renderColRef:n,renderItemWithColsRef:o,getLeft:r}),{listWidthRef:l,scrollLeftRef:i}}const Pt=ye({name:"VirtualListRow",props:{index:{type:Number,required:!0},item:{type:Object,required:!0}},setup(){const{startIndexRef:e,endIndexRef:n,columnsRef:o,getLeft:l,renderColRef:i,renderItemWithColsRef:c}=at(Ut);return{startIndex:e,endIndex:n,columns:o,renderCol:i,renderItemWithCols:c,getLeft:l}},render(){const{startIndex:e,endIndex:n,columns:o,renderCol:l,renderItemWithCols:i,getLeft:c,item:f}=this;if(i!=null)return i({itemIndex:this.index,startColIndex:e,endColIndex:n,allColumns:o,item:f,getLeft:c});if(l!=null){const r=[];for(let v=e;v<=n;++v){const m=o[v];r.push(l({column:m,left:c(v),item:f}))}return r}return null}}),io=nt(".v-vl",{maxHeight:"inherit",height:"100%",overflow:"auto",minWidth:"1px"},[nt("&:not(.v-vl--show-scrollbar)",{scrollbarWidth:"none"},[nt("&::-webkit-scrollbar, &::-webkit-scrollbar-track-piece, &::-webkit-scrollbar-thumb",{width:0,height:0,display:"none"})])]),ao=ye({name:"VirtualList",inheritAttrs:!1,props:{showScrollbar:{type:Boolean,default:!0},columns:{type:Array,default:()=>[]},renderCol:Function,renderItemWithCols:Function,items:{type:Array,default:()=>[]},itemSize:{type:Number,required:!0},itemResizable:Boolean,itemsStyle:[String,Object],visibleItemsTag:{type:[String,Object],default:"div"},visibleItemsProps:Object,ignoreItemResize:Boolean,onScroll:Function,onWheel:Function,onResize:Function,defaultScrollKey:[Number,String],defaultScrollIndex:Number,keyField:{type:String,default:"key"},paddingTop:{type:[Number,String],default:0},paddingBottom:{type:[Number,String],default:0}},setup(e){const n=Et();io.mount({id:"vueuc/virtual-list",head:!0,anchorMetaName:Wt,ssr:n}),Ge(()=>{const{defaultScrollIndex:d,defaultScrollKey:k}=e;d!=null?E({index:d}):k!=null&&E({key:k})});let o=!1,l=!1;wn(()=>{if(o=!1,!l){l=!0;return}E({top:F.value,left:f.value})}),xn(()=>{o=!0,l||(l=!0)});const i=Me(()=>{if(e.renderCol==null&&e.renderItemWithCols==null||e.columns.length===0)return;let d=0;return e.columns.forEach(k=>{d+=k.width}),d}),c=N(()=>{const d=new Map,{keyField:k}=e;return e.items.forEach((j,D)=>{d.set(j[k],D)}),d}),{scrollLeftRef:f,listWidthRef:r}=ro({columnsRef:ae(e,"columns"),renderColRef:ae(e,"renderCol"),renderItemWithColsRef:ae(e,"renderItemWithCols")}),v=B(null),m=B(void 0),y=new Map,w=N(()=>{const{items:d,itemSize:k,keyField:j}=e,D=new Kt(d.length,k);return d.forEach((Z,Q)=>{const G=Z[j],ne=y.get(G);ne!==void 0&&D.add(Q,ne)}),D}),x=B(0),F=B(0),b=Me(()=>Math.max(w.value.getBound(F.value-wt(e.paddingTop))-1,0)),S=N(()=>{const{value:d}=m;if(d===void 0)return[];const{items:k,itemSize:j}=e,D=b.value,Z=Math.min(D+Math.ceil(d/j+1),k.length-1),Q=[];for(let G=D;G<=Z;++G)Q.push(k[G]);return Q}),E=(d,k)=>{if(typeof d=="number"){H(d,k,"auto");return}const{left:j,top:D,index:Z,key:Q,position:G,behavior:ne,debounce:J=!0}=d;if(j!==void 0||D!==void 0)H(j,D,ne);else if(Z!==void 0)_(Z,ne,J);else if(Q!==void 0){const ue=c.value.get(Q);ue!==void 0&&_(ue,ne,J)}else G==="bottom"?H(0,Number.MAX_SAFE_INTEGER,ne):G==="top"&&H(0,0,ne)};let z,C=null;function _(d,k,j){const D=v.value;if(D==null)return;const{value:Z}=w,Q=Z.sum(d)+wt(e.paddingTop);if(!j)D.scrollTo({left:0,top:Q,behavior:k});else{z=d,C!==null&&window.clearTimeout(C),C=window.setTimeout(()=>{z=void 0,C=null},16);const{scrollTop:G,offsetHeight:ne}=D;if(Q>G){const J=Z.get(d);Q+J<=G+ne||D.scrollTo({left:0,top:Q+J-ne,behavior:k})}else D.scrollTo({left:0,top:Q,behavior:k})}}function H(d,k,j){const D=v.value;D!=null&&D.scrollTo({left:d,top:k,behavior:j})}function q(d,k){var j,D,Z;if(o||e.ignoreItemResize||W(k.target))return;const{value:Q}=w,G=c.value.get(d),ne=Q.get(G),J=(Z=(D=(j=k.borderBoxSize)===null||j===void 0?void 0:j[0])===null||D===void 0?void 0:D.blockSize)!==null&&Z!==void 0?Z:k.contentRect.height;if(J===ne)return;J-e.itemSize===0?y.delete(d):y.set(d,J-e.itemSize);const be=J-ne;if(be===0)return;Q.add(G,be);const a=v.value;if(a!=null){if(z===void 0){const g=Q.sum(G);a.scrollTop>g&&a.scrollBy(0,be)}else if(G<z)a.scrollBy(0,be);else if(G===z){const g=Q.sum(G);J+g>a.scrollTop+a.offsetHeight&&a.scrollBy(0,be)}X()}x.value++}const V=!lo();let R=!1;function Y(d){var k;(k=e.onScroll)===null||k===void 0||k.call(e,d),(!V||!R)&&X()}function oe(d){var k;if((k=e.onWheel)===null||k===void 0||k.call(e,d),V){const j=v.value;if(j!=null){if(d.deltaX===0&&(j.scrollTop===0&&d.deltaY<=0||j.scrollTop+j.offsetHeight>=j.scrollHeight&&d.deltaY>=0))return;d.preventDefault(),j.scrollTop+=d.deltaY/It(),j.scrollLeft+=d.deltaX/It(),X(),R=!0,jn(()=>{R=!1})}}}function le(d){if(o||W(d.target))return;if(e.renderCol==null&&e.renderItemWithCols==null){if(d.contentRect.height===m.value)return}else if(d.contentRect.height===m.value&&d.contentRect.width===r.value)return;m.value=d.contentRect.height,r.value=d.contentRect.width;const{onResize:k}=e;k!==void 0&&k(d)}function X(){const{value:d}=v;d!=null&&(F.value=d.scrollTop,f.value=d.scrollLeft)}function W(d){let k=d;for(;k!==null;){if(k.style.display==="none")return!0;k=k.parentElement}return!1}return{listHeight:m,listStyle:{overflow:"auto"},keyToIndex:c,itemsStyle:N(()=>{const{itemResizable:d}=e,k=Ue(w.value.sum());return x.value,[e.itemsStyle,{boxSizing:"content-box",width:Ue(i.value),height:d?"":k,minHeight:d?k:"",paddingTop:Ue(e.paddingTop),paddingBottom:Ue(e.paddingBottom)}]}),visibleItemsStyle:N(()=>(x.value,{transform:`translateY(${Ue(w.value.sum(b.value))})`})),viewportItems:S,listElRef:v,itemsElRef:B(null),scrollTo:E,handleListResize:le,handleListScroll:Y,handleListWheel:oe,handleItemResize:q}},render(){const{itemResizable:e,keyField:n,keyToIndex:o,visibleItemsTag:l}=this;return ke(zt,{onResize:this.handleListResize},{default:()=>{var i,c;return ke("div",Oe(this.$attrs,{class:["v-vl",this.showScrollbar&&"v-vl--show-scrollbar"],onScroll:this.handleListScroll,onWheel:this.handleListWheel,ref:"listElRef"}),[this.items.length!==0?ke("div",{ref:"itemsElRef",class:"v-vl-items",style:this.itemsStyle},[ke(l,Object.assign({class:"v-vl-visible-items",style:this.visibleItemsStyle},this.visibleItemsProps),{default:()=>{const{renderCol:f,renderItemWithCols:r}=this;return this.viewportItems.map(v=>{const m=v[n],y=o.get(m),w=f!=null?ke(Pt,{index:y,item:v}):void 0,x=r!=null?ke(Pt,{index:y,item:v}):void 0,F=this.$slots.default({item:v,renderedCols:w,renderedItemWithCols:x,index:y})[0];return e?ke(zt,{key:m,onResize:b=>this.handleItemResize(m,b)},{default:()=>F}):(F.key=m,F)})}})]):(c=(i=this.$slots).empty)===null||c===void 0?void 0:c.call(i)])}})}}),Ce="v-hidden",so=nt("[v-hidden]",{display:"none!important"}),Bt=ye({name:"Overflow",props:{getCounter:Function,getTail:Function,updateCounter:Function,onUpdateCount:Function,onUpdateOverflow:Function},setup(e,{slots:n}){const o=B(null),l=B(null);function i(f){const{value:r}=o,{getCounter:v,getTail:m}=e;let y;if(v!==void 0?y=v():y=l.value,!r||!y)return;y.hasAttribute(Ce)&&y.removeAttribute(Ce);const{children:w}=r;if(f.showAllItemsBeforeCalculate)for(const _ of w)_.hasAttribute(Ce)&&_.removeAttribute(Ce);const x=r.offsetWidth,F=[],b=n.tail?m==null?void 0:m():null;let S=b?b.offsetWidth:0,E=!1;const z=r.children.length-(n.tail?1:0);for(let _=0;_<z-1;++_){if(_<0)continue;const H=w[_];if(E){H.hasAttribute(Ce)||H.setAttribute(Ce,"");continue}else H.hasAttribute(Ce)&&H.removeAttribute(Ce);const q=H.offsetWidth;if(S+=q,F[_]=q,S>x){const{updateCounter:V}=e;for(let R=_;R>=0;--R){const Y=z-1-R;V!==void 0?V(Y):y.textContent=`${Y}`;const oe=y.offsetWidth;if(S-=F[R],S+oe<=x||R===0){E=!0,_=R-1,b&&(_===-1?(b.style.maxWidth=`${x-oe}px`,b.style.boxSizing="border-box"):b.style.maxWidth="");const{onUpdateCount:le}=e;le&&le(Y);break}}}}const{onUpdateOverflow:C}=e;E?C!==void 0&&C(!0):(C!==void 0&&C(!1),y.setAttribute(Ce,""))}const c=Et();return so.mount({id:"vueuc/overflow",head:!0,anchorMetaName:Wt,ssr:c}),Ge(()=>i({showAllItemsBeforeCalculate:!1})),{selfRef:o,counterRef:l,sync:i}},render(){const{$slots:e}=this;return St(()=>this.sync({showAllItemsBeforeCalculate:!1})),ke("div",{class:"v-overflow",ref:"selfRef"},[kn(e,"default"),e.counter?e.counter():ke("span",{style:{display:"inline-block"},ref:"counterRef"}),e.tail?e.tail():null])}});function _t(e){switch(typeof e){case"string":return e||void 0;case"number":return String(e);default:return}}function jt(e,n){n&&(Ge(()=>{const{value:o}=e;o&&vt.registerHandler(o,n)}),_e(e,(o,l)=>{l&&vt.unregisterHandler(l)},{deep:!1}),Dt(()=>{const{value:o}=e;o&&vt.unregisterHandler(o)}))}var $t=ye({name:"NBaseSelectGroupHeader",props:{clsPrefix:{type:String,required:!0},tmNode:{type:Object,required:!0}},setup(){const{renderLabelRef:e,renderOptionRef:n,labelFieldRef:o,nodePropsRef:l}=at(Ft);return{labelField:o,nodeProps:l,renderLabel:e,renderOption:n}},render(){const{clsPrefix:e,renderLabel:n,renderOption:o,nodeProps:l,tmNode:{rawNode:i}}=this,c=l==null?void 0:l(i),f=n?n(i,!1):Ee(i[this.labelField],i,!1),r=(u(),M("div",Oe(c,{class:[`${e}-base-select-group-header`,c==null?void 0:c.class]}),[I(()=>f)],16));return i.render?i.render({node:r,option:i}):o?o({node:r,option:i,selected:!1}):r}}),co=ye({name:"Checkmark",render(){return(()=>{const e=st("3c84eac8ae4e1f96");return e[0]||(e[0]=de("svg",{xmlns:"http://www.w3.org/2000/svg",viewBox:"0 0 16 16"},[de("g",{fill:"none"},[de("path",{d:"M14.046 3.486a.75.75 0 0 1-.032 1.06l-7.93 7.474a.85.85 0 0 1-1.188-.022l-2.68-2.72a.75.75 0 1 1 1.068-1.053l2.234 2.267l7.468-7.038a.75.75 0 0 1 1.06.032z",fill:"currentColor"})])],-1))})()}});const uo=["onClick","onMouseenter","onMousemove"];function fo(e,n){return u(),te(Lt,{name:"fade-in-scale-up-transition"},{default:()=>e?(u(),te(Cn,{key:1,clsPrefix:n,class:P(`${n}-base-select-option__check`)},{default:()=>ke(co)},1032,["clsPrefix","class"])):null},1024)}var At=ye({name:"NBaseSelectOption",props:{clsPrefix:{type:String,required:!0},tmNode:{type:Object,required:!0}},setup(e){const{valueRef:n,pendingTmNodeRef:o,multipleRef:l,valueSetRef:i,renderLabelRef:c,renderOptionRef:f,labelFieldRef:r,valueFieldRef:v,showCheckmarkRef:m,nodePropsRef:y,handleOptionClick:w,handleOptionMouseEnter:x}=at(Ft),F=Me(()=>{const{value:z}=o;return z?e.tmNode.key===z.key:!1});function b(z){const{tmNode:C}=e;C.disabled||w(z,C)}function S(z){const{tmNode:C}=e;C.disabled||x(z,C)}function E(z){const{tmNode:C}=e,{value:_}=F;C.disabled||_||x(z,C)}return{multiple:l,isGrouped:Me(()=>{const{tmNode:z}=e,{parent:C}=z;return C&&C.rawNode.type==="group"}),showCheckmark:m,nodeProps:y,isPending:F,isSelected:Me(()=>{const{value:z}=n,{value:C}=l;if(z===null)return!1;const _=e.tmNode.rawNode[v.value];if(C){const{value:H}=i;return H.has(_)}else return z===_}),labelField:r,renderLabel:c,renderOption:f,handleMouseMove:E,handleMouseEnter:S,handleClick:b}},render(){const{clsPrefix:e,tmNode:{rawNode:n},isSelected:o,isPending:l,isGrouped:i,showCheckmark:c,nodeProps:f,renderOption:r,renderLabel:v,handleClick:m,handleMouseEnter:y,handleMouseMove:w}=this,x=fo(o,e),F=v?[v(n,o),c&&x]:[Ee(n[this.labelField],n,o),c&&x],b=f==null?void 0:f(n),S=(u(),M("div",Oe(b,{class:[`${e}-base-select-option`,n.class,b==null?void 0:b.class,{[`${e}-base-select-option--disabled`]:n.disabled,[`${e}-base-select-option--selected`]:o,[`${e}-base-select-option--grouped`]:i,[`${e}-base-select-option--pending`]:l,[`${e}-base-select-option--show-checkmark`]:c}],style:[(b==null?void 0:b.style)||"",n.style||""],onClick:gt([m,b==null?void 0:b.onClick]),onMouseenter:gt([y,b==null?void 0:b.onMouseenter]),onMousemove:gt([w,b==null?void 0:b.onMousemove])}),[de("div",{class:P(`${e}-base-select-option__content`)},[I(()=>F)],2)],16,uo));return n.render?n.render({node:S,option:n,selected:o}):r?r({node:S,option:n,selected:o}):S}}),ho=T("base-select-menu",`
 line-height: 1.5;
 outline: none;
 z-index: 0;
 position: relative;
 border-radius: var(--n-border-radius);
 transition:
 background-color .3s var(--n-bezier),
 box-shadow .3s var(--n-bezier);
 background-color: var(--n-color);
`,[T("scrollbar",`
 max-height: var(--n-height);
 `),T("virtual-list",`
 max-height: var(--n-height);
 `),T("base-select-option",`
 min-height: var(--n-option-height);
 font-size: var(--n-option-font-size);
 display: flex;
 align-items: center;
 `,[U("content",`
 z-index: 1;
 white-space: nowrap;
 text-overflow: ellipsis;
 overflow: hidden;
 `)]),T("base-select-group-header",`
 min-height: var(--n-option-height);
 font-size: .93em;
 display: flex;
 align-items: center;
 `),T("base-select-menu-option-wrapper",`
 position: relative;
 width: 100%;
 `),U("loading, empty",`
 display: flex;
 padding: 12px 32px;
 flex: 1;
 justify-content: center;
 `),U("loading",`
 color: var(--n-loading-color);
 font-size: var(--n-loading-size);
 `),U("header",`
 padding: 8px var(--n-option-padding-left);
 font-size: var(--n-option-font-size);
 transition: 
 color .3s var(--n-bezier),
 border-color .3s var(--n-bezier);
 border-bottom: 1px solid var(--n-action-divider-color);
 color: var(--n-action-text-color);
 `),U("action",`
 padding: 8px var(--n-option-padding-left);
 font-size: var(--n-option-font-size);
 transition: 
 color .3s var(--n-bezier),
 border-color .3s var(--n-bezier);
 border-top: 1px solid var(--n-action-divider-color);
 color: var(--n-action-text-color);
 `),T("base-select-group-header",`
 position: relative;
 cursor: default;
 padding: var(--n-option-padding);
 color: var(--n-group-header-text-color);
 `),T("base-select-option",`
 cursor: pointer;
 position: relative;
 padding: var(--n-option-padding);
 transition:
 color .3s var(--n-bezier),
 opacity .3s var(--n-bezier);
 box-sizing: border-box;
 color: var(--n-option-text-color);
 opacity: 1;
 `,[se("show-checkmark",`
 padding-right: calc(var(--n-option-padding-right) + 20px);
 `),ie("&::before",`
 content: "";
 position: absolute;
 left: 4px;
 right: 4px;
 top: 0;
 bottom: 0;
 border-radius: var(--n-border-radius);
 transition: background-color .3s var(--n-bezier);
 `),ie("&:active",`
 color: var(--n-option-text-color-pressed);
 `),se("grouped",`
 padding-left: calc(var(--n-option-padding-left) * 1.5);
 `),se("pending",[ie("&::before",`
 background-color: var(--n-option-color-pending);
 `)]),se("selected",`
 color: var(--n-option-text-color-active);
 `,[ie("&::before",`
 background-color: var(--n-option-color-active);
 `),se("pending",[ie("&::before",`
 background-color: var(--n-option-color-active-pending);
 `)])]),se("disabled",`
 cursor: not-allowed;
 `,[xt("selected",`
 color: var(--n-option-text-color-disabled);
 `),se("selected",`
 opacity: var(--n-option-opacity-disabled);
 `)]),U("check",`
 font-size: 16px;
 position: absolute;
 right: calc(var(--n-option-padding-right) - 4px);
 top: calc(50% - 7px);
 color: var(--n-option-check-color);
 transition: color .3s var(--n-bezier);
 `,[Nt({enterScale:"0.5"})])])]);const bo=["tabindex","onFocusin","onFocusout","onKeyup","onKeydown","onMousedown","onMouseenter","onMouseleave"];var vo=ye({name:"InternalSelectMenu",props:{...Ie.props,clsPrefix:{type:String,required:!0},scrollable:{type:Boolean,default:!0},treeMate:{type:Object,required:!0},multiple:Boolean,size:{type:String,default:"medium"},value:{type:[String,Number,Array],default:null},autoPending:Boolean,virtualScroll:{type:Boolean,default:!0},show:{type:Boolean,default:!0},labelField:{type:String,default:"label"},valueField:{type:String,default:"value"},loading:Boolean,focusable:Boolean,renderLabel:Function,renderOption:Function,nodeProps:Function,showCheckmark:{type:Boolean,default:!0},onMousedown:Function,onScroll:Function,onFocus:Function,onBlur:Function,onKeyup:Function,onKeydown:Function,onTabOut:Function,onMouseenter:Function,onMouseleave:Function,onResize:Function,resetMenuOnOptionsChange:{type:Boolean,default:!0},inlineThemeDisabled:Boolean,scrollbarProps:Object,onToggle:Function},setup(e){const{mergedClsPrefixRef:n,mergedRtlRef:o,mergedComponentPropsRef:l}=qe(e),i=Rt("InternalSelectMenu",o,n),c=Ie("InternalSelectMenu","-internal-select-menu",ho,Fn,e,ae(e,"clsPrefix")),f=B(null),r=B(null),v=B(null),m=N(()=>e.treeMate.getFlattenedNodes()),y=N(()=>no(m.value)),w=B(null);function x(){const{treeMate:a}=e;let g=null;const{value:re}=e;re===null?g=a.getFirstAvailableNode():(e.multiple?g=a.getNode((re||[])[(re||[]).length-1]):g=a.getNode(re),(!g||g.disabled)&&(g=a.getFirstAvailableNode())),D(g||null)}function F(){const{value:a}=w;a&&!e.treeMate.getNode(a.key)&&(w.value=null)}let b;_e(()=>e.show,a=>{a?b=_e(()=>e.treeMate,()=>{e.resetMenuOnOptionsChange?(e.autoPending?x():F(),St(Z)):F()},{immediate:!0}):b==null||b()},{immediate:!0}),Dt(()=>{b==null||b()});const S=N(()=>wt(c.value.self[Se("optionHeight",e.size)])),E=N(()=>je(c.value.self[Se("padding",e.size)])),z=N(()=>e.multiple&&Array.isArray(e.value)?new Set(e.value):new Set),C=N(()=>{const a=m.value;return a&&a.length===0}),_=N(()=>{var a,g;return(g=(a=l==null?void 0:l.value)==null?void 0:a.Select)==null?void 0:g.renderEmpty});function H(a){const{onToggle:g}=e;g&&g(a)}function q(a){const{onScroll:g}=e;g&&g(a)}function V(a){var g;(g=v.value)==null||g.sync(),q(a)}function R(){var a;(a=v.value)==null||a.sync()}function Y(){const{value:a}=w;return a||null}function oe(a,g){g.disabled||D(g,!1)}function le(a,g){g.disabled||H(g)}function X(a){var g;He(a,"action")||(g=e.onKeyup)==null||g.call(e,a)}function W(a){var g;He(a,"action")||(g=e.onKeydown)==null||g.call(e,a)}function d(a){var g;(g=e.onMousedown)==null||g.call(e,a),!e.focusable&&a.preventDefault()}function k(){const{value:a}=w;a&&D(a.getNext({loop:!0}),!0)}function j(){const{value:a}=w;a&&D(a.getPrev({loop:!0}),!0)}function D(a,g=!1){w.value=a,g&&Z()}function Z(){var re,ge;const a=w.value;if(!a)return;const g=y.value(a.key);g!==null&&(e.virtualScroll?(re=r.value)==null||re.scrollTo({index:g}):(ge=v.value)==null||ge.scrollTo({index:g,elSize:S.value}))}function Q(a){var g,re;(g=f.value)!=null&&g.contains(a.target)&&((re=e.onFocus)==null||re.call(e,a))}function G(a){var g,re;(g=f.value)!=null&&g.contains(a.relatedTarget)||(re=e.onBlur)==null||re.call(e,a)}ot(Ft,{handleOptionMouseEnter:oe,handleOptionClick:le,valueSetRef:z,pendingTmNodeRef:w,nodePropsRef:ae(e,"nodeProps"),showCheckmarkRef:ae(e,"showCheckmark"),multipleRef:ae(e,"multiple"),valueRef:ae(e,"value"),renderLabelRef:ae(e,"renderLabel"),renderOptionRef:ae(e,"renderOption"),labelFieldRef:ae(e,"labelField"),valueFieldRef:ae(e,"valueField")}),ot(Hn,f),Ge(()=>{const{value:a}=v;a&&a.sync()});const ne=N(()=>{const{size:a}=e,{common:{cubicBezierEaseInOut:g},self:{height:re,borderRadius:ge,color:Re,groupHeaderTextColor:me,actionDividerColor:ve,optionTextColorPressed:Te,optionTextColor:we,optionTextColorDisabled:De,optionTextColorActive:Le,optionOpacityDisabled:Ne,optionCheckColor:Pe,actionTextColor:Be,optionColorPending:Ve,optionColorActive:We,loadingColor:Ke,loadingSize:$e,optionColorActivePending:Ae,[Se("optionFontSize",a)]:pe,[Se("optionHeight",a)]:s,[Se("optionPadding",a)]:p}}=c.value;return{"--n-height":re,"--n-action-divider-color":ve,"--n-action-text-color":Be,"--n-bezier":g,"--n-border-radius":ge,"--n-color":Re,"--n-option-font-size":pe,"--n-group-header-text-color":me,"--n-option-check-color":Pe,"--n-option-color-pending":Ve,"--n-option-color-active":We,"--n-option-color-active-pending":Ae,"--n-option-height":s,"--n-option-opacity-disabled":Ne,"--n-option-text-color":we,"--n-option-text-color-active":Le,"--n-option-text-color-disabled":De,"--n-option-text-color-pressed":Te,"--n-option-padding":p,"--n-option-padding-left":je(p,"left"),"--n-option-padding-right":je(p,"right"),"--n-loading-color":Ke,"--n-loading-size":$e}}),{inlineThemeDisabled:J}=e,ue=J?ct("internal-select-menu",N(()=>e.size[0]),ne,e):void 0,be={selfRef:f,next:k,prev:j,getPendingTmNode:Y};return jt(f,e.onResize),{mergedTheme:c,mergedClsPrefix:n,rtlEnabled:i,virtualListRef:r,scrollbarRef:v,itemSize:S,padding:E,flattenedNodes:m,empty:C,mergedRenderEmpty:_,virtualListContainer(){const{value:a}=r;return a==null?void 0:a.listElRef},virtualListContent(){const{value:a}=r;return a==null?void 0:a.itemsElRef},doScroll:q,handleFocusin:Q,handleFocusout:G,handleKeyUp:X,handleKeyDown:W,handleMouseDown:d,handleVirtualListResize:R,handleVirtualListScroll:V,cssVars:J?void 0:ne,themeClass:ue==null?void 0:ue.themeClass,onRender:ue==null?void 0:ue.onRender,...be}},render(){const{$slots:e,virtualScroll:n,clsPrefix:o,mergedTheme:l,themeClass:i,onRender:c}=this;return c==null||c(),u(),M("div",{ref:"selfRef",tabindex:this.focusable?0:-1,class:P([`${o}-base-select-menu`,`${o}-base-select-menu--${this.size}-size`,this.rtlEnabled&&`${o}-base-select-menu--rtl`,i,this.multiple&&`${o}-base-select-menu--multiple`]),style:lt(this.cssVars),onFocusin:this.handleFocusin,onFocusout:this.handleFocusout,onKeyup:this.handleKeyUp,onKeydown:this.handleKeyDown,onMousedown:this.handleMouseDown,onMouseenter:this.onMouseenter,onMouseleave:this.onMouseleave},[I(()=>kt(e.header,f=>f&&(u(),M("div",{class:P(`${o}-base-select-menu__header`),"data-header":!0,key:"header"},[I(()=>f)],2)))),this.loading?(u(),M("div",{key:0,class:P(`${o}-base-select-menu__loading`)},[(u(),te(Sn,{clsPrefix:o,strokeWidth:20},null,8,["clsPrefix"]))],2)):(u(),M(he,{key:1},[this.empty?(u(),M("div",{key:1,class:P(`${o}-base-select-menu__empty`),"data-empty":!0},[I(()=>Tn(e.empty,()=>{var f;return[((f=this.mergedRenderEmpty)==null?void 0:f.call(this))||(u(),te(eo,{theme:l.peers.Empty,themeOverrides:l.peerOverrides.Empty,size:this.size},null,8,["theme","themeOverrides","size"]))]}))],2)):(u(),te(Rn,Oe({key:0,ref:"scrollbarRef",theme:l.peers.Scrollbar,themeOverrides:l.peerOverrides.Scrollbar,scrollable:this.scrollable,container:n?this.virtualListContainer:void 0,content:n?this.virtualListContent:void 0,onScroll:n?void 0:this.doScroll},this.scrollbarProps),{default:()=>n?(u(),te(ao,{key:1,ref:"virtualListRef",class:P(`${o}-virtual-list`),items:this.flattenedNodes,itemSize:this.itemSize,showScrollbar:!1,paddingTop:this.padding.top,paddingBottom:this.padding.bottom,onResize:this.handleVirtualListResize,onScroll:this.handleVirtualListScroll,itemResizable:!0},{default:({item:f})=>f.isGroup?(u(),te($t,{key:f.key,clsPrefix:o,tmNode:f},null,8,["clsPrefix","tmNode"])):f.ignored?null:(u(),te(At,{clsPrefix:o,key:f.key,tmNode:f},null,8,["clsPrefix","tmNode"]))},1032,["class","items","itemSize","paddingTop","paddingBottom","onResize","onScroll"])):(u(),M("div",{key:4,class:P(`${o}-base-select-menu-option-wrapper`),style:lt({paddingTop:this.padding.top,paddingBottom:this.padding.bottom})},[I(()=>this.flattenedNodes.map(f=>f.isGroup?(u(),te($t,{key:f.key,clsPrefix:o,tmNode:f},null,8,["clsPrefix","tmNode"])):(u(),te(At,{clsPrefix:o,key:f.key,tmNode:f},null,8,["clsPrefix","tmNode"]))))],6))},1040,["theme","themeOverrides","scrollable","container","content","onScroll"]))],64)),I(()=>kt(e.action,f=>f&&[(u(),M("div",{class:P(`${o}-base-select-menu__action`),"data-action":!0,key:"action"},[I(()=>f)],2)),(u(),te(to,{onFocus:this.onTabOut,key:"focus-detector"},null,8,["onFocus"]))]))],46,bo)}});function it(e){return e.type==="group"}function Ht(e){return e.type==="ignored"}function yt(e,n){try{return!!(1+n.toString().toLowerCase().indexOf(e.trim().toLowerCase()))}catch{return!1}}function go(e,n){return{getIsGroup:it,getIgnored:Ht,getKey(o){return it(o)?o.name||o.key||"key-required":o[e]},getChildren(o){return o[n]}}}function mo(e,n,o,l){if(!n)return e;function i(c){if(!Array.isArray(c))return[];const f=[];for(const r of c)if(it(r)){const v=i(r[l]);v.length&&f.push(Object.assign({},r,{[l]:v}))}else{if(Ht(r))continue;n(o,r)&&f.push(r)}return f}return i(e)}function po(e,n,o){const l=new Map;return e.forEach(i=>{it(i)?i[o].forEach(c=>{l.set(c[n],c)}):l.set(i[n],i)}),l}var yo=()=>(()=>{const e=st("75be776d8875fa17");return e[0]||(e[0]=de("svg",{viewBox:"0 0 64 64",class:"check-icon"},[de("path",{d:"M50.42,16.76L22.34,39.45l-8.1-11.46c-1.12-1.58-3.3-1.96-4.88-0.84c-1.58,1.12-1.95,3.3-0.84,4.88l10.26,14.51  c0.56,0.79,1.42,1.31,2.38,1.45c0.16,0.02,0.32,0.03,0.48,0.03c0.8,0,1.57-0.27,2.2-0.78l30.99-25.03c1.5-1.21,1.74-3.42,0.52-4.92  C54.13,15.78,51.93,15.55,50.42,16.76z"})],-1))})(),wo=()=>(()=>{const e=st("c6eed899356c8404");return e[0]||(e[0]=de("svg",{viewBox:"0 0 100 100",class:"line-icon"},[de("path",{d:"M80.2,55.5H21.4c-2.8,0-5.1-2.5-5.1-5.5l0,0c0-3,2.3-5.5,5.1-5.5h58.7c2.8,0,5.1,2.5,5.1,5.5l0,0C85.2,53.1,82.9,55.5,80.2,55.5z"})],-1))})(),xo=ie([T("checkbox",`
 font-size: var(--n-font-size);
 outline: none;
 cursor: pointer;
 display: inline-flex;
 flex-wrap: nowrap;
 align-items: flex-start;
 word-break: break-word;
 line-height: var(--n-size);
 --n-merged-color-table: var(--n-color-table);
 `,[se("show-label","line-height: var(--n-label-line-height);"),ie("&:hover",[T("checkbox-box",[U("border","border: var(--n-border-checked);")])]),ie("&:focus:not(:active)",[T("checkbox-box",[U("border",`
 border: var(--n-border-focus);
 box-shadow: var(--n-box-shadow-focus);
 `)])]),se("inside-table",[T("checkbox-box",`
 background-color: var(--n-merged-color-table);
 `)]),se("checked",[T("checkbox-box",`
 background-color: var(--n-color-checked);
 `,[T("checkbox-icon",[ie(".check-icon",`
 opacity: 1;
 transform: scale(1);
 `)])])]),se("indeterminate",[T("checkbox-box",[T("checkbox-icon",[ie(".check-icon",`
 opacity: 0;
 transform: scale(.5);
 `),ie(".line-icon",`
 opacity: 1;
 transform: scale(1);
 `)])])]),se("checked, indeterminate",[ie("&:focus:not(:active)",[T("checkbox-box",[U("border",`
 border: var(--n-border-checked);
 box-shadow: var(--n-box-shadow-focus);
 `)])]),T("checkbox-box",`
 background-color: var(--n-color-checked);
 border-left: 0;
 border-top: 0;
 `,[U("border",{border:"var(--n-border-checked)"})])]),se("disabled",{cursor:"not-allowed"},[se("checked",[T("checkbox-box",`
 background-color: var(--n-color-disabled-checked);
 `,[U("border",{border:"var(--n-border-disabled-checked)"}),T("checkbox-icon",[ie(".check-icon, .line-icon",{fill:"var(--n-check-mark-color-disabled-checked)"})])])]),T("checkbox-box",`
 background-color: var(--n-color-disabled);
 `,[U("border",`
 border: var(--n-border-disabled);
 `),T("checkbox-icon",[ie(".check-icon, .line-icon",`
 fill: var(--n-check-mark-color-disabled);
 `)])]),U("label",`
 color: var(--n-text-color-disabled);
 `)]),T("checkbox-box-wrapper",`
 position: relative;
 width: var(--n-size);
 flex-shrink: 0;
 flex-grow: 0;
 user-select: none;
 -webkit-user-select: none;
 `),T("checkbox-box",`
 position: absolute;
 left: 0;
 top: 50%;
 transform: translateY(-50%);
 height: var(--n-size);
 width: var(--n-size);
 display: inline-block;
 box-sizing: border-box;
 border-radius: var(--n-border-radius);
 background-color: var(--n-color);
 transition: background-color 0.3s var(--n-bezier);
 `,[U("border",`
 transition:
 border-color .3s var(--n-bezier),
 box-shadow .3s var(--n-bezier);
 border-radius: inherit;
 position: absolute;
 left: 0;
 right: 0;
 top: 0;
 bottom: 0;
 border: var(--n-border);
 `),T("checkbox-icon",`
 display: flex;
 align-items: center;
 justify-content: center;
 position: absolute;
 left: 1px;
 right: 1px;
 top: 1px;
 bottom: 1px;
 `,[ie(".check-icon, .line-icon",`
 width: 100%;
 fill: var(--n-check-mark-color);
 opacity: 0;
 transform: scale(0.5);
 transform-origin: center;
 transition:
 fill 0.3s var(--n-bezier),
 transform 0.3s var(--n-bezier),
 opacity 0.3s var(--n-bezier),
 border-color 0.3s var(--n-bezier);
 `),zn({left:"1px",top:"1px"})])]),U("label",`
 color: var(--n-text-color);
 transition: color .3s var(--n-bezier);
 user-select: none;
 -webkit-user-select: none;
 padding: var(--n-label-padding);
 font-weight: var(--n-label-font-weight);
 `,[ie("&:empty",{display:"none"})])]),Mn(T("checkbox",`
 --n-merged-color-table: var(--n-color-table-modal);
 `)),On(T("checkbox",`
 --n-merged-color-table: var(--n-color-table-popover);
 `))]);const ko=["id"],Co=["tabindex","aria-checked","aria-labelledby","onKeyup","onKeydown","onClick"],So={...Ie.props,size:String,checked:{type:[Boolean,String,Number],default:void 0},defaultChecked:{type:[Boolean,String,Number],default:!1},value:[String,Number],disabled:{type:Boolean,default:void 0},indeterminate:Boolean,label:String,focusable:{type:Boolean,default:!0},checkedValue:{type:[Boolean,String,Number],default:!0},uncheckedValue:{type:[Boolean,String,Number],default:!1},"onUpdate:checked":[Function,Array],onUpdateChecked:[Function,Array],privateInsideTable:Boolean,onChange:[Function,Array]};var Ro=ye({name:"Checkbox",props:So,setup(e){const n=at(Gt,null),o=B(null),{mergedClsPrefixRef:l,inlineThemeDisabled:i,mergedRtlRef:c,mergedComponentPropsRef:f}=qe(e),r=B(e.defaultChecked),v=ae(e,"checked"),m=rt(v,r),y=Me(()=>{if(n){const R=n.valueSetRef.value;return R&&e.value!==void 0?R.has(e.value):!1}else return m.value===e.checkedValue}),w=Tt(e,{mergedSize(R){var le,X;const{size:Y}=e;if(Y!==void 0)return Y;if(n){const{value:W}=n.mergedSizeRef;if(W!==void 0)return W}if(R){const{mergedSize:W}=R;if(W!==void 0)return W.value}const oe=(X=(le=f==null?void 0:f.value)==null?void 0:le.Checkbox)==null?void 0:X.size;return oe||"medium"},mergedDisabled(R){const{disabled:Y}=e;if(Y!==void 0)return Y;if(n){if(n.disabledRef.value)return!0;const{maxRef:{value:oe},checkedCountRef:le}=n;if(oe!==void 0&&le.value>=oe&&!y.value)return!0;const{minRef:{value:X}}=n;if(X!==void 0&&le.value<=X&&y.value)return!0}return R?R.disabled.value:!1}}),{mergedDisabledRef:x,mergedSizeRef:F}=w,b=Ie("Checkbox","-checkbox",xo,Bn,e,l);function S(R){if(n&&e.value!==void 0)n.toggleCheckbox(!y.value,e.value);else{const{onChange:Y,"onUpdate:checked":oe,onUpdateChecked:le}=e,{nTriggerFormInput:X,nTriggerFormChange:W}=w,d=y.value?e.uncheckedValue:e.checkedValue;oe&&ee(oe,d,R),le&&ee(le,d,R),Y&&ee(Y,d,R),X(),W(),r.value=d}}function E(R){x.value||S(R)}function z(R){if(!x.value)switch(R.key){case" ":case"Enter":S(R)}}function C(R){switch(R.key){case" ":R.preventDefault()}}const _={focus:()=>{var R;(R=o.value)==null||R.focus()},blur:()=>{var R;(R=o.value)==null||R.blur()}},H=Rt("Checkbox",c,l),q=N(()=>{const{value:R}=F,{common:{cubicBezierEaseInOut:Y},self:{borderRadius:oe,color:le,colorChecked:X,colorDisabled:W,colorTableHeader:d,colorTableHeaderModal:k,colorTableHeaderPopover:j,checkMarkColor:D,checkMarkColorDisabled:Z,border:Q,borderFocus:G,borderDisabled:ne,borderChecked:J,boxShadowFocus:ue,textColor:be,textColorDisabled:a,checkMarkColorDisabledChecked:g,colorDisabledChecked:re,borderDisabledChecked:ge,labelPadding:Re,labelLineHeight:me,labelFontWeight:ve,[Se("fontSize",R)]:Te,[Se("size",R)]:we}}=b.value;return{"--n-label-line-height":me,"--n-label-font-weight":ve,"--n-size":we,"--n-bezier":Y,"--n-border-radius":oe,"--n-border":Q,"--n-border-checked":J,"--n-border-focus":G,"--n-border-disabled":ne,"--n-border-disabled-checked":ge,"--n-box-shadow-focus":ue,"--n-color":le,"--n-color-checked":X,"--n-color-table":d,"--n-color-table-modal":k,"--n-color-table-popover":j,"--n-color-disabled":W,"--n-color-disabled-checked":re,"--n-text-color":be,"--n-text-color-disabled":a,"--n-check-mark-color":D,"--n-check-mark-color-disabled":Z,"--n-check-mark-color-disabled-checked":g,"--n-font-size":Te,"--n-label-padding":Re}}),V=i?ct("checkbox",N(()=>F.value[0]),q,e):void 0;return Object.assign(w,_,{rtlEnabled:H,selfRef:o,mergedClsPrefix:l,mergedDisabled:x,renderedChecked:y,mergedTheme:b,labelId:_n(),handleClick:E,handleKeyUp:z,handleKeyDown:C,cssVars:i?void 0:q,themeClass:V==null?void 0:V.themeClass,onRender:V==null?void 0:V.onRender})},render(){var b;const{$slots:e,renderedChecked:n,mergedDisabled:o,indeterminate:l,privateInsideTable:i,cssVars:c,labelId:f,label:r,mergedClsPrefix:v,focusable:m,handleKeyUp:y,handleKeyDown:w,handleClick:x}=this;(b=this.onRender)==null||b.call(this);const F=kt(e.default,S=>r||S?(u(),M("span",{key:1,class:P(`${v}-checkbox__label`),id:f},[I(()=>r||S)],10,ko)):null);return(()=>{const S=st("70be6e74cd27cb50");return u(),M("div",{ref:"selfRef",class:P([`${v}-checkbox`,this.themeClass,this.rtlEnabled&&`${v}-checkbox--rtl`,n&&`${v}-checkbox--checked`,o&&`${v}-checkbox--disabled`,l&&`${v}-checkbox--indeterminate`,i&&`${v}-checkbox--inside-table`,F&&`${v}-checkbox--show-label`]),tabindex:o||!m?void 0:0,role:"checkbox","aria-checked":l?"mixed":n,"aria-labelledby":f,style:lt(c),onKeyup:y,onKeydown:w,onClick:x,onMousedown:S[0]||(S[0]=()=>{Pn("selectstart",window,E=>{E.preventDefault()},{once:!0})})},[de("div",{class:P(`${v}-checkbox-box-wrapper`)},[S[1]||(S[1]=I(" ",-1)),de("div",{class:P(`${v}-checkbox-box`)},[Vt(In,null,{default:()=>this.indeterminate?(u(),M("div",{key:"indeterminate",class:P(`${v}-checkbox-icon`)},[I(()=>wo())],2)):(u(),M("div",{key:"check",class:P(`${v}-checkbox-icon`)},[I(()=>yo())],2))},1024),de("div",{class:P(`${v}-checkbox-box__border`)},null,2)],2)],2),I(()=>F)],46,Co)})()}});const Gt=$n("n-checkbox-group"),To={min:Number,max:Number,size:String,options:Array,labelField:{type:String,default:"label"},valueField:{type:String,default:"value"},value:Array,defaultValue:{type:Array,default:null},disabled:{type:Boolean,default:void 0},"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onChange:[Function,Array]};var No=ye({name:"CheckboxGroup",props:To,setup(e){const{mergedClsPrefixRef:n}=qe(e),o=Tt(e),{mergedSizeRef:l,mergedDisabledRef:i}=o,c=B(e.defaultValue),f=N(()=>e.value),r=rt(f,c),v=N(()=>{var w;return((w=r.value)==null?void 0:w.length)||0}),m=N(()=>Array.isArray(r.value)?new Set(r.value):new Set);function y(w,x){const{nTriggerFormInput:F,nTriggerFormChange:b}=o,{onChange:S,"onUpdate:value":E,onUpdateValue:z}=e;if(Array.isArray(r.value)){const C=Array.from(r.value),_=C.findIndex(H=>H===x);w?~_||(C.push(x),z&&ee(z,C,{actionType:"check",value:x}),E&&ee(E,C,{actionType:"check",value:x}),F(),b(),c.value=C,S&&ee(S,C)):~_&&(C.splice(_,1),z&&ee(z,C,{actionType:"uncheck",value:x}),E&&ee(E,C,{actionType:"uncheck",value:x}),S&&ee(S,C),c.value=C,F(),b())}else w?(z&&ee(z,[x],{actionType:"check",value:x}),E&&ee(E,[x],{actionType:"check",value:x}),S&&ee(S,[x]),c.value=[x],F(),b()):(z&&ee(z,[],{actionType:"uncheck",value:x}),E&&ee(E,[],{actionType:"uncheck",value:x}),S&&ee(S,[]),c.value=[],F(),b())}return ot(Gt,{checkedCountRef:v,maxRef:ae(e,"max"),minRef:ae(e,"min"),valueSetRef:m,disabledRef:i,mergedSizeRef:l,toggleCheckbox:y}),{mergedClsPrefix:n}},render(){const{options:e,labelField:n,valueField:o}=this.$props;return u(),M("div",{class:P(`${this.mergedClsPrefix}-checkbox-group`),role:"group"},[e?(u(),M(he,{key:0},[I(()=>e.map(l=>{const i=l[o];return u(),te(Ro,{key:i,value:i,disabled:l.disabled,label:l[n]},null,8,["value","disabled","label"])}))],64)):(u(),M(he,{key:1},[I(()=>{var l,i;return(i=(l=this.$slots).default)==null?void 0:i.call(l)})],64))],2)}}),Fo=ie([T("base-selection",`
 --n-padding-single: var(--n-padding-single-top) var(--n-padding-single-right) var(--n-padding-single-bottom) var(--n-padding-single-left);
 --n-padding-multiple: var(--n-padding-multiple-top) var(--n-padding-multiple-right) var(--n-padding-multiple-bottom) var(--n-padding-multiple-left);
 position: relative;
 z-index: auto;
 box-shadow: none;
 width: 100%;
 max-width: 100%;
 display: inline-block;
 vertical-align: bottom;
 border-radius: var(--n-border-radius);
 min-height: var(--n-height);
 line-height: 1.5;
 font-size: var(--n-font-size);
 `,[T("base-loading",`
 color: var(--n-loading-color);
 `),T("base-selection-tags","min-height: var(--n-height);"),U("border, state-border",`
 position: absolute;
 left: 0;
 right: 0;
 top: 0;
 bottom: 0;
 pointer-events: none;
 border: var(--n-border);
 border-radius: inherit;
 transition:
 box-shadow .3s var(--n-bezier),
 border-color .3s var(--n-bezier);
 `),U("state-border",`
 z-index: 1;
 border-color: #0000;
 `),T("base-suffix",`
 cursor: pointer;
 position: absolute;
 top: 50%;
 transform: translateY(-50%);
 right: 10px;
 `,[U("arrow",`
 font-size: var(--n-arrow-size);
 color: var(--n-arrow-color);
 transition: color .3s var(--n-bezier);
 `)]),T("base-selection-overlay",`
 display: flex;
 align-items: center;
 white-space: nowrap;
 pointer-events: none;
 position: absolute;
 top: 0;
 right: 0;
 bottom: 0;
 left: 0;
 padding: var(--n-padding-single);
 transition: color .3s var(--n-bezier);
 `,[U("wrapper",`
 flex-basis: 0;
 flex-grow: 1;
 overflow: hidden;
 text-overflow: ellipsis;
 `)]),T("base-selection-placeholder",`
 color: var(--n-placeholder-color);
 `,[U("inner",`
 max-width: 100%;
 overflow: hidden;
 `)]),T("base-selection-tags",`
 cursor: pointer;
 outline: none;
 box-sizing: border-box;
 position: relative;
 z-index: auto;
 display: flex;
 padding: var(--n-padding-multiple);
 flex-wrap: wrap;
 align-items: center;
 width: 100%;
 vertical-align: bottom;
 background-color: var(--n-color);
 border-radius: inherit;
 transition:
 color .3s var(--n-bezier),
 box-shadow .3s var(--n-bezier),
 background-color .3s var(--n-bezier);
 `),T("base-selection-label",`
 height: var(--n-height);
 display: inline-flex;
 width: 100%;
 vertical-align: bottom;
 cursor: pointer;
 outline: none;
 z-index: auto;
 box-sizing: border-box;
 position: relative;
 transition:
 color .3s var(--n-bezier),
 box-shadow .3s var(--n-bezier),
 background-color .3s var(--n-bezier);
 border-radius: inherit;
 background-color: var(--n-color);
 align-items: center;
 `,[T("base-selection-input",`
 font-size: inherit;
 line-height: inherit;
 outline: none;
 cursor: pointer;
 box-sizing: border-box;
 border:none;
 width: 100%;
 padding: var(--n-padding-single);
 background-color: #0000;
 color: var(--n-text-color);
 transition: color .3s var(--n-bezier);
 caret-color: var(--n-caret-color);
 `,[U("content",`
 text-overflow: ellipsis;
 overflow: hidden;
 white-space: nowrap; 
 `)]),U("render-label",`
 color: var(--n-text-color);
 `)]),xt("disabled",[ie("&:hover",[U("state-border",`
 box-shadow: var(--n-box-shadow-hover);
 border: var(--n-border-hover);
 `)]),se("focus",[U("state-border",`
 box-shadow: var(--n-box-shadow-focus);
 border: var(--n-border-focus);
 `)]),se("active",[U("state-border",`
 box-shadow: var(--n-box-shadow-active);
 border: var(--n-border-active);
 `),T("base-selection-label","background-color: var(--n-color-active);"),T("base-selection-tags","background-color: var(--n-color-active);")])]),se("disabled","cursor: not-allowed;",[U("arrow",`
 color: var(--n-arrow-color-disabled);
 `),T("base-selection-label",`
 cursor: not-allowed;
 background-color: var(--n-color-disabled);
 `,[T("base-selection-input",`
 cursor: not-allowed;
 color: var(--n-text-color-disabled);
 `),U("render-label",`
 color: var(--n-text-color-disabled);
 `)]),T("base-selection-tags",`
 cursor: not-allowed;
 background-color: var(--n-color-disabled);
 `),T("base-selection-placeholder",`
 cursor: not-allowed;
 color: var(--n-placeholder-color-disabled);
 `)]),T("base-selection-input-tag",`
 height: calc(var(--n-height) - 6px);
 line-height: calc(var(--n-height) - 6px);
 outline: none;
 display: none;
 position: relative;
 margin-bottom: 3px;
 max-width: 100%;
 vertical-align: bottom;
 `,[U("input",`
 font-size: inherit;
 font-family: inherit;
 min-width: 1px;
 padding: 0;
 background-color: #0000;
 outline: none;
 border: none;
 max-width: 100%;
 overflow: hidden;
 width: 1em;
 line-height: inherit;
 cursor: pointer;
 color: var(--n-text-color);
 caret-color: var(--n-caret-color);
 `),U("mirror",`
 position: absolute;
 left: 0;
 top: 0;
 white-space: pre;
 visibility: hidden;
 user-select: none;
 -webkit-user-select: none;
 opacity: 0;
 `)]),["warning","error"].map(e=>se(`${e}-status`,[U("state-border",`border: var(--n-border-${e});`),xt("disabled",[ie("&:hover",[U("state-border",`
 box-shadow: var(--n-box-shadow-hover-${e});
 border: var(--n-border-hover-${e});
 `)]),se("active",[U("state-border",`
 box-shadow: var(--n-box-shadow-active-${e});
 border: var(--n-border-active-${e});
 `),T("base-selection-label",`background-color: var(--n-color-active-${e});`),T("base-selection-tags",`background-color: var(--n-color-active-${e});`)]),se("focus",[U("state-border",`
 box-shadow: var(--n-box-shadow-focus-${e});
 border: var(--n-border-focus-${e});
 `)])])]))]),T("base-selection-popover",`
 margin-bottom: -3px;
 display: flex;
 flex-wrap: wrap;
 margin-right: -8px;
 `),T("base-selection-tag-wrapper",`
 max-width: 100%;
 display: inline-flex;
 padding: 0 7px 3px 0;
 `,[ie("&:last-child","padding-right: 0;"),T("tag",`
 font-size: 14px;
 max-width: 100%;
 `,[U("content",`
 line-height: 1.25;
 text-overflow: ellipsis;
 overflow: hidden;
 `)])])]);const zo=["disabled","value","autofocus","onBlur","onFocus","onKeydown","onInput","onCompositionstart","onCompositionend"],Mo=["tabindex"],Oo=["title"],Io=["value","readonly","disabled","autofocus","onFocus","onBlur","onInput","onCompositionstart","onCompositionend"],Po=["tabindex"],Bo=["onClick","onMouseenter","onMouseleave","onKeydown","onFocusin","onFocusout","onMousedown"];var _o=ye({name:"InternalSelection",props:{...Ie.props,clsPrefix:{type:String,required:!0},bordered:{type:Boolean,default:void 0},active:Boolean,pattern:{type:String,default:""},placeholder:String,selectedOption:{type:Object,default:null},selectedOptions:{type:Array,default:null},labelField:{type:String,default:"label"},valueField:{type:String,default:"value"},multiple:Boolean,filterable:Boolean,clearable:Boolean,disabled:Boolean,size:{type:String,default:"medium"},loading:Boolean,autofocus:Boolean,showArrow:{type:Boolean,default:!0},inputProps:Object,focused:Boolean,renderTag:Function,onKeydown:Function,onClick:Function,onBlur:Function,onFocus:Function,onDeleteOption:Function,maxTagCount:[String,Number],ellipsisTagPopoverProps:Object,onClear:Function,onPatternInput:Function,onPatternFocus:Function,onPatternBlur:Function,renderLabel:Function,status:String,inlineThemeDisabled:Boolean,ignoreComposition:{type:Boolean,default:!0},onResize:Function},setup(e){const{mergedClsPrefixRef:n,mergedRtlRef:o}=qe(e),l=Rt("InternalSelection",o,n),i=B(null),c=B(null),f=B(null),r=B(null),v=B(null),m=B(null),y=B(null),w=B(null),x=B(null),F=B(null),b=B(!1),S=B(!1),E=B(!1),z=Ie("InternalSelection","-internal-selection",Fo,En,e,ae(e,"clsPrefix")),C=N(()=>e.clearable&&!e.disabled&&(E.value||e.active)),_=N(()=>e.selectedOption?e.renderTag?e.renderTag({option:e.selectedOption,handleClose:()=>{}}):e.renderLabel?e.renderLabel(e.selectedOption,!0):Ee(e.selectedOption[e.labelField],e.selectedOption,!0):e.placeholder),H=N(()=>{const s=e.selectedOption;if(s)return s[e.labelField]}),q=N(()=>e.multiple?!!(Array.isArray(e.selectedOptions)&&e.selectedOptions.length):e.selectedOption!==null);function V(){var p;const{value:s}=i;if(s){const{value:fe}=c;fe&&(fe.style.width=`${s.offsetWidth}px`,e.maxTagCount!=="responsive"&&((p=x.value)==null||p.sync({showAllItemsBeforeCalculate:!1})))}}function R(){const{value:s}=F;s&&(s.style.display="none")}function Y(){const{value:s}=F;s&&(s.style.display="inline-block")}_e(ae(e,"active"),s=>{s||R()}),_e(ae(e,"pattern"),()=>{e.multiple&&St(V)});function oe(s){const{onFocus:p}=e;p&&p(s)}function le(s){const{onBlur:p}=e;p&&p(s)}function X(s){const{onDeleteOption:p}=e;p&&p(s)}function W(s){const{onClear:p}=e;p&&p(s)}function d(s){const{onPatternInput:p}=e;p&&p(s)}function k(s){var p;(!s.relatedTarget||!((p=f.value)!=null&&p.contains(s.relatedTarget)))&&oe(s)}function j(s){var p;(p=f.value)!=null&&p.contains(s.relatedTarget)||le(s)}function D(s){W(s)}function Z(){E.value=!0}function Q(){E.value=!1}function G(s){!e.active||!e.filterable||s.target!==c.value&&s.preventDefault()}function ne(s){X(s)}const J=B(!1);function ue(s){if(s.key==="Backspace"&&!J.value&&!e.pattern.length){const{selectedOptions:p}=e;p!=null&&p.length&&ne(p[p.length-1])}}let be=null;function a(s){const{value:p}=i;p&&(p.textContent=s.target.value,V()),e.ignoreComposition&&J.value?be=s:d(s)}function g(){J.value=!0}function re(){J.value=!1,e.ignoreComposition&&d(be),be=null}function ge(s){var p;S.value=!0,(p=e.onPatternFocus)==null||p.call(e,s)}function Re(s){var p;S.value=!1,(p=e.onPatternBlur)==null||p.call(e,s)}function me(){var s,p;if(e.filterable)S.value=!1,(s=m.value)==null||s.blur(),(p=c.value)==null||p.blur();else if(e.multiple){const{value:fe}=r;fe==null||fe.blur()}else{const{value:fe}=v;fe==null||fe.blur()}}function ve(){var s,p,fe;e.filterable?(S.value=!1,(s=m.value)==null||s.focus()):e.multiple?(p=r.value)==null||p.focus():(fe=v.value)==null||fe.focus()}function Te(){const{value:s}=c;s&&(Y(),s.focus())}function we(){const{value:s}=c;s&&s.blur()}function De(s){const{value:p}=y;p&&p.setTextContent(`+${s}`)}function Le(){const{value:s}=w;return s}function Ne(){return c.value}let Pe=null;function Be(){Pe!==null&&window.clearTimeout(Pe)}function Ve(){e.active||(Be(),Pe=window.setTimeout(()=>{q.value&&(b.value=!0)},100))}function We(){Be()}function Ke(s){s||(Be(),b.value=!1)}_e(q,s=>{s||(b.value=!1)}),Ge(()=>{Dn(()=>{const s=m.value;s&&(e.disabled?s.removeAttribute("tabindex"):s.tabIndex=S.value?-1:0)})}),jt(f,e.onResize);const{inlineThemeDisabled:$e}=e,Ae=N(()=>{const{size:s}=e,{common:{cubicBezierEaseInOut:p},self:{fontWeight:fe,borderRadius:dt,color:ut,placeholderColor:ft,textColor:Ye,paddingSingle:Xe,paddingMultiple:Je,caretColor:ht,colorDisabled:bt,textColorDisabled:Qe,placeholderColorDisabled:Fe,colorActive:t,boxShadowFocus:h,boxShadowActive:O,boxShadowHover:L,border:$,borderFocus:A,borderHover:K,borderActive:ce,arrowColor:xe,arrowColorDisabled:qt,loadingColor:Yt,colorActiveWarning:Xt,boxShadowFocusWarning:Jt,boxShadowActiveWarning:Qt,boxShadowHoverWarning:Zt,borderWarning:en,borderFocusWarning:tn,borderHoverWarning:nn,borderActiveWarning:on,colorActiveError:ln,boxShadowFocusError:rn,boxShadowActiveError:an,boxShadowHoverError:sn,borderError:cn,borderFocusError:dn,borderHoverError:un,borderActiveError:fn,clearColor:hn,clearColorHover:bn,clearColorPressed:vn,clearSize:gn,arrowSize:mn,[Se("height",s)]:pn,[Se("fontSize",s)]:yn}}=z.value,Ze=je(Xe),et=je(Je);return{"--n-bezier":p,"--n-border":$,"--n-border-active":ce,"--n-border-focus":A,"--n-border-hover":K,"--n-border-radius":dt,"--n-box-shadow-active":O,"--n-box-shadow-focus":h,"--n-box-shadow-hover":L,"--n-caret-color":ht,"--n-color":ut,"--n-color-active":t,"--n-color-disabled":bt,"--n-font-size":yn,"--n-height":pn,"--n-padding-single-top":Ze.top,"--n-padding-multiple-top":et.top,"--n-padding-single-right":Ze.right,"--n-padding-multiple-right":et.right,"--n-padding-single-left":Ze.left,"--n-padding-multiple-left":et.left,"--n-padding-single-bottom":Ze.bottom,"--n-padding-multiple-bottom":et.bottom,"--n-placeholder-color":ft,"--n-placeholder-color-disabled":Fe,"--n-text-color":Ye,"--n-text-color-disabled":Qe,"--n-arrow-color":xe,"--n-arrow-color-disabled":qt,"--n-loading-color":Yt,"--n-color-active-warning":Xt,"--n-box-shadow-focus-warning":Jt,"--n-box-shadow-active-warning":Qt,"--n-box-shadow-hover-warning":Zt,"--n-border-warning":en,"--n-border-focus-warning":tn,"--n-border-hover-warning":nn,"--n-border-active-warning":on,"--n-color-active-error":ln,"--n-box-shadow-focus-error":rn,"--n-box-shadow-active-error":an,"--n-box-shadow-hover-error":sn,"--n-border-error":cn,"--n-border-focus-error":dn,"--n-border-hover-error":un,"--n-border-active-error":fn,"--n-clear-size":gn,"--n-clear-color":hn,"--n-clear-color-hover":bn,"--n-clear-color-pressed":vn,"--n-arrow-size":mn,"--n-font-weight":fe}}),pe=$e?ct("internal-selection",N(()=>e.size[0]),Ae,e):void 0;return{mergedTheme:z,mergedClearable:C,mergedClsPrefix:n,rtlEnabled:l,patternInputFocused:S,filterablePlaceholder:_,label:H,selected:q,showTagsPanel:b,isComposing:J,counterRef:y,counterWrapperRef:w,patternInputMirrorRef:i,patternInputRef:c,selfRef:f,multipleElRef:r,singleElRef:v,patternInputWrapperRef:m,overflowRef:x,inputTagElRef:F,handleMouseDown:G,handleFocusin:k,handleClear:D,handleMouseEnter:Z,handleMouseLeave:Q,handleDeleteOption:ne,handlePatternKeyDown:ue,handlePatternInputInput:a,handlePatternInputBlur:Re,handlePatternInputFocus:ge,handleMouseEnterCounter:Ve,handleMouseLeaveCounter:We,handleFocusout:j,handleCompositionEnd:re,handleCompositionStart:g,onPopoverUpdateShow:Ke,focus:ve,focusInput:Te,blur:me,blurInput:we,updateCounter:De,getCounter:Le,getTail:Ne,renderLabel:e.renderLabel,cssVars:$e?void 0:Ae,themeClass:pe==null?void 0:pe.themeClass,onRender:pe==null?void 0:pe.onRender}},render(){const{status:e,multiple:n,size:o,disabled:l,filterable:i,maxTagCount:c,bordered:f,clsPrefix:r,ellipsisTagPopoverProps:v,onRender:m,renderTag:y,renderLabel:w}=this;m==null||m();const x=c==="responsive",F=typeof c=="number",b=x||F,S=(u(),te(An,null,{default:()=>(u(),te(qn,{clsPrefix:r,loading:this.loading,showArrow:this.showArrow,showClear:this.mergedClearable&&this.selected,onClear:this.handleClear},{default:()=>{var z,C;return(C=(z=this.$slots).arrow)==null?void 0:C.call(z)}},1032,["clsPrefix","loading","showArrow","showClear","onClear"]))},1024));let E;if(n){const{labelField:z}=this,C=W=>(u(),M("div",{class:P(`${r}-base-selection-tag-wrapper`),key:W.value},[y?(u(),M(he,{key:0},[I(()=>y({option:W,handleClose:()=>{this.handleDeleteOption(W)}}))],64)):(u(),te(mt,{key:1,size:o,closable:!W.disabled,disabled:l,onClose:()=>{this.handleDeleteOption(W)},internalCloseIsButtonTag:!1,internalCloseFocusable:!1},{default:()=>w?w(W,!0):Ee(W[z],W,!0)},1032,["size","closable","disabled","onClose"]))],2)),_=()=>(F?this.selectedOptions.slice(0,c):this.selectedOptions).map(C),H=i?(u(),M("div",{class:P(`${r}-base-selection-input-tag`),ref:"inputTagElRef",key:"__input-tag__"},[de("input",Oe(this.inputProps,{ref:"patternInputRef",tabindex:-1,disabled:l,value:this.pattern,autofocus:this.autofocus,class:`${r}-base-selection-input-tag__input`,onBlur:this.handlePatternInputBlur,onFocus:this.handlePatternInputFocus,onKeydown:this.handlePatternKeyDown,onInput:this.handlePatternInputInput,onCompositionstart:this.handleCompositionStart,onCompositionend:this.handleCompositionEnd}),null,16,zo),de("span",{ref:"patternInputMirrorRef",class:P(`${r}-base-selection-input-tag__mirror`)},[I(()=>this.pattern)],2)],2)):null,q=x?()=>(u(),M("div",{class:P(`${r}-base-selection-tag-wrapper`),ref:"counterWrapperRef"},[(u(),te(mt,{size:o,ref:"counterRef",onMouseenter:this.handleMouseEnterCounter,onMouseleave:this.handleMouseLeaveCounter,disabled:l},null,8,["size","onMouseenter","onMouseleave","disabled"]))],2)):void 0;let V;if(F){const W=this.selectedOptions.length-c;W>0&&(V=(d=>(u(),M("div",{class:P(`${r}-base-selection-tag-wrapper`),key:"__counter__"},[(u(),te(mt,{size:o,ref:"counterRef",onMouseenter:this.handleMouseEnterCounter,disabled:l},{default:()=>`+${W}`},1032,["size","onMouseenter","disabled"]))],2)))())}const R=x?i?(u(),te(Bt,{key:3,ref:"overflowRef",updateCounter:this.updateCounter,getCounter:this.getCounter,getTail:this.getTail,style:{width:"100%",display:"flex",overflow:"hidden"}},{default:_,counter:q,tail:()=>H},1032,["updateCounter","getCounter","getTail"])):(u(),te(Bt,{key:4,ref:"overflowRef",updateCounter:this.updateCounter,getCounter:this.getCounter,style:{width:"100%",display:"flex",overflow:"hidden"}},{default:_,counter:q},1032,["updateCounter","getCounter"])):F&&V?_().concat(V):_(),Y=b?()=>(u(),M("div",{class:P(`${r}-base-selection-popover`)},[x?(u(),M(he,{key:0},[I(()=>_())],64)):(u(),M(he,{key:1},[I(()=>this.selectedOptions.map(C))],64))],2)):void 0,oe=b?{show:this.showTagsPanel,trigger:"hover",overlap:!0,placement:"top",width:"trigger",onUpdateShow:this.onPopoverUpdateShow,theme:this.mergedTheme.peers.Popover,themeOverrides:this.mergedTheme.peerOverrides.Popover,...v}:null,le=!this.selected&&(!this.active||!this.pattern&&!this.isComposing)?(u(),M("div",{key:5,class:P(`${r}-base-selection-placeholder ${r}-base-selection-overlay`)},[de("div",{class:P(`${r}-base-selection-placeholder__inner`)},[I(()=>this.placeholder)],2)],2)):null,X=i?(u(),M("div",{key:6,ref:"patternInputWrapperRef",class:P(`${r}-base-selection-tags`)},[I(()=>R),x?I(()=>null):(u(),M(he,{key:1},[I(()=>H)],64)),I(()=>S)],2)):(u(),M("div",{key:7,ref:"multipleElRef",class:P(`${r}-base-selection-tags`),tabindex:l?void 0:0},[I(()=>R),I(()=>S)],10,Mo));E=(W=>(u(),M(he,{key:8},[b?(u(),te(Gn,Oe({key:0},oe,{scrollable:!0,style:"max-height: calc(var(--v-target-height) * 6.6);"}),{trigger:()=>X,default:Y},1040)):(u(),M(he,{key:1},[I(()=>X)],64)),I(()=>le)],64)))()}else if(i){const z=this.pattern||this.isComposing,C=this.active?!z:!this.selected,_=this.active?!1:this.selected;E=(H=>(u(),M("div",{key:9,ref:"patternInputWrapperRef",class:P(`${r}-base-selection-label`),title:this.patternInputFocused?void 0:_t(this.label)},[de("input",Oe(this.inputProps,{ref:"patternInputRef",class:`${r}-base-selection-input`,value:this.active?this.pattern:"",placeholder:"",readonly:l,disabled:l,tabindex:-1,autofocus:this.autofocus,onFocus:this.handlePatternInputFocus,onBlur:this.handlePatternInputBlur,onInput:this.handlePatternInputInput,onCompositionstart:this.handleCompositionStart,onCompositionend:this.handleCompositionEnd}),null,16,Io),_?(u(),M("div",{class:P(`${r}-base-selection-label__render-label ${r}-base-selection-overlay`),key:"input"},[de("div",{class:P(`${r}-base-selection-overlay__wrapper`)},[y?(u(),M(he,{key:0},[I(()=>y({option:this.selectedOption,handleClose:()=>{}}))],64)):(u(),M(he,{key:1},[w?(u(),M(he,{key:0},[I(()=>w(this.selectedOption,!0))],64)):(u(),M(he,{key:1},[I(()=>Ee(this.label,this.selectedOption,!0))],64))],64))],2)],2)):I(()=>null),C?(u(),M("div",{class:P(`${r}-base-selection-placeholder ${r}-base-selection-overlay`),key:"placeholder"},[de("div",{class:P(`${r}-base-selection-overlay__wrapper`)},[I(()=>this.filterablePlaceholder)],2)],2)):I(()=>null),I(()=>S)],10,Oo)))()}else E=(z=>(u(),M("div",{key:10,ref:"singleElRef",class:P(`${r}-base-selection-label`),tabindex:this.disabled?void 0:0},[this.label!==void 0?(u(),M("div",{class:P(`${r}-base-selection-input`),title:_t(this.label),key:"input"},[de("div",{class:P(`${r}-base-selection-input__content`)},[y?(u(),M(he,{key:0},[I(()=>y({option:this.selectedOption,handleClose:()=>{}}))],64)):(u(),M(he,{key:1},[w?(u(),M(he,{key:0},[I(()=>w(this.selectedOption,!0))],64)):(u(),M(he,{key:1},[I(()=>Ee(this.label,this.selectedOption,!0))],64))],64))],2)],10,["title"])):(u(),M("div",{class:P(`${r}-base-selection-placeholder ${r}-base-selection-overlay`),key:"placeholder"},[de("div",{class:P(`${r}-base-selection-placeholder__inner`)},[I(()=>this.placeholder)],2)],2)),I(()=>S)],10,Po)))();return u(),M("div",{ref:"selfRef",class:P([`${r}-base-selection`,this.rtlEnabled&&`${r}-base-selection--rtl`,this.themeClass,e&&`${r}-base-selection--${e}-status`,{[`${r}-base-selection--active`]:this.active,[`${r}-base-selection--selected`]:this.selected||this.active&&this.pattern,[`${r}-base-selection--disabled`]:this.disabled,[`${r}-base-selection--multiple`]:this.multiple,[`${r}-base-selection--focus`]:this.focused}]),style:lt(this.cssVars),onClick:this.onClick,onMouseenter:this.handleMouseEnter,onMouseleave:this.handleMouseLeave,onKeydown:this.onKeydown,onFocusin:this.handleFocusin,onFocusout:this.handleFocusout,onMousedown:this.handleMouseDown},[I(()=>E),f?(u(),M("div",{key:0,class:P(`${r}-base-selection__border`)},null,2)):I(()=>null),f?(u(),M("div",{key:2,class:P(`${r}-base-selection__state-border`)},null,2)):I(()=>null)],46,Bo)}}),$o=ie([T("select",`
 z-index: auto;
 outline: none;
 width: 100%;
 position: relative;
 font-weight: var(--n-font-weight);
 `),T("select-menu",`
 margin: 4px 0;
 box-shadow: var(--n-menu-box-shadow);
 `,[Nt({originalTransition:"background-color .3s var(--n-bezier), box-shadow .3s var(--n-bezier)"})])]);const Ao={...Ie.props,to:Ct.propTo,bordered:{type:Boolean,default:void 0},clearable:Boolean,clearCreatedOptionsOnClear:{type:Boolean,default:!0},clearFilterAfterSelect:{type:Boolean,default:!0},options:{type:Array,default:()=>[]},defaultValue:{type:[String,Number,Array],default:null},keyboard:{type:Boolean,default:!0},value:[String,Number,Array],placeholder:String,menuProps:Object,multiple:Boolean,size:String,menuSize:{type:String},filterable:Boolean,disabled:{type:Boolean,default:void 0},remote:Boolean,loading:Boolean,filter:Function,placement:{type:String,default:"bottom-start"},widthMode:{type:String,default:"trigger"},tag:Boolean,onCreate:Function,fallbackOption:{type:[Function,Boolean],default:void 0},show:{type:Boolean,default:void 0},showArrow:{type:Boolean,default:!0},maxTagCount:[Number,String],ellipsisTagPopoverProps:Object,consistentMenuWidth:{type:Boolean,default:!0},virtualScroll:{type:Boolean,default:!0},labelField:{type:String,default:"label"},valueField:{type:String,default:"value"},childrenField:{type:String,default:"children"},renderLabel:Function,renderOption:Function,renderTag:Function,"onUpdate:value":[Function,Array],inputProps:Object,nodeProps:Function,ignoreComposition:{type:Boolean,default:!0},showOnFocus:Boolean,onUpdateValue:[Function,Array],onBlur:[Function,Array],onClear:[Function,Array],onFocus:[Function,Array],onScroll:[Function,Array],onSearch:[Function,Array],onUpdateShow:[Function,Array],"onUpdate:show":[Function,Array],displayDirective:{type:String,default:"show"},resetMenuOnOptionsChange:{type:Boolean,default:!0},status:String,showCheckmark:{type:Boolean,default:!0},scrollbarProps:Object,onChange:[Function,Array],items:Array};var Vo=ye({name:"Select",props:Ao,slots:Object,setup(e){const{mergedClsPrefixRef:n,mergedBorderedRef:o,namespaceRef:l,inlineThemeDisabled:i,mergedComponentPropsRef:c}=qe(e),f=Ie("Select","-select",$o,Wn,e,n),r=B(e.defaultValue),v=ae(e,"value"),m=rt(v,r),y=B(!1),w=B(""),x=Jn(e,["items","options"]),F=B([]),b=B([]),S=N(()=>b.value.concat(F.value).concat(x.value)),E=N(()=>{const{filter:t}=e;if(t)return t;const{labelField:h,valueField:O}=e;return(L,$)=>{if(!$)return!1;const A=$[h];if(typeof A=="string")return yt(L,A);const K=$[O];return typeof K=="string"?yt(L,K):typeof K=="number"?yt(L,String(K)):!1}}),z=N(()=>{if(e.remote)return x.value;{const{value:t}=S,{value:h}=w;return!h.length||!e.filterable?t:mo(t,E.value,h,e.childrenField)}}),C=N(()=>{const{valueField:t,childrenField:h}=e,O=go(t,h);return oo(z.value,O)}),_=N(()=>po(S.value,e.valueField,e.childrenField)),H=B(!1),q=rt(ae(e,"show"),H),V=B(null),R=B(null),Y=B(null),{localeRef:oe}=Xn("Select"),le=N(()=>e.placeholder??oe.value.placeholder),X=[],W=B(new Map),d=N(()=>{const{fallbackOption:t}=e;if(t===void 0){const{labelField:h,valueField:O}=e;return L=>({[h]:String(L),[O]:L})}return t===!1?!1:h=>Object.assign(t(h),{value:h})});function k(t){const h=e.remote,{value:O}=W,{value:L}=_,{value:$}=d,A=[];return t.forEach(K=>{if(L.has(K))A.push(L.get(K));else if(h&&O.has(K))A.push(O.get(K));else if($){const ce=$(K);ce&&A.push(ce)}}),A}const j=N(()=>{if(e.multiple){const{value:t}=m;return Array.isArray(t)?k(t):[]}return null}),D=N(()=>{const{value:t}=m;return!e.multiple&&!Array.isArray(t)?t===null?null:k([t])[0]||null:null}),Z=Tt(e,{mergedSize:t=>{var $,A;const{size:h}=e;if(h)return h;const{mergedSize:O}=t||{};if(O!=null&&O.value)return O.value;const L=(A=($=c==null?void 0:c.value)==null?void 0:$.Select)==null?void 0:A.size;return L||"medium"}}),{mergedSizeRef:Q,mergedDisabledRef:G,mergedStatusRef:ne}=Z;function J(t,h){const{onChange:O,"onUpdate:value":L,onUpdateValue:$}=e,{nTriggerFormChange:A,nTriggerFormInput:K}=Z;O&&ee(O,t,h),$&&ee($,t,h),L&&ee(L,t,h),r.value=t,A(),K()}function ue(t){const{onBlur:h}=e,{nTriggerFormBlur:O}=Z;h&&ee(h,t),O()}function be(){const{onClear:t}=e;t&&ee(t)}function a(t){const{onFocus:h,showOnFocus:O}=e,{nTriggerFormFocus:L}=Z;h&&ee(h,t),L(),O&&me()}function g(t){const{onSearch:h}=e;h&&ee(h,t)}function re(t){const{onScroll:h}=e;h&&ee(h,t)}function ge(){var O;const{remote:t,multiple:h}=e;if(t){const{value:L}=W;if(h){const{valueField:$}=e;(O=j.value)==null||O.forEach(A=>{L.set(A[$],A)})}else{const $=D.value;$&&L.set($[e.valueField],$)}}}function Re(t){const{onUpdateShow:h,"onUpdate:show":O}=e;h&&ee(h,t),O&&ee(O,t),H.value=t}function me(){G.value||(Re(!0),H.value=!0,e.filterable&&Je())}function ve(){Re(!1)}function Te(){w.value="",b.value=X}const we=B(!1);function De(){e.filterable&&(we.value=!0)}function Le(){e.filterable&&(we.value=!1,q.value||Te())}function Ne(){G.value||(q.value?e.filterable?Je():ve():me())}function Pe(t){var h,O;(O=(h=Y.value)==null?void 0:h.selfRef)!=null&&O.contains(t.relatedTarget)||(y.value=!1,ue(t),ve())}function Be(t){a(t),y.value=!0}function Ve(){y.value=!0}function We(t){var h;(h=V.value)!=null&&h.$el.contains(t.relatedTarget)||(y.value=!1,ue(t),ve())}function Ke(){var t;(t=V.value)==null||t.focus(),ve()}function $e(t){var h;q.value&&((h=V.value)!=null&&h.$el.contains(Nn(t))||ve())}function Ae(t){if(!Array.isArray(t))return[];if(d.value)return Array.from(t);{const{remote:h}=e,{value:O}=_;if(h){const{value:L}=W;return t.filter($=>O.has($)||L.has($))}else return t.filter(L=>O.has(L))}}function pe(t){s(t.rawNode)}function s(t){if(G.value)return;const{tag:h,remote:O,clearFilterAfterSelect:L,valueField:$}=e;if(h&&!O){const{value:A}=b,K=A[0]||null;if(K){const ce=F.value;ce.length?ce.push(K):F.value=[K],b.value=X}}if(O&&W.value.set(t[$],t),e.multiple){const A=Ae(m.value),K=A.findIndex(ce=>ce===t[$]);if(~K){if(A.splice(K,1),h&&!O){const ce=p(t[$]);~ce&&(F.value.splice(ce,1),L&&(w.value=""))}}else A.push(t[$]),L&&(w.value="");J(A,k(A))}else{if(h&&!O){const A=p(t[$]);~A?F.value=[F.value[A]]:F.value=X}Xe(),ve(),J(t[$],t)}}function p(t){return F.value.findIndex(h=>h[e.valueField]===t)}function fe(t){q.value||me();const{value:h}=t.target;w.value=h;const{tag:O,remote:L}=e;if(g(h),O&&!L){if(!h){b.value=X;return}const{onCreate:$}=e,A=$?$(h):{[e.labelField]:h,[e.valueField]:h},{valueField:K,labelField:ce}=e;x.value.some(xe=>xe[K]===A[K]||xe[ce]===A[ce])||F.value.some(xe=>xe[K]===A[K]||xe[ce]===A[ce])?b.value=X:b.value=[A]}}function dt(t){t.stopPropagation();const{multiple:h,tag:O,remote:L,clearCreatedOptionsOnClear:$}=e;!h&&e.filterable&&ve(),O&&!L&&$&&(F.value=X),be(),h?J([],[]):J(null,null)}function ut(t){!He(t,"action")&&!He(t,"empty")&&!He(t,"header")&&t.preventDefault()}function ft(t){re(t)}function Ye(t){var h,O,L,$,A;if(!e.keyboard){t.preventDefault();return}switch(t.key){case" ":if(e.filterable)break;t.preventDefault();case"Enter":if(!((h=V.value)!=null&&h.isComposing)){if(q.value){const K=(O=Y.value)==null?void 0:O.getPendingTmNode();K?pe(K):e.filterable||(ve(),Xe())}else if(me(),e.tag&&we.value){const K=b.value[0];if(K){const ce=K[e.valueField],{value:xe}=m;e.multiple&&Array.isArray(xe)&&xe.includes(ce)||s(K)}}}t.preventDefault();break;case"ArrowUp":if(t.preventDefault(),e.loading)return;q.value&&((L=Y.value)==null||L.prev());break;case"ArrowDown":if(t.preventDefault(),e.loading)return;q.value?($=Y.value)==null||$.next():me();break;case"Escape":q.value&&(Vn(t),ve()),(A=V.value)==null||A.focus()}}function Xe(){var t;(t=V.value)==null||t.focus()}function Je(){var t;(t=V.value)==null||t.focusInput()}function ht(){var t;q.value&&((t=R.value)==null||t.syncPosition())}ge(),_e(ae(e,"options"),ge);const bt={focus:()=>{var t;(t=V.value)==null||t.focus()},focusInput:()=>{var t;(t=V.value)==null||t.focusInput()},blur:()=>{var t;(t=V.value)==null||t.blur()},blurInput:()=>{var t;(t=V.value)==null||t.blurInput()}},Qe=N(()=>{const{self:{menuBoxShadow:t}}=f.value;return{"--n-menu-box-shadow":t}}),Fe=i?ct("select",void 0,Qe,e):void 0;return{...bt,mergedStatus:ne,mergedClsPrefix:n,mergedBordered:o,namespace:l,treeMate:C,isMounted:Ln(),triggerRef:V,menuRef:Y,pattern:w,uncontrolledShow:H,mergedShow:q,adjustedTo:Ct(e),uncontrolledValue:r,mergedValue:m,followerRef:R,localizedPlaceholder:le,selectedOption:D,selectedOptions:j,mergedSize:Q,mergedDisabled:G,focused:y,activeWithoutMenuOpen:we,inlineThemeDisabled:i,onTriggerInputFocus:De,onTriggerInputBlur:Le,handleTriggerOrMenuResize:ht,handleMenuFocus:Ve,handleMenuBlur:We,handleMenuTabOut:Ke,handleTriggerClick:Ne,handleToggle:pe,handleDeleteOption:s,handlePatternInput:fe,handleClear:dt,handleTriggerBlur:Pe,handleTriggerFocus:Be,handleKeydown:Ye,handleMenuAfterLeave:Te,handleMenuClickOutside:$e,handleMenuScroll:ft,handleMenuKeydown:Ye,handleMenuMousedown:ut,mergedTheme:f,cssVars:i?void 0:Qe,themeClass:Fe==null?void 0:Fe.themeClass,onRender:Fe==null?void 0:Fe.onRender}},render(){return u(),M("div",{class:P(`${this.mergedClsPrefix}-select`)},[Vt(Yn,null,{_:1,default:ze(()=>[(u(),te(Qn,null,{_:1,default:ze(()=>(u(),te(_o,{ref:"triggerRef",inlineThemeDisabled:this.inlineThemeDisabled,status:this.mergedStatus,inputProps:this.inputProps,clsPrefix:this.mergedClsPrefix,showArrow:this.showArrow,maxTagCount:this.maxTagCount,ellipsisTagPopoverProps:this.ellipsisTagPopoverProps,bordered:this.mergedBordered,active:this.activeWithoutMenuOpen||this.mergedShow,pattern:this.pattern,placeholder:this.localizedPlaceholder,selectedOption:this.selectedOption,selectedOptions:this.selectedOptions,multiple:this.multiple,renderTag:this.renderTag,renderLabel:this.renderLabel,filterable:this.filterable,clearable:this.clearable,disabled:this.mergedDisabled,size:this.mergedSize,theme:this.mergedTheme.peers.InternalSelection,labelField:this.labelField,valueField:this.valueField,themeOverrides:this.mergedTheme.peerOverrides.InternalSelection,loading:this.loading,focused:this.focused,onClick:this.handleTriggerClick,onDeleteOption:this.handleDeleteOption,onPatternInput:this.handlePatternInput,onClear:this.handleClear,onBlur:this.handleTriggerBlur,onFocus:this.handleTriggerFocus,onKeydown:this.handleKeydown,onPatternBlur:this.onTriggerInputBlur,onPatternFocus:this.onTriggerInputFocus,onResize:this.handleTriggerOrMenuResize,ignoreComposition:this.ignoreComposition},{_:1,arrow:ze(()=>{var e,n;return[(n=(e=this.$slots).arrow)==null?void 0:n.call(e)]})},8,["inlineThemeDisabled","status","inputProps","clsPrefix","showArrow","maxTagCount","ellipsisTagPopoverProps","bordered","active","pattern","placeholder","selectedOption","selectedOptions","multiple","renderTag","renderLabel","filterable","clearable","disabled","size","theme","labelField","valueField","themeOverrides","loading","focused","onClick","onDeleteOption","onPatternInput","onClear","onBlur","onFocus","onKeydown","onPatternBlur","onPatternFocus","onResize","ignoreComposition"])))})),(u(),te(Zn,{ref:"followerRef",show:this.mergedShow,to:this.adjustedTo,teleportDisabled:this.adjustedTo===Ct.tdkey,containerClass:this.namespace,width:this.consistentMenuWidth?"target":void 0,minWidth:"target",placement:this.placement},{_:1,default:ze(()=>(u(),te(Lt,{name:"fade-in-scale-up-transition",appear:this.isMounted,onAfterLeave:this.handleMenuAfterLeave},{_:1,default:ze(()=>{var e,n,o;return this.mergedShow||this.displayDirective==="show"?((e=this.onRender)==null||e.call(this),Kn((u(),te(vo,Oe(this.menuProps,{ref:"menuRef",onResize:this.handleTriggerOrMenuResize,inlineThemeDisabled:this.inlineThemeDisabled,virtualScroll:this.consistentMenuWidth&&this.virtualScroll,class:[`${this.mergedClsPrefix}-select-menu`,this.themeClass,(n=this.menuProps)==null?void 0:n.class],clsPrefix:this.mergedClsPrefix,focusable:!0,labelField:this.labelField,valueField:this.valueField,autoPending:!0,nodeProps:this.nodeProps,theme:this.mergedTheme.peers.InternalSelectMenu,themeOverrides:this.mergedTheme.peerOverrides.InternalSelectMenu,treeMate:this.treeMate,multiple:this.multiple,size:this.menuSize,renderOption:this.renderOption,renderLabel:this.renderLabel,value:this.mergedValue,style:[(o=this.menuProps)==null?void 0:o.style,this.cssVars],onToggle:this.handleToggle,onScroll:this.handleMenuScroll,onFocus:this.handleMenuFocus,onBlur:this.handleMenuBlur,onKeydown:this.handleMenuKeydown,onTabOut:this.handleMenuTabOut,onMousedown:this.handleMenuMousedown,show:this.mergedShow,showCheckmark:this.showCheckmark,resetMenuOnOptionsChange:this.resetMenuOnOptionsChange,scrollbarProps:this.scrollbarProps}),{_:1,empty:ze(()=>{var l,i;return[(i=(l=this.$slots).empty)==null?void 0:i.call(l)]}),header:ze(()=>{var l,i;return[(i=(l=this.$slots).header)==null?void 0:i.call(l)]}),action:ze(()=>{var l,i;return[(i=(l=this.$slots).action)==null?void 0:i.call(l)]})},16,["onResize","inlineThemeDisabled","virtualScroll","class","clsPrefix","labelField","valueField","nodeProps","theme","themeOverrides","treeMate","multiple","size","renderOption","renderLabel","value","style","onToggle","onScroll","onFocus","onBlur","onKeydown","onTabOut","onMousedown","show","showCheckmark","resetMenuOnOptionsChange","scrollbarProps"])),this.displayDirective==="show"?[[Un,this.mergedShow],[Mt,this.handleMenuClickOutside,void 0,{capture:!0}]]:[[Mt,this.handleMenuClickOutside,void 0,{capture:!0}]])):null})},8,["appear","onAfterLeave"])))},8,["show","to","teleportDisabled","containerClass","width","placement"]))])})],2)}});export{Ro as C,Vo as S,ao as V,co as a,vo as b,go as c,No as d,Bt as e,_t as g};
