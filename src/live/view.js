// The live view: the hall, the players, and the eyes of the listener.
// Each seat has a recording made for that very place: hall.py has the best seat, and places.py the others.
// at is where the eyes and ears are, look is what they face, and close is the same for a chamber group.
const SEATS={
  seat:{name:'Best seat',at:[0,-5.5,3.6],look:[0,4.4,1.1],fov:56,close:[0,-5.5,3.6],closeLook:[0,.2,.75],closeFov:38},
  front:{name:'Front row',at:[-4.4,-4.3,.25],look:[-.8,3.5,1.15],fov:64,close:[-1.6,-4.3,.25],closeLook:[0,.6,.95],closeFov:52},
  podium:{name:'Podium',at:[0,-.35,1.9],look:[0,5,.95],fov:76,close:[0,-1.3,1.35],closeLook:[0,1,1.05],closeFov:78},
  inside:{name:'Among the players',at:[0,6.2,1.35],look:[0,0,1.2],fov:72,close:[0,3,1.35],closeLook:[0,0,.95],closeFov:66},
  balcony:{name:'Balcony',at:[0,-24.7,6.1],look:[0,4,.9],fov:33,close:[0,-24.7,6.1],closeLook:[0,.6,1.2],closeFov:28},
};
// The balcony of the Golden Hall is further back and higher.
const GOLDEN_SEATS={...SEATS,balcony:{name:'Balcony',at:[0,-25.9,7],look:[0,4,2.2],fov:36,close:[0,-25.9,7],closeLook:[0,.6,1.6],closeFov:29}};
// In Amsterdam the balcony is lower, and the winds begin a step closer to the strings.
const GEBOUW_SEATS={...SEATS,inside:{...SEATS.inside,at:[0,5.45,1.35],close:[0,5.45,1.35]},balcony:{name:'Balcony',at:[0,-26.9,4.6],look:[0,4,2.0],fov:36,close:[0,-26.9,4.6],closeLook:[0,.6,1.4],closeFov:29}};
// In Berlin it is the first row of the highest terrace.
const SCHAROUN_SEATS={...SEATS,balcony:{name:'Balcony',at:[0,-23.1,6.7],look:[0,4,2.6],fov:44,close:[0,-23.1,6.7],closeLook:[0,.6,1.6],closeFov:32}};
// The halls that can be seen, by the names of src/halls.py. A song without one plays in the usual hall.
const HALLS={
  hall:{make:makeHall,seats:SEATS,riser,walls:HALL},
  // The timpani stand between two pilasters of the organ, where there is room for a pair of drums.
  vienna:{make:makeGolden,seats:GOLDEN_SEATS,riser:goldenRiser,timpani:{at:[-1.8,10.6],most:2},walls:{left:-GOLDEN.wide,right:GOLDEN.wide,ceiling:GOLDEN.ceiling,back:GOLDEN.face,far:GOLDEN.far}},
  amsterdam:{make:makeGebouw,seats:GEBOUW_SEATS,riser:gebouwRiser,walls:{left:-GEBOUW.wide,right:GEBOUW.wide,ceiling:GEBOUW.ceiling,back:GEBOUW.back,far:GEBOUW.far}},
  // above is where to look down from, when something hangs over the players.
  berlin:{make:makePhilharmonie,seats:SCHAROUN_SEATS,riser:scharounRiser,walls:SCHAROUN.heard,above:[0,-3.6,10.6]},
},hallOf=info=>HALLS[info?.house||'hall'];
// These move only the camera.
const VIEWS={follow:'Follow the music',above:'From above'};
// Which part to look at, chosen from how much each stands out against its own usual level
function direct(desks,length){
  const shots=[],usual=desks.map(d=>{const on=d.levels.filter(v=>v>8);return on.reduce((a,b)=>a+b,0)/Math.max(1,on.length)}),used=desks.map(()=>-99);
  let t=0,n=0;
  while(t<length){
    const long=n%4===0?9:7.5,a=Math.floor(t*10),b=Math.floor((t+long)*10);
    let best=-1,top=-1e9;
    desks.forEach((d,i)=>{
      if(d.crowd||!d.seen)return;
      let sum=0;for(let k=a;k<b;k++)sum+=d.levels[k]||0;
      // Who really plays in this stretch, and not only rings on in the hall
      let busy=0;for(let k=0;k<12;k++){const x=t+(k+.5)/12*long;if(d.notes.some(n=>n[0]<x+.3&&n[1]>x-.3))busy++}
      if(busy<7)return;
      const v=busy*1.5+sum/(b-a)-usual[i]*.75-Math.max(0,30-(t-used[i]))*1.1+(WINDS[d.name]?6:d.name==='Solo violin'?10:0);
      if(sum/(b-a)>18&&v>top){top=v;best=i}
    });
    // Begin wide, and come back to the whole orchestra and the conductor in between.
    const what=n%4===0||best<0?'wide':n%8===6?'conductor':desks[best].name;
    if(what===desks[best]?.name)used[best]=t;
    // Leave a little early, to be there when it begins.
    shots.push([Math.max(0,t-1),what]);t+=long;n++;
  }
  return shots;
}
function makeLive(canvas){
  const renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});
  renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.92;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(50,1,.08,90);
  scene.background=new T.Color('#0d0907');
  // Reflections come from a small room with warm lamps.
  const glow=new T.Scene();
  glow.add(new T.Mesh(new T.BoxGeometry(20,12,20),new T.MeshBasicMaterial({color:'#2e1d11',side:T.BackSide})));
  for(const [x,y,z,w,c] of [[-5,5.5,2,3,14],[5,5.5,2,3,14],[0,5.5,-6,5,9],[0,2,9.5,7,1.3],[-9.5,1,0,4,1.6],[9.5,1,0,4,1.6]]){const m=new T.Mesh(new T.BoxGeometry(w,.3+(y<4)*3,w),new T.MeshBasicMaterial());m.material.color.setRGB(c,c*.78,c*.5);m.position.set(x,y,z);glow.add(m)}
  const maker=new T.PMREMGenerator(renderer);scene.environment=maker.fromScene(glow,.03).texture;maker.dispose();
  // Each hall is built the first time a song plays in it. Only the one in use is drawn.
  let room=null;const rooms=new Map();
  function enter(hall){
    if(!rooms.has(hall)){const r=hall.make();rooms.set(hall,r);scene.add(r)}
    room=rooms.get(hall);for(const r of rooms.values())r.visible=r===room;
  }

  let house=null,info=null,desks=[],shots=[],mode='seat',focus=null,ratio=Math.min(2,devicePixelRatio),slow=0,seen=0,quiet=0,changed=true;
  const calm=matchMedia('(prefers-reduced-motion:reduce)');
  // Where the eyes are, what they look at and how wide they see
  const eye={p:spot(...SEATS.seat.at),to:spot(0,4.4,1.1),fov:56},goal={p:eye.p.clone(),to:eye.to.clone(),fov:56},look={yaw:0,pitch:0,zoom:1};
  const turned=()=>Math.abs(look.yaw)+Math.abs(look.pitch)>1e-4;
  function middle(name){const list=house.players.filter(p=>p.name===name),n=list.length;return list.length?[0,1,2].map(k=>list.reduce((a,p)=>a+p.place[k],0)/n):[0,4,0]}
  function shot(p,to,fov){goal.p.copy(spot(...p));goal.to.copy(spot(...to));goal.fov=fov}
  function near(x,y,h,size,wide){
    // Stand between the player and the front of the stage, above the heads of those in front.
    const far=Math.hypot(x,y+3),d=wide?3.1+size*.75:2.15,ux=-x/far,uy=(-3-y)/far;
    shot([x+ux*d+(wide?0:.25*Math.sign(ux||1)),y+uy*d,h+(wide?2.55:1.95)],[x,y,h+(wide?.95:1.12)],wide?46:38);
  }
  // A harp hides its strings and most of its player from the front.
  function beside(x,y,h){const a=Math.atan2(-3-y,-x)-1.05;shot([x+2.7*Math.cos(a),y+2.7*Math.sin(a),h+1.75],[x+.3*Math.cos(a+1.05),y+.3*Math.sin(a+1.05),h+1.02],40)}
  function aim(t){
    if(focus){
      if(focus===house.conductor)return shot([focus.x+1.5,focus.y+3.1,2.35],[focus.x,focus.y,1.55],36);
      const [x,y,h]=focus.place;if(focus.name==='Harp')return beside(x,y,h);return near(x,y,h+(focus.stands?.35:0),0,false);
    }
    const small=(info.scale??1)<1;
    if(mode==='above')return shot(small?[0,-3.4,6.4]:hallOf(info).above||[0,-3.2,12.8],small?[0,.2,.4]:[0,5.2,0],small?44:hallOf(info).above?60:52);
    if(mode==='follow'){
      const [from,what]=shots[Math.max(0,last(shots.map(s=>s[0]),t))]||[0,'wide'],u=(t-from)/8;
      if(what==='conductor'&&house.conductor)return shot([1.8-1.1*u,3.5,2.5],[0,-.3,1.5],38);
      if(what!=='wide'&&what!=='conductor'){
        const list=house.players.filter(p=>p.name===what),[x,y,h]=middle(what),size=Math.max(...list.map(p=>Math.hypot(p.place[0]-x,p.place[1]-y)));
        if(what==='Harp'){beside(x,y,h);goal.p.x+=.5*(u-.5);return}
        near(x,y,h+(list[0].stands?.3:0),Math.min(size,3),list.length>1||list[0].stands);goal.p.x+=.5*(u-.5);return;
      }
      return shot([2.2*(u-.5),small?-3.6:-5.1,small?2.5:3.5],small?[0,.3,.9]:[0,4.2,1.1],small?46:54);
    }
    const all=hallOf(info).seats,s=all[mode]||all.seat;
    return small?shot(s.close,s.closeLook,s.closeFov):shot(s.at,s.look,s.fov);
  }
  const lens=()=>{
    const wide=camera.aspect<1.25?1.25/camera.aspect:1;
    return clamp(2*Math.atan(Math.tan(eye.fov*Math.PI/360)*look.zoom*Math.min(1.5,wide))*180/Math.PI,9,88);
  };
  function size(){
    const w=canvas.clientWidth,h=canvas.clientHeight;
    if(!w||!h)return false;
    const need=renderer.getSize(new T.Vector2());
    if(need.x!==w||need.y!==h||renderer.getPixelRatio()!==ratio){renderer.setPixelRatio(ratio);renderer.setSize(w,h,false);camera.aspect=w/h;changed=true}
    return true;
  }
  const api={
    seats:SEATS,views:VIEWS,scene,camera,renderer,stats:{},
    get mode(){return focus?'':mode},get house(){return house},get focus(){return focus},
    song(data,list){
      if(house){scene.remove(house.group);house.dispose()}
      info=data;desks=list;focus=null;enter(hallOf(info));
      for(const d of desks)d.seen=info.seats.some(s=>s[0]===d.name)&&known(d.name);
      house=new House(info,desks);scene.add(house.group);
      shots=direct(desks,Math.max(...desks.map(d=>d.levels.length))/10);
      seen=0;changed=true;aim(0);eye.p.copy(goal.p);eye.to.copy(goal.to);eye.fov=goal.fov;
    },
    view(name){mode=name;focus=null;look.yaw=look.pitch=0;look.zoom=1;changed=true},
    turn(dx,dy){const k=lens()/canvas.clientHeight*Math.PI/180;look.yaw+=dx*k;look.pitch=clamp(look.pitch+dy*k,-1.2,1.2);changed=true},
    zoom(k){look.zoom=clamp(look.zoom*k,.16,1.6);changed=true},
    // The player under the pointer
    find(e){
      if(!house)return null;
      const r=canvas.getBoundingClientRect(),v=V();let best=null,close=1e9;
      for(const p of [...house.players,...(house.conductor?[house.conductor]:[])]){
        if(!p.face)continue;
        const at=k=>{v.setFromMatrixPosition(p.face);v.y+=k;const depth=v.distanceTo(camera.position);v.project(camera);return[(v.x+1)/2*r.width,(1-v.y)/2*r.height,v.z<1,depth]};
        const [x,y,front,depth]=at(.05),[,low]=at(-.55),span=Math.max(12,low-y);
        if(!front)continue;
        const dx=e.clientX-r.left-x,dy=e.clientY-r.top-clamp(e.clientY-r.top,y,low),d=Math.hypot(dx,dy);
        if(d<span*.42&&depth+d/span<close){close=depth+d/span;best={player:p,d:{name:p.name||'Conductor'},left:x,top:y-span*.25}}
      }
      return best;
    },
    visit(p){focus=p;look.yaw=look.pitch=0;look.zoom=1;changed=true},
    draw(t,playing){
      if(!house||!size())return;
      const now=performance.now(),dt=Math.min(.1,(now-(seen||now-16))/1000);seen=now;
      aim(t);
      // Glide to the new place. Long moves rise a little, over the heads.
      const go=calm.matches?1:1-Math.exp(-dt*(mode==='follow'&&!focus?1.25:2.6)),away=eye.p.distanceTo(goal.p)+eye.to.distanceTo(goal.to)+Math.abs(eye.fov-goal.fov)*.05;
      if(away>.004){
        // Rise over the heads on the way to another seat, and come down on arrival.
        const far=Math.hypot(goal.p.x-eye.p.x,goal.p.z-eye.p.z),y=goal.p.y;
        if(!calm.matches&&(mode!=='follow'||focus))goal.p.y+=clamp((far-.5)*.4,0,2.2);
        eye.p.lerp(goal.p,go);goal.p.y=y;eye.to.lerp(goal.to,go);eye.fov=mix(eye.fov,goal.fov,go);changed=true}
      quiet=playing||changed||t!==api.then?0:quiet+1;api.then=t;changed=false;
      if(quiet>40)return;
      let force=0,n=0;for(const d of desks)if(!d.crowd){force+=d.value||0;n++}
      api.force=mix(api.force||0,n?force/n/100:0,.06);
      const began=performance.now(),lead=house.conductor;
      // You are the conductor while you stand on the podium.
      if(lead)lead.away=eye.p.distanceTo(spot(lead.x,lead.y,1.9))<1.1;
      if(house.troupe.finish())changed=true;
      const f0=lens();house.watch(eye.p,camera.getWorldDirection(V()),f0);house.pose(t,clamp(api.force*1.5));
      camera.position.copy(eye.p);camera.up.set(0,1,0);camera.lookAt(eye.to);
      if(turned()){camera.rotation.reorder('YXZ');camera.rotation.y+=look.yaw;camera.rotation.x=clamp(camera.rotation.x+look.pitch,-1.45,1.45);camera.rotation.z=0}
      const f=lens();if(camera.fov!==f){camera.fov=f}camera.updateProjectionMatrix();
      renderer.render(scene,camera);
      api.stats={pose:performance.now()-began,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,ratio};
      // Lower the resolution on a slower Mac rather than fall behind.
      if(playing&&document.visibilityState==='visible'){slow=dt>.028?slow+1:Math.max(0,slow-.5);if(slow>45&&ratio>1){ratio=Math.max(1,ratio-.25);slow=0}}
    },
  };
  canvas.addEventListener('webglcontextrestored',()=>{changed=true});
  return api;
}
return {makeLive,House,Line,Baton,direct,known,halls:Object.fromEntries(Object.entries(HALLS).map(([k,{seats,walls}])=>[k,{seats,walls}]))};
