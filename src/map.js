// The map of the halls: the land in dots, like the players on the stage, and a light for every hall. The dots come from src/land.js.
// places are the halls with their id, city, name and at (degrees north and east). Those without a place on earth are left out.
function makeMap(box,places,pick){
  const canvas=box.querySelector('canvas'),g=canvas.getContext('2d'),still=document.createElement('canvas'),halls=places.filter(p=>p.at);
  const north=lat=>Math.asinh(Math.tan(lat*Math.PI/180))*180/Math.PI,top=north(LAND.north),F=LAND.fine,wide=360*F;
  const land=LAND.rows.split(';').map(r=>{const row=new Uint8Array(wide);let x=0,on=0;for(const n of r.split(',')){const to=x+parseInt(n,36);if(on)row.fill(1,x,to);x=to;on^=1}return row});
  for(const p of halls){
    p.x=p.at[1];p.y=north(p.at[0]);
    const b=p.pin=document.createElement('button'),dot=document.createElement('i'),city=document.createElement('b'),name=document.createElement('span');
    b.className='pin';b.dataset.place=p.id;city.textContent=p.city;name.textContent=p.name;b.append(dot,city,name);b.onclick=()=>pick(p.id);box.append(b);
  }
  // The middle of the view in degrees of longitude and of the Mercator map, and pixels to a degree
  let view=null,drawn='',measured='';
  function frame(w,h,room){
    const xs=halls.map(p=>p.x),ys=halls.map(p=>p.y),[a,b]=[Math.min(...xs),Math.max(...xs)],[c,d]=[Math.min(...ys),Math.max(...ys)];
    const W=Math.max(120,w-room.left-room.right),H=Math.max(120,h-room.top-room.bottom);
    // Never closer than half a continent, with the halls well inside
    const k=Math.min(W/Math.max(30,(b-a)*1.7),H/Math.max(26,(d-c)*1.7));
    return {x:(a+b)/2-((room.left-room.right)/2)/k,y:(c+d)/2+((room.top-room.bottom)/2)/k,k};
  }
  function dots(ctx,w,h){
    // As the view widens, every second dot fades away, then every second of those that are left.
    const gap=6.2,level=Math.log2(gap/(view.k/F)),step=2**Math.max(0,Math.ceil(level)),fresh=level>0?Math.ceil(level)-level:0,r=Math.max(gap,view.k/F)*.29;
    const X=x=>w/2+(x-view.x)*view.k,Y=y=>h/2-(y-view.y)*view.k,far=halls.length;
    const pass=(every,skip,alpha)=>{
      const from=Math.floor((view.x-w/2/view.k+180)*F/every)*every,to=(view.x+w/2/view.k+180)*F,low=Math.max(0,Math.floor((top-view.y-h/2/view.k)*F/every)*every),high=Math.min(land.length-1,(top-view.y+h/2/view.k)*F);
      const groups=[[],[],[],[]];
      for(let j=low;j<=high;j+=every)for(let i=from;i<=to;i+=every){
        if(skip&&!(i%skip)&&!(j%skip)||!land[j][(i%wide+wide)%wide])continue;
        const x=(i+.5)/F-180,y=top-(j+.5)/F;let near=99;for(let n=0;n<far;n++)near=Math.min(near,Math.hypot(x-halls[n].x,y-halls[n].y));
        groups[near<1.6?3:near<3.4?2:near<6?1:0].push(X(x),Y(y));
      }
      groups.forEach((list,n)=>{
        ctx.fillStyle=['#a98f73','#c0986a','#d9ab70','#fac786'][n];ctx.globalAlpha=alpha*[.34,.44,.6,.85][n];ctx.beginPath();
        for(let i=0;i<list.length;i+=2){ctx.moveTo(list[i]+r,list[i+1]);ctx.arc(list[i],list[i+1],r,0,7)}ctx.fill();
      });
    };
    pass(step,0,1);if(fresh>.02&&step>1)pass(step/2,step,fresh);
    ctx.globalAlpha=1;
  }
  // A name stands to the right of its light, or to the left when another is in the way. Without room for either, only the light is left.
  function label(w,h,chosen){
    const size=w+' '+h,done=[],at=p=>[w/2+(p.x-view.x)*view.k,h/2-(p.y-view.y)*view.k];
    if(size!==measured){measured=size;for(const p of halls){p.pin.classList.remove('bare');p.long=p.pin.offsetWidth}}
    const box=(p,side)=>{const [x,y]=at(p);return side>0?[x-17,x-17+p.long,y]:[x+17-p.long,x+17,y]};
    const free=([a,b,y],p)=>a>0&&b<w&&done.every(([c,d,v])=>b<c||d<a||Math.abs(v-y)>36)&&halls.every(o=>{if(o===p)return true;const [x,v]=at(o);return x+9<a||x-9>b||Math.abs(v-y)>27});
    for(const p of [...halls].sort((a,b)=>(b.id===chosen)-(a.id===chosen))){
      p.side=[1,-1].find(s=>free(box(p,s),p))||(p.id===chosen?1:0);
      if(p.side)done.push(box(p,p.side));
    }
  }
  const calm=matchMedia('(prefers-reduced-motion:reduce)');
  return {
    // chosen is the hall on the card, here the one where the music is, and force how loud it plays, from 0 to 1
    draw(room,chosen,here,force){
      const w=canvas.clientWidth,h=canvas.clientHeight,ratio=Math.min(2,devicePixelRatio);if(!w||!h)return;
      if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){for(const c of [canvas,still]){c.width=Math.round(w*ratio);c.height=Math.round(h*ratio)}drawn=''}
      const goal=frame(w,h,room);
      // It opens on the whole world and comes closer.
      if(!view)view=calm.matches?{...goal}:{x:goal.x,y:20,k:Math.max(w/330,1.2)};
      const near=Math.abs(Math.log(goal.k/view.k))+Math.hypot(goal.x-view.x,goal.y-view.y)*goal.k/w<.002,u=near||calm.matches?1:.055;
      view.k*=(goal.k/view.k)**u;view.x+=(goal.x-view.x)*u;view.y+=(goal.y-view.y)*u;
      const now=[w,h,ratio,view.x,view.y,view.k].join();
      if(now!==drawn){const c=still.getContext('2d');c.setTransform(ratio,0,0,ratio,0,0);c.clearRect(0,0,w,h);dots(c,w,h);drawn=now}
      g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,canvas.width,canvas.height);g.drawImage(still,0,0);g.setTransform(ratio,0,0,ratio,0,0);
      label(w,h,chosen);
      for(const p of halls){
        const x=w/2+(p.x-view.x)*view.k,y=h/2-(p.y-view.y)*view.k,size=(p.id===chosen?46:30)+(p.id===here?34*force:0),s=g.createRadialGradient(x,y,0,x,y,size);
        s.addColorStop(0,'#fac786'+(p.id===chosen||p.id===here?'cc':'80'));s.addColorStop(.35,'#fac78638');s.addColorStop(1,'#fac78600');g.fillStyle=s;g.fillRect(x-size,y-size,2*size,2*size);
        p.pin.style.transform=`translate(${x-(p.side<0?p.long-34:0)}px,${y}px)`;p.pin.classList.toggle('left',p.side<0);p.pin.classList.toggle('bare',!p.side);p.pin.setAttribute('aria-pressed',String(p.id===chosen));p.pin.classList.toggle('here',p.id===here);
      }
    },
  };
}
