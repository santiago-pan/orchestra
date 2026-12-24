// The stage seen from above, shared by the player and the library. Every dot is a seat, placed where its player is heard.
// y runs away from the audience.
function color(name){
  if(name==='Audience')return '#aaa098';
  if(name==='Piano'||name==='Harpsichord')return '#fff0d6';
  if(['Flute','Clarinet','Oboe','Piccolo','Bassoon'].includes(name))return '#80c6c0';
  if(['Trumpet','Trombone','Horn','Tuba'].includes(name))return '#e4a185';
  if(['Timpani','Glockenspiel','Harp','Snare drum','Bass drum','Cymbals','Suspended cymbal','Triangle'].includes(name))return '#bda6e1';
  return '#e6b570';
}
const LABELS={'Violins':[-6.6,-.65],'Violins II':[-5.1,6.0],'Violas':[5.2,6.0],'Cellos':[5.2,-.65],'Double bass':[7.2,5.4],'Glockenspiel':[-4.2,11.5],
  'Suspended cymbal':[-6.2,11.5],'Triangle':[-7.15,10.4],'Bass drum':[.3,12.5],
  'Violin I':[-3.75,-.95],'Violin II':[-1.7,-1.62],'Viola':[1.6,-1.62],'Cello':[3.5,-.95]};
// Names of neighbours that would touch
const ASIDE={Flute:-1,Clarinet:-1.2,Oboe:1,Bassoon:1.3};
// desks have name, notes, tone, on and value (0 to 100). The platform and the hall are those of plans.js.
const LOW=-6.3;
function makeStage(platform,info,desks){
  const seats=[],plan=PLANS[info.house||'hall'](),crowd=[],api={draw,find};
  // A chamber group is seen from closer by.
  const closer=(info.scale??1)<1?2.1:1;
  let view={};
  const podium=info.conductor===undefined?[0,-.35]:info.conductor,way=podium&&info.enters&&walkOn(info.house,podium);
  for(const [name,voice,x,y] of info.seats){
    const d=desks.find(d=>d.name===name);
    if(d)seats.push({d,voice,x,y,size:name==='Piano'?.4:.23,glow:0,pulse:0,last:-1});
  }
  for(const d of desks)d.longest=Math.max(...d.notes.map(n=>n[1]-n[0]));
  // The nearest rows of the stalls and the boxes, or whoever sits around the stage. The balconies are left out.
  plan.people.forEach(([x,y,h],i)=>{if(h<(plan.crowd||2)&&y>LOW-.2)crowd.push({x,y,seed:i*57%101/101})});
  function find(e){
    const r=platform.getBoundingClientRect();
    const x=(e.clientX-r.left-view.x)/view.s,y=(view.y-(e.clientY-r.top))/(view.s*view.tilt);
    let best=null,near=.75;
    for(const s of seats){const far=Math.hypot(s.x-x,s.y-y);if(far<near){near=far;best=s}}
    return best&&{d:best.d,left:view.x+best.x*view.s,top:view.y-best.y*view.s*view.tilt};
  }
  function draw(t){
    const ratio=devicePixelRatio,w=platform.clientWidth,h=platform.clientHeight;
    if(platform.width!==Math.round(w*ratio)||platform.height!==Math.round(h*ratio)){
      platform.width=Math.round(w*ratio);platform.height=Math.round(h*ratio);
    }
    const g=platform.getContext('2d'),tilt=.82,low=closer>1?-4.5:LOW,s=Math.min(w/(2*plan.half),h/((plan.top-LOW)*tilt))*closer,u=s*(closer>1?.75:1);
    view={s,tilt,x:w/2,y:h+low*s*tilt};
    const X=x=>view.x+x*s,Y=y=>view.y-y*s*tilt;
    const path=(points,shut)=>{g.beginPath();points.forEach(([x,y],i)=>g[i?'lineTo':'moveTo'](X(x),Y(y)));if(shut)g.closePath()};
    g.setTransform(ratio,0,0,ratio,0,0);g.clearRect(0,0,w,h);
    // The platform, lighter with every step, the organ behind it and the walls of the hall
    g.lineWidth=1;g.lineJoin='round';
    path(plan.floor,true);
    const wood=g.createRadialGradient(X(0),Y(4),0,X(0),Y(4),13*s);
    wood.addColorStop(0,'#5a3f2a70');wood.addColorStop(1,'#38281d60');g.fillStyle=wood;g.fill();g.strokeStyle='#ffffff1c';g.stroke();
    g.save();g.clip();
    for(const line of plan.steps){
      path([...line,[line.at(-1)[0],plan.top+1],[line[0][0],plan.top+1]],true);g.fillStyle='#ffd9a80a';g.fill();
      path(line);g.strokeStyle='#ffe2bd30';g.stroke();
    }
    g.restore();
    if(plan.organ){
      const [side,front,back]=plan.organ;
      path([[-side,back],[-side,front],[side,front],[side,back]],true);g.fillStyle='#1d1613';g.fill();g.strokeStyle='#fac7864d';g.stroke();
      g.strokeStyle='#fac78638';g.beginPath();for(let x=-side+.3;x<side-.1;x+=.3){g.moveTo(X(x),Y(front+.25));g.lineTo(X(x),Y(back-.15))}g.stroke();
    }
    for(const line of plan.walls){path(line);g.strokeStyle='#ffffff30';g.stroke()}
    for(const line of plan.gilt){path(line);g.strokeStyle='#fac78670';g.stroke()}
    g.fillStyle='#d8a54ab0';for(const [x,y] of plan.dots){g.beginPath();g.arc(X(x),Y(y),Math.max(1.6,s*.13),0,7);g.fill()}
    // Which voices are playing now, and when each last began a note
    for(const d of desks){
      d.sounding=new Map();
      let low=0,high=d.notes.length;
      while(low<high){const m=low+high>>1;if(d.notes[m][0]<=t)low=m+1;else high=m}
      for(let i=low-1;i>=0&&d.notes[i][0]>t-d.longest-.01;i--){
        const [a,b,,,voice]=d.notes[i];
        if(b>t&&!d.sounding.has(voice))d.sounding.set(voice,a);
      }
    }
    g.globalCompositeOperation='lighter';
    for(const p of seats){
      const began=Math.max(p.d.sounding.get(p.voice)??-1,p.d.sounding.get(-1)??-1);
      const on=p.d.on&&began>=0;
      if(on&&began!==p.last){p.pulse=1;p.last=began}
      p.pulse*=.86;
      p.glow+=((on?.25+.75*p.d.value/100:0)-p.glow)*(on?.45:.13);
      if(p.glow>.02){
        const r=u*(p.size*2+1.0*p.glow+.25*p.pulse*p.glow),light=g.createRadialGradient(X(p.x),Y(p.y),0,X(p.x),Y(p.y),r);
        light.addColorStop(0,p.d.tone+Math.round(150*Math.min(1,p.glow)).toString(16).padStart(2,'0'));light.addColorStop(1,p.d.tone+'00');
        g.fillStyle=light;g.beginPath();g.arc(X(p.x),Y(p.y),r,0,7);g.fill();
      }
    }
    g.globalCompositeOperation='source-over';
    for(const p of seats){
      g.globalAlpha=p.d.on?Math.min(1,.34+.8*p.glow):.13;g.fillStyle=p.d.tone;
      g.beginPath();g.arc(X(p.x),Y(p.y),u*(p.size+.05*p.pulse*p.glow+.04*p.glow),0,7);g.fill();
      if(p.glow>.25){g.globalAlpha=Math.min(.75,p.glow*.8*(.5+p.pulse));g.fillStyle='#fff8ea';g.beginPath();g.arc(X(p.x),Y(p.y),u*p.size*.43,0,7);g.fill()}
    }
    // Names
    g.textAlign='center';g.textBaseline='middle';g.font='500 '+Math.max(9.5,Math.min(12,s/closer*.45))+'px -apple-system,BlinkMacSystemFont,Arial,sans-serif';
    for(const d of desks){
      const mine=seats.filter(p=>p.d===d);
      if(!mine.length)continue;
      const middle=mine.reduce((a,p)=>a+p.x,0)/mine.length,aside=closer===1&&ASIDE[d.name];
      const [x,y]=info.names?.[d.name]||closer===1&&(plan.names?.[d.name]||LABELS[d.name])||[aside?Math.sign(aside)*Math.max(Math.abs(middle),Math.abs(aside)):middle,Math.min(...mine.map(p=>p.y))-mine[0].size-.32];
      g.globalAlpha=d.on?.8:.3;g.fillStyle='#d6cabd';g.fillText(d.name,X(x),Y(y));
    }
    // The conductor walks to the podium, then beats time.
    const [from,to]=info.enters||[-1,0],beats=info.beats,walk=Math.min(1,Math.max(0,(t-from)/(to-from)));
    if(podium&&t>=from){
      let i=0,high=beats.length;
      while(i<high){const m=i+high>>1;if(beats[m][0]<=t)i=m+1;else high=m}
      const b=beats[i-1],beat=b&&t-b[0]<1.5?Math.exp(-(t-b[0])/.13)*(b[1]?1:.6):0;
      const [x,y]=way&&walk<1?way(walk*walk*(3-2*walk)):podium;
      g.globalAlpha=.95;g.fillStyle='#fac786';g.beginPath();g.arc(X(x),Y(y),s*(.27+.10*beat),0,7);g.fill();
      g.globalAlpha=.25+.6*beat;g.strokeStyle='#fac786';g.lineWidth=1.5;g.beginPath();g.arc(X(x),Y(y),s*(.45+.28*beat),0,7);g.stroke();
    }
    const people=desks.find(d=>d.crowd);
    {
      const now=people&&people.notes.find(([a,b])=>a<=t&&b>t),clap=people&&people.on&&now&&now[3]>60?people.value/100:0,step=Math.floor(t*9);
      for(const c of crowd){
        const flick=clap?Math.abs(Math.sin((c.seed*91+step)*(12.9+c.seed*7)))**2*clap:0;
        g.globalAlpha=(!people||people.on?.2:.09)+.75*flick;g.fillStyle=flick>.5?'#f3e2c8':'#aaa098';
        g.beginPath();g.arc(X(c.x),Y(c.y),s*(.13+.06*flick),0,7);g.fill();
      }
    }
    g.globalAlpha=1;
    // The hall goes on beyond the picture, so let it fade there.
    g.globalCompositeOperation='destination-in';
    const fade=g.createLinearGradient(0,0,0,h);fade.addColorStop(0,closer>1?'#0000':'#000');fade.addColorStop(.14,'#000');fade.addColorStop(.88,'#000');fade.addColorStop(1,'#0003');
    g.fillStyle=fade;g.fillRect(0,0,w,h);
    if(closer>1){const sides=g.createLinearGradient(0,0,w,0);for(const [at,c] of [[0,'#0000'],[.18,'#000'],[.82,'#000'],[1,'#0000']])sides.addColorStop(at,c);g.fillStyle=sides;g.fillRect(0,0,w,h)}
    g.globalCompositeOperation='source-over';
  }
  return api;
}
