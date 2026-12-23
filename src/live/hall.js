// The concert hall of src/hall.py: 28 m wide and 17 m high, with the back wall 14.5 m behind the conductor.
// The decoration is only for the eye. The stage is at height 0 and the audience sits a little lower.
const HALL={left:-14,right:14,ceiling:17,back:14.5,far:-29,floor:-1.1};
const RISERS=[[7,.2],[8.35,.42],[9.75,.68],[11.15,.94]];
function riser(x,y){
  const r=Math.hypot(x,y),a=Math.atan2(y,x)*180/Math.PI;
  return a<44||a>136?0:RISERS.reduce((h,[from,to])=>r>=from?to:h,0);
}
function makeHall(scene){
  const {left,right,ceiling,back,far,floor}=HALL,long=back-far,middle=(back+far)/2,room=new T.Group();
  const add=(g,m,cast=false,receive=true)=>{const o=new T.Mesh(g,m);o.castShadow=cast;o.receiveShadow=receive;room.add(o);return o};
  const paint=new T.MeshStandardMaterial({vertexColors:true,roughness:.82});
  const gilt=new T.MeshStandardMaterial({color:'#c99a4c',metalness:.85,roughness:.36});
  const planks=repeat=>drawn(1024,512,boards(27,41,9,7),repeat),panel=drawn(512,512,boards(22,24,5,3),[.5,.5]);
  const wood=new T.MeshStandardMaterial({map:planks([.22,.34]),roughness:.42,envMapIntensity:.55});
  const dark=new T.MeshStandardMaterial({map:panel,roughness:.5,envMapIntensity:.5});

  // The platform with its curved front, and risers for the winds and brass
  const deck=new T.Shape();
  deck.moveTo(-11.8,-1.5);deck.quadraticCurveTo(0,-3.1,11.8,-1.5);deck.lineTo(11.8,back);deck.lineTo(-11.8,back);deck.closePath();
  const flat=new T.Matrix4().makeRotationX(-Math.PI/2);
  add(new T.ExtrudeGeometry(deck,{depth:-floor,bevelEnabled:false,curveSegments:40}).applyMatrix4(flat).translate(0,floor,0),[wood,dark]);
  for(const [r,h] of RISERS){
    const s=new T.Shape(),a=Math.PI/4,b=Math.PI*3/4;
    s.absarc(0,0,14,a,b,false);s.absarc(0,0,r,b,a,true);s.closePath();
    add(new T.ExtrudeGeometry(s,{depth:h,bevelEnabled:false,curveSegments:48}).applyMatrix4(flat),[wood,dark],true);
  }
  const edge=[];for(let i=0;i<=40;i++){const u=i/40;edge.push([-11.8+23.6*u,.015,-(-1.5-3.2*u*(1-u))])}
  add(pipe(edge,.035,80),gilt);

  // Floor, walls and ceiling
  const carpet=new T.MeshStandardMaterial({color:'#4a1f1c',roughness:.95});
  add(new T.PlaneGeometry(right-left,long).rotateX(-Math.PI/2).translate(0,floor,-middle),carpet);
  const cream='#a8916c',shade='#8a7352',rose='#8c4a38',list=[];
  const wall=(w,h,x,y,z,ry,c=cream)=>list.push([new T.PlaneGeometry(w,h).rotateY(ry).translate(x,y,z),c]);
  wall(long,ceiling-floor,left,(ceiling+floor)/2,-middle,Math.PI/2);wall(long,ceiling-floor,right,(ceiling+floor)/2,-middle,-Math.PI/2);
  wall(right-left,ceiling-floor,0,(ceiling+floor)/2,-back,0);wall(right-left,ceiling-floor,0,(ceiling+floor)/2,-far,Math.PI);
  list.push([new T.PlaneGeometry(right-left,long).rotateX(Math.PI/2).translate(0,ceiling,-middle),'#8f7852']);
  const gold=[],panels=[],bays=9,bay=long/bays;
  for(const side of [-1,1]){
    const x=side*(right-.02),into=-side;
    panels.push(box(.14,3.6,long,x,floor+1.8,-middle));
    gold.push(box(.2,.09,long,x+into*.02,floor+3.62,-middle),box(.42,.16,long,x+into*.12,ceiling-1.75,-middle),box(.3,.07,long,x+into*.08,ceiling-2.05,-middle));
    for(let i=0;i<=bays;i++){
      const z=-(far+i*bay);
      // Pilasters with gilded capitals, and round-headed niches between them
      list.push([box(.34,ceiling-2-2.6,.72,x+into*.12,(ceiling-2+2.6)/2,z),'#b9a37c']);
      gold.push(box(.44,.34,.86,x+into*.15,ceiling-2.3,z),box(.42,.16,.84,x+into*.14,2.75,z));
      if(i<bays){
        const c=z-bay/2,arch=new T.Shape();arch.moveTo(-1.35,0);arch.lineTo(-1.35,3.7);arch.absarc(0,3.7,1.35,Math.PI,0,true);arch.lineTo(1.35,0);arch.closePath();
        list.push([new T.ShapeGeometry(arch,20).rotateY(-side*Math.PI/2).translate(x+into*.05,8.3,c),rose]);
        const line=new T.TorusGeometry(1.4,.055,6,24,Math.PI).rotateY(-side*Math.PI/2).translate(x+into*.07,12,c);
        gold.push(line,box(.1,3.7,.1,x+into*.07,10.15,c-1.4),box(.1,3.7,.1,x+into*.07,10.15,c+1.4),box(.2,.12,3.1,x+into*.1,8.25,c));
      }
    }
    // Side balcony with a panelled front
    const inner=side*(right-2.5),end=6.2,size=end-far;
    list.push([box(2.5,.28,size,side*(right-1.25),4.6,-(end+far)/2),shade],[box(.14,.92,size,inner,5.0,-(end+far)/2),'#b9a37c']);
    gold.push(box(.24,.09,size,inner,5.5,-(end+far)/2),box(.2,.07,size,inner,4.56,-(end+far)/2));
    for(let z=far+.9;z<end;z+=1.75)gold.push(ring(.24,.022,inner+into*.085,5.03,-z,0,Math.PI/2),box(.03,.5,.05,inner+into*.085,5.03,-z-.875));
    for(let z=far+4;z<end;z+=6)list.push([new T.CylinderGeometry(.12,.14,4.6-floor,12).translate(inner-into*.3,(4.6+floor)/2,-z),'#b9a37c']);
  }
  // The far balcony
  list.push([box(23,.3,5,0,4.6,-(far+2.5)),shade],[box(23,.92,.14,0,5,-(far+5)),'#b9a37c']);
  gold.push(box(23,.09,.24,0,5.5,-(far+5)),box(23,.07,.2,0,4.56,-(far+5)));
  // Coffers in the ceiling
  for(let x=-11.2;x<=11.3;x+=5.6)list.push([box(.5,.42,long,x,ceiling-.2,-middle),'#a38c66']);
  for(let i=0;i<=bays;i++)list.push([box(right-left,.42,.5,0,ceiling-.2,-(far+i*bay)),'#a38c66']);
  for(let i=0;i<bays;i++)for(let x=-8.4;x<9;x+=5.6)gold.push(ring(.85,.07,x,ceiling-.06,-(far+(i+.5)*bay),Math.PI/2));

  // The organ fills the wall behind the orchestra
  panels.push(box(12.4,3.4,.9,0,2.1,-back+.45),box(23.4,2.4,.16,0,1.2,-back+.1));
  gold.push(box(12.7,.13,1.1,0,3.85,-back+.5));
  const tubes=[];
  const tower=(from,to,tall,dip,front)=>{
    const n=Math.round((to-from)/.24);
    for(let i=0;i<n;i++){
      const u=(i+.5)/n*2-1,x=from+(i+.5)*(to-from)/n,h=tall-dip*(1-u*u),z=-back+.5+front*Math.sqrt(Math.max(0,1-u*u));
      tubes.push(new T.CylinderGeometry(.098,.098,h,12).translate(x,4.55+h/2,z),new T.CylinderGeometry(.098,.045,.6,12).translate(x,4.25,z));
      gold.push(box(.09,.05,.05,x,4.72,z+.085));
    }
    list.push([box(to-from+.24,.3,.75,(from+to)/2,4.55+tall+.25,-back+.42),'#5a3420']);
    gold.push(box(to-from+.32,.07,.85,(from+to)/2,4.55+tall+.42,-back+.45));
  };
  tower(-6.1,-4.55,5.6,.5,.35);tower(-4.3,-1.35,4.2,1.1,0);tower(-1.1,1.1,7.3,.8,.5);tower(1.35,4.3,4.2,1.1,0);tower(4.55,6.1,5.6,.5,.35);
  for(const x of [-6.25,-4.42,-1.22,1.22,4.42,6.25])list.push([box(.16,Math.abs(x)<2?7.6:5.9,.7,x,4.3+(Math.abs(x)<2?3.8:2.95),-back+.4),'#5a3420']);

  add(merge(list),paint);add(merge(tint('#fff',gold)),gilt);
  add(merge(tint('#fff',panels)),new T.MeshStandardMaterial({color:'#5b3520',roughness:.48,envMapIntensity:.6}));
  add(merge(tint('#fff',tubes)),new T.MeshStandardMaterial({color:'#d9c39a',metalness:.92,roughness:.27}));

  // Chandeliers, with a soft glow
  const lamps=[],halo=drawn(128,128,(g,w)=>{const r=g.createRadialGradient(w/2,w/2,0,w/2,w/2,w/2);r.addColorStop(0,'#ffe9c4');r.addColorStop(.18,'#ffcf8e88');r.addColorStop(1,'#ffb56000');g.fillStyle=r;g.fillRect(0,0,w,w)});
  const metal=[];
  for(const y of [7,-4.5,-15.5,-25])for(const x of [-5.6,5.6]){
    const h=11.6,z=-y;
    metal.push(rod(V(x,h,z),V(x,ceiling,z),.03),ring(1.05,.035,x,h,z,Math.PI/2),ring(.6,.03,x,h+.5,z,Math.PI/2),ball(.16,x,h-.1,z));
    for(let i=0;i<20;i++){const a=i*Math.PI/10,r=i%2?1.05:.6,up=i%2?.1:.6;lamps.push([x+r*Math.cos(a),h+up,z+r*Math.sin(a)])}
    const s=new T.Sprite(new T.SpriteMaterial({map:halo,blending:T.AdditiveBlending,depthWrite:false,transparent:true,opacity:.5}));
    s.scale.set(4.6,4.6,1);s.position.set(x,h+.25,z);room.add(s);
  }
  add(merge(tint('#fff',metal)),gilt);
  const bulbs=new T.InstancedMesh(new T.SphereGeometry(.055,10,8),new T.MeshBasicMaterial({color:new T.Color(5,3.7,2.1)}),lamps.length);
  lamps.forEach((p,i)=>bulbs.setMatrixAt(i,new T.Matrix4().makeTranslation(...p)));room.add(bulbs);

  audience(room);
  scene.add(room);
  // Warm light on the players, and little in the hall
  const aim=(l,x,y,h)=>{l.target.position.copy(spot(x,y,h));scene.add(l,l.target);return l};
  const key=aim(new T.SpotLight('#ffe6c4',1020,46,.62,.7,2),0,4.8,0);key.position.copy(spot(-5,-6.5,15.2));
  key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.camera.near=6;key.shadow.camera.far=32;key.shadow.bias=-.0004;key.shadow.normalBias=.025;key.shadow.radius=3;
  const fill=aim(new T.SpotLight('#ffdcb4',430,46,.7,.8,2),1,5,0);fill.position.copy(spot(9,-5,14.5));
  const rim=aim(new T.SpotLight('#ffe2bd',620,40,.8,.8,2),0,4,0);rim.position.copy(spot(2,13.2,14.5));
  const organ=aim(new T.SpotLight('#ffc48a',300,30,.6,.9,2),0,14.5,7);organ.position.copy(spot(0,5,1.4));
  for(const y of [-6,-20]){const l=new T.PointLight('#ffc88e',120,34,1.9);l.position.copy(spot(0,y,12.5));scene.add(l)}
  scene.add(new T.HemisphereLight('#ffdcb0','#3a2418',.34));
}
// People in the stalls and balconies, in the half dark
function audience(room){
  const r=chance(41),places=[];
  for(let y=-4.1;y>-27.5;y-=1.02)for(let x=-10.6;x<=10.7;x+=.62){
    if(Math.abs(x)<.75||Math.abs(Math.abs(x)-7.1)<.35)continue;
    places.push([x+(Math.round(y)%2?.14:-.14),y,HALL.floor+Math.max(0,-y-12)*.035,0]);
  }
  for(const side of [-1,1])for(let y=5.6;y>-23;y-=.68)for(const [k,x] of [12.0,12.95].entries())places.push([side*x,y,4.75+k*.28,-side*(1.25-(y<0?.45:0))]);
  for(let row=0;row<4;row++)for(let x=-10.8;x<11;x+=.62)places.push([x,HALL.far+4.4-row*1.0,4.75+row*.3,0]);
  // Leave the seats of the listener free.
  for(const s of Object.values(SEATS))for(const at of [s.at,s.close])for(let i=places.length-1;i>=0;i--){
    const [x,y,h]=places[i];if(Math.hypot(x-at[0],y-at[1])<.5&&Math.abs(h+1.3-at[2])<.9)places.splice(i,1);
  }
  const cloth=new T.MeshStandardMaterial({roughness:.95,side:T.DoubleSide}),skin=new T.MeshStandardMaterial({roughness:.8,vertexColors:true}),plush=new T.MeshStandardMaterial({color:'#7a2a25',roughness:.9});
  const seat=merge(tint('#fff',box(.54,.12,.5,0,.42,0),box(.54,.62,.1,0,.72,-.27),box(.05,.3,.4,-.28,.5,0),box(.05,.3,.4,.28,.5,0)));
  const person=merge(tint('#fff',turned([[0,.42],[.19,.44],[.17,.6],[.16,.78],[.2,.96],[.17,1.05],[.06,1.11],[0,1.12]],12).applyMatrix4(new T.Matrix4().makeScale(1.08,1,.68)),limb(V(.1,.52,.05),V(.1,.52,.46),.085,.07,8),limb(V(-.1,.52,.05),V(-.1,.52,.46),.085,.07,8)));
  const head=merge([...tint('#fff',ball(.1,0,1.25,.01,.86,1.14,1,14,10),ball(.014,0,1.232,.110,1,1.2,1,6,5)),...tint('#1a100c',...[1,-1].map(s=>ball(.0115,s*.034,1.257,.096,1,1.25,.7,6,5))),...tint('#8a4a40',ball(.012,0,1.196,.095,1.9,.4,.6,6,4))]),hair=merge(tint('#fff',new T.SphereGeometry(.118,14,9,0,6.2832,0,1.72).rotateX(-.45).translate(0,1.262,.001)));
  const here=places.map(p=>[...p,r()<.93]),make=(g,m,list,tone)=>{
    const o=new T.InstancedMesh(g,m,list.length),c=new T.Color();
    list.forEach(([x,y,h,turn],i)=>{
      const lean=g===seat?0:(r()-.5)*.09;
      o.setMatrixAt(i,new T.Matrix4().compose(spot(x,y,h),new T.Quaternion().setFromEuler(new T.Euler(0,Math.PI-turn+lean,0)),V(1,1,1)));
      if(tone)o.setColorAt(i,c.set(tone[Math.floor(r()*tone.length)]).multiplyScalar(.6+.5*r()));
    });
    o.frustumCulled=false;room.add(o);
  };
  const people=here.filter(p=>p[4]);
  make(seat,plush,here);make(person,cloth,people,['#2b2a30','#3b2f35','#23303d','#4b3a30','#51303a','#33382f','#5d5348']);
  make(head,skin,people,['#c99a78','#a9734f','#e0b592','#7b4d34','#d3a27f']);make(hair,cloth,people,['#241a14','#3c2a1c','#6b4a2c','#8d8781','#b8b1a8','#15110f']);
}
