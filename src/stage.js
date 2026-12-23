// The stage, shared by the player and the library. Every dot is a seat, placed where its player is heard.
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
// desks have name, notes, tone, on and value (0 to 100). Set small for the small room.
function makeStage(platform,info,desks){
  const seats=[],crowd=[],wide=info.scale??1,api={small:false,draw,find};
  let view={};
  for(const [name,voice,x,y] of info.seats){
    const d=desks.find(d=>d.name===name);
    if(d)seats.push({d,voice,x,y,size:name==='Piano'?.4:.23,glow:0,pulse:0,last:-1});
  }
  for(const d of desks)d.longest=Math.max(...d.notes.map(n=>n[1]-n[0]));
  // Four curved rows of audience in front of the stage. The small room has a few chairs from the front two.
  for(let row=0;row<4;row++){
    const count=26+row*2;
    for(let i=0;i<count;i++){
      const a=(i+.5)/count*2-1;
      if(Math.abs(a)<.035)continue;
      crowd.push({x:a*(9.6+row*.35),y:-2.6-row*.72-.9*(1-a*a),seed:(row*97+i*57)%101/101,close:row<2&&Math.abs(a)<.55});
    }
  }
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
    // wide shrinks the platform and the audience around a chamber group.
    const g=platform.getContext('2d'),tilt=.82,s=Math.min(w/20.5,h/((12.9+6.2)*tilt))/wide,u=s*(wide<1?.75:1);
    view={s,tilt,x:w/2,y:h-6.0*s*wide*tilt};
    const X=x=>view.x+x*s,Y=y=>view.y-y*s*tilt;
    g.setTransform(ratio,0,0,ratio,0,0);g.clearRect(0,0,w,h);
    // The platform and its shell
    const A=x=>X(x*wide),B=y=>Y(y*wide);
    g.beginPath();
    if(api.small){
      // Straight walls close around the players.
      g.moveTo(A(-9.3),B(-1.5));g.lineTo(A(-9.3),B(11.6));g.quadraticCurveTo(A(-9.3),B(12.7),A(-8),B(12.7));
      g.lineTo(A(8),B(12.7));g.quadraticCurveTo(A(9.3),B(12.7),A(9.3),B(11.6));g.lineTo(A(9.3),B(-1.5));g.closePath();
    }else{
      g.moveTo(A(-9.6),B(-1.35));g.lineTo(A(-9.2),B(5));g.quadraticCurveTo(A(-8.2),B(12.7),A(0),B(12.8));
      g.quadraticCurveTo(A(8.2),B(12.7),A(9.2),B(5));g.lineTo(A(9.6),B(-1.35));g.quadraticCurveTo(A(0),B(-2.3),A(-9.6),B(-1.35));
    }
    const floor=g.createRadialGradient(A(0),B(4),0,A(0),B(4),11*s*wide);
    floor.addColorStop(0,api.small?'#5a3f2a80':'#3d2c2070');floor.addColorStop(1,api.small?'#3a291d70':'#241c1650');
    g.fillStyle=floor;g.fill();g.strokeStyle='#ffffff1c';g.lineWidth=1;g.stroke();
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
    g.textAlign='center';g.textBaseline='middle';g.font='500 '+Math.max(9.5,Math.min(12,s*wide*.45))+'px -apple-system,BlinkMacSystemFont,Arial,sans-serif';
    for(const d of desks){
      const mine=seats.filter(p=>p.d===d);
      if(!mine.length)continue;
      const middle=mine.reduce((a,p)=>a+p.x,0)/mine.length,aside=wide===1&&ASIDE[d.name];
      const [x,y]=info.names?.[d.name]||wide===1&&LABELS[d.name]||[aside?Math.sign(aside)*Math.max(Math.abs(middle),Math.abs(aside)):middle,Math.min(...mine.map(p=>p.y))-mine[0].size-.32];
      g.globalAlpha=d.on?.8:.3;g.fillStyle='#d6cabd';g.fillText(d.name,X(x),Y(y));
    }
    // The conductor walks to the podium, then beats time.
    const [from,to]=info.enters||[-1,0],beats=info.beats,podium=info.conductor===undefined?[0,-.35]:info.conductor,walk=Math.min(1,Math.max(0,(t-from)/(to-from)));
    if(podium&&t>=from){
      let i=0,high=beats.length;
      while(i<high){const m=i+high>>1;if(beats[m][0]<=t)i=m+1;else high=m}
      const b=beats[i-1],beat=b&&t-b[0]<1.5?Math.exp(-(t-b[0])/.13)*(b[1]?1:.6):0;
      const ease=walk*walk*(3-2*walk),x=podium[0]-8.9*(1-ease),y=podium[1];
      g.globalAlpha=.95;g.fillStyle='#fac786';g.beginPath();g.arc(X(x),Y(y),s*(.27+.10*beat),0,7);g.fill();
      g.globalAlpha=.25+.6*beat;g.strokeStyle='#fac786';g.lineWidth=1.5;g.beginPath();g.arc(X(x),Y(y),s*(.45+.28*beat),0,7);g.stroke();
    }
    const people=api.small?null:desks.find(d=>d.crowd);
    {
      const now=people&&people.notes.find(([a,b])=>a<=t&&b>t),clap=people&&people.on&&now&&now[3]>60?people.value/100:0,step=Math.floor(t*9);
      for(const c of crowd){
        if(api.small&&!c.close)continue;
        const flick=clap?Math.abs(Math.sin((c.seed*91+step)*(12.9+c.seed*7)))**2*clap:0;
        g.globalAlpha=(!people||people.on?.2:.09)+.75*flick;g.fillStyle=flick>.5?'#f3e2c8':'#aaa098';
        g.beginPath();g.arc(A(c.x),B(c.y),s*wide*(.13+.06*flick),0,7);g.fill();
      }
    }
    g.globalAlpha=1;
  }
  return api;
}
