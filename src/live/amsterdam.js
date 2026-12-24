// The Main Hall of the Concertgebouw in Amsterdam: cream and gold, red seats, and an oak organ between two red stairs.
// Its measures are in src/plans.js. The decoration follows photographs of it and is only for the eye.
// Names of composers are all around it. These are the forty-six that Wikipedia lists, in that order. The first eleven and then six more
// are taken to be on the balcony: that makes the seventeen there are, and puts Reger where he is in photographs.
const ON_BALCONY=['ZWEERS','BRUCKNER','MAHLER','FRANCK','DIEPENBROCK','DEBUSSY','DOPPER','RICH. STRAUSS','RÖNTGEN','BARTÓK','DVOŘÁK','TSCHAIKOWSKY','STRAWINSKY','WAGENAAR','REGER','RAVEL','PIJPER'];
const ON_WALLS=['HÄNDEL','LULLY','SCARLATTI','MOZART','CHERUBINI','WEBER','BERLIOZ','CHOPIN','LISZT','WAGNER','GOUNOD','REINCKEN','SCHUYT','OBRECHT','SWEELINCK','LASSUS','WANNING','CLEMENS','SCHUBERT','MENDELSSOHN','SCHUMANN','VERHULST','GADE','RUBINSTEIN','SPOHR','BEETHOVEN','BRAHMS','HAYDN','BACH'];
// Every name on one picture, a row for each
function plaques(names,ground,ink){
  return (g,w,h)=>{
    const tall=h/names.length;g.fillStyle=ground;g.fillRect(0,0,w,h);g.textAlign='center';g.textBaseline='middle';g.fillStyle=ink;
    names.forEach((name,i)=>{g.font=`600 ${tall*.56}px Georgia,serif`;try{g.letterSpacing=tall*.07+'px'}catch{}g.fillText(name,w/2,(i+.54)*tall,w*.88);g.strokeStyle=ink;g.lineWidth=1.2;g.strokeRect(5,i*tall+4,w-10,tall-8)});
  };
}
// One coffer of the ceiling: frames within frames, with a rosette
function coffer(g,w,h){
  g.fillStyle='#cdb387';g.fillRect(0,0,w,h);
  const frame=(m,light,dark,t)=>{g.lineWidth=t;g.strokeStyle=dark;g.strokeRect(m,m,w-2*m,h-2*m);g.lineWidth=t*.45;g.strokeStyle=light;g.strokeRect(m+t*.4,m+t*.4,w-2*m-t*.8,h-2*m-t*.8)};
  frame(8,'#f0dcb0','#a5854e',9);frame(26,'#e8cd97','#957443',5);
  g.save();g.translate(w/2,h/2);
  g.strokeStyle='#a9834a';g.lineWidth=5;g.beginPath();g.moveTo(-w*.36,0);g.lineTo(0,-h*.36);g.lineTo(w*.36,0);g.lineTo(0,h*.36);g.closePath();g.stroke();g.strokeStyle='#efd9a9';g.lineWidth=2;g.stroke();
  for(let i=0;i<12;i++){g.save();g.rotate(i*Math.PI/6);g.fillStyle=i%2?'#b38d52':'#e3c78d';g.beginPath();g.ellipse(w*.115,0,w*.085,w*.030,0,0,7);g.fill();g.restore()}
  g.fillStyle='#d6a650';g.beginPath();g.arc(0,0,w*.04,0,7);g.fill();
  for(const a of [-1,1])for(const b of [-1,1]){g.fillStyle='#b38d52';g.beginPath();g.arc(a*w*.34,b*h*.34,w*.035,0,7);g.fill()}
  g.restore();
}
// A half-round window with bars like a fan, and the last daylight behind it
function fanlight(g,w,h){
  const s=g.createLinearGradient(0,0,0,h);s.addColorStop(0,'#7f9fbd');s.addColorStop(1,'#d5dcd8');g.fillStyle=s;g.fillRect(0,0,w,h);
  g.strokeStyle='#efe4c8';g.lineWidth=5;
  for(const r of [.42,.72]){g.beginPath();g.ellipse(w/2,h,w/2*r,h*r,0,Math.PI,0);g.stroke()}
  for(let i=1;i<8;i++){const a=Math.PI*i/8;g.beginPath();g.moveTo(w/2+w*.09*Math.cos(a),h-h*.18*Math.sin(a));g.lineTo(w/2+w*.5*Math.cos(a),h-h*Math.sin(a));g.stroke()}
}
function makeGebouw(){
  const {wide:W,ceiling,back,far,floor,face,side:S,deck,rail,front:F,rear,end,edge,seats,stairs}=GEBOUW,long=back-far,middle=(back+far)/2,room=new T.Group();
  const add=(g,m,receive=true)=>{const o=new T.Mesh(g,m);o.receiveShadow=receive;room.add(o);return o};
  const matt=o=>new T.MeshStandardMaterial({roughness:.8,...o}),paint=matt({vertexColors:true}),gilt=new T.MeshStandardMaterial({color:'#cda052',metalness:.8,roughness:.38});
  const cream='#dccfae',light='#ece1c6',shade='#c9b68e',oak='#7b4522',deep='#5d3218',red='#8c1d1b',iron='#2b332b',list=[],gold=[],lace=[],tubes=[];
  const flat=new T.Matrix4().makeRotationX(-Math.PI/2),slab=(points,h,from=0)=>{const s=new T.Shape();points.forEach(([x,y],i)=>s[i?'lineTo':'moveTo'](x,y));s.closePath();return new T.ExtrudeGeometry(s,{depth:h,bevelEnabled:false}).applyMatrix4(flat).translate(0,from,0)};
  // Stands a piece against something: x along it, y up and z out of it. at is a place and the direction it faces.
  const stand=(g,[x,y,nx,ny],along=0,out=0)=>g.translate(along,0,out).rotateY(Math.atan2(nx,-ny)).translate(x,0,-y);
  const sheet=(w,h,y,u=1,v=1)=>{const g=new T.PlaneGeometry(w,h).translate(0,y,0),a=g.attributes.uv;for(let i=0;i<a.count;i++)a.setXY(i,a.getX(i)*w/u,a.getY(i)*v);return g};
  // merge() keeps the picture on a shape that brings colours of its own.
  const printed=g=>g.setAttribute('color',new T.Float32BufferAttribute(new Array(g.attributes.position.count*3).fill(1),3));
  // One name out of a picture with many
  const plate=(w,h,y,i,n)=>{const g=printed(new T.PlaneGeometry(w,h).translate(0,y,0)),a=g.attributes.uv;for(let k=0;k<4;k++)a.setY(k,1-(i+1-a.getY(k))/n);return g};
  const arch=(w,h,n=20)=>{const s=new T.Shape(),r=w/2;s.moveTo(-r,0);s.lineTo(-r,h-r);s.absarc(0,h-r,r,Math.PI,0,true);s.lineTo(r,0);s.closePath();return new T.ShapeGeometry(s,n)};
  // A surface between two lines of points
  const between=(a,b,u=1)=>{
    const p=[],uv=[],index=[];let far=0;
    a.forEach((q,i)=>{if(i)far+=Math.hypot(q[0]-a[i-1][0],q[2]-a[i-1][2]);p.push(...q,...b[i]);uv.push(far/u,0,far/u,1);if(i){const k=2*i-2;index.push(k,k+1,k+2,k+2,k+1,k+3)}});
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(new Array(p.length).fill(1),3));g.setIndex(index);g.computeVertexNormals();return g;
  };

  // The platform of pale wood, its steps, and its front with cream panels
  const planks=drawn(1024,512,boards(33,55,8,7),[.22,.34]),wood=new T.MeshStandardMaterial({map:planks,roughness:.42,envMapIntensity:.55}),riser=new T.MeshStandardMaterial({map:drawn(512,512,boards(26,36,6,3),[.5,.5]),roughness:.5,envMapIntensity:.5});
  add(slab(gebouwStage(),-floor-.02,floor),[wood,paint.clone()]).material[1].color.set(shade);
  TIERS.forEach(([r,h])=>{
    const a=Math.asin(WINGS/r)*180/Math.PI,b=Math.asin(WINGS/seats)*180/Math.PI,o=Math.acos(S/seats)*180/Math.PI;
    const o2=add(slab([...gebouwArc(r,a,180-a),...gebouwArc(seats,180-b,180-o),[-S,face],[S,face],...gebouwArc(seats,o,b)],h),[wood,riser]);o2.castShadow=true;
  });
  const line=[];for(let i=0;i<=60;i++){const x=-edge+2*edge*i/60;line.push([x,gebouwEdge(x)-.03])}
  const low=line.map(([x,y])=>[x,floor,-y]),high=line.map(([x,y])=>[x,-.02,-y]);
  list.push([between(high,low),cream]);
  const along=(x,h)=>{const s=5*x/edge**2,k=Math.hypot(1,s);return [x,gebouwEdge(x)-.04,s/k,-1/k]};
  for(const [h,r] of [[0,.05],[-.17,.02],[floor+.2,.035]])gold.push(pipe(line.map(([x,y])=>[x,h,-y+.02]),r,90));
  for(let i=0;i<13;i++){const x=-edge+(i+.5)*2*edge/13,p=along(x);list.push([stand(new T.PlaneGeometry(1.18,.92).translate(0,-.75,0),p,0,.03),shade],[stand(new T.PlaneGeometry(1.06,.80).translate(0,-.75,0),p,0,.04),light])}
  for(let i=0;i<=13;i++){const x=-edge+i*2*edge/13;list.push([stand(box(.16,-floor,.08,0,floor/2,0),along(x),0,.03),light])}
  // A thin rail along the front
  const posts=[];for(let i=0;i<=20;i++){const x=-edge+2*edge*i/20;posts.push(rod(V(x,0,-gebouwEdge(x)-.1),V(x,.42,-gebouwEdge(x)-.1),.012))}
  posts.push(pipe(line.map(([x,y])=>[x,.42,-y-.1]),.014,90));
  // At both sides panelled walls that go down in curls, a door in them and stairs to the stalls
  const y0=gebouwEdge(edge);
  for(const s of [-1,1]){
    const outline=new T.Shape();outline.moveTo(0,floor);outline.lineTo(0,.62);outline.bezierCurveTo(.25,.68,.3,1.0,.7,1.02);outline.lineTo(1.7,1.05);outline.bezierCurveTo(1.95,1.08,2.0,1.5,2.35,1.52);outline.lineTo(W-edge,1.56);outline.lineTo(W-edge,floor);outline.closePath();
    const wall=new T.ExtrudeGeometry(outline,{depth:.16,bevelEnabled:false,curveSegments:10}),turn=g=>s>0?g:g.applyMatrix4(new T.Matrix4().makeScale(-1,1,1));
    const mirrored=g=>{turn(g);if(s<0){const n=g.index;if(n){for(let i=0;i<n.count;i+=3){const a=n.getX(i);n.setX(i,n.getX(i+1));n.setX(i+1,a)}}else for(const q of Object.values(g.attributes))for(let i=0;i<q.count;i+=3)for(let c=0;c<q.itemSize;c++){const v=q.array[i*q.itemSize+c];q.array[i*q.itemSize+c]=q.array[(i+1)*q.itemSize+c];q.array[(i+1)*q.itemSize+c]=v}}return g};
    list.push([mirrored(wall).translate(s*edge,0,-y0-.08),cream]);
    gold.push(pipe([[0,.62],[.25,.72],[.5,.98],[.8,1.03],[1.65,1.06],[1.9,1.16],[2.1,1.45],[2.4,1.54],[W-edge,1.58]].map(([x,h])=>[s*(edge+x),h,-y0]),.045,60));
    for(const [x,w,h] of [[.95,1.35,1.7],[3.05,1.35,2.3]])list.push([box(w,h,.02,s*(edge+x),floor+.2+h/2,-y0+.09),shade],[box(w-.12,h-.12,.02,s*(edge+x),floor+.2+h/2,-y0+.10),light]);
    list.push([box(.26,2.75,.14,s*(edge+1.95),floor+1.37,-y0+.12),light]);
    // The stairs run along that wall.
    for(let i=0;i<8;i++)list.push([box(.34,.1,1.0,s*(edge+.15+i*.3),-.1-i*.185,-y0+.65),'#b98a52'],[box(.3,-floor-.15-i*.185,.94,s*(edge+.15+i*.3),(floor-.15-i*.185)/2,-y0+.65),deep]);
    for(const z of [1.12])posts.push(rod(V(s*edge,.85,-y0+z),V(s*(edge+2.4),-.63,-y0+z),.018),...[0,1.2,2.4].map(x=>rod(V(s*(edge+x),-.1-x*.617,-y0+z),V(s*(edge+x),.85-x*.617,-y0+z),.016)));
  }

  // The floor, with red carpet in the aisles
  add(new T.PlaneGeometry(2*W,long).rotateX(-Math.PI/2).translate(0,floor,-middle),matt({color:'#4a2417',roughness:.9}));
  for(const [x,w] of [[0,1.1],[-7.65,.95],[7.65,.95],[-11.4,1.0],[11.4,1.0]])list.push([new T.PlaneGeometry(w,27.5).rotateX(-Math.PI/2).translate(x,floor+.012,16),'#6a1311']);

  // The wall all around in bays: pilasters, blind arches, names, a cornice, and half-round windows in the curve below the ceiling
  const cornice=10.55,D=3.9,rise=ceiling-cornice,sconces=[],names=[],windows=[],curtains=[],vault=[];let bayNumber=0;
  const wallNames=[...ON_WALLS.slice(0,11),...ON_WALLS.slice(11,18),...ON_WALLS.slice(18)];
  gebouwWall().forEach((piece,which)=>{
    const bay=piece.long/piece.bays,steps=piece.bend?26:1,strip=(from,to,out,c,u)=>{
      const a=[],b=[];for(let i=0;i<=steps;i++){const [x,y,nx,ny]=piece.at(piece.long*i/steps),q=[x+nx*out,y+ny*out];a.push([q[0],from,-q[1]]);b.push([q[0],to,-q[1]])}
      const g=between(a,b,u);c?list.push([g,c]):lace.push(g);
      // Closed below and above
      if(out)for(const h of [from,to]){const p=[],q=[];for(let i=0;i<=steps;i++){const [x,y,nx,ny]=piece.at(piece.long*i/steps),k=Math.max(0,out-.24);p.push([x+nx*out,h,-y-ny*out]);q.push([x+nx*k,h,-y-ny*k])}list.push([h===from?between(p,q):between(q,p),h===from?shade:light])}
    };
    strip(floor,cornice,0,cream);strip(8.55,9.35,.06,null,2.4);strip(8.40,8.55,.14,light);strip(9.35,9.45,.14,light);strip(9.95,10.25,.22,light);strip(10.25,10.55,.42,light);
    const band=(h,out,r)=>{const p=[];for(let i=0;i<=Math.max(2,steps);i++){const [x,y,nx,ny]=piece.at(piece.long*i/Math.max(2,steps));p.push([x+nx*out,h,-y-ny*out])}gold.push(pipe(p,r,piece.bend?40:2))};
    band(8.47,.16,.03);band(9.40,.16,.03);band(9.97,.24,.035);band(10.53,.44,.05);if(which!==2)band(deck+.98,.05,.03);
    for(let u=.2;u<piece.long;u+=.42)list.push([stand(box(.2,.13,.16,0,10.18,0),piece.at(u),0,.31),light]);
    // The cornice has a top.
    {const a=[],b=[];for(let i=0;i<=steps;i++){const [x,y,nx,ny]=piece.at(piece.long*i/steps);a.push([x+nx*.42,cornice,-y-ny*.42]);b.push([x,cornice,-y])}list.push([between(a,b),light])}
    for(let i=0;i<=piece.bays;i++){
      const p=piece.at(Math.min(piece.long-.001,i*bay)),organ=which===2&&Math.abs(p[0])<S+.4;if(organ)continue;
      list.push([stand(box(.62,8.4-deck,.16,0,(8.4+deck)/2,0),p,0,.08),light],[stand(box(.74,.5,.24,0,deck+.25,0),p,0,.1),light]);
      for(const x of [-.17,0,.17])list.push([stand(box(.05,3.4,.02,0,deck+2.6,0),p,x,.17),shade]);
      gold.push(stand(box(.74,.12,.26,0,8.34,0),p,0,.1),stand(box(.66,.07,.22,0,7.86,0),p,0,.1));
      for(const x of [-.24,0,.24])gold.push(stand(ball(.13,0,8.1,0,.95,1.5,.6,10,8),p,x,.2));
      list.push([stand(box(.66,.5,.2,0,9.7,0),p,0,.1),light]);
    }
    for(let i=0;i<piece.bays;i++){
      const u=(i+.5)*bay,p=piece.at(u),behind=which===2&&Math.abs(p[0])<S,door=piece.bend?i===(which===1?1:0):which===2&&!behind;
      // Windows, and the vault that each cuts out of the curve
      const w=Math.min(1.72,bay*.42),tall=2.55;
      if(!behind){
        const pane=printed(new T.CircleGeometry(1,28,0,Math.PI)),q=pane.attributes.uv,o=pane.attributes.position;for(let k=0;k<q.count;k++)q.setXY(k,o.getX(k)/2+.5,o.getY(k));
        list.push([stand(new T.CircleGeometry(1,36,0,Math.PI).scale(w*1.03,tall+.16,1).translate(0,cornice,0),p,0,piece.bend?.02:.01),cream]);
        if(piece.bend||which===2)list.push([stand(pane.scale(w*.86,tall*.86,1).translate(0,cornice+.1,0),p,0,.05),light]);else windows.push(stand(pane.scale(w*.86,tall*.86,1).translate(0,cornice+.1,0),p,0,.05));
        const rim=[];for(let k=0;k<=24;k++){const a=Math.PI*k/24;rim.push([w*.88*Math.cos(a),cornice+.1+tall*.88*Math.sin(a),0])}gold.push(stand(pipe(rim,.045,40),p,0,.08));
      }
      const N=28,M=16,pos=[],index=[];
      for(let a=0;a<=N;a++)for(let b=0;b<=M;b++){
        const v=(a/N-.5)*bay,d=D*(1-Math.cos(b/M*Math.PI/2)),[x,y,nx,ny]=piece.at(u+v),corner=piece.bend||which===2?99:which===0?u+v:which===4?piece.long-u-v:Math.min(u+v,piece.long-u-v);
        const m=Math.min(d,Math.max(0,corner)),h=rise*Math.sqrt(1-(1-m/D)**2),dome=behind?0:Math.abs(v)<w?tall*Math.sqrt(1-(v/w)**2)+.1:0;
        pos.push(x+nx*d,cornice+Math.max(h,dome),-y-ny*d);
        if(a&&b){const k=a*(M+1)+b;index.push(k,k-1,k-M-1,k-M-1,k-1,k-M-2)}
      }
      const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(index);g.computeVertexNormals();vault.push(g);
      // The edge where window and curve meet
      if(!behind){const seam=[];for(let k=0;k<=30;k++){const v=(k/30-.5)*2*w*.995,h=tall*Math.sqrt(1-(v/w)**2)+.1,d=D*(1-Math.sqrt(1-Math.min(1,h/rise)**2)),[x,y,nx,ny]=piece.at(u+v);seam.push([x+nx*(d+.03),cornice+h-.02,-y-ny*(d+.03)])}list.push([pipe(seam,.055,50),light])}
      if(behind)continue;
      // Names in the frieze
      const index2=which===0?i:which===1?9+i:which===2?(i<2?11:16)+(i%2):which===3?18+i:which===4?20+i:-1;
      if(index2>=0){names.push(stand(plate(1.35,.34,8.95,Math.min(index2,ON_WALLS.length-1),ON_WALLS.length),p,0,.10));gold.push(stand(box(1.45,.05,.05,0,9.15,0),p,0,.1),stand(box(1.45,.05,.05,0,8.75,0),p,0,.1))}
      if(door){
        // Red doors with curtains
        list.push([stand(box(2.0,4.5,.08,0,deck+2.25,0),p,0,.05),light],[stand(box(1.75,4.1,.06,0,deck+2.05,0),p,0,.10),'#6d1613'],[stand(box(.03,3.0,.02,0,deck+1.5,0),p,0,.14),'#3c0a08']);
        for(const s of [-1,1])curtains.push(stand(drape(s),p,0,.22));
        curtains.push(stand(box(2.0,.55,.3,0,deck+4.05,0),p,0,.18));gold.push(stand(box(2.1,.1,.36,0,deck+4.35,0),p,0,.18));
      }else if(piece.bend||which===2){
        list.push([stand(new T.PlaneGeometry(bay-1.3,3.7).translate(0,deck+2.9,0),p,0,.04),shade],[stand(new T.PlaneGeometry(bay-1.45,3.55).translate(0,deck+2.9,0),p,0,.05),light]);
      }else{
        list.push([stand(arch(bay-1.25,4.6).translate(0,deck+.2,0),p,0,.03),light],[stand(arch(bay-1.75,4.15).translate(0,deck+.35,0),p,0,.05),'#cfbd95']);
        const r=(bay-1.25)/2,bow=[];for(let k=0;k<=20;k++){const a=Math.PI*k/20;bow.push([r*Math.cos(a),deck+4.8-r+r*Math.sin(a),0])}gold.push(stand(pipe(bow,.04,30),p,0,.06));
        list.push([stand(box(bay-.7,.14,.1,0,deck+4.8-r,0),p,0,.04),light]);
        // Below the balcony: flowers in gold over a plain panel
        list.push([stand(arch(bay-1.1,3.9).translate(0,floor+.45,0),p,0,.03),light],[stand(new T.PlaneGeometry(bay-1.6,2.1).translate(0,floor+1.6,0),p,0,.05),'#cfbd95']);
        lace.push(stand(sheet(bay-1.7,.85,floor+3.25,2.4),p,0,.05));
      }
      for(const s of [-.5,.5]){const q=piece.at(Math.min(piece.long-.01,Math.max(.01,u+s*bay)));if(s>0||i===0)if(!(which===2&&Math.abs(q[0])<S+.4))sconces.push([q[0]+q[2]*.34,deck+2.15,-q[1]-q[3]*.34,1])}
    }
  });
  function drape(s){
    const g=new T.PlaneGeometry(1,4.0,14,12),p=g.attributes.position;
    for(let i=0;i<p.count;i++){const u=p.getX(i)+.5,v=(p.getY(i)+2)/4,pull=Math.max(.28,Math.min(1,v>.42?.42+(v-.42)*1.0:.36+.10*(.42-v)));p.setXYZ(i,s*(.98-u*pull*.96),deck+.05+v*4,.06*Math.sin(u*22)*(.5+.5*v))}
    if(s>0){const n=g.index;for(let i=0;i<n.count;i+=3){const a=n.getX(i);n.setX(i,n.getX(i+1));n.setX(i+1,a)}}
    g.computeVertexNormals();return g;
  }

  // The ceiling: five rows of coffers inside a thick moulding, skylights and one great chandelier
  const inner=[];gebouwWall().forEach((piece,which)=>{const n=piece.bend?14:1;for(let i=0;i<=n;i++){let u=piece.long*i/n;if(which===0&&!i||which===5&&!i)u=D;if(which===4&&i||which===5&&i)u=piece.long-D;const [x,y,nx,ny]=piece.at(u);inner.push([x+nx*D,y+ny*D])}});
  const roof=new T.Shape();inner.forEach(([x,y],i)=>roof[i?'lineTo':'moveTo'](x,y));roof.closePath();
  const X=W-D,cell=2*X/5,rows=Math.round((long-2*D)/cell),deepth=(long-2*D)/rows,top=new T.ShapeGeometry(roof).rotateX(Math.PI/2),uv=top.attributes.uv,at=top.attributes.position;
  for(let i=0;i<uv.count;i++)uv.setXY(i,(at.getX(i)+X)/cell,(-at.getZ(i)-far-D)/deepth);
  // ShapeGeometry turned over: y of the shape becomes z, so mirror it back.
  top.applyMatrix4(new T.Matrix4().makeScale(1,1,-1));{const n=top.index;for(let i=0;i<n.count;i+=3){const a=n.getX(i);n.setX(i,n.getX(i+1));n.setX(i+1,a)}}for(let i=0;i<uv.count;i++)uv.setXY(i,(at.getX(i)+X)/cell,(-at.getZ(i)-far-D)/deepth);top.computeVertexNormals();top.translate(0,ceiling,0);
  add(top,matt({map:drawn(512,512,coffer,[1,1]),side:T.DoubleSide}));
  for(let i=1;i<5;i++)list.push([box(.42,.5,long-2*D-.4,-X+i*cell,ceiling-.24,-middle),light]);
  for(let i=1;i<rows;i++)list.push([box(2*X-.2,.5,.42,0,ceiling-.24,-(far+D+i*deepth)),light]);
  const loop=inner.map(([x,y])=>[x,y]);
  for(const [h,r,c] of [[ceiling-.10,.30,light],[ceiling-.46,.10,0]]){const ringed=[];loop.forEach(([x,y],i)=>{const [a,b]=loop[(i+1)%loop.length];if(Math.hypot(a-x,b-y)>.01)ringed.push(rod(V(x,h,-y),V(a,h,-b),r,r,8),ball(r,x,h,-y,1,1,1,8,6))});c?list.push(...ringed.map(g=>[g,c])):gold.push(...ringed)}
  const sky=[],lampsUp=[];
  for(const [i,j] of [[2,rows-3],[2,Math.floor(rows/2)-1],[0,rows-1],[2,rows-1],[4,rows-1],[2,0]])sky.push([-X+(i+.5)*cell,far+D+(j+.5)*deepth]);
  const glass=new T.MeshBasicMaterial({color:new T.Color('#fff3d8').multiplyScalar(1.5)});
  add(merge(sky.flatMap(([x,y])=>tint('#fff',new T.PlaneGeometry(cell-.9,deepth-.9).rotateX(Math.PI/2).translate(x,ceiling-.06,-y)))),glass,false);
  for(const [x,y] of sky)for(let i=-2;i<=2;i++)list.push([box(.035,.05,deepth-.9,x+i*(cell-.9)/5,ceiling-.09,-y),light],[box(cell-.9,.05,.035,x,ceiling-.09,-y+i*(deepth-.9)/5),light]);

  // The balcony, on dark iron columns with gilded heads
  const start=y0-.1,size=start-rear,names2=[],row=Array.from({length:4},(_,i)=>start-.35-i*(size-1)/6);
  const under=(w,d,x,y)=>list.push([box(w,.26,d,x,deck-.14,-y),cream]);
  for(const s of [-1,1]){
    under(W-F,start-far,s*(W+F)/2,(start+far)/2);
    for(let k=1;k<3;k++)list.push([box(W-F-.42-k*.76,.26*k,start-far,s*(W-(W-F-.42-k*.76)/2),deck+.13*k,-(start+far)/2),'#5a1a16']);
    const run=[s*F,(start+rear)/2,-s,0];
    list.push([stand(box(size,rail-deck+.3,.12,0,(rail+deck-.3)/2,0),run,0,-.02),light]);
    gold.push(stand(box(size,.05,.16,0,rail,0),run),stand(box(size,.05,.16,0,deck-.02,0),run,0,.02));
    lace.push(stand(sheet(size,.3,deck-.24,1.5),run,0,.07));
    list.push([box(.12,rail-deck+.3,W-F,s*(W+F)/2,(rail+deck-.3)/2,-start).rotateY(0),light]);
    for(let i=0;i<=6;i++){
      const y=start-.6-i*(size-1.2)/6,z=-y;
      // A lower part with a pattern, a dark shaft, and leaves at the top that carry the front
      list.push([turned([[0,floor],[.24,floor],[.24,floor+.12],[.17,floor+.2],[.17,floor+1.3],[.2,floor+1.36],[.2,floor+1.44],[.13,floor+1.5],[.115,2.35],[0,2.35]],16).translate(s*(F+.05),0,z),iron]);
      gold.push(turned([[.13,2.3],[.17,2.38],[.15,2.5],[.24,2.72],[.33,2.92],[.33,3.0],[0,3.0]],12).translate(s*(F+.05),0,z),ring(.135,.025,s*(F+.05),2.2,z,Math.PI/2),ring(.18,.022,s*(F+.05),floor+1.02,z,Math.PI/2),ring(.18,.022,s*(F+.05),floor+.5,z,Math.PI/2),box(.5,.12,.42,s*(F+.1),3.06,z));
      sconces.push([s*(F+.4),2.0,z,.9]);
      if(i<6){const p=[s*F,y-(size-1.2)/12,-s,0],n=s<0?i:16-i;names2.push(stand(plate(1.55,.36,rail-.42,n,17),p,0,.075));for(const d of [-1.55,1.55])lyre(p,d);for(const d of [-1,1])list.push([stand(box(.05,.5,.03,0,rail-.42,0),p,d*1.1,.06),shade])}
    }
  }
  function lyre(p,d){for(const s of [-1,1])gold.push(stand(ring(.10,.018,0,0,0,0,0,s>0?-1.4:1.74,3.1,14).scale(.8,1.5,1).translate(0,rail-.42,0),p,d+s*.03,.09));gold.push(stand(box(.2,.03,.03,0,rail-.29,0),p,d,.09),stand(box(.2,.05,.04,0,rail-.59,0),p,d,.09));for(const x of [-.03,0,.03])gold.push(stand(box(.008,.28,.01,0,rail-.44,0),p,d+x,.09))}
  under(2*F,rear-far,0,(rear+far)/2);
  for(let k=1;k<4;k++)list.push([box(2*F,.26*k,rear-far-.42-k*.78,0,deck+.13*k,-(far+(rear-far-.42-k*.78)/2)),'#5a1a16']);
  // Its edge at the far end is a little lower, for whoever sits there.
  const run=[0,rear,0,1],brim=rail-.12;
  list.push([stand(box(2*F,brim-deck+.3,.12,0,(brim+deck-.3)/2,0),run,0,-.02),light]);gold.push(stand(box(2*F,.05,.16,0,brim,0),run),stand(box(2*F,.05,.16,0,deck-.02,0),run));lace.push(stand(sheet(2*F,.3,deck-.24,1.5),run,0,.07));
  for(let i=0;i<5;i++){const d=(i-2)*4.3;names2.push(stand(plate(1.55,.36,rail-.48,6+i,17),[-d,rear,0,1],0,.075));if(i<4)lyre(run,-6.45+i*4.3)}
  for(const x of [-8.6,-4.3,0,4.3,8.6]){list.push([turned([[0,floor],[.24,floor],[.17,floor+.2],[.17,floor+1.4],[.13,floor+1.5],[.115,2.35],[0,2.35]],16).translate(x,0,-rear+.1),iron]);gold.push(turned([[.13,2.3],[.24,2.72],[.33,3.0],[0,3.0]],12).translate(x,0,-rear+.1))}

  // Behind the orchestra: seats in half circles up to the height of the balcony, with a red stair on each side of the organ
  const rad=stairs*Math.PI/180,clip=(r,a)=>{let x=r*Math.cos(a),y=r*Math.sin(a);const cx=W-6,cy=back-6;x=Math.min(x,W);y=Math.min(y,back);if(x>cx&&y>cy){const k=Math.hypot(x-cx,y-cy);if(k>6){x=cx+(x-cx)*6/k;y=cy+(y-cy)*6/k}}return [x,y]};
  const block=(r,from,to,h,s,c)=>{const p=[];for(let i=0;i<=24;i++)p.push(clip(r,from+(to-from)*i/24));for(let i=24;i>=0;i--)p.push(clip(26,from+(to-from)*i/24));list.push([slab(s>0?p:p.map(([x,y])=>[-x,y]).reverse(),h+.4,-.4),c])};
  for(const s of [-1,1]){
    for(let k=0;k<8;k++){const r=seats+k*.84+(k?.12:0),a=Math.asin((y0+.05)/r),b=rad-Math.asin(.78/r);block(r,a,b,1.0+k*.31,s,k?'#5a1a16':'#a8754a')}
    // Steps of the stair, and the landing at its door
    for(let i=0;i<16;i++){const r=9.75+i*.31,x=r*Math.cos(rad),y=r*Math.sin(rad),h=.72+(i+1)*(deck-.72)/16;if(i>1||true)list.push([box(1.5,h+.3,.36,0,h/2-.15,0).rotateY(s*(Math.PI/2-rad)).translate(s*x,0,-y),red])}
    const r0=9.65,r1=14.7;
    for(const d of [-.8,.8]){const at=(r,h)=>V(s*(r*Math.cos(rad)-d*Math.sin(rad)),h,-(r*Math.sin(rad)+d*Math.cos(rad)));gold.push(rod(at(r0,1.55),at(r1,deck+.85),.03),ball(.055,...at(r0,1.55).toArray()));for(let i=0;i<=8;i++){const u=i/8,r=r0+(r1-r0)*u;posts.push(rod(at(r,.72+(deck-.72)*u),at(r,1.55+(deck+.85-1.55)*u),.014))}}
    // The dark floor beside the organ
    list.push([slab(s>0?[[S,face+.3],[S+1.0,face+.6],[W-7.4,back],[S,back]]:[[-S,face+.3],[-S,back],[7.4-W,back],[-S-1.0,face+.6]],.5,0),deep]);
  }

  // The organ of 1890: an oak case with three round towers and two flat fields between them
  const O=[0,face,0,-1],put=(g,x,out=0)=>stand(g,O,x,out),flute=(x,from,h,out,r=.085)=>{tubes.push(put(new T.CylinderGeometry(r,r,h,12).translate(0,from+h/2,0),x,out),put(new T.CylinderGeometry(r,r*.35,.4,12).translate(0,from-.2,0),x,out));gold.push(put(box(r*1.5,.09,.03,0,from+.12,0),x,out+r))};
  const deckO=4.55,topO=9.0;
  list.push([put(box(2*S,deckO,4.0,0,deckO/2,0),0,-2.0),oak],[put(box(2*S-.3,topO-deckO,3.4,0,(topO+deckO)/2,0),0,-2.4),deep],[put(box(2.3,3.5,.5,0,1.75,0),0,.2),oak],[put(box(2*S+.24,.55,4.1,0,.95,0),0,-1.95),deep]);
  for(const [y,h] of [[2.15,1.7],[3.6,.85]])for(let i=0;i<8;i++){const x=(i-3.5)*.98,out=Math.abs(x)<1.2&&y<3.4?.46:.005;list.push([put(box(.82,h,.04,0,y,0),x,out),deep],[put(box(.68,h-.14,.04,0,y,0),x,out+.015),'#8d5229'])}
  for(const [y,d] of [[deckO,.22],[4.1,.12],[1.25,.12]])list.push([put(box(2*S+.1,.14,.4,0,y,0),0,d-.2),'#8d5229']);
  const tower=(x,w,from,to,pipes,dip)=>{
    // It stands out on a carved bowl.
    list.push([put(turned([[0,from-1.0],[.12,from-.95],[w*.32,from-.62],[w*.52,from-.25],[w*.58,from-.1],[w*.58,from],[0,from]],22).applyMatrix4(new T.Matrix4().makeScale(1,1,.8)),x,-.02),oak]);
    for(let i=0;i<14;i++){const a=Math.PI*(i+.5)/14;list.push([put(rod(V(w*.5*Math.cos(a),from-.28,w*.40*Math.sin(a)),V(w*.2*Math.cos(a),from-.8,w*.15*Math.sin(a)),.05,.02,6),x,-.0),'#8d5229'])}
    gold.push(put(ring(w*.58,.035,0,from,0,Math.PI/2).applyMatrix4(new T.Matrix4().makeScale(1,1,.8)),x,-.02));
    for(let i=0;i<pipes;i++){const u=(i+.5)/pipes*2-1,a=u*1.35,h=to-from-.75-dip*Math.abs(u);flute(x+w*.44*Math.sin(a),from+.5,h,w*.36*Math.cos(a)-.02,w*.46/pipes*1.35)}
    for(const s of [-1,1]){list.push([put(box(.13,to-from,.16,0,(from+to)/2,0),x+s*w*.52,.06),'#8d5229']);gold.push(put(box(.17,.1,.2,0,to-.75,0),x+s*w*.52,.07))}
    list.push([put(turned([[0,to-.05],[w*.56,to-.05],[w*.58,to+.1],[w*.66,to+.2],[w*.66,to+.34],[0,to+.34]],8).applyMatrix4(new T.Matrix4().makeScale(1,1,.85)),x,-.02),oak]);
    gold.push(put(ring(w*.63,.03,0,to+.34,0,Math.PI/2).applyMatrix4(new T.Matrix4().makeScale(1,1,.85)),x,-.02));
    lace.push(put(new T.CylinderGeometry(w*.5,w*.5,.55,16,1,true,-Math.PI/2,Math.PI).applyMatrix4(new T.Matrix4().makeScale(1,1,.8)).translate(0,to-.35,0),x,.02));
  };
  for(const s of [-1,1]){
    tower(s*3.3,1.25,deckO+.12,topO+.1,7,.35);
    // A pointed cap
    list.push([put(turned([[.72,topO+.44],[.66,topO+.7],[.42,topO+.98],[.14,topO+1.16],[.07,topO+1.3],[0,topO+1.32]],8),s*3.3,-.02),'#8d5229']);gold.push(put(turned([[0,topO+1.28],[.05,topO+1.3],[.09,topO+1.4],[.03,topO+1.5],[.015,topO+1.8],[0,topO+1.85]],10),s*3.3,-.02));
    // The flat field, under a round arch
    for(let i=0;i<9;i++){const u=i-4,h=2.45-.2*Math.abs(u);flute(s*2.0+u*.142,deckO+.62,h,.02,.064)}
    list.push([put(box(1.5,.3,.3,0,topO-1.0,0),s*2.0,.02),oak],[put(box(1.5,1.1,.12,0,topO-.45,0),s*2.0,-.05),'#8d5229']);
    const bow=[];for(let k=0;k<=16;k++){const a=Math.PI*k/16;bow.push([.62*Math.cos(a),topO-1.55+.5*Math.sin(a),0])}gold.push(put(pipe(bow,.05,24),s*2.0,.12),put(box(1.5,.06,.36,0,topO+.1,0),s*2.0,.02));
    lace.push(put(sheet(1.4,.45,topO+.38,1.2),s*2.0,.0),put(sheet(1.4,.4,topO-.5,1.2),s*2.0,.02));
    for(let i=0;i<6;i++)list.push([put(rod(V(0,deckO+.1,0),V(0,deckO+.5,0),.035,.035,6),s*2.0+(i-2.5)*.22,.14),'#8d5229']);list.push([put(box(1.45,.07,.12,0,deckO+.52,0),s*2.0,.14),oak]);
    for(let i=0;i<3;i++)flute(s*(1.18-.0*i)+s*(i-1)*.1,deckO+.7,topO-deckO-1.2,.16,.045);
  }
  tower(0,1.95,deckO+.12,topO+.35,9,.8);
  // The crest: a round gable full of gold leaves, and a spire
  const crest=new T.Shape();crest.moveTo(-1.2,0);crest.bezierCurveTo(-1.15,.5,-.75,.55,-.6,.95);crest.absarc(0,.95,.6,Math.PI,0,true);crest.bezierCurveTo(.75,.55,1.15,.5,1.2,0);crest.closePath();
  list.push([put(new T.ExtrudeGeometry(crest,{depth:.2,bevelEnabled:false,curveSegments:14}).translate(0,topO+.65,-.1),0,.35),oak]);
  gold.push(put(ring(.42,.07,0,topO+1.6,0),0,.48),put(ball(.2,0,topO+1.6,0,1,1,.5),0,.48),put(turned([[0,topO+2.15],[.12,topO+2.2],[.05,topO+2.4],[.09,topO+2.5],[.02,topO+2.7],[0,topO+3.0]],10),0,.42));
  for(const s of [-1,1])gold.push(put(ring(.2,.05,0,topO+1.0,0,0,0,0,5,16),s*.82,.48),put(ring(.13,.04,0,topO+1.3,0,0,0,0,5,14),s*.6,.48));
  // A niche behind it with a round top
  list.push([stand(arch(10.2,8.6,30).translate(0,3.35,0),[0,back,0,-1],0,.07),'#cdb98d']);
  {const r=5.1,p=[[-r,3.4,0]];for(let k=0;k<=24;k++){const a=Math.PI*(1-k/24);p.push([r*Math.cos(a),6.85+r*Math.sin(a),0])}p.push([r,3.4,0]);gold.push(stand(pipe(p,.07,80),[0,back,0,-1],0,.1))}

  // Draw it all
  add(merge(list),paint);add(merge(tint('#fff',gold)),gilt);
  add(merge(vault.map(g=>[g,'#fff'])),matt({color:light,side:T.DoubleSide,roughness:.88}));
  add(merge(tint('#fff',tubes)),new T.MeshStandardMaterial({color:'#c9cdd0',metalness:.92,roughness:.27}));
  add(merge(tint('#fff',posts)),new T.MeshStandardMaterial({color:'#3a3028',metalness:.6,roughness:.4}));
  add(merge(tint('#fff',curtains)),matt({color:'#7d1916',roughness:.95,side:T.DoubleSide}));
  add(merge(lace.map(g=>[g,'#fff'])),matt({map:drawn(768,300,scrolls('#d3c096','#b58a44',1,2,.5),[1,1]),side:T.DoubleSide,roughness:.7}));
  add(merge(windows.map(g=>[g,'#fff'])),new T.MeshBasicMaterial({map:drawn(256,128,fanlight),color:new T.Color(.85,.85,.85)}),false);
  add(merge(names.map(g=>[g,'#fff'])),matt({map:drawn(512,29*96,plaques(ON_WALLS,'#8a8f7c','#f6e7bd'))}));
  add(merge(names2.map(g=>[g,'#fff'])),matt({map:drawn(512,17*110,plaques(ON_BALCONY,'#1c211c','#e9d09a')),roughness:.5}));

  // The chandelier hangs in the great skylight over the front of the stalls. Small lamps are on every pilaster and column.
  const halo=drawn(128,128,(g,w)=>{const r=g.createRadialGradient(w/2,w/2,0,w/2,w/2,w/2);r.addColorStop(0,'#fff0d4');r.addColorStop(.2,'#ffd79a77');r.addColorStop(1,'#ffb56000');g.fillStyle=r;g.fillRect(0,0,w,w)}),glow=(x,y,z,s,o)=>{const p=new T.Sprite(new T.SpriteMaterial({map:halo,blending:T.AdditiveBlending,depthWrite:false,transparent:true,opacity:o}));p.scale.set(s,s,1);p.position.set(x,y,z);room.add(p)};
  const beads=drawn(256,512,crystal,[4,1]),lustre=new T.MeshBasicMaterial({map:beads,color:new T.Color('#ffe9c6').multiplyScalar(2.4)});
  const bowl=turned([[0,-1.15],[.12,-1.1],[.16,-.9],[.55,-.62],[1.0,-.2],[1.15,.1],[1.05,.2],[.8,.75],[.45,1.2],[.4,1.35]],30);
  for(const [x,y] of sky.slice(0,2)){const m=add(bowl.clone().translate(x,ceiling-1.75,-y),lustre,false);m.frustumCulled=false;add(merge(tint('#fff',ring(1.17,.05,x,ceiling-1.62,-y,Math.PI/2),rod(V(x,ceiling-.4,-y),V(x,ceiling,-y),.05))),gilt);glow(x,ceiling-1.7,-y,6.4,.5)}
  const bulbs=new T.InstancedMesh(new T.SphereGeometry(.085,10,8),new T.MeshBasicMaterial({color:new T.Color(4,3,1.8)}),sconces.length*3),arms=[];
  sconces.forEach(([x,y,z,k],i)=>{for(let n=0;n<3;n++){const a=n*2.09+.5;bulbs.setMatrixAt(3*i+n,new T.Matrix4().makeTranslation(x+.17*Math.cos(a),y+(n?0:.14),z+.17*Math.sin(a)).scale(V(1,1.25,1)))}arms.push(ball(.05,x,y-.14,z),ring(.15,.018,x,y-.1,z,Math.PI/2));if(y>3)glow(x,y+.05,z,1.7*k,.42)});
  bulbs.frustumCulled=false;room.add(bulbs);add(merge(tint('#fff',arms)),gilt);

  crowd(room,gebouwPlaces(),GEBOUW_SEATS,'#96201d');

  // A bright hall: soft light from above on everything, and more of it on the players
  const aim=(l,x,y,h)=>{l.target.position.copy(spot(x,y,h));room.add(l,l.target);return l};
  const key=aim(new T.SpotLight('#ffeacd',960,46,.66,.7,2),0,4.4,0);key.position.copy(spot(-4.5,-6.5,14.4));
  key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.camera.near=6;key.shadow.camera.far=32;key.shadow.bias=-.0004;key.shadow.normalBias=.025;key.shadow.radius=3;
  const fill=aim(new T.SpotLight('#ffe2c0',430,46,.75,.8,2),1,5,0);fill.position.copy(spot(8.5,-5,13.8));
  const rim=aim(new T.SpotLight('#ffe7c8',380,40,.8,.8,2),0,3,0);rim.position.copy(spot(1.5,9,14.2));
  const organ=aim(new T.SpotLight('#ffe0b4',260,34,.5,.9,2),0,11,6.5);organ.position.copy(spot(0,-4,8));
  for(const [y,k] of [[4,90],[-9,130],[-22,120]]){const l=new T.PointLight('#ffe0b2',k,44,1.75);l.position.copy(spot(0,y,10.4));room.add(l)}
  room.add(new T.HemisphereLight('#ffeed2','#9a7a50',.5));
  return room;
}
