// Musicians. Each is drawn from shared shapes, so the whole orchestra takes a few dozen drawing calls.
// Seated players look along +z from a chair at the origin. +x is their left.
const HIP={seated:.5,standing:.95},SHOULDER=[.185,.525,0],ARM=[.285,.345],NECK=[0,.636,.016],MOUTH=[0,.677,.106];
const SKIN=['#cf9f7f','#c68f6a','#b57a54','#d6ab90','#95603f','#6f452f','#c99673','#543323'];
const HAIR=['#1b1411','#2e1f16','#4a3020','#7a5230','#b08a55','#0f0d0d','#8f8b87','#cfcac2','#5a2a18'];
// Cloth, in concert black. Silk for lapels, ties and shoes shines a little.
const NIGHT='#19191d',SILK='#1d1d22',LINEN='#e9e5dc',LEATHER='#0c0b0c';
// A tube through stations [[x, y, z], half width, half depth], smoothed. The width stays along x.
function drape(stations,rows,cols,crease=()=>0){
  const spline=f=>new T.CatmullRomCurve3(stations.map(f),false,'centripetal'),c=spline(s=>V(...s[0])),n=stations.length-1;
  const size=(u,k)=>{const x=u*n,i=Math.min(n-1,Math.floor(x));return mix(stations[i][k],stations[i+1][k],smooth(x-i))};
  const g=sheet(rows,cols,(u,j)=>{
    const p=c.getPoint(u),t=c.getPoint(Math.min(1,u+.01)).sub(c.getPoint(Math.max(0,u-.01))).normalize(),b=V(1,0,0).addScaledVector(t,-t.x).normalize(),a=b.clone().cross(t),q=j*6.2832,k=1+crease(u,q);
    return p.addScaledVector(b,Math.cos(q)*size(u,1)*k).addScaledVector(a,Math.sin(q)*size(u,2)*k);
  },true);
  // Out is away from the middle line.
  const p=g.attributes.position,m=g.attributes.normal,o=c.getPoint(.5);let w=0;
  for(let i=0;i<=rows;i++){const q=c.getPoint(i/rows);for(let j=0;j<cols;j++){const k=i*cols+j;w+=(p.getX(k)-q.x)*m.getX(k)+(p.getY(k)-q.y)*m.getY(k)+(p.getZ(k)-q.z)*m.getZ(k)}}
  return w<0?flipped(g):g;
}
// Folds gather where cloth bends.
const gather=(at,wide,deep,many)=>(u,q)=>{const k=Math.exp(-(((u-at)/wide)**2));return k*deep*(Math.sin(u*many+1.7*Math.sin(q+.6))+.5*Math.sin(u*many*1.9-1.3*Math.cos(q*1.0)))};
const both=(...f)=>(u,q)=>f.reduce((a,g)=>a+g(u,q),0);
// The body under the clothes, from the hips to the neck
const torso=man=>(x,y,z)=>{
  x=Math.abs(x);
  if(man){
    let d=egg(x,y-.330,z+.004,.156,.250,.110);
    d=melt(d,egg(x,y-.050,z-.002,.146,.200,.110),.070);
    d=melt(d,egg(x-.066,y-.420,z-.050,.064,.052,.040),.050);
    d=melt(d,stick(x,y,z,0,.560,-.016,.156,.522,-.006,.044,.050),.040);
    d=melt(d,orb(x-.174,y-.512,z+.002,.055),.045);
    return melt(d,stick(x,y,z,0,.54,-.010,0,.70,-.002,.054,.052),.030);
  }
  let d=egg(x,y-.350,z+.004,.136,.220,.094);
  d=melt(d,egg(x,y-.150,z,.114,.150,.084),.060);
  d=melt(d,egg(x,y+.020,z+.002,.156,.110,.112),.060);
  d=melt(d,egg(x-.060,y-.372,z-.056,.050,.050,.050),.030);
  d=melt(d,stick(x,y,z,0,.560,-.016,.138,.524,-.006,.032,.040),.034);
  d=melt(d,orb(x-.158,y-.515,z+.002,.048),.036);
  return melt(d,stick(x,y,z,0,.54,-.010,0,.70,-.002,.045,.044),.026);
};
// Rows of the body: level at first, then turning up over the shoulders. u runs from the hem to the neck and q round from the front.
const MID=.42,TURN=.60,HIGH=1.235;
function onBody(at,u,q,off=0,guess=.13,low=-.07){
  const e=u<TURN?0:(u-TURN)/(1-TURN)*HIGH,o=V(0,u<TURN?mix(low,MID,u/TURN):MID,0),d=V(Math.sin(q)*Math.cos(e),Math.sin(e),Math.cos(q)*Math.cos(e));
  return o.addScaledVector(d,outward(at,o,d,guess,12)+off);
}
function rowAt(at,y){let a=0,b=1;for(let i=0;i<18;i++){const m=(a+b)/2;if(onBody(at,m,0).y<y)a=m;else b=m}return(a+b)/2}
const outer=g=>{const p=g.attributes.position,n=g.attributes.normal;let w=0;for(let i=0;i<p.count;i++)w+=p.getX(i)*n.getX(i)+p.getZ(i)*n.getZ(i);return w<0?flipped(g):g};
function bodies(){
  const him=torso(true),her=torso(false);
  const crumple=(p,k=1)=>{const x=Math.abs(p.x),arm=Math.exp(-(((x-.135)/.045)**2)-((p.y-.40)/.09)**2),waist=Math.exp(-(((p.y-.13)/.07)**2)),front=p.z>0?1:.7;return k*front*(.0075*arm*Math.sin((p.y*1.1+x*.9)*95)+.0052*waist*Math.sin(p.y*120+x*30+p.z*24)+.0022*Math.sin(p.y*41+p.x*23+p.z*31))};
  // A jacket is open in front down to the button. A tailcoat is cut away below the waist.
  const jacket=(tails)=>{
    const button=tails?.115:.175,neck=.585,half=y=>-.012+(tails?.094:.084)*clamp((y-button)/(neck-button))**(tails?.75:.9),cut=y=>tails?clamp((.10-y)/.16)*.13:0;
    const rows=[],open=u=>{const p=onBody(him,u,0),x=Math.max(half(p.y),cut(p.y));return Math.atan2(x,Math.max(.02,p.z))};
    const loose=p=>(tails?.014:.010)+Math.max(0,.10-p.y)*(tails?.03:.13)+.004*Math.exp(-(((p.y-.45)/.1)**2)),coat=(u,q)=>{const p=onBody(him,u,q),l=loose(p)+crumple(p),d=V(p.x,0,p.z).normalize();if(u>TURN)d.y=.9*(u-TURN)/(1-TURN);return p.addScaledVector(d.normalize(),l)};
    const cloth=outer(sheet(40,46,(u,j)=>{const a=open(u);return coat(u,mix(a,6.2832-a,j))})),silk=[],top=rowAt(him,.470),low=rowAt(him,button+.005);
    for(const s of [1,-1]){
      // Lapels: folded back from the opening, widest at the chest and pointing up
      const lapel=sheet(20,6,(u,k)=>{const r=mix(low,top,u),a=open(r)-.05,wide=(tails?.070:.062)*Math.sin(Math.min(1,u*1.15+.06)*1.5708)**.8,z=.105,p=coat(Math.min(.97,r+.075*k*u**7),a+k*wide/z),d=V(p.x,.2,p.z).normalize();p.addScaledVector(d,.0045+.0050*Math.sin(k*3.1416)+.003*(1-k));p.x*=s;return p});
      silk.push(outer(lapel));
    }
    const neckRow=1,rim=(q,k)=>{ // the collar: up the opening, then round the back of the neck
      const s=Math.abs(q),front=open(top)-.05,up=open(rowAt(him,.575)),v=clamp((s-front)/(up-front)),u0=mix(top,.955,v),p=coat(Math.max(0,u0-k*mix(.02,.17,v)),(s+k*(1-v)*.42)*Math.sign(q)),d=V(p.x,.25+.6*v,p.z).normalize();
      p.addScaledVector(d,.0055+.0045*Math.sin(k*3.1416));
      // It lies close to the neck.
      const far=Math.hypot(p.x,p.z+.004),near=mix(1,Math.min(1,.0650/far),v*(1-k)**1.5);return V(p.x*near,p.y+.004*v*(1-k),(p.z+.004)*near-.004);
    };
    const front=open(top)-.05;for(const s of [1,-1])silk.push(outer(sheet(26,5,(u,k)=>rim(s*mix(front,3.1416,u),k))));
    const list=[...tint(NIGHT,cloth),...tint(SILK,...silk)];
    if(!tails)for(const y of [.165,.085]){const p=onBody(him,rowAt(him,y),0);list.push(...tint('#08080a',ball(.0075,0,y,p.z+.0115+Math.max(0,.10-p.y)*.13,1,1,.4,10,6)))}
    if(tails)list.push(...tint(NIGHT,ball(.13,0,.015,-.004,1.14,.70,.86,20,12)));
    if(tails)for(const s of [1,-1]){
      list.push(...tint(NIGHT,outer(sheet(16,8,(u,j)=>{const y=.03-.56*u,x=mix(.004,.120-.045*u,j);return V(s*x,y,-.128-.022*Math.sin(u*2.2)-.010*Math.sin(j*3.1416)+.03*j*j)}))));
      for(const y of [.27,.20,.13]){const p=coat(rowAt(him,y),.62*s);list.push(...tint('#08080a',ball(.0075,p.x,p.y,p.z+.001,1,1,.5,10,6)))}
    }
    return list;
  };
  const shirt=white=>{
    const tails0=rowAt(him,white?.10:.21);
    const front=outer(sheet(20,14,(u,j)=>{const p=onBody(him,mix(tails0,1,u),mix(-1.05,1.05,j)),d=V(p.x,0,p.z).normalize();return p.addScaledVector(d,.0035+.0008*Math.sin(p.x*900)*(Math.abs(p.x)<.03?1:0))}));
    // A wing collar with a bow tie
    const band=outer(sheet(4,30,(u,j)=>{const a=j*6.2832,y=.566+.052*u,r=.0620-.0055*u;return V(Math.sin(a)*r,y-.012*Math.cos(a)*(1-u*.4)-.004,-.004+Math.cos(a)*r*1.02)},true)),wing=s=>{const g=new T.BufferGeometry();const p=[[.004,.602,.0575],[.027,.601,.0505],[.024,.586,.0615]];g.setAttribute('position',new T.BufferAttribute(new Float32Array([...p,...(s>0?[p[0],p[1],p[2]]:[p[0],p[2],p[1]])].slice(3).flatMap(q=>[q[0]*s,q[1],q[2]])),3));g.computeVertexNormals();return g};
    const loop=s=>drapeX(s),tie=white?'#f1eee6':'#101013';
    const list=[...tint(LINEN,front,band,wing(1),wing(-1)),...tint(tie,loop(1),loop(-1),ball(.0095,0,.581,.0665,.95,1.05,.75,12,8))];
    if(white)list.push(...tint('#f3f0e8',outer(sheet(16,18,(u,j)=>{const q=mix(-1.1,1.1,j),y=mix(.02+.035*Math.min(1,Math.abs(q)*1.2),.30+.13*Math.abs(q)**1.3,u),p=onBody(him,rowAt(him,y),q),d=V(p.x,0,p.z).normalize();return p.addScaledVector(d,.0055)}))));
    else for(const y of [.46,.38,.30]){const p=onBody(him,rowAt(him,y),0);list.push(...tint('#15151a',ball(.0042,0,y,p.z+.0045,1,1,.6,8,6)))}
    return list;
  };
  // One side of a bow: narrow at the knot, full at the end
  function drapeX(s){return outer(sheet(8,14,(u,j)=>{const a=j*6.2832,h=mix(.0075,.0215,smooth(u*1.25))*(u>.99?.92:1),d=mix(.0060,.0065,u)*(u>.99?.4:1);return V(s*(.004+.047*u),.581+Math.sin(a)*h,.0645-.012*u*u+Math.cos(a)*d+.0018*Math.sin(a*2+u*5))},true))}
  // A long black dress with sleeves and an open neck. The skin above it has its own shape.
  const front0=rowAt(her,.482),neckline=q=>{const c=Math.cos(q);return c>0?mix(.875,front0,smooth(c*1.5-.45)):mix(.875,.915,-c)};
  const dress=outer(sheet(40,46,(u,j)=>{
    const q=j*6.2832,a=neckline(q);
    const p=onBody(her,a*u,q),d=V(p.x,u>.9?.3:0,p.z).normalize();return p.addScaledVector(d,(u===1?.0005:.0042)+Math.max(0,.05-p.y)*.10+crumple(p,.55));
  },true));
  const skinTop=outer(sheet(16,46,(u,j)=>onBody(her,mix(.52,1,u),j*6.2832,mix(.52,1,u)<neckline(j*6.2832)-.012?-.010:0),true));
  // A black blouse with a soft collar, for the others
  const blouse=()=>[...tint('#1b1a1f',outer(sheet(42,46,(u,j)=>{const p=onBody(her,u*.945,j*6.2832),d=V(p.x,u>.7?.35:0,p.z).normalize();return p.addScaledVector(d,.0060+Math.max(0,.07-p.y)*.14+crumple(p,.8))},true)),outer(sheet(5,30,(u,j)=>{const a=j*6.2832,r=.0570-.0045*u+.005*Math.exp(-((u-1)**2)*18);return V(Math.sin(a)*r,.545+.050*u-.020*Math.max(0,Math.cos(a))*(1-u*.3),-.004+Math.cos(a)*r*1.03)},true))),...tint('#08080a',...[.44,.36,.28,.20].map(y=>{const p=onBody(her,rowAt(her,y),0);return ball(.0048,0,y,p.z+.0065,1,1,.6,8,6)}))];
  // Shoes point along z from the ankle.
  const shoe=(x,y,z,slim=1)=>{
    const L=[-.068,-.066,-.045,-.01,.03,.075,.12,.155,.176,.184],W=[.012,.027,.031,.030,.034,.040,.040,.033,.020,.004],Hh=[.02,.052,.066,.070,.060,.044,.036,.031,.024,.012];
    const at=(a,k)=>{const q=k*(L.length-1),i=Math.min(L.length-2,Math.floor(q));return mix(a[i],a[i+1],q-i)};
    const top=outer(sheet(15,12,(u,j)=>{const a=j*3.1416,c=Math.cos(a),s=Math.max(0,Math.sin(a));return V(Math.sign(c)*Math.abs(c)**.8*at(W,u)*slim,.012+s**.75*at(Hh,u),at(L,u))}));
    const base=outer(sheet(15,8,(u,j,i,k)=>V((k%8<4?1:-1)*(at(W,u)*slim+.0010),k%8>1&&k%8<6?.013:(u<.42&&u>.05?0:u<.05?0:.0035),at(L,u)*1.012),true));
    top.computeVertexNormals();const n=top.attributes.normal;let up=0;for(let i=0;i<n.count;i++)up+=n.getY(i);if(up<0)flipped(top);
    return[...tint(LEATHER,top),...tint('#080707',base)].map(([g,c])=>[g.translate(x,y,z),c]);
  };
  const knee=both(gather(.50,.13,.045,46),gather(.06,.10,.035,40),gather(.97,.07,.030,60));
  const trouser=(s,w,x)=>drape([[[s*.075,.035,-.055],.092,.080],[[s*.088,.036,.10],.088,.078],[[s*mix(.088,x,.7),.030,.28],.076,.070],[[s*x,.020,.405],.067,.066],[[s*x,-.045,.448],.061,.064],[[s*x,-.19,.436],.057,.060],[[s*(x+.004),-.33,.422],.052,.055],[[s*(x+.005),-.436,.420],.051,.056]].map(([p,a,b])=>[[p[0],p[1],p[2]-w*Math.max(0,p[2])],a,b]),30,14,knee);
  const lap=[ball(.12,0,.016,-.030,1.30,.70,1.04,20,12),ball(.088,.075,.036,-.055,1.04,.92,1,18,12),ball(.088,-.075,.036,-.055,1.04,.92,1,18,12)];
  const sit=merge([...tint(NIGHT,lap,trouser(1,0,.118),trouser(-1,0,.118)),...shoe(.123,-.499,.425),...shoe(-.123,-.499,.425)]);
  const wide=merge([...tint(NIGHT,lap,trouser(1,.16,.275),trouser(-1,.16,.275)),...shoe(.280,-.499,.355),...shoe(-.280,-.499,.355)]);
  const pleat=(u,q)=>.055*smooth((u-.30)/.5)*Math.sin(q*9+2*Math.sin(q*2))+.02*Math.sin(u*30+3*Math.cos(q))*Math.exp(-(((u-.5)/.14)**2));
  const skirt=merge([...tint('#17171b',ball(.13,0,.018,-.035,1.31,.67,.98,24,14),drape([[[0,.018,-.045],.170,.086],[[0,.020,.16],.180,.084],[[0,.010,.34],.180,.082],[[0,-.055,.435],.176,.080],[[0,-.20,.450],.182,.092],[[0,-.36,.440],.198,.112],[[0,-.462,.432],.212,.128]],34,44,pleat)),...shoe(.085,-.499,.44,.82),...shoe(-.085,-.499,.44,.82)]);
  const walk=both(gather(.52,.09,.030,60),gather(.96,.07,.035,60),gather(.08,.08,.025,50)),upright=(x,lean)=>drape([[[x,.05,-.004],.074,.092],[[x,-.06,0],.082,.092],[[x+lean*.4,-.26,.008],.075,.080],[[x+lean*.7,-.46,.014],.062,.066],[[x+lean,-.68,-.004],.057,.061],[[x+lean,-.888,-.006],.052,.058]],28,14,walk);
  const leg=merge([...tint(NIGHT,upright(0,0),ball(.078,0,.045,-.004,.96,1,1.18,16,10)),...shoe(0,-.948,-.002)]);
  const stand=merge([...tint(NIGHT,ball(.13,0,.02,-.004,1.18,.75,.86,20,12),upright(.088,.034),upright(-.088,-.034)),...shoe(.124,-.948,-.002),...shoe(-.124,-.948,-.002)]);
  // Sleeves
  const top=both(gather(.93,.12,.050,46),gather(.16,.10,.006,38)),fore=both(gather(.08,.13,.050,50),gather(.86,.10,.032,60));
  const sleeve=(k,cuff)=>[merge(tint(k<1?'#19181c':NIGHT,ball(.0565*k,0,.004,0,1,1,1.04,14,9),drape([[[0,-.004,0],.0555*k,.0575*k],[[0,.05,0],.058*k,.060*k],[[0,.15,0],.052*k,.054*k],[[0,.25,0],.046*k,.048*k],[[0,ARM[0]+.012,0],.043*k,.045*k]],20,14,top),ball(.0445*k,0,ARM[0],0,1,1,1,16,10))),
    merge([...tint(k<1?'#19181c':NIGHT,drape([[[0,-.012,0],.040*k,.042*k],[[0,.05,0],.045*k,.045*k],[[0,.14,0],.040*k,.039*k],[[0,.225,0],.0355*k,.0330*k]],18,14,fore),drape([[[0,.225,0],.0355*k,.0330*k],[[0,.2255,0],.024,.020]],2,14)),...(cuff?[...tint(LINEN,drape([[[0,.205,0],.0320,.0290],[[0,.240,0],.0325,.0295],[[0,.2405,0],.0290,.0260],[[0,.22,0],.0280,.0250]],5,14)),...tint('#c9a24a',ball(.0040,-.0315,.234,.004,.6,1,1,8,6))]:[])])];
  const [upperA,lowerA]=sleeve(1,true),[upperB,lowerB]=sleeve(.86,false);
  const chair=merge([...tint('#101012',box(.43,.05,.41,0,.445,-.02),box(.40,.27,.035,0,.79,-.245,-.12)),...tint('#232326',...[[-.19,.16],[.19,.16]].map(([x,z])=>rod(V(x,.43,z),V(x*1.06,0,z+.03),.012)),...[[-.19,-.2],[.19,-.2]].map(([x,z])=>rod(V(x,.92,z-.055),V(x*1.06,0,z-.03),.012)))]);
  const stool=merge([...tint('#101012',new T.CylinderGeometry(.17,.17,.055,24).translate(0,.72,-.13)),...tint('#232326',...[0,1,2,3].map(i=>{const a=i*1.5708+.78;return rod(V(.12*Math.cos(a),.70,-.13+.12*Math.sin(a)),V(.2*Math.cos(a),0,-.13+.2*Math.sin(a)),.012)}),ring(.165,.009,0,.28,-.13,Math.PI/2))]);
  const desk=merge([...tint('#1b1b1e',rod(V(0,.0,0),V(0,.78,0),.0125),box(.50,.34,.012,0,.88,.03,-.5),box(.50,.012,.05,0,.735,-.035,-.5),...[0,1,2].map(i=>rod(V(0,.12,0),V(.22*Math.sin(i*2.094),.0,.22*Math.cos(i*2.094)),.009)))]);
  const pages=merge(tint('#fffaf0',box(.21,.29,.004,-.108,.885,.018,-.5,0,0),box(.21,.29,.004,.108,.885,.018,-.5,0,0)));
  return{chestA:merge([...jacket(false),...shirt(false)]),chestT:merge([...jacket(true),...shirt(true)]),chestB:merge(tint('#18171b',dress)),chestC:merge(blouse()),bust:merge(tint('#fff',skinTop)),legsA:sit,legsB:skirt,wide,leg,stand,upperA,lowerA,upperB,lowerB,chair,stool,desk,sheet:pages};
}
// Shapes used many times. Take a place with add(), and move it with put().
// A shape with a coarse version is drawn in full only for the people near the eye.
class Troupe{
  constructor(){this.kinds={};this.todo=[];this.group=new T.Group()}
  kind(name,geometry,material,cast=true,coarse=null){if(!this.kinds[name])this.kinds[name]={geometry,material,cast,coarse,tones:[]};return name}
  add(name,tone='#fff'){const k=this.kinds[name];if(!k)throw new Error('No shape called '+name);k.tones.push(tone);return[name,k.tones.length-1]}
  build(){
    const make=(k,g,n)=>{const m=new T.InstancedMesh(g,k.material,n);m.castShadow=k.cast;m.receiveShadow=true;m.frustumCulled=false;m.instanceMatrix.setUsage(T.DynamicDrawUsage);this.group.add(m);return m};
    for(const k of Object.values(this.kinds)){
      const n=k.tones.length;if(!n)continue;
      const c=new T.Color();k.mesh=make(k,k.coarse||k.geometry,n);k.tones.forEach((t,i)=>k.mesh.setColorAt(i,c.set(t)));
      if(!k.coarse)continue;
      k.rgb=k.mesh.instanceColor.array.slice();k.place=new Float32Array(n*16);k.near=new Uint8Array(n);
      // The full version may still have to be made.
      if(k.geometry.call)this.todo.push(k);else this.full(k,make);
    }
    this.make=make;
  }
  full(k,make=this.make){const n=k.tones.length,c=new T.Color();if(k.geometry.call)k.geometry=k.geometry();k.close=make(k,k.geometry,n);k.tones.forEach((t,i)=>k.close.setColorAt(i,c.set(t)))}
  // Make one more full version. The picture goes on in between.
  finish(){const k=this.todo.shift();if(k)this.full(k);return!!k}
  put([name,i],matrix,near){const k=this.kinds[name];if(!k.coarse)return k.mesh.setMatrixAt(i,matrix);matrix.toArray(k.place,i*16);k.near[i]=near?1:0}
  sent(){
    for(const k of Object.values(this.kinds)){
      if(!k.mesh)continue;
      k.mesh.instanceMatrix.needsUpdate=true;
      if(!k.coarse)continue;
      const used=[0,0],to=[k.mesh,k.close];
      for(let i=0;i<k.near.length;i++){const w=k.close?k.near[i]:0,m=to[w],n=used[w]++;m.instanceMatrix.array.set(k.place.subarray(i*16,i*16+16),n*16);m.instanceColor.array.set(k.rgb.subarray(i*3,i*3+3),n*3)}
      to.forEach((m,w)=>{if(!m)return;m.count=used[w];m.visible=used[w]>0;m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true});
    }
  }
  dispose(){for(const k of Object.values(this.kinds)){k.geometry.dispose?.();k.coarse?.dispose();k.mesh?.dispose();k.close?.dispose()}}
}
// Shapes take a moment to make, so they are kept for the next song.
const KEPT={},kept=(name,make)=>KEPT[name]||=make(),later=(name,make)=>KEPT[name]||(()=>kept(name,make));
// Someone's looks: a face, hair and clothes. All of it follows from one row of chances, so a player stays the same person.
function looks(r){
  const woman=r()<.5,face=(woman?5:0)+Math.floor(r()*5),skin=Math.floor(r()*SKIN.length),dark=[2,4,5,7].includes(skin),f=FACES[face],old=f.age>.7||r()<.10;
  const tone=old?6+Math.floor(r()*2):dark?[0,5,1][Math.floor(r()*3)]:[0,1,2,3,4,8,2,1][Math.floor(r()*8)];
  const hair=woman?5+Math.floor(r()*5):f.age>.5&&r()<.45?3:f.beard&&r()<.5?2:[0,1,2,0,2][Math.floor(r()*5)];
  return{woman,face,skin:SKIN[skin],hair:hair===9&&r()<.4?5:hair,tone:HAIR[tone],iris:dark||r()<.55?['#6b3f22','#7a4a26','#4a2c1a'][Math.floor(r()*3)]:['#5b86a6','#6f8a58','#8a7440','#6d8290'][Math.floor(r()*4)],glasses:r()<(old?.6:.22),dress:woman&&r()<.55,skirt:woman&&r()<.6};
}
// A living head: it blinks, and its eyes go from place to place.
class Face{
  constructor(house,who,phase){
    const add=(k,t)=>house.troupe.add(k,t);this.house=house;this.phase=phase;house.person(who);
    this.still=[add('head'+who.face,who.skin),add('brow'+who.face,who.tone),add('hair'+who.hair,who.tone),add('eyes'),...(who.glasses?[add('glasses',phase>3?'#17171a':'#8a7444')]:[])];
    this.iris=[1,-1].map(()=>add('iris',who.iris));this.lids=[1,-1].map(()=>add(FACES[who.face].man?'lid':'lashes',who.skin));
  }
  // aim(n) is where to look during the nth stretch of time.
  pose(t,head,near,aim){
    const put=(k,m)=>this.house.troupe.put(k,m,near),{phase}=this,dice=n=>{const x=Math.sin(n*12.9898+phase*78.233)*43758.5453;return x-Math.floor(x)};
    for(const k of this.still)put(k,head);
    if(!near){
      // From afar the eyes only need to be there.
      for(const [i,s] of [[0,1],[1,-1]]){const m=M().multiplyMatrices(head,M().makeTranslation(s*EYE[0],EYE[1],EYE[2]));put(this.iris[i],m);put(this.lids[i],m)}
      return;
    }
    const back=head.clone().invert(),n=Math.floor(t/2.6+phase),u=smooth(((t/2.6+phase)-n)*2.6/.13);
    const turn=k=>{const p=aim(k,dice).applyMatrix4(back);p.y-=EYE[1];return[clamp(Math.atan2(p.x,p.z),-.55,.55),clamp(Math.atan2(p.y,Math.hypot(p.x,p.z)),-.50,.25)]};
    const a=turn(n-1),b=turn(n),yaw=mix(a[0],b[0],u),pitch=mix(a[1],b[1],u),q=t/3.3+phase*2,w=Math.floor(q),shut=Math.exp(-((((q-w)-.15-.7*dice(w+500))*3.3/.060)**2));
    const lid=clamp(Math.max(0,-pitch)*.55-Math.max(0,pitch)*.4+.05,-.02,.3)*(1-shut)+SHUT*shut;
    for(const [i,s] of [[0,1],[1,-1]]){
      const at=[s*EYE[0],EYE[1],EYE[2]];
      put(this.iris[i],M().multiplyMatrices(head,pose(at,Q().setFromEuler(new T.Euler(-pitch,yaw,0,'YXZ')))));put(this.lids[i],M().multiplyMatrices(head,pose(at,euler(lid,0,0))));
    }
  }
}
