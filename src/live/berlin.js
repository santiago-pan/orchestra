// The Philharmonie in Berlin: white terraces with brown seats all around the orchestra, under a ceiling like a tent.
// Its measures are in src/plans.js. The decoration follows photographs of it and is only for the eye.
// The hall as far as its outer walls, on the right and on the left: how far to the side at each y, from the far end to the wall behind the orchestra
const OUTSIDE=[[[15.5,-32.6],[24.4,-19],[23.8,-12.5],[27,-3],[28.4,6.5],[21.8,12.5],[21.2,20.5],[8,28.6],[0,29.3]],[[15.5,-32.6],[24.4,-19],[23.8,-12.5],[27,-3],[28,5],[27,11.5],[21.5,21.5],[8,28.6],[0,29.3]]];
// The ceiling hangs in curves from a ridge over the players, down to both ends and to the sides.
function tent(x,y){
  const {peak,front,behind}=SCHAROUN,curve=[[front,13.6],[-9.8,16.9],[peak,21.2],[behind,13.2]],i=y<-9.8?0:y<peak?1:2,[[a,h],[b,k]]=[curve[i],curve[i+1]],u=clamp((y-a)/(b-a)),side=Math.min(1,Math.abs(x)/29);
  return h+(k-h)*u-[.5,.8,1.3][i]*4*u*(1-u)-3.4*(1-(1-side)**1.7);
}
function makePhilharmonie(){
  const {floor,clouds,front,behind,peak}=SCHAROUN,room=new T.Group();
  const add=(g,m,receive=true)=>{const o=new T.Mesh(g,m);o.receiveShadow=receive;room.add(o);return o};
  const matt=o=>new T.MeshStandardMaterial({roughness:.8,...o}),paint=matt({vertexColors:true});
  const white='#ddd2bc',stone='#c3b497',shade='#b9ab90',parquet='#94744f',brown='#4d2216',list=[],steel=[],tubes=[],panels=[];
  const flat=new T.Matrix4().makeRotationX(-Math.PI/2),slab=(points,h,from=0)=>{const s=new T.Shape();points.forEach(([x,y],i)=>s[i?'lineTo':'moveTo'](x,y));s.closePath();return new T.ExtrudeGeometry(s,{depth:h-from,bevelEnabled:false}).applyMatrix4(flat).translate(0,from,0)};
  // A wall from a to b on the plan, as high as ha at one end and hb at the other
  const wall=(a,b,ha,hb,la,lb,thick)=>{
    const long=Math.hypot(b[0]-a[0],b[1]-a[1]),n=[-(b[1]-a[1])/long*thick/2,(b[0]-a[0])/long*thick/2],P=[];
    for(const s of [1,-1])for(const [q,h,l] of [[a,ha,la],[b,hb,lb]])P.push([q[0]+s*n[0],l,-q[1]-s*n[1]],[q[0]+s*n[0],h,-q[1]-s*n[1]]);
    const p=[];for(const f of [[0,2,3,1],[4,5,7,6],[1,3,7,5],[0,1,5,4],[2,6,7,3],[0,4,6,2]])for(const i of [0,2,1,0,3,2])p.push(...P[f[i]]);
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.computeVertexNormals();return g;
  };
  // The white front of a terrace, with a broad top of pale stone and a rail
  const parapet=(a,b,ha,hb,foot,rail=true)=>{
    list.push([wall(a,b,ha,hb,foot,foot,.2),white],[wall(a,b,ha+.09,hb+.09,ha-.02,hb-.02,.42),stone]);
    // Joints between the panels
    const n=Math.round(Math.hypot(b[0]-a[0],b[1]-a[1])/2.6);
    for(let i=1;i<n;i++){const u=i/n,x=a[0]+(b[0]-a[0])*u,y=a[1]+(b[1]-a[1])*u;list.push([box(.02,ha+(hb-ha)*u-foot,.215,0,(ha+(hb-ha)*u+foot)/2,0).rotateY(Math.atan2(b[1]-a[1],b[0]-a[0])).translate(x,0,-y),shade])}
    if(rail)steel.push(rod(spot(...a,ha+.3),spot(...b,hb+.3),.014,.014,6));
  };
  const stand=(g,[x,y,nx,ny],along=0,out=0)=>g.translate(along,0,out).rotateY(Math.atan2(nx,-ny)).translate(x,0,-y);
  const surface=(rows,u=1)=>{
    const p=[],uv=[],index=[],n=rows[0].length;
    rows.forEach((row,i)=>row.forEach((q,k)=>{p.push(...q);uv.push(k/(n-1)*u,i/(rows.length-1));if(i&&k){const c=i*n+k;index.push(c,c-1,c-n,c-n,c-1,c-n-1)}}));
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(index);g.computeVertexNormals();return g;
  };

  // The stage of light wood, its steps, and the last ones for a choir
  const wood=new T.MeshStandardMaterial({map:drawn(1024,512,boards(29,52,8,17),[.22,.34]),roughness:.42,envMapIntensity:.55}),step=new T.MeshStandardMaterial({map:drawn(512,512,boards(24,30,5,3),[.5,.5]),roughness:.5,envMapIntensity:.5});
  add(slab(scharounStage(),-.02,floor),[wood,matt({color:shade})]);
  const stage=scharounStage(),rest=stage.slice(8,11);
  for(const [r,h] of ROUNDS){const line=scharounRound(r),far=[[8.4,LOFT],...rest,[-8.4,LOFT]];add(slab([...line,...far.slice().reverse()],h),[wood,step]).castShadow=true}
  for(let i=0;i<4;i++){const y=i*.95,w=8.4-.12*i;add(slab([[w,LOFT+y-.3],[0,LOFT+.6+y-.2],[-w,LOFT+y-.3],...rest.slice().reverse()],scharounLoft(i)),[wood,step])}
  const edge=scharounEdge();
  edge.slice(1).forEach((b,i)=>{const a=edge[i];list.push([wall(a,b,.03,.03,-.12,-.12,.3),stone])});
  for(const s of [-1,1]){
    // A white corner with a door on each side of the last steps
    const p=[[8.55,12.95],[9.25,11.75],[13.3,15.2],[8.9,17.3]].map(([x,y])=>[s*x,y]);
    list.push([slab(p,3.1,floor),white],[slab(p.map(([x,y])=>[x*1.004,y]),3.2,3.1),stone]);
    list.push([wall([s*8.72,12.6],[s*9.12,11.95],2.35,2.35,.2,.2,.1),shade]);
  }

  // The floor, and the terraces around the stage. Neighbours share their steps.
  add(new T.PlaneGeometry(58,64).rotateX(-Math.PI/2).translate(0,floor-.01,1.6),matt({color:'#75603f',roughness:.7}));
  const BACK={A:1.2,B:1.5,C:8,D:9,E:1.0,F:1.6,G:10,H:1.4,K:7},SPREAD={A:.56,B:.56,C:1.2,H:.46,K:.46};
  for(const block of TERRACES)for(const s of block.side?[block.side]:[1,-1]){
    const {name,rows,low,high,from,to}=block,out=SPREAD[name]||.12,open=name==='A',put=([x,y])=>[s*x,y],wide=(a,b,k)=>{const n=Math.hypot(b[0]-a[0],b[1]-a[1]);return [a[0]-(b[0]-a[0])/n*k,a[1]-(b[1]-a[1])/n*k]};
    // Blocks beside the middle meet there.
    const inner=(a,b)=>wide(a,b,name==='C'||a[0]<.5?a[0]*Math.hypot(b[0]-a[0],b[1]-a[1])/(b[0]-a[0]):out);
    for(let i=0;i<rows;i++){
      const {front:[a,b],back:[c,d],h,face:[nx,ny]}=terraceRow(block,i),more=i===rows-1?BACK[name]:.02,last=name==='C'||SPREAD[name]?out:.12;
      const quad=[inner(a,b),wide(b,a,last),wide(d,c,last),inner(c,d)];quad[2]=[quad[2][0]-nx*more,quad[2][1]-ny*more];quad[3]=[quad[3][0]-nx*more,quad[3][1]-ny*more];
      list.push([slab(quad.map(put),h,floor),parquet]);
    }
    const {face:[nx,ny]}=terraceRow(block,0),[a,b]=from,[c,d]=to,end=b[0]>5||name>'C'&&!SPREAD[name],lip=.72;
    const fore=p=>[p[0]+nx*.36,p[1]+ny*.36],A=inner(a,b),B=wide(b,a,.12+(end?0:out-.12));
    // Along the front, and down both sides
    if(!open)parapet(put(fore(A)),put(fore(B)),low+lip,low+lip,floor);
    if(end)parapet(put(fore(B)),put(wide(d,c,.12)),low+(open?.35:lip),high+lip,floor,false);
    if(!SPREAD[name])parapet(put(fore(A)),put(wide(c,d,.12)),low+lip,high+lip,floor,false);
    if('EFDG'.includes(name)&&BACK[name]<3)parapet(put(wide(c,d,.12)),put(wide(d,c,.12)),high+.95,high+.95,floor,false);
  }

  // The outer walls, of dark red wood in tall panels, up to the ceiling
  OUTSIDE.forEach((line,left)=>line.slice(1).forEach((b,i)=>{
    const a=line[i],s=left?-1:1,n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/1.5),low=[],high=[];
    for(let k=0;k<=n;k++){const x=s*(a[0]+(b[0]-a[0])*k/n),y=a[1]+(b[1]-a[1])*k/n;low.push([x,floor,-y]);high.push([x,tent(x,y)+.05,-y]);if(k)panels.push([rod(V(x,floor,-y),V(x,tent(x,y),-y),.035,.035,5),'#3a180f'])}
    const g=surface([low,high]);panels.push([g,i%2?'#6d3421':'#64301f']);
  }));
  {const w=15.5;panels.push([surface([[[-w,floor,-front],[0,floor,-front],[w,floor,-front]],[-w,0,w].map(x=>[x,tent(x,front)+.05,-front])]),'#6d3421'])}

  // The ceiling, with dark slits where its parts meet
  const reach=(line,y)=>{for(let i=1;i<line.length;i++){const [[a,c],[b,d]]=[line[i-1],line[i]];if(y<=d||i===line.length-1)return a+(b-a)*clamp((y-c)/(d-c))}};
  const skin=[],ys=[];for(let i=0;i<=22;i++)ys.push(front+(-9.8-front)*i/22);for(let i=1;i<=16;i++)ys.push(-9.8+(peak+9.8)*i/16);for(let i=1;i<=24;i++)ys.push(peak+(behind-peak)*i/24);
  for(const y of ys){const r=reach(OUTSIDE[0],y),l=reach(OUTSIDE[1],y),row=[];for(let k=0;k<=44;k++){const u=k/22-1,x=u<0?u*l:u*r;row.push([x,tent(x,y),-y])}skin.push(row)}
  add(surface(skin),matt({color:'#d3c0a0',side:T.DoubleSide,roughness:.9}));
  for(const y of [-9.8,peak]){const p=[];for(let k=0;k<=30;k++){const x=(k/15-1)*(y===peak?26:22);p.push([x,tent(x,y)-.09,-y])}list.push([pipe(p,.13,60),'#2b1b12'])}
  // Pyramids that take in the lowest notes, in groups towards the edges
  const shine=new T.MeshStandardMaterial({color:'#e2d2b2',roughness:.75}),peaks=[],holes=[];
  for(const [cx,cy,nx,ny] of [[15,-22,4,3],[17.5,-14,4,3],[19,-4,4,4],[18.5,3.5,4,3],[14,13,4,3],[11,21,4,3],[7,-27,4,2]])for(const s of [-1,1])for(let i=0;i<nx;i++)for(let k=0;k<ny;k++){
    const x=s*(cx+(i-(nx-1)/2)*1.75+(k%2)*.85),y=cy+(k-(ny-1)/2)*1.6;if(Math.abs(x)>reach(OUTSIDE[s>0?0:1],y)-1)continue;
    peaks.push(new T.ConeGeometry(.78,.62,4).rotateX(Math.PI).applyMatrix4(new T.Matrix4().makeScale(1.15,1,.8)).translate(x,tent(x,y)-.28,-y));
  }
  add(merge(tint('#fff',peaks)),shine);
  const r=chance(63);
  for(let y=front+2.5;y<behind-2;y+=2.7)for(let x=-24;x<=24;x+=2.9){const q=x+(r()-.5)*1.4,z=y+(r()-.5)*1.2;if(Math.abs(q)<reach(OUTSIDE[q>0?0:1],z)-1.2)holes.push([q,tent(q,z)-.05,-z])}
  const spots=new T.InstancedMesh(new T.CircleGeometry(.1,12).rotateX(Math.PI/2),new T.MeshBasicMaterial({color:new T.Color(3.4,2.8,2)}),holes.length);
  holes.forEach((p,i)=>spots.setMatrixAt(i,new T.Matrix4().makeTranslation(...p)));spots.frustumCulled=false;room.add(spots);

  // Ten clouds over the players, bent like sails, and long lamps between them, all on wires
  const sails=[],wires=[],hung=(x,y,h)=>wires.push(rod(V(x,h,-y),V(x,tent(x,y),-y),.008,.008,4));
  [[-3.5,-3,4.6,3.2,.2],[3.5,-3,4.6,3.2,-.2],[-7.6,1.6,4.4,3.4,.5],[0,1.9,4.8,3.2,0],[7.6,1.6,4.4,3.4,-.5],[-4.1,6.2,4.6,3.2,-.15],[4.1,6.2,4.6,3.2,.15],[-7.8,10.8,4.4,3.2,-.5],[0,10.6,5,3.4,0],[7.8,10.8,4.4,3.2,.5]].forEach(([x,y,w,d,turn],n)=>{
    const h=clouds+(n%3)*.28,c=Math.cos(turn),s=Math.sin(turn),at=(u,v)=>{const a=u*w/2*(1-.16*v*v),b=v*d/2*(1-.2*u*u);return [x+a*c-b*s,h+.5*u*u-.42*v*v,-(y+a*s+b*c)]},rows=[];
    for(let i=0;i<=10;i++)rows.push(Array.from({length:15},(_,k)=>at(k/7-1,i/5-1)));
    sails.push(surface(rows));for(const [u,v] of [[-.8,-.7],[.8,-.7],[.8,.7],[-.8,.7]]){const p=at(u,v);hung(p[0],-p[2],p[1])}
  });
  add(merge(tint('#fff',sails)),new T.MeshStandardMaterial({color:'#dcb27a',roughness:.55,side:T.DoubleSide,emissive:'#6b4420',emissiveIntensity:.35}));
  const lamps=[],ends=[];
  for(const [x,y,h] of [[-5.6,-.7,10.6],[5.6,-.7,10.6],[-9.6,3.9,9.8],[9.6,3.9,9.8],[-2.2,3.9,11],[2.2,3.9,11],[-6.4,4.1,10.2],[6.4,4.1,10.2],[-9.4,7.4,9.4],[9.4,7.4,9.4],[-1.4,8.2,10.8],[1.4,8.2,10.8],[-6.6,8.4,10],[6.6,8.4,10],[-3.4,12.8,10.2],[3.4,12.8,10.2],[-10.2,13,9.8],[10.2,13,9.8],[-6.2,13.6,9.4],[6.2,13.6,9.4],[0,14.2,10],[-7.6,-5.2,10.8],[7.6,-5.2,10.8],[0,-6,11.3],[-11.6,-1.2,10.4],[11.6,-1.2,10.4]]){
    lamps.push(new T.CylinderGeometry(.19,.19,1.05,18,1,true).translate(x,h,-y),new T.CircleGeometry(.19,18).rotateX(-Math.PI/2).translate(x,h+.52,-y));ends.push(new T.CircleGeometry(.175,18).rotateX(Math.PI/2).translate(x,h-.45,-y));hung(x,y,h+.5);
  }
  add(merge(tint('#fff',lamps)),matt({color:'#d9cbae',side:T.DoubleSide,emissive:'#7a5c38',emissiveIntensity:.35}));
  add(merge(tint('#fff',ends)),new T.MeshBasicMaterial({color:new T.Color(4.2,3.5,2.5)}),false);
  add(merge(tint('#fff',wires)),matt({color:'#6d6152'}),false);

  // The organ is on the right, behind the players: dark wood and open rows of pipes that rise and fall
  const O=[17.0,15.4,-.8,-.6],put=(g,x,out=0)=>stand(g,O,x,out),flute=(x,from,h,out,r)=>tubes.push(put(new T.CylinderGeometry(r,r,h,12).translate(0,from+h/2,0),x,out),put(new T.CylinderGeometry(r,r*.3,.42,12).translate(0,from-.21,0),x,out));
  list.push([put(box(8.6,5.4+.9,3,0,(4.9-.9)/2,0),0,-1.6),white],[put(box(8.8,.12,3.2,0,4.95,0),0,-1.6),stone]);
  list.push([put(box(2.2,1.7,.9,0,5.8,0),.5,-.6),brown],[put(box(6.6,6.4,.3,0,8.6,0),-.1,-1.7),brown]);
  const field=(from,to,n,low,high,out,r)=>{for(let i=0;i<n;i++){const u=i/(n-1);flute(from+(to-from)*u,low,high(u),out,r)}list.push([put(box(Math.abs(to-from)+.35,.16,.5,0,low-.35,0),(from+to)/2,out-.1),brown])};
  // Long low row on one side, points that meet in the middle, and tall pipes that stand free on the other side
  field(-4.1,-1.0,17,5.6,u=>2.6-1.5*u,.1,.08);field(-3.9,-2.7,6,7.9,u=>4.3-1.2*u,-.9,.095);
  field(-2.35,-1.25,6,7.4,u=>3.1+1.7*u,-.7,.085);field(-1.0,.1,6,7.3,u=>4.4-2.0*u,-.6,.085);field(.35,1.35,6,7.3,u=>2.2+1.8*u,-.6,.085);field(1.6,2.5,5,7.3,u=>4.2-1.5*u,-.6,.085);
  field(2.85,3.5,4,6.6,u=>6.2-.5*u,.15,.11);field(3.65,4.25,4,6.9,u=>4.3+1.3*u,-.3,.1);
  for(let i=0;i<9;i++)tubes.push(put(turned([[.03,0],[.04,.7],[.13,1.1]],12).rotateX(Math.PI/2).translate(0,6.95+(i%2)*.2,0),-.35+i*.21,-.1));

  // White piers that lean, at the far end and beside the orchestra, and a cabin above the last rows behind it
  for(const [x,y,h] of [[0,-31,13],[12.4,-28.6,11.6],[-12.4,-28.6,11.6],[13.6,21.6,12.5],[-13.6,21.9,12.5]]){const s=Math.sign(x)*.7;list.push([wall([x-1.1,y],[x+1.1,y],h,h,floor,floor,.9),white],[wall([x-.5+s,y+.6],[x+.5+s,y+.6],h,h,floor,floor,.5),shade])}
  list.push([slab([[-3.2,29],[-2.6,27.6],[2.6,27.6],[3.2,29]],11.4,10.2),white],[slab([[-2.9,29],[-2.4,27.7],[2.4,27.7],[2.9,29]],12.7,11.4),'#2a1a14']);

  add(merge(list),paint);
  add(merge(panels),new T.MeshStandardMaterial({vertexColors:true,roughness:.5,side:T.DoubleSide,envMapIntensity:.6}));
  add(merge(tint('#fff',tubes)),new T.MeshStandardMaterial({color:'#d2c8b8',metalness:.92,roughness:.27}));
  add(merge(tint('#fff',steel)),new T.MeshStandardMaterial({color:'#a9a49a',metalness:.7,roughness:.35}));

  crowd(room,scharounPlaces(),SCHAROUN_SEATS,'#6d4a31');

  // Bright light on the stage from between the clouds, and a soft one over all the terraces
  const aim=(l,x,y,h)=>{l.target.position.copy(spot(x,y,h));room.add(l,l.target);return l};
  const key=aim(new T.SpotLight('#ffe9cc',980,46,.70,.7,2),0,4.8,0);key.position.copy(spot(-4.5,-6.5,14.4));
  key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.camera.near=6;key.shadow.camera.far=34;key.shadow.bias=-.0004;key.shadow.normalBias=.025;key.shadow.radius=3;
  const fill=aim(new T.SpotLight('#ffe2c0',430,46,.75,.8,2),1,5,0);fill.position.copy(spot(8.5,-5,13.8));
  const rim=aim(new T.SpotLight('#ffe7c8',460,40,.8,.8,2),0,3,0);rim.position.copy(spot(1.5,13,14.2));
  const pipes=aim(new T.SpotLight('#ffe3bd',420,34,.42,.9,2),17,15.4,8.5);pipes.position.copy(spot(4,4,9));
  for(const [x,y,k] of [[0,18,120],[-15,3,110],[15,3,110],[0,-14,130],[0,-24,90]]){const l=new T.PointLight('#ffdfb4',k,46,1.8);l.position.copy(spot(x,y,11.2));room.add(l)}
  room.add(new T.HemisphereLight('#ffeed6','#94704a',.42));
  return room;
}
