// Poses every player of every song, without a screen. Prints what it finds as JSON. Run by tests/test_live.py.
import {createRequire} from 'node:module';
import {readFileSync,readdirSync} from 'node:fs';
import {join} from 'node:path';
const root=process.argv[2],files=process.argv[3].split(',');
console.warn=()=>{};
const THREE=createRequire(import.meta.url)(join(root,'vendor/three/three.min.js'));
const plans=readFileSync(join(root,'src/plans.js'),'utf8'),{PLANS,walkOn,GOLDEN,PILASTERS}=new Function(plans+'\nreturn{PLANS,walkOn,GOLDEN,PILASTERS}')();
const kit=new Function('THREE',"'use strict';\n"+plans+files.map(f=>readFileSync(join(root,'src/live',f+'.js'),'utf8')).join('\n'))(THREE);
const found={halls:kit.halls,songs:{},shapes:{}};
// Full versions are made as well, and every number in every shape must be a number.
function shapes(house){
  while(house.troupe.finish());
  for(const [name,k] of Object.entries(house.troupe.kinds))for(const g of [k.geometry,k.coarse])if(g&&!g.call&&!found.shapes[name+(g===k.coarse?' far':'')]){
    let bad=0,size=0;for(const a of Object.values(g.attributes))for(const v of a.array)if(!Number.isFinite(v))bad++;
    for(const v of g.attributes.position.array)size=Math.max(size,Math.abs(v));
    found.shapes[name+(g===k.coarse?' far':'')]={bad,size,triangles:g.index.count/3};
  }
}
// Everyone near is drawn once, in full or from afar, and eyelids move.
function closer(house){
  const lids=new Set(),who=house.players[0],heads=()=>{const c=[0,0];for(const [n,k] of Object.entries(house.troupe.kinds))if(/^head/.test(n)&&k.mesh){c[0]+=k.mesh.count;c[1]+=k.close.count}return c};
  house.players.forEach((p,i)=>{p.near=i<5});
  for(let t=20;t<34;t+=1/30){house.pose(t,.5);const [n,i]=who.look.lids[0],m=house.troupe.kinds[n].place;lids.add(Math.round(1e3*m[i*16+6]))}
  const now=heads();house.players.forEach(p=>{p.near=false});return{heads:now,lids:lids.size};
}
// Whether a player seen from above is on the platform, and not inside an organ that stands on it
function onStage([,,x,y],{floor,organ:[side,front]=[0,0]}){
  let inside=false;floor.forEach(([a,b],i)=>{const [c,d]=floor.at(i-1);if(b>y!==d>y&&x<(c-a)*(y-b)/(d-b)+a)inside=!inside});
  return inside&&!(Math.abs(x)<side&&y>front);
}
// Players and timpani that touch a pilaster of the organ in Vienna, as they are drawn
function squeezed(players){
  const hits=(x,y,r)=>PILASTERS.some(([a,out])=>Math.hypot(Math.max(0,Math.abs(x-a)-.25),Math.max(0,GOLDEN.face-out-.23-y))<r),found=[];
  for(const p of players){
    if(hits(p.place[0],p.place[1],.12))found.push(p.name);
    for(const d of p.drums||[]){const v=new THREE.Vector3(d.x,0,d.z).applyMatrix4(p.base);if(hits(v.x,-v.z,d.R))found.push(p.name+' drum')}
  }
  return found;
}
// Whoever plays the timpani, over the minute with the most changes of drum: how far in front of the body the hands stay, how far they are from crossing,
// how fast the player turns, and how far from the middle of the drum a stroke lands, in radii.
function drummed(house){
  const p=house.players.find(p=>p.drums);if(!p)return null;
  const {all,tune}=p.sticks,moves=all.filter((t,i)=>i&&tune[i]!==tune[i-1]),put=house.troupe.put,sticks=[];let torso,front=9,apart=9,turn=0,miss=0,from=0,old=null;
  all.forEach((t,i)=>{const n=s=>moves.filter(u=>u>=s&&u<s+60).length;if(i%10===0&&n(t)>n(from))from=t});
  house.troupe.put=(k,m)=>{if(k===p.chest[0])torso=m.clone();const n=p.beaters.indexOf(k);if(n>=0)sticks[n]=m.clone()};
  const hits=p.sticks.hands.map((h,n)=>h.map((t,i)=>[t,p.sticks.pitch[n][i]]));
  for(let t=from-3;t<from+60;t+=1/60){
    p.pose(t);if(t<from-1)continue;
    const back=torso.clone().invert(),[a,b]=p.arms.map(({at:{elements:m}})=>new THREE.Vector3(...[12,13,14].map(i=>m[i]+m[i-8]*.33)).applyMatrix4(back));
    front=Math.min(front,a.z,b.z);apart=Math.min(apart,a.x-b.x);
    if(old!==null)turn=Math.max(turn,Math.abs(p.facing-old)*60);old=p.facing;
    hits.forEach((h,n)=>h.forEach(([s,pitch])=>{if(Math.abs(s-p.late-t)>1/120)return;const d=p.drum(pitch),c=new THREE.Vector3(d.x,.88,d.z).applyMatrix4(p.base),e=new THREE.Vector3(0,0,.35).applyMatrix4(sticks[n]);miss=Math.max(miss,Math.hypot(e.x-c.x,e.z-c.z)/d.R)}));
  }
  house.troupe.put=put;return{front,apart,turn,miss,drums:p.drums.length};
}
// The way to the podium: on the platform, clear of everyone's chair, without a jump, and there at the end
function walks({enters,house,seats,conductor=[0,-.35]}){
  if(!enters)return null;
  const way=walkOn(house,conductor),plan=PLANS[house||'hall']();let off=0,close=9,step=0,old=null;
  for(let i=0;i<=400;i++){
    const p=way(i/400);if(!onStage([,,p[0],p[1]],plan))off++;
    for(const [,,x,y] of seats)close=Math.min(close,Math.hypot(x-p[0],y-p[1]));
    if(old)step=Math.max(step,Math.hypot(p[0]-old[0],p[1]-old[1]));old=p;
  }
  return{off,close,step:step*400,ends:Math.hypot(old[0]-conductor[0],old[1]-conductor[1]),begins:way(0)};
}
for(const file of readdirSync(join(root,'library/songs')).sort()){
  const data=JSON.parse(readFileSync(join(root,'library/songs',file),'utf8').slice(8,-3));
  const desks=Object.entries(data.parts).map(([name,p])=>({...p,name,value:0}));
  const house=new kit.House(data.stage,desks),everyone=[...house.players,...(house.conductor?[house.conductor]:[])],length=data.duration;
  shapes(house);const near=closer(house);
  let bad=0,fastest=0,early=0;
  const hand=({elements:m})=>[12,13,14].map(i=>m[i]+m[i-8]*.33);
  for(const from of [0,.35,.7,1]){
    let old=null;const start=from*Math.max(0,length-3);
    for(let t=start;t<start+3;t+=1/60){
      house.pose(t,.5);
      const now=everyone.map(p=>p.arms.map(a=>hand(a.at)));
      now.forEach((p,i)=>p.forEach((q,k)=>{
        if(!q.every(Number.isFinite))bad++;
        if(old&&!everyone[i].sticks)fastest=Math.max(fastest,Math.hypot(...q.map((v,j)=>v-old[i][k][j]))*60);
      }));
      old=now;
    }
  }
  // A string bow must stay on the hair, and be at the string when a note begins.
  for(const p of house.players)for(const [a,b] of p.line.bow)if(a<.069||a>.931||b<.069||b>.931)early++;
  found.songs[data.id]={squeezed:data.stage.house==='vienna'?squeezed(house.players):[],walk:walks(data.stage),drummed:drummed(house),off:data.stage.seats.filter(s=>!onStage(s,PLANS[data.stage.house||'hall']())).map(s=>s[0]),seats:data.stage.seats.length,players:house.players.length,people:everyone.length,near,bad,fastest,offbow:early,up:Math.min(...house.players.flatMap(p=>p.line.start.slice(0,200).map(t=>p.line.up(t)))),reach:Math.max(...everyone.map(p=>p.stretch)),shots:kit.direct(desks.map(d=>({...d,seen:kit.known(d.name)})),length).length};
}
console.log(JSON.stringify(found));
