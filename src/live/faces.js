// Heads, hair and hands. Each is a solid described by its distance to any point, like clay: parts melt together, and hollows are pressed in.
// In a head, y is up from the neck and z is forward. The eyes are at .104 and the mouth at .04.
const melt=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25},press=(a,b,k)=>-melt(-a,b,k);
const egg=(x,y,z,a,b,c)=>{const k=Math.hypot(x/a,y/b,z/c),g=Math.hypot(x/(a*a),y/(b*b),z/(c*c));return g<1e-6?-Math.min(a,b,c):k*(k-1)/g};
const orb=(x,y,z,r)=>Math.sqrt(x*x+y*y+z*z)-r;
function stick(x,y,z,ax,ay,az,bx,by,bz,r1,r2){
  const X=bx-ax,Y=by-ay,Z=bz-az;x-=ax;y-=ay;z-=az;
  const h=clamp((x*X+y*Y+z*Z)/(X*X+Y*Y+Z*Z));return Math.hypot(x-X*h,y-Y*h,z-Z*h)-(r1+(r2-r1)*h);
}
// A surface from rows and columns of points. Closed all round if it is a ring.
function sheet(rows,cols,at,ring=false){
  const n=ring?cols:cols+1,p=new Float32Array((rows+1)*n*3),index=[];
  for(let i=0;i<=rows;i++)for(let j=0;j<n;j++){const v=at(i/rows,j/cols,i,j),k=(i*n+j)*3;p[k]=v.x;p[k+1]=v.y;p[k+2]=v.z}
  for(let i=0;i<rows;i++)for(let j=0;j<cols;j++){const a=i*n+j,b=i*n+(j+1)%n;index.push(a,b,a+n,b,b+n,a+n)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(index);g.computeVertexNormals();return g;
}
// The other way out
function flipped(g){const i=g.index.array;for(let k=0;k<i.length;k+=3)[i[k],i[k+1]]=[i[k+1],i[k]];g.computeVertexNormals();return g}
function mirrored(g){const p=g.attributes.position.array;for(let k=0;k<p.length;k+=3)p[k]=-p[k];return flipped(g)}
// Colour every point, from its place
function painted(g,tone){
  const p=g.attributes.position,c=new Float32Array(p.count*3);
  for(let i=0;i<p.count;i++)c.set(tone(p.getX(i),p.getY(i),p.getZ(i),i),i*3);
  g.setAttribute('color',new T.BufferAttribute(c,3));return g;
}

const EYE=[.0310,.1040,.0665],BALL=.0122;
// Five men, then five women. 1 is usual.
const FACES=[
  {man:1,wide:1,jaw:1,chin:1,nose:[1,1,1],lips:.9,brow:1,cheek:1,age:.15},
  {man:1,wide:1.05,jaw:1.12,chin:1.15,nose:[1.08,1.15,1.05],lips:.8,brow:1.25,cheek:.8,age:.55},
  {man:1,wide:.95,jaw:.88,chin:.95,nose:[1.12,.92,1.18],lips:.85,brow:1,cheek:1.05,age:.35},
  {man:1,wide:1.04,jaw:1.02,chin:1,nose:[.95,1.28,.95],lips:1.35,brow:.95,cheek:1.1,age:.1,beard:true},
  {man:1,wide:1,jaw:1.08,chin:1.05,nose:[1.12,1.1,1.12],lips:.75,brow:1.2,cheek:.75,age:1},
  {man:0,wide:.95,jaw:.84,chin:.86,nose:[.92,.86,.86],lips:1.15,brow:.35,cheek:1.05,age:0},
  {man:0,wide:.98,jaw:.88,chin:.9,nose:[1,.92,.96],lips:1,brow:.45,cheek:.95,age:.35},
  {man:0,wide:1,jaw:.86,chin:.84,nose:[.86,1.05,.80],lips:1.4,brow:.3,cheek:1.2,age:0},
  {man:0,wide:.93,jaw:.80,chin:.92,nose:[1.05,.85,1.02],lips:1.05,brow:.4,cheek:1.15,age:.15},
  {man:0,wide:1,jaw:.90,chin:.92,nose:[1,1,.95],lips:.8,brow:.45,cheek:.85,age:.8},
];
const lipsAt=(x,y,z,f)=>Math.min(stick(x,y,z,0,.0450,.0908,.0235,.0418,.0795,.0040*f.lips+.0008,.0018),stick(x,y,z,0,.0358,.0900,.0205,.0400,.0805,.0052*f.lips+.0007,.0020));
function headAt(f){
  const {man,wide:w,jaw:j,chin:c,nose:[long,broad,out],brow,cheek,age}=f,neck=man?.0535:.0445,tipY=.0665-.007*(long-1)*3,tipZ=.1035+.022*(out-1);
  return (x,y,z)=>{
    x=Math.abs(x);
    let d=egg(x,y-.128,z+.012,.0750,.0860,.0960);
    d=melt(d,egg(x,y-.064,z-.020,.0560*w,.0760,.0620),.034);
    d=melt(d,stick(x,y,z,.0465*j*w,.034,.004,.0130*j,-.001,.066,.0135,.0125),.030);
    d=melt(d,egg(x,y+.0005,z-.0725,.0165*c,.0125,.0125*c),.020);
    d=melt(d,egg(x-.0410*w,y-.0760,z-.0560,.0175,.0150,.0170*cheek),.026);
    d=melt(d,egg(x-.0400*w,y-.0480,z-.0360,.0180,.0300,.0270*(1.02-.06*age)),.030);
    d=melt(d,stick(x,y,z,.010,.1215,.0790,.0440,.1195,.0610,.0050+.0032*brow,.0055),.020);
    d=press(d,egg(x-.0310,y-.1035,z-.0940,.0200,.0125,.0205),.013);
    d=melt(d,egg(x,y-.0410,z-.0640,.0300,.0250,.0250),.022);
    // Nose
    d=melt(d,stick(x,y,z,0,.1130,.0800,0,tipY+.004,tipZ-.003,man?.0048:.0038,man?.0072:.0058),man?.013:.011);
    d=melt(d,orb(x,y-tipY,z-tipZ,.0082+.0016*(broad-1)),.007);
    d=melt(d,egg(x-.0112*broad,y-tipY+.0030,z-tipZ+.0115,.0058*(.5+.5*broad),.0062,.0082),.006);
    d=press(d,egg(x-.0058*broad,y-tipY+.0088,z-tipZ+.0068,.0030*broad,.0030,.0048),.003);
    // Mouth
    d=melt(d,lipsAt(x,y,z,f),.0045);
    d=press(d,stick(x,y,z,0,.0408,.0974,.0262,.0416,.0815,.0013,.0011),.0035);
    d=press(d,egg(x,y-.0245,z-.1005,.0160,.0065,.0110),.014);
    d=press(d,stick(x,y,z,0,.0555,.0985,0,.0490,.0980,.0022,.0026),.006);
    // Lines beside the mouth and hollow cheeks come with the years.
    d=press(d,stick(x,y,z,.0185,.0620,.0905,.0295,.0420,.0790,.0002+.0013*age,-.0004),.007+.004*age);
    if(age>.3){d=press(d,stick(x,y,z,.0200,.0910,.0830,.0400,.0890,.0720,.0008*age,.0004),.006);d=press(d,egg(x-.0730,y-.0440,z-.0600,.0160,.0220,.0240),.016*age)}
    d=press(d,egg(x-.0830,y-.1290,z-.0450,.0110,.0260,.0260),.020);
    // Neck
    d=melt(d,stick(x,y,z,0,.040,-.024,0,-.11,-.024,neck,neck*.95),.026);
    d=melt(d,stick(x,y,z,.050,.040,-.028,.010,-.10,.028,.0085,.0070),.022);
    if(man)d=melt(d,orb(x,y+.034,z-.0290,.0075),.016);
    return Math.max(d,-.104-y);
  };
}
// How far out along a line from the middle the surface is. Starting from a guess, it takes a few steps.
function outward(at,o,d,r,steps=8){for(let i=0;i<steps;i++){const s=at(o.x+d.x*r,o.y+d.y*r,o.z+d.z*r);r-=s*.97;if(Math.abs(s)<6e-5)break}return Math.max(.004,r)}
function ear(fine){
  // Seen from the side: a rim, a hollow and a lobe
  const rows=fine?13:5,cols=fine?30:12,top=(u,j)=>{
    const a=j*6.2832,ca=Math.cos(a),sa=Math.sin(a),x=ca*(.0150+.0035*Math.max(0,sa))*(sa<-.3?.86:1),y=sa*.0305,q=u;
    let h=.0035;
    h+=.0062*Math.exp(-(((q-.86)/.12)**2))*(ca>.55&&sa<.5?.35:1)*(sa<-.72?.45:1);
    h+=.0048*Math.exp(-(((q-.52)/.13)**2))*(ca<.2?1:.2)*(sa<-.75?.2:1);
    h-=.0062*Math.exp(-((Math.hypot(x*q-.0030,y*q+.0035)/.0085)**2));
    if(ca>.6)h+=.004*Math.exp(-(((a>3.1416?a-6.2832:a)/.38)**2))*Math.exp(-(((q-.75)/.2)**2));
    if(q>.97)h=-.001;
    return V(h,y*q,x*q);
  };
  const g=sheet(rows,cols,(u,j)=>top(u,j),true),back=sheet(3,cols,(u,j)=>{const v=top(mix(1,.5,u),j);v.x=-.001-.007*u;return v},true);
  const p=g.attributes.position;let tip=0;for(let i=0;i<p.count;i++)tip+=g.attributes.normal.getX(i);if(tip<0)flipped(g);
  const m=new T.Matrix4().compose(V(.0735,.0885,-.0100),Q().setFromEuler(new T.Euler(-.16,-.42,-.10)),ONE);
  const tone=(x)=>{const k=clamp(.62+x*62,.45,1);return[k,k*.90,k*.87]};
  for(const s of [g,back])painted(s,tone).applyMatrix4(m);
  return[g,back];
}
const FRONT=.2;
function sculptHead(f,at,fine){
  const o=V(0,.074,.004),pole=V(0,.064,.104).sub(o).normalize(),side=V(1,0,0),up=side.clone().cross(pole).multiplyScalar(-1);
  // Rings around the nose. They are closest in the face.
  const inner=fine?62:25,outer=fine?24:13,rows=inner+outer,cols=fine?132:46,last=new Float32Array(cols).fill(.1),wide=1.02;
  const g=sheet(rows,cols,(u,j,i,k)=>{
    const a=i<=inner?wide*i/inner:wide+(3.1416-wide)*(i-inner)/outer,b=j*6.2832,s=Math.sin(a);
    const d=pole.clone().multiplyScalar(Math.cos(a)).addScaledVector(side,s*Math.cos(b)).addScaledVector(up,s*Math.sin(b));
    const r=last[k]=Math.min(.21,outward(at,o,d,last[k],24));return o.clone().addScaledVector(d,r);
  },true);
  const n=g.attributes.normal,p=g.attributes.position;let way=0;for(let i=0;i<p.count;i+=7)way+=n.getX(i)*p.getX(i);if(way<0)flipped(g);
  painted(g,(x,y,z,i)=>{
    const X=Math.abs(x),nx=n.getX(i),ny=n.getY(i),nz=n.getZ(i);
    // Hollows are darker.
    const open=clamp(at(x+nx*.012,y+ny*.012,z+nz*.012)/.012,0,1),k=mix(.58,1,open);
    let c=[k,k*mix(.90,1,open),k*mix(.86,1,open)];
    const by=(m,t)=>{c=c.map((v,q)=>v*mix(1,t[q],clamp(m)))};
    by(Math.exp(-(((X-.042)/.017)**2)-((y-.070)/.016)**2)*(z>.03?.6:0),[1.02,.84,.80]);
    by(Math.exp(-((X/.012)**2)-((y-.066)/.010)**2)*(z>.09?.5:0),[1.02,.85,.82]);
    by(z>.03?smooth((.0012-lipsAt(X,y,z,f))/.0016):0,f.man?[.86,.62,.58]:[.86,.46,.46]);
    if(f.beard)by(smooth((.046-y+Math.max(0,X-.03)*1.1)/.008)*smooth((y+.030)/.012)*smooth((z+.012)/.012)*smooth((lipsAt(X,y,z,f)-.002)/.003)*.85,[.42,.38,.36]);
    if(f.man)by(smooth((.060-y)/.012)*smooth((y+.030)/.02)*smooth((z+.01)/.04)*.55,[.84,.86,.90]);
    by(Math.exp(-(((X-.031)/.017)**2)-((y-.097)/.009)**2)*(z>.04?.35+.3*f.age:0),[.84,.74,.74]);
    // Skin is never one even tone.
    const m=1+.022*Math.sin(x*310+y*170)*Math.sin(y*260-z*190)+.015*Math.sin(x*900)*Math.sin(y*840+z*700);
    return c.map(v=>v*m);
  });
  const parts=[[g,'#fff']];
  for(const s of [1,-1]){for(const e of ear(fine))parts.push([s>0?e:mirrored(e),'#fff']);parts.push([lidShape(false,fine).translate(s*EYE[0],EYE[1],EYE[2]),'#fff'])}
  return merge(parts);
}
// A lid is a piece of a ball a little larger than the eye. Its edge makes the almond shape.
function lidShape(upper,fine=true){
  const cols=fine?20:8,rows=fine?7:3,r=BALL+(upper?.00125:.0009),rim=a=>(1-a*a)**.62,wide=1.08;
  const edge=a=>upper?.015+.235*rim(a)+.02*a:-.015-.265*rim(a);
  const g=sheet(rows+1,cols,(u,j,i)=>{
    const a=j*2-1,e=edge(a),k=Math.max(0,i-1)/rows,far=upper?1.35:-1.15,b=mix(e,far,k),R=i?r:BALL-.0004,q=a*wide;
    return V(R*Math.sin(q)*Math.cos(b*.9),R*Math.sin(b),R*Math.cos(q)*Math.cos(b));
  });
  const n=g.attributes.normal,p=g.attributes.position;let out=0;for(let i=cols+1;i<p.count;i++)out+=n.getZ(i);if(out<0)flipped(g);
  return painted(g,(x,y,z,i)=>{const row=Math.floor(i/(cols+1));if(upper&&row<2)return[.10,.06,.05];if(row<2)return[.72,.50,.46];const k=mix(.80,.94,row/rows);return[k,k*.90,k*.87]});
}
const eyeball=()=>painted(new T.SphereGeometry(BALL,22,16),(x,y,z)=>{const k=clamp(z/BALL),l=mix(1,.42,smooth((y/BALL-.02)/.42));return[mix(.50,.74,k)*l,mix(.38,.70,k)*l,mix(.35,.66,k)*l]});
function irisShape(){
  const R=.0064,at=q=>Math.sqrt(BALL*BALL-q*q);
  const g=sheet(9,24,(u,j)=>{const q=Math.max(1e-5,u*R),a=j*6.2832;return V(Math.cos(a)*q,Math.sin(a)*q,at(q)+.00022*(1-u*.8))},true);
  if(g.attributes.normal.getZ(30)<0)flipped(g);
  return painted(g,(x,y)=>{const q=Math.hypot(x,y)/R,a=Math.atan2(y,x);if(q<.40)return[.004,.004,.004];const l=mix(1,.55,smooth((y/BALL-.05)/.4)),k=l*(q>.88?.22:.75+.35*Math.sin(a*17+Math.sin(a*5)*2)*.5+(q<.6?.35:0));return[k,k,k]});
}
const glassesShape=()=>merge(tint('#fff',...[1,-1].flatMap(s=>[ring(.0205,.0011,0,0,0,0,0,0,6.2832,34).applyMatrix4(new T.Matrix4().makeScale(1.08,.86,1)).applyMatrix4(new T.Matrix4().compose(V(s*.0315,.1005,.0865),euler(.06,s*.16,0),ONE)),pipe([[s*.0525,.1055,.0830],[s*.066,.1060,.060],[s*.0765,.1055,-.004],[s*.0770,.0980,-.020]],.0011,16)]),pipe([[-.0105,.1025,.0905],[0,.1065,.0930],[.0105,.1025,.0905]],.0011,10)));

// Hair grows in locks: each starts at a root, follows the comb over the head, and falls. A thin layer underneath hides the scalp.
class Locks{
  constructor(seed,sides){this.r=chance(seed);for(let i=0;i<5;i++)this.r();this.sides=sides;this.p=[];this.n=[];this.c=[];this.uv=[];this.i=[]}
  // Points along the lock, the way out at each, half its width and thickness, and its brightness
  add(points,outs,width,thick,tone,blunt=.15){
    const m=points.length-1,s=this.sides,first=this.p.length/3,u=this.r();
    if(m<1)return;
    points.forEach((p,i)=>{
      const d=points[Math.min(m,i+1)].clone().sub(points[Math.max(0,i-1)]).normalize(),b=d.clone().cross(outs[i]).normalize(),n=b.clone().cross(d),t=i/m,k=Math.min(1,.55+t*2)*Math.max(i===m?.05:blunt,1-t**3.2);
      for(let j=0;j<s;j++){
        const a=j/s*6.2832,x=Math.cos(a),y=Math.sin(a),q=p.clone().addScaledVector(b,x*width*k).addScaledVector(n,y*thick*k);
        const m2=b.clone().multiplyScalar(x*.75).addScaledVector(n,y*.45+.95).normalize();
        this.p.push(q.x,q.y,q.z);this.n.push(m2.x,m2.y,m2.z);const l=tone*mix(.80,1.04,Math.min(1,t*2.5))*(y<-.2?.6:1);this.c.push(l,l,l);this.uv.push(u+(x+1)*.5*.22,t);
      }
    });
    for(let i=0;i<m;i++)for(let j=0;j<s;j++){const a=first+i*s+j,b=first+i*s+(j+1)%s;this.i.push(a,a+s,b,b,a+s,b+s)}
  }
  shape(){
    const g=new T.BufferGeometry();
    for(const [k,a,n] of [['position',this.p,3],['normal',this.n,3],['color',this.c,3],['uv',this.uv,2]])g.setAttribute(k,new T.BufferAttribute(new Float32Array(a),n));
    g.setIndex(this.i);return g;
  }
}
const HEAD=headAt({...FACES[0],wide:.97}),skull=(x,y,z)=>{x=Math.abs(x);let d=egg(x,y-.128,z+.012,.0750,.0860,.0960);d=melt(d,egg(x,y-.064,z-.020,.0560,.0760,.0620),.034);d=melt(d,egg(x-.0720,y-.0880,z+.012,.0110,.0290,.0170),.012);return melt(d,stick(x,y,z,0,.04,-.024,0,-.11,-.024,.050,.052),.026)};
// The same with the shoulders, for long hair
const upTo=(x,y,z)=>Math.min(skull(x,y,z),melt(stick(Math.abs(x),y,z,0,-.085,-.036,.15,-.125,-.026,.044,.052),egg(x,y+.31,z+.022,.165,.25,.118),.04));
function slope(at,p,out){const e=.0012,d=at(p.x,p.y,p.z);return out.set(at(p.x+e,p.y,p.z)-d,at(p.x,p.y+e,p.z)-d,at(p.x,p.y,p.z+e)-d).normalize()}
const hairline=(front,side,back,part=0)=>(x,y,z)=>{const c=(z+.012)/Math.max(1e-4,Math.hypot(x,z+.012));return(c>0?mix(side,front,smooth(c*1.75-.62))+.012*Math.exp(-(((c-.80)/.13)**2)):mix(side,back,smooth(-c*1.35)))+part*x*Math.max(0,c)*.3};
const toward=(x,y,z)=>p=>V(x-p.x,y-p.y,z-p.z).normalize();
// edge: where hair begins. comb: which way it lies. long, lift and wide in metres. fall: how heavy it is.
const HAIRS=[
  // Men: side parting, swept back, short, thin on top, long and wavy
  {n:560,edge:hairline(.176,.116,.040),comb:p=>{const s=p.x>.026?1:-1;return V(s*1.1,.05,-.35+(p.z>.05?.25:0))},long:.066,lift:.0165,wide:.0040,fall:.35,wave:.0016},
  {n:560,edge:hairline(.178,.116,.036),comb:p=>V(p.x*5,.10,-1),long:.074,lift:.0175,wide:.0040,fall:.35,wave:.0014},
  {n:900,edge:hairline(.177,.117,.045),comb:p=>V(p.x*7,-.25,p.z>.02?.9:-.35),long:.024,lift:.0098,wide:.0030,fall:.1,wave:.001,messy:.5},
  {n:620,edge:hairline(.250,.124,.040),comb:p=>V(p.x*3,-.45,-1),long:.030,lift:.0065,wide:.0034,fall:.3,wave:.001},
  {n:600,edge:hairline(.180,.112,.012),comb:p=>V(p.x*5,.18,-1),long:.115,lift:.0235,wide:.0046,fall:.55,wave:.0045},
  // Women: low bun, long, chin length, pony tail, curls
  {n:560,edge:hairline(.180,.108,.030),comb:p=>{const g=toward(0,.080,-.118)(p),s=p.x>0?1:-1;g.x+=s*1.3*clamp((p.y-.17)/.035);return g},long:.15,lift:.0125,wide:.0040,fall:0,wave:.001,stop:V(0,.080,-.112),bun:V(0,.078,-.134)},
  {n:640,edge:hairline(.179,.104,.020),comb:p=>V((p.x>.018?1:-1)*(p.y>.12?1:.12),-.75,-.55),long:.300,lift:.0165,wide:.0050,fall:.9,wave:.0040,free:true},
  {n:640,edge:hairline(.179,.104,.020),comb:p=>V((p.x>-.02?1:-1)*(p.y>.12?1:.1),-.80,-.30),long:.170,lift:.0190,wide:.0050,fall:.9,wave:.0024,free:true,floor:-.012},
  {n:560,edge:hairline(.180,.110,.032),comb:toward(0,.142,-.118),long:.15,lift:.0125,wide:.0040,fall:0,wave:.001,stop:V(0,.142,-.110),tail:V(0,.142,-.112)},
  {n:900,edge:hairline(.178,.104,.016),comb:p=>V(p.x*6,.1,-.2),long:.050,lift:.0330,wide:.0036,fall:.2,wave:.0070,messy:1.6,curl:true},
];
function growHair(k,fine){
  const s=HAIRS[k],L=new Locks(k*77+5,fine?4:3),{r}=L,at=s.free?upTo:skull,n=V(),seg=fine?(s.long>.2?12:s.long>.12?9:s.curl?8:s.long<.04?4:6):(s.long>.12?6:3),many=Math.round(s.n*(fine?(s.curl?1.6:2.2):.62)),wide=s.wide*(fine?.86:1.8);
  const shell=sheet(fine?34:22,fine?52:34,(u,j)=>{
    const a=u*3.1416,b=j*6.2832,d=V(Math.sin(a)*Math.sin(b),Math.cos(a),Math.sin(a)*Math.cos(b)),o=V(0,.105,-.010),R=outward(skull,o,d,.09),p=o.addScaledVector(d,R),cover=smooth((p.y-s.edge(p.x,p.y,p.z))/.016);
    return p.addScaledVector(d,mix(-.026,s.lift*(s.curl?.50:fine?.26:.55),cover));
  },true);
  {const p=shell.attributes.position,q=shell.attributes.normal;let w=0;for(let i=0;i<p.count;i++)w+=q.getX(i)*p.getX(i);if(w<0)flipped(shell)}
  painted(shell,()=>[.30,.30,.30]);shell.setAttribute('uv',new T.BufferAttribute(new Float32Array(shell.attributes.position.count*2).fill(.5),2));
  for(let i=0;i<many;i++){
    const y=1-(i+.5)/many*1.75,a=i*2.39996,q=Math.sqrt(Math.max(0,1-y*y)),d=V(Math.cos(a)*q,y,Math.sin(a)*q),o=V(0,.112,-.012);
    let p=o.clone().addScaledVector(d,outward(skull,o,d,.09));
    if(p.y<s.edge(p.x,p.y,p.z)+.001+.004*r())continue;
    // A bald crown keeps only a few hairs.
    const lay=r(),phase=r()*6.28,step=s.long*(.75+.4*r())/seg,jitter=V(r()-.5,r()-.5,r()-.5).multiplyScalar(s.messy||.16),points=[],outs=[];
    let way=s.comb(p).normalize().add(jitter);
    for(let m=0;m<=seg;m++){
      slope(at,p,n);
      const t=m/seg,lift=s.lift*(.30+.70*lay)*(t<.3?mix(.62,1,t/.3):mix(1,.80,(t-.3)/.7)),h=at(p.x,p.y,p.z);
      if(h<lift||!s.free||p.y>.10)p.addScaledVector(n,(lift-h)*(m?.75:1));
      // Combed out of the face
      if(s.free&&p.z>.030&&p.y<.158){const out=.050+.012*smooth((.158-p.y)/.05);if(Math.abs(p.x)<out)p.x+=(Math.sign(p.x||1)*out-p.x)*.8}
      const b=way.clone().cross(n).normalize(),w=s.wave*Math.sin(phase+t*(s.curl?15:7)+p.y*20)*Math.min(1,t*2);
      points.push(p.clone().addScaledVector(b,w).addScaledVector(n,s.curl?s.wave*Math.cos(phase+t*15)*.8:0));outs.push(n.clone());
      if(s.stop&&p.distanceTo(s.stop)<.022)break;
      if(s.floor!==undefined&&p.y<s.floor+.02*lay-.012)break;
      way.multiplyScalar(.8).addScaledVector(s.comb(p).normalize().add(jitter),.45);way.y-=s.fall*(.25+t);
      way.addScaledVector(n,-way.dot(n)*(at(p.x,p.y,p.z)<.03?1:.3)).normalize();
      // At the nape and past the head it hangs.
      p=p.clone().addScaledVector(way,step);
    }
    L.add(points,outs,wide*(.7+.6*r()),wide*.30,(.72+.40*r())*(.70+.38*lay));
  }
  if(s.bun){
    const c=s.bun,N=fine?90:26;
    for(let i=0;i<N;i++){const tilt=r()*1.5-.75,from=r()*6.28,R=.031+.006*r(),ax=V(Math.sin(tilt)*.7,Math.cos(from*.5)*.5,-1).normalize(),u=ax.clone().cross(V(0,1,.2)).normalize(),v=ax.clone().cross(u),points=[],outs=[],off=(r()-.5)*.034;
      for(let m=0;m<=8;m++){const a=from+m*.33,q=Math.sqrt(Math.max(.0001,R*R-off*off)),d=u.clone().multiplyScalar(Math.cos(a)*q).addScaledVector(v,Math.sin(a)*q).addScaledVector(ax,off);points.push(c.clone().add(d));outs.push(d.normalize())}
      L.add(points,outs,wide*1.1,wide*.5,.62+.5*r())}
  }
  if(s.tail){
    const N=fine?130:34;
    for(let i=0;i<N;i++){const a=r()*6.28,q=Math.sqrt(r()),points=[],outs=[],side=V(Math.cos(a)*q,Math.sin(a)*q*.8,0);let p=s.tail.clone().addScaledVector(side,.011),way=V(side.x*.35,.25+side.y*.3,-1).normalize();const len=.23*(.75+.3*r());
      for(let m=0;m<=9;m++){points.push(p.clone().addScaledVector(V(1,0,0),.003*Math.sin(m*.8+a)));outs.push(V(side.x,.1,-.6).normalize());way.y-=.42;way.x*=.8;way.normalize();p=p.clone().addScaledVector(way,len/9);const h=upTo(p.x,p.y,p.z);if(h<.012)p.z-=.012-h}
      L.add(points,outs,wide,wide*.5,.60+.55*r())}
    L.add([V(-.001,.142,-.106),V(0,.142,-.112),V(0,.141,-.119)],[V(0,1,0),V(0,1,0),V(0,1,0)],.015,.015,.12,1);
  }
  return merge([[L.shape(),'#fff'],[shell,'#fff']]);
}
// Eyebrows, and a beard for one of them, in the colour of the hair
function browShape(f,at){
  const L=new Locks(91,3),{r}=L,n=V(),front=(x,y)=>{let z=.125;for(let i=0;i<22;i++)z-=at(x,y,z)*.8;return V(x,y,z)};
  const strand=(p,way,long,lift,wide,tone,seg=2)=>{const points=[],outs=[];for(let m=0;m<=seg;m++){slope(at,p,n);p=p.clone().addScaledVector(n,lift*(m?1:.4)-at(p.x,p.y,p.z));points.push(p);outs.push(n.clone());way.addScaledVector(n,-way.dot(n)).normalize();p=p.clone().addScaledVector(way,long/seg)}L.add(points,outs,wide,wide*.55,tone)};
  const thick=f.man?1:.72;
  for(const s of [1,-1])for(let i=0;i<46;i++){const u=i/45,y=.1218+(f.man?.0035:.0055)*Math.sin(u*2.5)-.0035*u*u+(r()-.5)*.0046*thick*(1-.6*u);strand(front(s*(.0125+.0335*u),y),V(s,mix(.75,-.30,Math.min(1,u*1.4)),0),.0085,.0011,.00095*thick+.0003,.75+.4*r())}
  if(f.beard)for(let i=0;i<1100;i++){
    const a=(r()*2-1)*1.5,x=Math.sin(a)*.066,y=-.022+.085*r(),d=V(Math.sin(a),0,Math.cos(a)),o=V(0,y,.010),p=o.addScaledVector(d,outward(at,V(0,y,.010),d,.07,14)),X=Math.abs(p.x);
    // Not on the lips, and up to the ears at the side
    if(lipsAt(X,p.y,p.z,f)<.0035||(p.y>.052&&X<.040)||(X>.024&&X<.044&&p.y>.036)||p.z<-.002||(X<.0105&&p.y>.022&&p.y<.034&&r()<.6))continue;
    strand(p,V(Math.sign(x)*.12,-1,.05),.011,.0026,.0013,.65+.5*r());
  }
  return merge([[L.shape(),'#fff']]);
}

// A solid turned into a surface: one point in each cell it passes through
function cast(at,[x0,x1],[y0,y1],[z0,z1],h){
  const nx=Math.ceil((x1-x0)/h)+1,ny=Math.ceil((y1-y0)/h)+1,nz=Math.ceil((z1-z0)/h)+1,f=new Float32Array(nx*ny*nz),cell=new Int32Array(nx*ny*nz).fill(-1),p=[],index=[],id=(i,j,k)=>i+nx*(j+ny*k);
  for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;){
    // Far from the surface, the next few cells must be on the same side.
    const d=at(x0+i*h,y0+j*h,z0+k*h);let skip=Math.max(1,Math.floor(Math.abs(d)*.8/h));while(skip-->0&&i<nx)f[id(i++,j,k)]=d;
  }
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){
    let n=0,sx=0,sy=0,sz=0;
    for(let e=0;e<12;e++){
      const ax=e>>2,u=e&1,v=e>>1&1,a=ax===0?[0,u,v]:ax===1?[u,0,v]:[u,v,0],b=[...a];b[ax]=1;
      const fa=f[id(i+a[0],j+a[1],k+a[2])],fb=f[id(i+b[0],j+b[1],k+b[2])];
      if(fa<0===fb<0)continue;const t=fa/(fa-fb);n++;sx+=a[0]+(b[0]-a[0])*t;sy+=a[1]+(b[1]-a[1])*t;sz+=a[2]+(b[2]-a[2])*t;
    }
    if(n){cell[id(i,j,k)]=p.length/3;p.push(x0+(i+sx/n)*h,y0+(j+sy/n)*h,z0+(k+sz/n)*h)}
  }
  const quad=(a,b,c,d,turn)=>{if(Math.min(a,b,c,d)<0)return;turn?index.push(a,b,c,a,c,d):index.push(a,c,b,a,d,c)};
  for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){
    const o=f[id(i,j,k)]<0;
    if(o!==f[id(i+1,j,k)]<0)quad(cell[id(i,j-1,k-1)],cell[id(i,j,k-1)],cell[id(i,j,k)],cell[id(i,j-1,k)],o);
    if(o!==f[id(i,j+1,k)]<0)quad(cell[id(i-1,j,k-1)],cell[id(i-1,j,k)],cell[id(i,j,k)],cell[id(i,j,k-1)],o);
    if(o!==f[id(i,j,k+1)]<0)quad(cell[id(i-1,j-1,k)],cell[id(i,j-1,k)],cell[id(i,j,k)],cell[id(i-1,j,k)],o);
  }
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(p),3));g.setIndex(index);g.computeVertexNormals();return g;
}
// A right hand at the end of a forearm along y, with the palm towards z and the thumb towards x
function handShape(open,size,slim=1){
  const bones=[],soft=[];
  [[.0295,.322,.041,.026,.021,.0084],[.0100,.327,.045,.029,.022,.0086],[-.0095,.323,.042,.027,.021,.0081],[-.0275,.313,.033,.021,.019,.0071]].forEach(([x,y,a,b,c,r],n)=>{
    // Each finger bends at three joints.
    let p=[x,y,-.001],angle=open?.16+.05*n:.42;const spread=(open?.13:.05)*(1.2-n*.8);
    bones.push([x*.42,.250,0,x,y,-.001,.0105,r*1.18]);
    [a,b,c].forEach((len,i)=>{const q=[p[0]+spread*len,p[1]+Math.cos(angle)*len,p[2]+Math.sin(angle)*len];soft.push([...p,...q,r*(1-.09*i),r*(1-.09*(i+1))]);p=q;angle+=open?.20+.03*n:[.98,.86,0][i]});
  });
  const thumb=open?[[.014,.262,.008],[.040,.290,.018],[.056,.318,.025],[.064,.342,.028]]:[[.014,.262,.008],[.038,.288,.023],[.043,.316,.040],[.034,.338,.050]];
  const at=(x,y,z)=>{
    let d=egg(x,y-.228,z,.0265,.050,.0185);
    for(const b of bones)d=melt(d,stick(x,y,z,...b),.012);
    d=melt(d,egg(x-.020,y-.282,z-.010,.0150,.0260,.0130),.012);d=melt(d,egg(x+.020,y-.278,z-.007,.0120,.0280,.0110),.012);
    let q=1;for(let i=0;i<4;i++){let e=1;for(let m=0;m<3;m++)e=melt(e,stick(x,y,z,...soft[i*3+m]),.004);q=melt(q,e,.0022)}
    d=melt(d,q,.007);
    let e=stick(x,y,z,...thumb[0],...thumb[1],.0130,.0112);e=melt(e,stick(x,y,z,...thumb[1],...thumb[2],.0104,.0092),.006);e=melt(e,stick(x,y,z,...thumb[2],...thumb[3],.0094,.0076),.004);
    return melt(d,e,.008);
  };
  const g=cast(at,[-.046,.082],[.196,open?.436:.392],[-.024,open?.062:.084],size),n=g.attributes.normal;
  painted(g,(x,y,z,i)=>{const k=mix(.58,1,clamp(at(x+n.getX(i)*.010,y+n.getY(i)*.010,z+n.getZ(i)*.010)/.010));
    // Knuckles and fingertips are pinker.
    let pink=0;for(let m=0;m<4;m++){const s=soft[m*3],e=soft[m*3+2];pink=Math.max(pink,Math.exp(-((Math.hypot(x-s[0],y-s[1],z-s[2])/.011)**2))*.6,Math.exp(-((Math.hypot(x-e[3],y-e[4],z-e[5])/.012)**2)))}
    return[k,k*mix(1,.86,pink)*mix(.92,1,k),k*mix(1,.83,pink)*mix(.88,1,k)]});
  return slim===1?g:g.applyMatrix4(new T.Matrix4().makeScale(slim,1,slim));
}
// Fine strands, drawn once and laid along every lock
const strands=()=>drawn(256,16,(g,w,h)=>{const r=chance(12);for(let x=0;x<w;x++){const l=Math.round(255*(.52+.48*r()*(.6+.4*Math.sin(x*.7))));g.fillStyle=`rgb(${l},${l},${l})`;g.fillRect(x,0,1,h)}},[1,1]);
// What people are made of. The same light, a little softer on skin.
function complexion(){
  const on=typeof document!=='undefined',std=o=>new T.MeshStandardMaterial({vertexColors:true,...o});
  const skin=std({roughness:.55,envMapIntensity:.8});
  // Light goes a little way into skin and comes out red, most of all where light turns to shade.
  skin.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nfloat soft=clamp(1.-dot(reflectedLight.directDiffuse,vec3(1.4)),0.,1.);reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(.105,.030,.014)*soft;')};
  return{skin,hair:std({roughness:.74,envMapIntensity:.55,map:on?strands():null}),eye:std({roughness:.06,envMapIntensity:1.6})};
}
