function r(o,n="info"){const s=window.$message;if(!s){console.warn("[toast] window.$message 未就绪：",o);return}n==="success"?s.success(o):n==="error"?s.error(o):s.info(o)}export{r as t};
