// Isometric café room, drawn as SVG. Used by the case study page and by the Design Studio prototype.
(() => {
const S0=26, OX=280, OY=150, N=8, H=5.2;
const P=(x,y,z=0)=>[OX+(x-y)*S0*0.866, OY+(x+y)*S0*0.5-z*S0];
const pts=a=>a.map(p=>P(...p).map(v=>v.toFixed(1)).join(',')).join(' ');
const poly=(a,f,extra='')=>`<polygon points="${pts(a)}" fill="${f}" ${extra}/>`;
function shade(hex,k){let n=parseInt(hex.slice(1,7),16),r=n>>16,g=n>>8&255,b=n&255;const f=v=>Math.max(0,Math.min(255,Math.round(k<0?v*(1+k):v+(255-v)*k)));return '#'+[f(r),f(g),f(b)].map(v=>v.toString(16).padStart(2,'0')).join('')}
function box(x,y,z,w,d,h,c,line='rgba(0,0,0,.18)'){
  return poly([[x,y,z+h],[x+w,y,z+h],[x+w,y+d,z+h],[x,y+d,z+h]],c,`stroke="${line}" stroke-width=".6"`)+
         poly([[x+w,y,z],[x+w,y+d,z],[x+w,y+d,z+h],[x+w,y,z+h]],shade(c,-.16),`stroke="${line}" stroke-width=".6"`)+
         poly([[x,y+d,z],[x+w,y+d,z],[x+w,y+d,z+h],[x,y+d,z+h]],shade(c,-.3),`stroke="${line}" stroke-width=".6"`);
}
function ell(x,y,z,r,c,stroke='rgba(0,0,0,.2)'){const [cx,cy]=P(x,y,z);return `<ellipse cx="${cx}" cy="${cy}" rx="${r*S0*1.22}" ry="${r*S0*0.61}" fill="${c}" stroke="${stroke}"/>`}
function floorShadow(x,y,w,d){return poly([[x-.1,y-.1,0.01],[x+w+.25,y-.1,0.01],[x+w+.25,y+d+.25,0.01],[x-.1,y+d+.25,0.01]],'rgba(0,0,0,.18)')}

const D={
 wall(v){
  const L=[[0,0,0],[0,N,0],[0,N,H],[0,0,H]], R=[[0,0,0],[N,0,0],[N,0,H],[0,0,H]];
  let s=poly(L,shade(v.base,-.12))+poly(R,v.base);
  if(v.pat==="brick"){for(let z=.4;z<H;z+=.4){s+=`<polyline points="${pts([[0,0,z],[0,N,z]])}" stroke="${shade(v.base,-.3)}" stroke-width=".8" fill="none"/><polyline points="${pts([[0,0,z],[N,0,z]])}" stroke="${shade(v.base,-.25)}" stroke-width=".8" fill="none"/>`}}
  if(v.pat==="stripe"){for(let i=.5;i<N;i+=.5){s+=`<polyline points="${pts([[0,i,0],[0,i,H]])}" stroke="${shade(v.base,-.1)}" stroke-width="3" fill="none"/><polyline points="${pts([[i,0,0],[i,0,H]])}" stroke="${shade(v.base,-.06)}" stroke-width="3" fill="none"/>`}}
  if(v.pat==="flake"){for(let i=.7;i<N;i+=1.1)for(let z=.8;z<H;z+=1.1){const [a,b]=P(0,i,z),[c,d]=P(i,0,z+.4);s+=`<circle cx="${a}" cy="${b}" r="2.2" fill="#fff"/><circle cx="${c}" cy="${d}" r="2.2" fill="#fff"/>`}}
  s+=poly([[0,0,0],[N,0,0],[N,0,.3],[0,0,.3]],'#5b3a2a')+poly([[0,0,0],[0,N,0],[0,N,.3],[0,0,.3]],'#4a2f22');
  s+=poly([[4.6,0,1.6],[7,0,1.6],[7,0,4.1],[4.6,0,4.1]],'#fff')+poly([[4.8,0,1.8],[6.8,0,1.8],[6.8,0,3.9],[4.8,0,3.9]],v.w?'#e9f6fb':'#9fd3ee');
  s+=`<polyline points="${pts([[5.8,0,1.8],[5.8,0,3.9]])}" stroke="#fff" stroke-width="3"/><polyline points="${pts([[4.8,0,2.85],[6.8,0,2.85]])}" stroke="#fff" stroke-width="3"/>`;
  if(v.w) s+=poly([[4.5,0,1.55],[7.1,0,1.55],[7.1,.25,1.7],[4.5,.25,1.7]],'#ffffff');
  s+=poly([[0,1.4,2.3],[0,3.4,2.3],[0,3.4,3.7],[0,1.4,3.7]],'#d9a441')+poly([[0,1.55,2.45],[0,3.25,2.45],[0,3.25,3.55],[0,1.55,3.55]],v.w?'#bcd8ea':'#7fb4a8');
  return s;
 },
 floor(v){let s='';for(let i=0;i<N;i++)for(let j=0;j<N;j++){const c=(i+j)%2?v.a:v.b;s+=poly([[i,j,0],[i+1,j,0],[i+1,j+1,0],[i,j+1,0]],c,'stroke="rgba(0,0,0,.08)" stroke-width=".6"')}return s},
 counter(v){let s=floorShadow(.3,4.4,1.3,3.2)+box(.3,4.4,0,1.3,3.2,1.35,v.body)+box(.2,4.3,1.35,1.5,3.4,.16,v.top);
  for(const [c,y] of [["#ff8fb1",4.8],["#ffd84d",5.7],["#8fe3ff",6.6]]){s+=box(.6,y,1.51,.55,.55,.3,c)+box(.68,y+.08,1.81,.39,.39,.12,'#ffffff')}
  s+=box(.45,7.3,1.51,.5,.3,.55,'#3b3b44');return s},
 sofa(v){const c=v.col;let s=floorShadow(1.7,.35,3.2,1.25)+box(1.7,.35,0,3.2,1.15,.55,c)+box(1.7,.35,.55,3.2,.38,.75,shade(c,-.05))+box(1.7,.35,0,.38,1.15,.95,shade(c,.05))+box(4.52,.35,0,.38,1.15,.95,shade(c,.05));
  for(const x of [2.3,3.5]) s+=box(x,.78,.55,.9,.55,.18,shade(c,.18));
  if(v.plaid){for(let x=1.9;x<4.8;x+=.45)s+=`<polyline points="${pts([[x,.35,1.3],[x,1.5,.55]])}" stroke="#fff" stroke-opacity=".55" stroke-width="2" fill="none"/>`}
  return s},
 rug(v){let s=poly([[2.6,2.8,.02],[6.6,2.8,.02],[6.6,6.6,.02],[2.6,6.6,.02]],v.b)+poly([[2.85,3.05,.03],[6.35,3.05,.03],[6.35,6.35,.03],[2.85,6.35,.03]],v.a);
  if(v.flake){for(let i=3.3;i<6.3;i+=.75)for(let j=3.3;j<6.3;j+=.75){const [a,b]=P(i,j,.03);s+=`<path d="M${a-4} ${b}h8M${a} ${b-3}v6" stroke="#fff" stroke-width="1.6"/>`}}
  return s},
 table(v){const ch=(x,y)=>box(x,y,0,.6,.6,.45,shade(v.chair,-.05))+box(x,y,.45,.6,.14,.7,v.chair);
  let s=ch(3.4,4.2)+ch(5.2,3.4);
  s+=ell(4.7,4.9,.02,.55,'rgba(0,0,0,.18)','none')+box(4.62,4.82,0,.16,.16,1.0,v.leg)+ell(4.7,4.9,1.02,.95,shade(v.top,-.25),'none')+ell(4.7,4.9,1.08,.95,v.top);
  if(v.cocoa){const [a,b]=P(4.5,4.8,1.1);s+=`<rect x="${a-6}" y="${b-14}" width="12" height="13" rx="3" fill="#e8457a"/><path d="M${a+6} ${b-10}q6 2 0 7" stroke="#e8457a" stroke-width="2.5" fill="none"/><path d="M${a-2} ${b-18}q2-5 0-9M${a+3} ${b-18}q2-5 0-9" stroke="#fff" stroke-width="1.6" fill="none" opacity=".8"/>`;const [c,d]=P(5,5.1,1.1);s+=`<circle cx="${c}" cy="${d-4}" r="5" fill="#8a4b25"/><circle cx="${c+9}" cy="${d-2}" r="4" fill="#d9a441"/>`}
  else{const [a,b]=P(4.7,4.9,1.1);s+=`<path d="M${a-7} ${b-2}l7-14l7 14z" fill="#ff8fb1"/><rect x="${a-3}" y="${b-20}" width="6" height="6" rx="2" fill="#fff"/>`}
  return s},
 lights(v){let s='';
  if(v.kind==="pend"){for(const [x,y] of [[3.2,2.4],[5.6,4.6]]){const [a,b]=P(x,y,H+.6),[c,d]=P(x,y,3.6);s+=`<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="#4a3426" stroke-width="2"/><path d="M${c-14} ${d+12}a14 12 0 0 1 28 0z" fill="#d9a441" stroke="#9c7022"/><ellipse cx="${c}" cy="${d+13}" rx="6" ry="3" fill="#fff3b0"/><ellipse cx="${c}" cy="${d+40}" rx="34" ry="14" fill="#ffe9a8" opacity=".18"/>`}}
  if(v.kind==="string"){const L=[],R=[];for(let i=0;i<=16;i++){const t=i/16;L.push(P(0,t*N,H-.35-Math.sin(t*Math.PI*4)*.18));R.push(P(t*N,0,H-.35-Math.sin(t*Math.PI*4)*.18))}
    s+=`<polyline points="${L.map(p=>p.join(',')).join(' ')}" fill="none" stroke="#4a3426" stroke-width="1.4"/><polyline points="${R.map(p=>p.join(',')).join(' ')}" fill="none" stroke="#4a3426" stroke-width="1.4"/>`;
    [...L,...R].forEach((p,i)=>{s+=`<circle cx="${p[0]}" cy="${p[1]+3}" r="4.2" fill="${['#ffd84d','#ff8fb1','#8fe3ff','#b5f28a'][i%4]}"/><circle cx="${p[0]}" cy="${p[1]+3}" r="9" fill="#fff6c8" opacity=".18"/>`})}
  if(v.kind==="lantern"){for(const [x,y,c] of [[2.6,2.2,'#ff9f6b'],[4.6,3.6,'#ff6b8a'],[6.2,5.2,'#ffd84d']]){const [a,b]=P(x,y,H+.6),[cx,cy]=P(x,y,3.9);s+=`<line x1="${a}" y1="${b}" x2="${cx}" y2="${cy}" stroke="#4a3426" stroke-width="1.6"/><ellipse cx="${cx}" cy="${cy+14}" rx="14" ry="17" fill="${c}" stroke="${shade(c,-.3)}"/><path d="M${cx-13} ${cy+8}h26M${cx-14} ${cy+15}h28M${cx-12} ${cy+22}h24" stroke="${shade(c,-.3)}" stroke-width="1.2"/>`}}
  return s},
 plant(v){const x=7,y=.7;let s=floorShadow(x-.05,y-.05,.7,.7)+box(x,y,0,.6,.6,.55,v.kind==="sun"?'#4a7fb5':'#c9653b');const [a,b]=P(x+.3,y+.3,.6);
  if(v.kind==="fern"){for(const [dx,dy,r] of [[0,-26,16],[-14,-16,13],[14,-16,13],[0,-40,12]])s+=`<ellipse cx="${a+dx}" cy="${b+dy}" rx="${r*.7}" ry="${r}" fill="#3f9b5a" stroke="#2c7442"/>`}
  if(v.kind==="pine"){s+=`<path d="M${a} ${b-78}l26 40h-12l18 30h-64l18-30h-12z" fill="#2f7d4f" stroke="#205a38"/>`;for(const [dx,dy,c] of [[-8,-40,'#ff6b8a'],[9,-28,'#ffd84d'],[-12,-18,'#8fe3ff'],[12,-12,'#ff6b8a'],[0,-56,'#ffffff']])s+=`<circle cx="${a+dx}" cy="${b+dy}" r="3.6" fill="${c}"/>`;s+=`<path d="M${a} ${b-90}l3 7h7l-6 4 2 7-6-4-6 4 2-7-6-4h7z" fill="#f5b400"/>`}
  if(v.kind==="sun"){for(const [dx,h] of [[-8,46],[8,56],[0,36]]){s+=`<line x1="${a+dx}" y1="${b}" x2="${a+dx}" y2="${b-h}" stroke="#3f9b5a" stroke-width="3"/><circle cx="${a+dx}" cy="${b-h}" r="10" fill="#f5b400"/><circle cx="${a+dx}" cy="${b-h}" r="4" fill="#7a4a2c"/>`}}
  return s}
};
const ORDER=["wall","floor","rug","counter","sofa","plant","table","lights"];
window.Room = {D, ORDER};
})();
