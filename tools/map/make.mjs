// 產生世界地圖 assets/img/map.svg，並印出地點座標（填進 content/data.py 的 SPOTS）
// 資料：Natural Earth（公有領域），npm i world-atlas@2 topojson-client 之後在這個資料夾執行
import fs from 'fs';import * as t from 'topojson-client';
const W=1000,LON0=-170; // equirect-ish: Miller 投影
const X=l=>{let d=l-LON0;if(d<0)d+=360;return d*W/360};
const R=Math.PI/180,mil=f=>1.25*Math.log(Math.tan(Math.PI/4+.4*f*R));
const K=W/(2*Math.PI),Y=f=>(mil(80)-mil(f))*K;
function rings(file,obj){const T=JSON.parse(fs.readFileSync(file));const f=t.feature(T,T.objects[obj]);const o=[];
 for(const g of (f.features||[f])){const G=g.geometry;(G.type==='Polygon'?[G.coordinates]:G.coordinates).forEach(p=>p.forEach(r=>o.push(r)))}return o}
function dp(p,e){if(p.length<3)return p;let m=0,k=0;const a=p[0],b=p[p.length-1],dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy);
 for(let i=1;i<p.length-1;i++){const d=L?Math.abs(dy*(p[i][0]-a[0])-dx*(p[i][1]-a[1]))/L:Math.hypot(p[i][0]-a[0],p[i][1]-a[1]);if(d>m){m=d;k=i}}
 return m>e?[...dp(p.slice(0,k+1),e).slice(0,-1),...dp(p.slice(k),e)]:[a,b]}
// 經度連續展開，跨過左右邊界的陸地不會被拉成橫線
const cut=r=>{let last=null;return r.map(p=>{let x=X(p[0]);if(last!==null){while(x-last>W/2)x-=W;while(last-x>W/2)x+=W}last=x;return [x,Y(Math.max(-60,Math.min(82,p[1])))]})};
const area=r=>Math.abs(r.reduce((a,p,i)=>{const q=r[(i+1)%r.length];return a+p[0]*q[1]-q[0]*p[1]},0)/2);
function path(rs,eps,minA,dec,box){let d='';for(const r0 of rs){if(Math.min(...r0.map(p=>p[1]))<-60)continue;const all=cut(r0),lo=Math.min(...all.map(p=>p[0])),hi=Math.max(...all.map(p=>p[0]));
 for(const off of [0,...(lo<0?[W]:[]),...(hi>W?[-W]:[])]){let r=all.map(p=>[p[0]+off,p[1]]);
  if(box){const xs=r.map(p=>p[0]),ys=r.map(p=>p[1]);if(Math.max(...xs)<box[0]||Math.min(...xs)>box[2]||Math.max(...ys)<box[1]||Math.min(...ys)>box[3])continue}
  if(area(r)<minA)continue;const mid=r.length>>1;r=[...dp(r.slice(0,mid+1),eps).slice(0,-1),...dp(r.slice(mid),eps)];if(r.length<4)continue;
  const f=v=>+v.toFixed(dec);let px=f(r[0][0]),py=f(r[0][1]);d+=`M${px} ${py}l`;const o=[];
  for(const p of r.slice(1,-1)){const x=f(p[0]),y=f(p[1]);if(x===px&&y===py)continue;o.push(`${+(x-px).toFixed(dec)} ${+(y-py).toFixed(dec)}`);px=x;py=y}
  d+=o.join(' ').replace(/ -/g,'-')+'z'}}return d}
const world=path(rings('node_modules/world-atlas/land-50m.json','land'),.18,.25,2);
const C=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-10m.json'));
const pick=(names,eps,min)=>{const o=[];for(const g of C.objects.countries.geometries)if(names.includes(g.properties.name)){const G=t.feature(C,g).geometry;(G.type==='Polygon'?[G.coordinates]:G.coordinates).forEach(p=>o.push(p[0]))}return path(o,eps,min,3)};
const jp=pick(['Japan','Taiwan'],.008,.0015);
const C5=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
const o=[];const ms=t.mesh(C5,C5.objects.countries,(a,b)=>a!==b).coordinates;let bd='';
for(const l of ms){const r=dp(cut(l),.1);if(r.some((p,i)=>i&&Math.abs(p[0]-r[i-1][0])>400))continue;bd+='M'+r.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L')}
const biwa=[[135.866,34.985],[135.885,34.975],[135.905,34.99],[135.915,35.02],[135.935,35.05],[135.95,35.085],[135.975,35.115],[136.0,35.12],[136.02,35.15],[136.055,35.175],[136.08,35.205],[136.13,35.22],[136.17,35.245],[136.22,35.265],[136.25,35.3],[136.262,35.35],[136.25,35.385],[136.215,35.41],[136.19,35.45],[136.165,35.49],[136.135,35.505],[136.115,35.495],[136.1,35.47],[136.075,35.46],[136.06,35.43],[136.075,35.395],[136.08,35.35],[136.055,35.31],[136.02,35.29],[136.0,35.255],[135.97,35.23],[135.955,35.19],[135.935,35.15],[135.92,35.12],[135.915,35.085],[135.895,35.05],[135.88,35.02]];
const lake='M'+biwa.map(p=>X(p[0]).toFixed(3)+' '+Y(p[1]).toFixed(3)).join('L')+'z';
fs.writeFileSync('../../assets/img/map.svg',`<svg xmlns="http://www.w3.org/2000/svg"><defs><path id="land" d="${world}"/><path id="border" d="${bd}"/><path id="near" d="${jp}"/><path id="lake" d="${lake}"/></defs></svg>`);
const P={taipei:[121.517,25.047],berlin:[13.26,52.47],dresden:[13.74,51.05],osaka:[135.5,34.69],kyoto:[135.77,35.01],hiei:[135.83,35.07],honnoji:[135.754,35.0056],hikone:[136.252,35.276],tokyo:[139.7,35.69],paris:[2.35,48.857],yehliu:[121.69,25.206],houtong:[121.827,25.087],jiufen:[121.845,25.109],pingxi:[121.739,25.026]};
for(const k in P)console.log(k,X(P[k][0]).toFixed(3),Y(P[k][1]).toFixed(3));
