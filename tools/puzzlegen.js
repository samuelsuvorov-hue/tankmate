// Puzzle generator (runs in headless Chrome with ENGINE and OPENINGS loaded; see tools/puzzlegen.sh).
// The engine plays noisy games from the end of each opening line; positions with one clear winning shot become puzzles:
//   m1 = mate in 1, m2 = mate in 2 (first move unique), mat = wins material (best move 2.5+ pawns better than any other, side not already winning)
(function(){
const E=ENGINE(),out=[],seen=new Set();let seed=+(location.hash.slice(1)||1);
const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const PVAL=[0,100,300,320,500,900,0];
const mat=s=>{let v=0;for(let i=0;i<64;i++){const p=s.b[i];if(p)v+=Math.sign(p)*PVAL[Math.abs(p)]}return v*s.t};
const sanOf=(s,m,ms)=>E.san(s,m,ms);
function rootVals(s,d){const ms=E.legal(s,false);return ms.map(m=>{const n=E.make(s,m),nl=E.legal(n,false);let v;
  if(!nl.length)v=E.inCheck(n)?99999:0;else{const r=E.search(n,{depth:d,time:4000});v=r?-r.score:0;if(v>90000)v-=1}  // shift mate scores by one ply for the root move
  return{m,v}}).sort((a,b)=>b.v-a.v)}
function attacksTwo(s,m){// after m, does the moved piece attack two enemy pieces worth more than a pawn (or the king)?
  const n=E.make(s,m);const me=s.t;const p={...n,t:me};const ms=E.legal(p,false);let k=0;
  for(const x of ms)if(x.f===m.t&&x.cap&&x.cap>1)k++;
  return k>=2||(E.inCheck(n)&&ms.some(x=>x.f===m.t&&x.cap>1))}
function consider(s,hist,tense){const k=E.key(s);if(seen.has(k))return;
  const quick=E.search(s,{depth:3,time:1500});if(!quick)return;
  const sc=quick.score,m0=mat(s);
  // def: a tense position (check or a capture just happened) where only one move holds
  if(sc<240&&!(tense&&sc>-100))return;
  if(sc<90000&&sc>=240&&(m0>150||m0<-150))return;          // only level positions for material puzzles
  const rv=rootVals(s,sc>90000?3:3);if(rv.length<2)return;const b=rv[0],c=rv[1],ms=E.legal(s,false);
  let kind=null;
  if(b.v>=99998)kind='m1';
  else if(b.v>=99996&&c.v<99996)kind='m2';
  else if(b.v<90000&&b.v>=250&&b.v-c.v>=250)kind=attacksTwo(s,b.m)?'fork':'mat';
  else if(b.v>-100&&b.v<250&&c.v<=b.v-300)kind='def';
  // few pieces left: file it as an endgame puzzle
  if(kind&&kind!=='m1'&&kind!=='m2'){let n=0;for(let i=0;i<64;i++){const p=Math.abs(s.b[i]);if(p>1&&p<6)n++}if(n<=3)kind='end'}
  if(!kind)return;
  seen.add(k);
  const line=[sanOf(s,b.m,ms)];let n=E.make(s,b.m);
  if(kind==='m2'){const rep=E.search(n,{depth:3,time:2000});if(!rep)return;const nl=E.legal(n,false);const rm=nl.find(x=>x.f===rep.f&&x.t===rep.t&&(x.p||0)===(rep.p||0));line.push(sanOf(n,rm,nl));n=E.make(n,rm);
    const fin=E.legal(n,false).find(x=>{const q=E.make(n,x);return E.inCheck(q)&&!E.legal(q,false).length});if(!fin)return;line.push(sanOf(n,fin,E.legal(n,false)))}
  if(kind==='mat'||kind==='fork'||kind==='def'||kind==='end'){const nl=E.legal(n,false);if(nl.length){const rep=E.search(n,{depth:3,time:2000});const rm=nl.find(x=>x.f===rep.f&&x.t===rep.t&&(x.p||0)===(rep.p||0));line.push(sanOf(n,rm,nl));n=E.make(n,rm);
    const rv2=rootVals(n,2);if(rv2.length>1&&rv2[0].m.cap&&rv2[0].v-rv2[1].v>=150)line.push(sanOf(n,rv2[0].m,E.legal(n,false)))}}
  out.push({k:kind,fen:E.fen?toFen(s):'',m:line.join(' '),v:b.v<90000?b.v:0})}
function toFen(s){let f='';for(let r=7;r>=0;r--){let e=0;for(let c=0;c<8;c++){const p=s.b[r*8+c];if(!p){e++;continue}if(e){f+=e;e=0}const ch=' pnbrqk'[Math.abs(p)];f+=p>0?ch.toUpperCase():ch}if(e)f+=e;if(r)f+='/'}
  const cs=(s.c&1?'K':'')+(s.c&2?'Q':'')+(s.c&4?'k':'')+(s.c&8?'q':'');
  return f+' '+(s.t===1?'w':'b')+' '+(cs||'-')+' '+(s.ep>=0?E.sqn(s.ep):'-')+' '+s.h+' '+s.f}
const lines=OPENINGS.filter(o=>!o.fen);let g=0;const T0=Date.now(),LIMIT=+(new URLSearchParams(location.search).get('t')||300)*1000;
function game(){if(g>=+(new URLSearchParams(location.search).get('g')||20)){document.getElementById('o').textContent=JSON.stringify(out);document.title='DONE '+out.length;return}
  g++;const op=lines[Math.floor(rnd()*lines.length)];let s=E.start();const toks=op.m.replace(/\{[^}]*\}/g,'').trim().split(/\s+/);
  const cut=Math.min(toks.length,4+Math.floor(rnd()*toks.length));
  for(let i=0;i<cut;i++){const ms=E.legal(s,false);const m=ms.find(x=>E.san(s,x,ms)===toks[i]);if(!m)break;s=E.make(s,m)}
  const hist=[];let cool=0,tense=false;
  for(let ply=0;ply<110;ply++){const ms=E.legal(s,false);if(!ms.length||s.h>=100)break;
    if(ply>2&&ply>=cool){const before=out.length;consider(s,hist,tense);if(out.length>before)cool=ply+8}
    let m;if(rnd()<.12)m=ms[Math.floor(rnd()*ms.length)];else{const r=E.search(s,{depth:2,time:400,noise:60});m=ms.find(x=>x.f===r.f&&x.t===r.t&&(x.p||0)===(r.p||0))}
    tense=!!(m.cap||E.inCheck(E.make(s,m)));s=E.make(s,m)}
  document.title='g'+g+' n'+out.length;setTimeout(game,0)}
setTimeout(game,0)})();
