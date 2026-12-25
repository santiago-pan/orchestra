// Each player, from the parts in people.js and instruments.js, posed for a moment of the music.
const M=()=>new T.Matrix4(),Q=()=>new T.Quaternion(),ONE=V(1,1,1);
const euler=(x,y,z)=>Q().setFromEuler(new T.Euler(x,y,z)),pose=(p,q=Q())=>M().compose(Array.isArray(p)?V(...p):p,q,ONE);
// A matrix at p whose z axis is along z, and whose y axis is as near as possible to y
function frame(p,z,y,out=M()){
  z=z.clone().normalize();const x=y.clone().cross(z).normalize();
  return out.makeBasis(x,z.clone().cross(x),z).setPosition(p);
}
// The same with y along a limb
function bone(p,y,z,out=M()){
  const x=y.clone().cross(z).normalize();return out.makeBasis(x,y,x.clone().cross(y)).setPosition(p);
}
const between=(a,b,u)=>{
  if(u<=0)return a;if(u>=1)return b;
  const p=V(),q=Q(),s=V(),p2=V(),q2=Q();a.decompose(p,q,s);b.decompose(p2,q2,s);return M().compose(p.lerp(p2,u),q.slerp(q2,u),ONE);
};
const way=(m,x,y,z)=>V(x,y,z).transformDirection(m),point=(m,x,y,z)=>V(x,y,z).applyMatrix4(m);

// body, nut, depth, wood, waist, chin rest, endpin | open strings | bow | how it is held
const STRINGS={
  Violins:{size:[.355,.485,.032,'#7d3512',1,true],open:[55,62,69,76],bow:.64,thick:1},
  Violas:{size:[.415,.565,.037,'#66290e',1,true],open:[48,55,62,69],bow:.64,thick:1.1},
  Cellos:{size:[.755,1.03,.115,'#702e10',1,false],open:[36,43,50,57],bow:.59,thick:1.4,low:true,pin:.34},
  'Double bass':{size:[1.12,1.55,.19,'#5a250d',.96,false],open:[28,33,38,43],bow:.54,thick:1.7,low:true,pin:.17,stands:true},
};
const SAME={'Solo violin':'Violins','Violins II':'Violins','Violin I':'Violins','Violin II':'Violins',Viola:'Violas',Cello:'Cellos'};
const STICKS={Timpani:1,Glockenspiel:1,'Snare drum':1},CRASH={'Bass drum':1,Cymbals:1,Triangle:1},KEYS={Harpsichord:1},known=n=>!!(STRINGS[SAME[n]||n]||WINDS[n]||STICKS[n]||CRASH[n]||KEYS[n]||n==='Harp');
// Where players look. Violins and cellos turn a little towards the audience.
const LOOK=n=>/^(Viol|Cell)/.test(n)?[0,-1.6]:n==='Double bass'?[0,-.6]:[0,-1.2];

// Which drum plays which pitch, from low to high. Notes that follow each other quickly are on drums side by side, and rare ones share a drum, which is tuned again.
function sharing(line,pitches,n){
  const quick=[];line.high.forEach((p,i)=>{if(i&&p!==line.high[i-1]&&line.start[i]-line.start[i-1]<1.5)quick.push([pitches.indexOf(line.high[i-1]),pitches.indexOf(p)])});
  let best=pitches.map((_,i)=>Math.min(i,n-1)),least=1e9;
  // Every way to cut the row of pitches into n groups
  for(let cuts=0;cuts<1<<Math.max(0,pitches.length-1);cuts++){
    const on=[0];for(let i=1;i<pitches.length;i++)on.push(on[i-1]+(cuts>>(i-1)&1));
    if(on[on.length-1]!==Math.min(n,pitches.length)-1)continue;
    const cost=quick.reduce((a,[p,q])=>a+[3,1,2.5][Math.abs(on[p]-on[q])],0);if(cost<least){least=cost;best=on}
  }
  return best;
}

class Player{
  constructor(house,name,x,y,line,desk,seed){
    const r=chance(seed*7919+13);for(let i=0;i<4;i++)r();
    Object.assign(this,{house,name,line,desk,late:(r()-.5)*.03,phase:r()*6.28,big:.9+.22*r(),stretch:0});
    this.string=STRINGS[SAME[name]||name];this.wind=WINDS[name]&&house.winds[name];
    this.solo=name==='Solo violin';this.stands=!!(this.string?.stands||this.solo||STICKS[name]||CRASH[name]);this.hip=this.stands?HIP.standing:HIP.seated;
    let h=house.riser(x,y),[tx,ty]=this.solo?[x+.9,y-2]:LOOK(name),turn=Math.atan2(tx-x,y-ty);
    if(name==='Timpani'){const far=Math.hypot(x,y),k=(far+.4)/far;[x,y]=house.timpani?.at||[x*k,y*k];h=house.riser(x,y)}
    if(name==='Harpsichord'){x-=1.2;turn=Math.PI/2}
    this.base=pose(spot(x,y,h),euler(0,turn+(r()-.5)*.10,0));this.place=[x,y,h];this.turn=turn;
    const who=looks(r),add=(k,t)=>house.troupe.add(k,t),{woman,skin}=who,cut=woman?'B':'A';this.broad=woman?.169:SHOULDER[0];
    const wide=this.string?.low&&!this.stands||name==='Harp';
    this.chest=[add(woman?who.dress?'chestB':'chestC':'chestA'),...(who.dress?[add('bust',skin)]:[])];this.legs=add(this.stands?'stand':wide?'wide':who.skirt?'legsB':'legsA');
    this.look=new Face(house,who,this.phase);const flat=name==='Harp'||name==='Harpsichord'?'open':'grip';
    this.arms=[1,-1].map(side=>({side,upper:add('upper'+cut),lower:add('lower'+cut),hand:add(flat+(side>0?'L':'R'),skin)}));
    if(!this.stands)house.fix(add('chair'),this.base);
    if(this.string?.stands)house.fix(add('stool'),this.base);
    if(this.string){this.fiddle=add(house.fiddle(SAME[name]||name));this.stick=add(house.bow(SAME[name]||name))}
    if(this.wind)this.pieces=this.wind.map(([k,part])=>[add(k),part]);
    this.furnish(add);
    const low=M().makeTranslation(0,this.hip,0);this.seat=M().multiplyMatrices(this.base,low);
    if(!this.stands)house.fix(this.legs,this.seat);
  }
  // Instruments that stand on the floor
  furnish(add){
    const {name,house,base}=this,at=(x,y,z,rx=0,ry=0)=>M().multiplyMatrices(base,pose([x,y,z],euler(rx,ry,0)));
    if(name==='Timpani'){
      const pitches=[...new Set(this.line.high)].sort((a,b)=>a-b),n=clamp(pitches.length,2,house.timpani?.most||3),on=sharing(this.line,pitches,n);
      // In an arc before the player. Three of them stand as close as they can, so that none is at the player's side.
      const size=i=>.37-.025*i,step=i=>n>2?2*Math.asin((size(i)+size(i+1)+.03)/2/.86):.98,angles=[0];
      for(let i=0;i<n-1;i++)angles.push(angles[i]-step(i));
      this.drums=angles.map((v,i)=>{const a=v-angles[n-1]/2;return{x:Math.sin(a)*.86,z:Math.cos(a)*.86-(n>2?.10:.06),R:size(i)}});
      this.drum=p=>this.drums[on[pitches.indexOf(p)]??0];
      this.drums.forEach((d,i)=>{for(const k of house.kettle(i,d.R))house.fix(add(k),at(d.x,.88,d.z))});
    }
    if(name==='Glockenspiel')house.fix(add(house.thing('bars',bars)),at(0,0,.42));
    if(name==='Snare drum')house.fix(add(house.thing('snare drum',snareDrum,'lacquer')),at(0,.90,.50,.10));
    if(STICKS[name]){
      this.sticks=new Sticks(this.line,{Timpani:.62,'Snare drum':.4}[name]||9,this.drums?p=>this.drum(p).x:null);
      const k=name==='Snare drum'?house.thing('drumstick',drumstick):house.thing('mallet',mallet);this.beaters=[add(k),add(k)];
    }
    if(name==='Bass drum'){house.fix(add(house.thing('big drum',bigDrum,'lacquer')),at(.50,1.02,.32));this.beater=add(house.thing('beater',beater))}
    if(name==='Cymbals'){const k=house.thing('plate',plate,'metalwood');this.plates=[add(k),add(k)]}
    if(name==='Triangle'){this.hung=add(house.thing('triangle',triangle,'metalwood'));this.beater=add(house.thing('striker',striker,'metalwood'))}
    if(name==='Harpsichord')house.fix(add(house.thing('harpsichord',harpsichord,'lacquer')),at(0,0,.47));
    if(name==='Harp')house.fix(add(house.thing('harp',harp,'metalwood')),at(-.13,0,.34,-.27));
  }
  // Bend an arm so that the palm reaches a point. elbow and palm are directions.
  reach(arm,torso,to,elbow,palm){
    const [a,b]=ARM,s=point(torso,(this.broad||SHOULDER[0])*arm.side,SHOULDER[1],SHOULDER[2]),d=to.clone().sub(s);let far=d.length();
    // For a long reach the shoulder comes along, by three centimetres at most.
    const give=clamp(far-a-b+.002,0,.03);if(give){s.addScaledVector(d,give/far);d.multiplyScalar(1-give/far);far-=give}
    const L=clamp(far,.12,a+b-.002);
    this.stretch=Math.max(this.stretch,far-L);
    d.divideScalar(far||1);
    const x=(a*a-b*b+L*L)/(2*L),y=Math.sqrt(Math.max(0,a*a-x*x)),side=elbow.addScaledVector(d,-elbow.dot(d)).normalize();
    const e=s.clone().addScaledVector(d,x).addScaledVector(side,y),end=s.clone().addScaledVector(d,L),put=this.house.troupe;
    put.put(arm.upper,bone(s,e.clone().sub(s).normalize(),side));
    const m=bone(e,end.sub(e).normalize(),palm);put.put(arm.lower,m);put.put(arm.hand,m,this.near);arm.at=m;
  }
  pose(t){
    t+=this.late;
    const {line,house,phase}=this,put=(k,m)=>house.troupe.put(k,m),i=line.at(t),on=line.sounds(t,i),up=line.up(t),force=(this.desk.value||0)/100;
    const sway=Math.sin(t*.83+phase)*.018+Math.sin(t*.37+phase*2)*.014,push=i>=0?Math.exp(-Math.max(0,t-line.start[i])/.16)*clamp((line.force[i]-55)/60):0;
    const into=up*(.05+.07*force*this.big),breath=line.from.length?Math.exp(-(((t-(line.from[last(line.from,t)+1]??1e9)+.28)/.16)**2)):0;
    let lean=.02+into+.035*push-.05*breath+(this.string?.stands?.17:0)+(STICKS[this.name]?.10:0),twist=sway*.8,roll=sway*(.6+force);
    const u=this.string&&line.bow.length?clamp(line.bowAt(t,i)+(this.phase-3.14)*.012,.05,.95):.4;
    if(this.string)twist+=(u-.5)*-.09*up;
    const seat=this.drums?this.turned(t):this.seat,torso=M().multiplyMatrices(seat,pose([0,0,0],euler(lean,twist,roll)));
    for(const k of this.chest)put(k,torso);if(this.stands)put(this.legs,seat);
    let nod=[.06+.05*push+.03*Math.sin(t*.5+phase),sway*2,0];
    if(this.string&&!this.string.low){const v=up;nod=[mix(.06,.12,v)+.03*push,mix(sway*3,.52,v),mix(0,-.13,v)]}
    else if(this.string)nod=[.14+.05*push,.10*up+sway*2,.06*up];
    else if(this.wind)nod=[mix(.05,0,up)*1+.02,mix(sway*3,0,up),0];
    if(this.drums)nod[1]-=.4*this.facing;
    const head=M().multiplyMatrices(torso,pose(NECK,euler(...nod)));
    // Eyes on the music, and now and then on the conductor
    const lead=house.conductor,far=this.string?.low?.98:.80;
    this.look.pose(t,head,this.near,(n,dice)=>lead&&dice(n)<.30?spot(lead.x,lead.y,1.72):this.solo?point(this.base,(dice(n+9)-.3)*1.6,1.35,3):point(this.base,(dice(n+9)-.5)*.30,this.stands?1.25:.88,far));
    if(this.string)this.bowing(t,i,on,up,u,torso);
    else if(this.wind)this.blowing(t,i,on,up,torso,force);
    else if(this.sticks)this.striking(t,torso);
    else if(CRASH[this.name])this.crashing(t,i,torso);
    else this.plucking(t,i,torso);
    this.face=head;
  }
  bowing(t,i,on,up,u,torso){
    const s=this.string,line=this.line,[body,nut]=s.size,k=body/.355,put=(a,b)=>this.house.troupe.put(a,b),[left,right]=this.arms;
    const lead=.08*k**.35,high=line.slide(t,(_,p)=>{let n=0;while(n<3&&s.open[n+1]<=p)n++;return n},i,lead),semis=line.slide(t,(_,p)=>{let n=0;while(n<3&&s.open[n+1]<=p)n++;return Math.max(0,p-s.open[n])},i,lead);
    let I;
    if(s.low){
      I=M().multiplyMatrices(this.seat,s.stands?frame(V(.02,-.79,.44),V(.17,.95,-.20),V(-.05,.2,1)):frame(V(.0,-.16,.43),V(.13,.93,-.34),V(-.03,.34,.94)));
    }else{
      const play=M().multiplyMatrices(torso,frame(V(.050,.592,.052),V(.62,.05+.02*Math.sin(t*.7+this.phase),.78),V(-.42,1,.1)));
      const lap=M().multiplyMatrices(this.seat,frame(V(.115,.115,.20),V(.10,.97,.10),V(-.55,-.02,.9)));
      I=between(lap,play,up);
    }
    put(this.fiddle,I);
    // Left hand on the string, with vibrato on longer notes
    const bridge=.195*k,shake=on&&line.end[i]-line.start[i]>.28?Math.sin(t*36+this.phase)*.0035*clamp((t-line.start[i]-.1)/.15)*k**.5:0;
    const z=mix(nut-.03*k,bridge+(nut-bridge)*2**(-Math.max(.8,semis)/12),up)+shake,across=(high-1.5)*.0065*k;
    const tip=point(I,(s.low?-1:-1)*across,.030*k,z),palm=s.low?way(I,.80,-.60,-.05):way(I,-.92,-.35,-.1);
    this.reach(left,torso,tip.addScaledVector(palm,-.052),s.low?way(this.base,.9,-.35,.1):way(this.base,.35,-1,.15),palm);
    // Right hand on the bow
    const f=s.low?1:-1,tilt=s.low?mix(-.28,.30,high/3):mix(.36,-.30,high/3),c=Math.cos(tilt),n=Math.sin(tilt);
    const next=line.start[i+1]??1e9,quiet=i<0||t>line.end[i]?smooth((t-(line.end[i]??-9)-.08)/.25)*smooth((next-t-.03)/.22):0;
    const along=way(I,-f*c,-n,0),above=way(I,-f*-n*-1,c,0),touch=point(I,f*n*.012*k*-1,.0355*k+.05*quiet*up,(s.stands?.275:.235)*k);
    const play=frame(touch.addScaledVector(along,-(u*(s.bow-.09)+.05)),along,above);
    let rest;
    if(s.stands)rest=M().multiplyMatrices(this.seat,frame(V(-.36,-.02,.22),V(-.12,-.85,.35),V(0,.3,1)));
    else rest=M().multiplyMatrices(this.seat,s.low?frame(V(-.31,.17,.20),V(-.25,-.10,.95),V(0,1,.1)):frame(V(-.17,.15,.24),V(.12,.45,.80),V(0,1,-.4)));
    const B=between(rest,play,up);put(this.stick,B);
    const hold=way(B,-.15,-1,.1);
    this.reach(right,torso,point(B,.006,.056,.03),s.low?way(this.base,-1,-.35,-.05):way(this.base,-.9,mix(-.25,-.8,high/3),.0),hold);
  }
  blowing(t,i,on,up,torso,force){
    const w=WINDS[this.name].made,[pos,turn]=w.rest,line=this.line,lift=Math.sin(t*.9+this.phase)*.02+.035*force*(on?1:0);
    const play=M().multiplyMatrices(torso,pose(MOUTH,euler(-lift+.03,0,Math.sin(t*.6+this.phase)*.012)));
    const lap=M().multiplyMatrices(torso,pose([MOUTH[0]+pos[0],MOUTH[1]+pos[1],MOUTH[2]+pos[2]],euler(...turn)));
    const I=between(lap,play,up),pull=this.name==='Trombone'?up*line.slide(t,(_,p)=>[0,.065,.13,.195,.26,.32,.37][((10-p%12)+12)%12%7],i,.11):0;
    for(const [k,part] of this.pieces)this.house.troupe.put(k,part==='slide'&&pull?M().multiplyMatrices(I,M().makeTranslation(0,-.02*pull,pull)):I);
    const tap=i>=0?Math.exp(-Math.max(0,t-line.start[i])/.05)*.006*(line.high[i]%3-1):0;
    this.arms.forEach((arm,n)=>{
      const [x,y,z]=w.hands[n],s=arm.side,pull2=n?pull:0,[palm,off,elbow]=GRIP[this.name]?.[n]||[[-s*.75,-.1,-.6],.042,[s*.75,-1,.05]];
      const p=way(I,...palm);
      this.reach(arm,torso,point(I,x,y,z+pull2+tap).addScaledVector(p,-off),way(this.base,...elbow),p);
    });
  }
  // Whoever plays the timpani turns to the drums of the next moment, no faster than a person would.
  turned(t){
    const way=p=>{const d=this.drum(p)||this.drums[0];return Math.atan2(d.x,d.z)},{all,tune}=this.sticks,since=Math.abs(t-(this.then??-9));
    let sum=0,n=0;for(let i=last(all,t-.25)+1;i<all.length&&all[i]<t+.8;i++){sum+=way(tune[i]);n++}
    const want=.85*(n?sum/n:way(this.sticks.now(t))),most=2.6*since;
    this.facing=since>.5?want:this.facing+clamp((want-this.facing)*(1-Math.exp(-7*since)),-most,most);
    return M().multiplyMatrices(this.seat,M().makeRotationY(this.facing));
  }
  striking(t,torso){
    if(this.drums)return this.drumming(t,torso);
    this.arms.forEach((arm,n)=>{
      const [h,p]=this.sticks.at(n,t),up=this.line.up(t),lift=mix(.10,h,up);
      let x,y,z;
      if(this.name==='Snare drum'){x=arm.side*.045;z=.50;y=.895}
      else{const u=clamp((p-77)/32);x=.40-.8*u+arm.side*.02;z=.44;y=.915}
      const old=this['aim'+n]||(this['aim'+n]=[x,z]),k=Math.abs(t-(this.then??t))>.5?1:.28;old[0]+=(x-old[0])*k;old[1]+=(z-old[1])*k;
      const to=point(this.base,old[0],y+.02+.26*lift,old[1]),near=Math.hypot(old[0],old[1]),grip=point(this.base,old[0]*(1-.33/near)+arm.side*.05,y+.09+.13*lift,old[1]*(1-.33/near)-.02);
      const z1=to.sub(grip);const B=frame(grip,z1,V(0,1,0));this.house.troupe.put(this.beaters[n],B);
      this.reach(arm,torso,point(B,0,.032,0),way(this.base,arm.side,-.45,-.25),way(B,-arm.side*.25,-1,0));
    });
    this.then=t;
  }
  // Both sticks on the timpani. Everything is measured from the player as they stand turned, so that the hands stay in front and on their own sides.
  drumming(t,torso){
    const front=M().multiplyMatrices(this.base,M().makeRotationY(this.facing)),c=Math.cos(this.facing),s=Math.sin(this.facing);
    this.arms.forEach((arm,n)=>{
      const [h,p]=this.sticks.at(n,t),lift=mix(.10,h,this.line.up(t)),d=this.drum(p)||this.drums[0],r=1-.62*d.R/Math.hypot(d.x,d.z);
      const aim=[d.x*r+arm.side*.07*c,d.z*r-arm.side*.07*s],old=this['aim'+n]||(this['aim'+n]=aim),since=Math.abs(t-(this.then??-9)),k=since>.5?1:1-Math.exp(-30*since);
      old[0]+=(aim[0]-old[0])*k;old[1]+=(aim[1]-old[1])*k;
      const x=old[0]*c-old[1]*s,z=old[0]*s+old[1]*c,near=Math.hypot(x,z),back=1-.33/near;
      const grip=point(front,arm.side*Math.max(.04,arm.side*x*back+.05),.98+.13*lift,Math.max(.27,z*back-.02)),aimed=point(front,x,.91+.26*lift,z).sub(grip),far=aimed.length();
      // For a drum further off, the hand goes along until the stick reaches it.
      if(far>.345)grip.addScaledVector(aimed,1-.345/far);
      const B=frame(grip,aimed,V(0,1,0));
      this.house.troupe.put(this.beaters[n],B);
      this.reach(arm,torso,point(B,0,.032,0),way(front,arm.side,-.7,-.25),way(B,-arm.side*.25,-1,0));
    });
    this.then=t;
  }
  // One stroke at a time: a pair of cymbals, a triangle, or the big drum with a beater
  crashing(t,i,torso){
    const {line,base}=this,up=line.up(t),since=i<0?9:t-line.start[i],to=(line.start[i+1]??1e9)-t,away=Math.min(clamp(to/.24)**.8,smooth(since/.34)),put=(k,m)=>this.house.troupe.put(k,m);
    if(this.plates){
      const y=mix(1.0,1.31,up)+.03*away*up,z=mix(.24,.37,up),d=mix(.25,.016+.19*away,up);
      this.arms.forEach((arm,n)=>{
        const s=arm.side,out=way(base,s,.16*away*s*-1,-.10*away),p=point(base,s*d,y+s*.07*away*up,z);
        put(this.plates[n],frame(p,way(base,0,0,1),out));
        this.reach(arm,torso,p.addScaledVector(out,.095),way(base,s*.8,-.9,-.35),out.clone().negate());
      });
      return;
    }
    const [left,right]=this.arms;
    if(this.hung){
      // The left hand holds it before the face. It swings a little after a stroke, and in a roll the beater runs to and fro.
      const hold=point(base,mix(.13,.07,up),mix(1.24,1.47,up),mix(.30,.36,up)),swing=.10*Math.exp(-since*1.6)*Math.sin(since*9)*up;
      const T1=frame(hold,way(base,.15,0,1),way(base,Math.sin(swing),Math.cos(swing),0));put(this.hung,T1);
      const rolling=i>=0&&t<line.end[i]&&line.end[i]-line.start[i]>.7,back=rolling?.25+.25*Math.sin(since*40):away;
      const touch=point(T1,-.01,TRIANGLE[2]-.012-.075*back,.004),B1=frame(touch,way(base,.86,mix(.1,.42,up),.30),V(0,1,0)).multiply(M().makeTranslation(0,0,-.165));put(this.beater,B1);
      this.reach(right,torso,point(B1,0,.03,-.02),way(base,-1,-.6,-.25),way(B1,.15,-1,0));
      this.reach(left,torso,point(T1,.01,.035,-.01),way(base,.7,-1,-.1),way(base,-.75,-.35,.35));
      return;
    }
    const lift=mix(.75,away,up);
    const grip=point(base,mix(-.09,-.25,lift),mix(1.04,1.08,lift),.31),B=frame(grip,way(base,1,.62*lift,.10+.25*lift),V(0,1,0));
    put(this.beater,B);
    this.reach(right,torso,point(B,0,.034,0),way(base,-1,-.5,-.35),way(B,.15,-1,0));
    // The other hand lies on the drum, ready to stop it.
    this.reach(left,torso,point(base,.262,mix(1.02,1.16,up),.17),way(base,.5,-.7,-.6),way(base,1,0,.1));
  }
  plucking(t,i,torso){
    const {line,name}=this,up=line.up(t),hit=i>=0?Math.exp(-Math.max(0,t-line.start[i])/.07):0;
    const p=i>=0?[line.low[i],line.high[i]]:[52,64];
    this.arms.forEach((arm,n)=>{
      const s=arm.side,want=n?p[1]:p[0],key='hand'+n,old=this[key]??want;
      const now=this[key]=Math.abs(t-(this.then??t))>.5?want:old+(want-old)*.25;
      if(name==='Harp'){
        const u=clamp((now-36)/50),pull=.03*hit;
        this.reach(arm,torso,point(this.seat,-.13+s*.075,mix(.42,.62,u)+(1-up)*-.2,mix(.50,.30,u)-pull),way(this.base,s,-.5,-.1),way(this.base,-s,-.1,-.2));
      }else{
        const x=.38-.76*clamp((now-29)/60)+s*.05;
        this.reach(arm,torso,point(this.seat,x,mix(.10,.285-.014*hit+.012,up),mix(.22,.375,up)),way(this.base,s*.8,-.8,-.1),way(this.base,0,-1,.15));
      }
    });
    this.then=t;
  }
}
// Palm direction, distance from the instrument, and elbow direction for hands that hold differently
const GRIP={
  Flute:[[[.15,-.2,-.97],.040,[.8,-1,.1]],[[.0,.2,.97],.032,[-.8,-1,-.1]]],
  Piccolo:[[[.15,-.2,-.97],.040,[.8,-1,.1]],[[.0,.2,.97],.032,[-.8,-1,-.1]]],
  Trumpet:[[[-.9,.1,.2],.040,[.9,-1,0]],[[.55,-.75,.2],.040,[-1,-.75,0]]],
  Trombone:[[[-.9,.1,.2],.040,[.9,-1,0]],[[.8,.1,.3],.030,[-.7,-1,0]]],
  Tuba:[[[-.85,.1,-.35],.052,[.8,-1,0]],[[.1,-.75,-.6],.036,[-1,-.45,-.1]]],
  Horn:[[[-.45,-.1,-.88],.042,[1,-.8,0]],[[.55,.1,.75],.02,[-1,-.6,-.4]]],
  Bassoon:[[[-.8,-.1,-.5],.045,[1,-.7,0]],[[.75,.1,-.5],.045,[-1,-.6,-.1]]],
};

// The conductor walks on when the song has an entrance, stands on the podium and beats time.
class Conductor{
  constructor(house,info){
    this.house=house;this.baton=new Baton(info.beats);this.enters=info.enters;[this.x,this.y]=info.conductor;if(this.enters)this.way=walkOn(info.house,info.conductor);
    const add=(k,t)=>house.troupe.add(k,t);
    const skin='#c68f6a';this.chest=add('chestT');this.legs=[add('leg'),add('leg')];this.look=new Face(house,{face:4,skin,hair:4,tone:'#a5a19b',iris:'#4d6a80'},2.2);
    this.arms=[1,-1].map(side=>({side,upper:add('upperA'),lower:add('lowerA'),hand:add(side>0?'openL':'gripR',skin)}));
    this.rod=add(house.thing('rod',()=>merge([...tint('#f4efe4',rod(V(0,0,-.03),V(0,0,.36),.0032,.0014,6)),...tint('#8a5a30',ball(.012,0,0,-.03,1,1,1.7,8,6))])));
    house.fix(add(house.thing('podium',()=>merge([...tint('#5b3520',box(1.15,.20,1.05,0,.10,0)),...tint('#7a2a25',box(1.07,.012,.97,0,.206,0)),...tint('#c99a4c',...[[-.52,.47],[.52,.47]].map(([x,z])=>rod(V(x,.2,z),V(x,1.15,z),.016)),rod(V(-.52,1.15,.47),V(.52,1.15,.47),.018),rod(V(-.52,.72,.47),V(.52,.72,.47),.010))]))),pose(spot(this.x,this.y+.02,0)));
    house.fix(add('desk'),pose(spot(this.x,this.y+.78,.02),Q()));house.fix(add('sheet'),pose(spot(this.x,this.y+.78,.02),Q()));
    this.stretch=0;
  }
  pose(t,force){
    const put=(k,m)=>this.house.troupe.put(k,m),[from,to]=this.enters||[-2,-1],u=clamp((t-from)/(to-from));
    let [x,y,h]=[this.x,this.y,.21],turn=Math.PI,swing=0;
    if(u<1&&this.way){
      // From the left, along the front of the stage
      const [a,b,dx,dy,far]=this.way(smooth(u));x=a;y=b;h=.21*smooth(1-far/.75)+this.house.riser(x,y);turn=mix(Math.PI,Math.atan2(dx,-dy),smooth(far/.9));
      swing=Math.sin(far*4.1)*.42*Math.min(1,far)*Math.min(1,u*8);
    }
    if(t<from||this.away)h=-9;
    const base=pose(spot(x,y,h+Math.abs(swing)*.03),euler(0,turn+.10*Math.sin(t*.31)*(u===1),0)),seat=M().multiplyMatrices(base,M().makeTranslation(0,.95,0));
    this.legs.forEach((k,n)=>put(k,M().multiplyMatrices(seat,pose([n?-.088:.088,0,0],euler(n?swing:-swing,0,n?-.03:.03)))));
    const [hx,hy,hz,ready]=this.baton.at(t,force),beat=ready*(hy+.1);
    const torso=M().multiplyMatrices(seat,pose([0,0,0],euler(.04+.10*force*ready-.12*beat,.07*Math.sin(t*.4),.02*Math.sin(t*.7))));
    put(this.chest,torso);
    const head=M().multiplyMatrices(torso,pose(NECK,euler(.10-.25*beat,.45*Math.sin(t*.23)*Math.sin(t*.11+1),0)));
    // Looks from section to section
    this.look.pose(t,head,this.near,(n,dice)=>spot((dice(n)-.5)*9,2+5*dice(n+3),1.2));
    const down=n=>[(n?-1:1)*.25,-.60+.525,.05+(n?1:-1)*swing*.35];
    const hand=(n,p,k)=>{const a=down(n);return point(torso,mix(a[0],p[0],k),.525+mix(a[1]-.525,p[1],k),mix(a[2],p[2],k))};
    const other=ready*smooth((force-.35)/.4+.25*Math.sin(t*.19)),[left,right]=this.arms,R=Player.prototype.reach;
    const L=hand(0,[-hx,hy*.8+.02+.03*Math.sin(t*1.3),hz],other);
    R.call(this,left,torso,L,way(base,1,-.7,-.2),way(base,-.45,-1,.1));
    const P=hand(1,[hx,hy,hz],ready);R.call(this,right,torso,P,way(base,-1,-.6,-.25),way(base,.1,-1,.1));
    put(this.rod,frame(P.addScaledVector(way(base,0,-1,0),.035),way(base,.30,mix(-.6,.28,ready),1),V(0,1,0)));
    this.face=head;
  }
}

// Everyone on stage, for one song
class House{
  constructor(info,desks){
    this.riser=hallOf(info).riser;this.timpani=hallOf(info).timpani;this.troupe=new Troupe();this.fixed=[];this.winds={};this.players=[];
    const std=o=>new T.MeshStandardMaterial({vertexColors:true,...o}),t=this.troupe;
    this.stuff={cloth:std({roughness:.80}),...complexion(),varnish:std({roughness:.28,envMapIntensity:1.1}),lacquer:std({roughness:.3}),metal:std({roughness:.24,metalness:.95}),metalwood:std({roughness:.42,metalness:.35}),paper:std({roughness:.95,emissive:'#4a3c28'})};
    const made=kept('bodies',bodies),group={bust:'skin',sheet:'paper'};
    for(const [k,g] of Object.entries(made))t.kind(k,g,this.stuff[group[k]||'cloth'],k!=='sheet');
    for(const open of [false,true]){
      const name=open?'open':'grip',right=fine=>()=>handShape(open,fine?.0028:.0068),left=fine=>()=>mirrored(kept(name+'R'+fine,right(fine)).clone());
      t.kind(name+'R',later(name+'Rtrue',right(true)),this.stuff.skin,true,kept(name+'Rfalse',right(false)));t.kind(name+'L',later(name+'Ltrue',left(true)),this.stuff.skin,true,kept(name+'Lfalse',left(false)));
    }
    for(const n of new Set(info.seats.map(s=>s[0]))){
      if(!WINDS[n])continue;
      const w=WINDS[n].made=WINDS[n]();
      this.winds[n]=['lacquer','metal','slide'].filter(k=>w[k]).map(k=>[t.kind(n+k,merge(w[k]),this.stuff[k==='slide'?'metal':k]),k]);
    }
    const lines={};
    info.seats.forEach(([name,voice,x,y],i)=>{
      const desk=desks.find(d=>d.name===name);
      if(!desk||!known(name))return;
      const line=lines[name+voice]||=new Line(desk.notes.filter(n=>n[4]===-1||n[4]===voice).sort((a,b)=>a[0]-b[0]));
      this.players.push(new Player(this,name,x,y,line,desk,i+1));
    });
    this.stands();
    // Older songs do not say where the podium is. Chamber groups say there is none.
    const podium=info.conductor===undefined?[0,-.35]:info.conductor;
    if(podium)this.conductor=new Conductor(this,{...info,conductor:podium});
    t.build();for(const [k,m] of this.fixed)t.put(k,m);
    this.group=t.group;
  }
  fix(k,m){this.fixed.push([k,m])}
  // The shapes of someone's head
  person({face,hair}){
    const t=this.troupe,{skin,hair:locks,eye}=this.stuff,two=(name,make,stuff,cast=true)=>{if(!t.kinds[name])t.kind(name,later(name+'full',()=>make(true)),stuff,cast,kept(name+'far',()=>make(false)))},f=FACES[face];
    two('head'+face,fine=>sculptHead(f,headAt(f,fine),fine),skin);two('hair'+hair,fine=>growHair(hair,fine),locks);two(f.man?'lid':'lashes',fine=>merge([[lidShape(true,fine,f.man?1:1.6),'#fff']]),skin,false);
    t.kind('brow'+face,kept('brow'+face,()=>browShape(f,headAt(f))),locks,false);
    t.kind('eyes',kept('eyes',()=>merge(tint('#fff',...[1,-1].map(s=>eyeball().translate(s*EYE[0],EYE[1],EYE[2])),...sparkle()))),eye,false);t.kind('iris',kept('iris',()=>merge([[irisShape(),'#fff']])),eye,false);t.kind('glasses',kept('glasses',glassesShape),this.stuff.varnish,false);
  }
  // Who is near enough to be drawn in full, seen from p with an opening of fov degrees
  watch(p,ahead,fov){
    const k=Math.tan(fov*Math.PI/360),v=V(),all=[...this.players,...(this.conductor?[this.conductor]:[])];
    const list=all.map(who=>{if(who.face)v.setFromMatrixPosition(who.face);else v.copy(spot(...(who.place||[who.x,who.y,1])));v.sub(p);const far=v.length();return[v.dot(ahead)<far*.2-.3?99:far*k*(who.near?.92:1),who]}).sort((a,b)=>a[0]-b[0]);
    list.forEach(([d,who],i)=>{who.near=i<16&&d<3.2});
  }
  thing(name,make,stuff='cloth'){return this.troupe.kinds[name]?name:this.troupe.kind(name,make(),this.stuff[stuff])}
  fiddle(n){return this.thing(n,()=>{const s=STRINGS[n],g=bowed(...s.size);return s.pin?merge([[g,'#fff'],...tint('#2a2a2d',rod(V(0,-s.size[2]/2,0),V(0,-s.size[2]/2,-s.pin),.007,.005))]):g},'varnish')}
  bow(n){return this.thing(n+' bow',()=>bowStick(STRINGS[n].bow,STRINGS[n].thick))}
  kettle(i,r){const make=k=>this.thing('kettle'+k+i,()=>merge(kettle(r)[k]),k);return[make('metal'),make('lacquer')]}
  // Two string players who sit close together share a stand.
  stands(){
    const left=this.players.filter(p=>!p.stands&&!['Harp','Harpsichord'].includes(p.name));
    while(left.length){
      const a=left.shift(),i=a.string?left.findIndex(b=>b.name===a.name&&Math.hypot(a.place[0]-b.place[0],a.place[1]-b.place[1])<.98):-1,b=i<0?a:left.splice(i,1)[0];
      const x=(a.place[0]+b.place[0])/2,y=(a.place[1]+b.place[1])/2,turn=(a.turn+b.turn)/2,far=a.string?.low?.98:.80;
      const m=pose(spot(x+Math.sin(turn)*far,y-Math.cos(turn)*far,a.place[2]),euler(0,turn+Math.PI,0));
      this.fix(this.troupe.add('desk'),m);this.fix(this.troupe.add('sheet'),m);
    }
    for(const p of this.players)if(p.string?.stands){const m=M().multiplyMatrices(p.base,pose([-.55,.12,.85],euler(0,Math.PI+.5,0)));this.fix(this.troupe.add('desk'),m);this.fix(this.troupe.add('sheet'),m)}
  }
  pose(t,force){for(const p of this.players)p.pose(t);this.conductor?.pose(t,force);this.troupe.sent()}
  dispose(){this.troupe.dispose();for(const m of Object.values(this.stuff))m.dispose()}
}
