// Heads, hair and hands. Each is a solid described by its distance to any point, like clay: parts melt together, and hollows are pressed in.
// In a head, y is up from the neck and z is forward. The eyes are at .104 and the mouth at .04.
const melt=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25},press=(a,b,k)=>-melt(-a,b,k);
const egg=(x,y,z,a,b,c)=>{x/=a;y/=b;z/=c;const k=Math.sqrt(x*x+y*y+z*z);x/=a;y/=b;z/=c;const g=Math.sqrt(x*x+y*y+z*z);return g<1e-6?-Math.min(a,b,c):k*(k-1)/g};
const orb=(x,y,z,r)=>Math.sqrt(x*x+y*y+z*z)-r;
function stick(x,y,z,ax,ay,az,bx,by,bz,r1,r2){
  const X=bx-ax,Y=by-ay,Z=bz-az;x-=ax;y-=ay;z-=az;
  const h=clamp((x*X+y*Y+z*Z)/(X*X+Y*Y+Z*Z));x-=X*h;y-=Y*h;z-=Z*h;return Math.sqrt(x*x+y*y+z*z)-(r1+(r2-r1)*h);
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

// People are drawn in the manner of an animated film: large bright eyes, soft features, a slight smile and hair in smooth shapes.
const EYE=[.0318,.1000,.0605],BALL=.0180;
// Five men, then five women. 1 is usual.
const FACES=[
  {man:1,wide:1,jaw:1,chin:1,nose:[1,1,1],lips:1,brow:1,cheek:1,age:0},
  {man:1,wide:1.04,jaw:1.14,chin:1.18,nose:[1.05,1.15,1.10],smile:.5,lips:.9,brow:1.25,cheek:.9,age:.4},
  {man:1,wide:.94,jaw:.86,chin:.92,nose:[1.15,.92,1.18],smile:1.2,lips:.9,brow:.9,cheek:1,age:.1},
  {man:1,wide:1.05,jaw:1.04,chin:1.05,nose:[.95,1.28,1],lips:1.25,brow:1.1,cheek:1.1,age:.1,beard:true},
  {man:1,wide:1,jaw:1.06,chin:1.08,nose:[1.15,1.12,1.12],smile:.8,lips:.8,brow:1.3,cheek:.9,age:1},
  {man:0,wide:.95,jaw:.78,chin:.84,nose:[.90,.84,.80],lips:1.15,brow:.7,cheek:1.05,age:0},
  {man:0,wide:.98,jaw:.84,chin:.90,nose:[1,.90,.92],smile:.6,lips:1.05,brow:.75,cheek:1,age:.2},
  {man:0,wide:1.02,jaw:.82,chin:.82,nose:[.85,1.05,.78],smile:1.2,lips:1.35,brow:.65,cheek:1.2,age:0},
  {man:0,wide:.93,jaw:.74,chin:.88,nose:[1.05,.85,.98],smile:.8,lips:1.15,brow:.7,cheek:1.1,age:0},
  {man:0,wide:1,jaw:.86,chin:.92,nose:[1,1,.95],lips:.95,brow:.75,cheek:1.05,age:.8},
];
// The mouth turns up a little at the corners.
const lipsAt=(x,y,z,f)=>Math.min(stick(x,y,z,0,.0436,.0895,.0190,.0434,.0790,.0032*f.lips+.0006,.0006),stick(x,y,z,0,.0360,.0882,.0170,.0405,.0785,.0045*f.lips+.0006,.0008));
// From afar the lips are left out, and only the line of the mouth is drawn.
function headAt(f,fine=true){
  const {man,wide:w,jaw:j,chin:c,nose:[long,broad,out],cheek,age}=f,neck=man?.0500:.0400,tipY=.0685-.012*(long-1),tipZ=.1015+.020*(out-1);
  return (x,y,z)=>{
    x=Math.abs(x);
    let d=egg(x,y-.128,z+.012,.0750,.0860,.0960);
    // The face is one soft shape, with a jaw, a chin and cheeks.
    d=melt(d,egg(x,y-.066,z-.014,.0600*w,.0720,.0680),.036);
    d=melt(d,stick(x,y,z,.0420*j*w,.034,.008,.0120*j,.0035,.060,.0150,.0140),.036);
    d=melt(d,egg(x,y-.0030,z-.0680,.0170*c,.0125,.0130*c),.026);
    d=melt(d,egg(x-.0390*w,y-.0640,z-.0510,.0200,.0190,.0200*cheek),.030);
    d=melt(d,stick(x,y,z,.012,.1250,.0745,.0420,.1240,.0590,.0050+.0014*man,.0050),.026);
    d=press(d,egg(x-EYE[0],y-EYE[1],z-.0945,.0215,.0170,.0175),.016);
    d=melt(d,egg(x,y-.0400,z-.0640,.0260,.0220,.0225),.024);
    // Nose
    d=melt(d,stick(x,y,z,0,.1120,.0740,0,tipY+.004,tipZ-.007,man?.0052:.0040,man?.0076:.0062),.016);
    d=melt(d,orb(x,y-tipY,z-tipZ,(man?.0088:.0076)+.0020*(broad-1)),.010);
    d=melt(d,egg(x-.0100*broad,y-tipY+.0022,z-tipZ+.0100,.0058*(.4+.6*broad),.0056,.0078),.008);
    d=press(d,egg(x-.0052*broad,y-tipY+.0088,z-tipZ+.0050,.0026*broad,.0022,.0036),.003);
    // Mouth
    if(fine){d=melt(d,lipsAt(x,y,z,f),.006);d=press(d,Math.min(stick(x,y,z,0,.0402,.0945,.0130,.0410,.0900,.0009,.0009),stick(x,y,z,.0130,.0410,.0900,.0235,.0412+.0030*(f.smile??1),.0815,.0009,.0002)),.0035)}
    d=press(d,egg(x,y-.0235,z-.0990,.0150,.0060,.0100),.016);
    // The years leave a fold beside the mouth.
    if(age>.3)d=press(d,stick(x,y,z,.0190,.0610,.0880,.0300,.0440,.0770,.0002+.0006*age,-.0004),.008);
    // Neck
    d=melt(d,stick(x,y,z,0,.040,-.022,0,-.11,-.024,neck,neck*1.04),.026);
    if(man)d=melt(d,orb(x,y+.034,z-.0250,.0065),.018);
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
    h-=.0050*Math.exp(-((Math.hypot(x*q-.0030,y*q+.0035)/.0085)**2));
    if(ca>.6)h+=.004*Math.exp(-(((a>3.1416?a-6.2832:a)/.38)**2))*Math.exp(-(((q-.75)/.2)**2));
    if(q>.97)h=-.001;
    return V(h,y*q,x*q);
  };
  const g=sheet(rows,cols,(u,j)=>top(u,j),true),back=sheet(3,cols,(u,j)=>{const v=top(mix(1,.5,u),j);v.x=-.001-.007*u;return v},true);
  const p=g.attributes.position;let tip=0;for(let i=0;i<p.count;i++)tip+=g.attributes.normal.getX(i);if(tip<0)flipped(g);
  const m=new T.Matrix4().compose(V(.0725,.0860,-.0100),Q().setFromEuler(new T.Euler(-.16,-.42,-.10)),ONE);
  const tone=(x)=>{const k=clamp(.76+x*40,.64,1);return[k,k*.93,k*.90]};
  for(const s of [g,back])painted(s,tone).applyMatrix4(m);
  return[g,back];
}
// The line of the mouth, thin at both ends
function mouthLine(f,at,fine){
  const n=V(),long=.0232,tall=fine?.00085:.0013,rise=.0030*(f.smile??1);
  const g=sheet(4,fine?26:12,(u,j)=>{
    const a=j*2-1,x=a*long,y=.0402+rise*Math.max(0,Math.abs(a)-.25)**1.5*1.5+(u*2-1)*tall*Math.sqrt(1.02-a*a);
    let z=.115;for(let i=0;i<22;i++)z-=at(x,y,z)*.8;const p=V(x,y,z);slope(at,p,n);return p.addScaledVector(n,fine?.00025:.0011);
  });
  if(g.attributes.normal.getZ(30)<0)flipped(g);
  return painted(g,()=>[.34,.17,.16]);
}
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
    // Hollows are a little darker and warmer.
    const open=clamp(at(x+nx*.012,y+ny*.012,z+nz*.012)/.012,0,1),k=mix(.82,1,open);
    let c=[k,k*mix(.90,1,open),k*mix(.86,1,open)];
    const by=(m,t)=>{c=c.map((v,q)=>v*mix(1,t[q],clamp(m)))};
    // Rosy cheeks and nose
    by(Math.exp(-(((X-.041)/.017)**2)-((y-.064)/.014)**2)*(z>.03?(f.man?.5:.9):0),[1.03,.88,.85]);
    by(Math.exp(-((X/.012)**2)-((y-.068)/.010)**2)*(z>.09?.5:0),[1.04,.84,.80]);
    by(z>.03?smooth((.0010-lipsAt(X,y,z,f))/(fine?.0018:.0040)):0,f.man?[.92,.70,.66]:[.92,.50,.50]);
    return c;
  });
  const parts=[[g,'#fff'],[mouthLine(f,at,fine),'#fff']];
  for(const s of [1,-1]){for(const e of ear(fine))parts.push([s>0?e:mirrored(e),'#fff']);parts.push([lidShape(false,fine).translate(s*EYE[0],EYE[1],EYE[2]),'#fff'])}
  return merge(parts);
}
// How far a lid turns to close the eye
const SHUT=.86;
// A lid is a piece of a ball a little larger than the eye. Its edge makes the almond shape, and the upper one has lashes.
function lidShape(upper,fine=true,lash=1){
  const cols=fine?32:12,rows=fine?9:4,r=BALL+(upper?.0013:.0010),rim=a=>Math.max(0,1-(a/.80)**2)**.55,wide=1.28,edge=a=>upper?.01+.44*rim(a):-.01-.40*rim(a);
  const g=sheet(rows+2,cols,(u,j,i)=>{
    const a=j*2-1,e=edge(a),q=a*wide,band=upper?.085*lash*rim(a):.03*rim(a);
    const b=i<2?e:i===2?e+(upper?band:-band):mix(e+(upper?band:-band),upper?2.15:-1.2,((i-2)/rows)**1.3),R=i?r+(upper&&i<3?.0007*lash:0):BALL-.0004;
    return V(R*Math.sin(q),R*Math.cos(q)*Math.sin(b),R*Math.cos(q)*Math.cos(b));
  });
  const n=g.attributes.normal,p=g.attributes.position;let out=0;for(let i=cols+1;i<p.count;i++)out+=n.getX(i)*p.getX(i)+n.getY(i)*p.getY(i)+n.getZ(i)*p.getZ(i);if(out<0)flipped(g);
  return painted(g,(x,y,z,i)=>{const row=Math.floor(i/(cols+1));if(upper&&row<3)return[.055,.035,.03];if(row<2)return[.94,.78,.74];const k=mix(.86,1,(row-2)/rows);return[k,k*.93,k*.90]});
}
// White, in the shade of the lid at the top
const eyeball=()=>painted(new T.SphereGeometry(BALL,26,18),(x,y,z)=>{const k=clamp(z/BALL),l=mix(1,.55,smooth((y/BALL-.12)/.40));return[mix(.66,.92,k)*l,mix(.58,.89,k)*l,mix(.55,.86,k)*l]});
// A point of light in each eye makes it alive. It stays where the lamp is while the eye turns.
const sparkle=()=>[1,-1].flatMap(s=>[[-.30,.27,.0021],[.27,-.20,.0010]].map(([a,b,r])=>painted(new T.CircleGeometry(r,12).applyMatrix4(new T.Matrix4().compose(V(Math.sin(a)*Math.cos(b),Math.sin(b),Math.cos(a)*Math.cos(b)).multiplyScalar(BALL+.0006).add(V(s*EYE[0],EYE[1],EYE[2])),Q().setFromEuler(new T.Euler(-b,a,0,'YXZ')),ONE)),()=>r>.0015?[5,4.8,4.5]:[1.6,1.5,1.4])));
function irisShape(){
  const R=.0098,at=q=>Math.sqrt(BALL*BALL-q*q);
  const g=sheet(11,28,(u,j)=>{const q=Math.max(1e-5,u*R),a=j*6.2832;return V(Math.cos(a)*q,Math.sin(a)*q,at(q)+.00022*(1-u*.8))},true);
  if(g.attributes.normal.getZ(30)<0)flipped(g);
  // Lighter below, where the light falls through
  return painted(g,(x,y)=>{const q=Math.hypot(x,y)/R,a=Math.atan2(y,x);if(q<.47)return[.004,.004,.004];const l=mix(1.35,.55,smooth(y/R*.6+.5)),k=l*(q>.90?.25:.85+.18*Math.sin(a*14+Math.sin(a*5)*2));return[k,k,k]});
}
const glassesShape=()=>merge(tint('#fff',...[1,-1].flatMap(s=>[ring(.0245,.0013,0,0,0,0,0,0,6.2832,40).applyMatrix4(new T.Matrix4().makeScale(1.05,.90,1)).applyMatrix4(new T.Matrix4().compose(V(s*.0330,.0985,.0850),euler(.05,s*.20,0),ONE)),pipe([[s*.0580,.1040,.0790],[s*.0730,.1050,.050],[s*.0790,.1045,-.004],[s*.0790,.0960,-.020]],.0013,16)]),pipe([[-.0085,.1010,.0895],[0,.1045,.0915],[.0085,.1010,.0895]],.0013,10)));

const skull=(x,y,z)=>{x=Math.abs(x);let d=egg(x,y-.128,z+.012,.0750,.0860,.0960);d=melt(d,egg(x,y-.066,z-.014,.0600,.0720,.0680),.036);return melt(d,stick(x,y,z,0,.04,-.022,0,-.11,-.024,.048,.050),.026)};
function slope(at,p,out){const e=.0012,d=at(p.x,p.y,p.z);return out.set(at(p.x+e,p.y,p.z)-d,at(p.x,p.y+e,p.z)-d,at(p.x,p.y,p.z+e)-d).normalize()}
// The height where hair begins, all round the head
const hairline=(front,side,back)=>(x,y,z)=>{const c=(z+.012)/Math.max(1e-4,Math.hypot(x,z+.012));return c>0?mix(side,front,smooth(c*2-.75)):mix(side,back,smooth(-c*1.35))};
const bump=(v,at,wide)=>Math.exp(-(((v-at)/wide)**2));
// Strands lie side by side around a point: from the crown down, from the brow back, or towards a knot.
const down=(x,y,z)=>Math.atan2(x,-(z+.018))*.085+Math.abs(x)*1.2*smooth((z+.055)/.03)*smooth((.10-y)/.05),low=z=>.095-.105*smooth(-z/.085),back=(x,y,z)=>Math.atan2(x,y-low(z))*.090,to=(ky,kz)=>(x,y,z)=>{const a=V(0,.13-ky,.02-kz).normalize(),Y=y-ky,Z=z-kz,up=Y*a.z-Z*a.y;return Math.atan2(x,up)*.075};
// Where strands meet they are fine, and pressed in less.
const meet=(a,b)=>smooth((Math.hypot(a,b)-.014)/.045);
// Hair that hangs beside the face is smoother.
const loose=(x,y,z)=>1-.9*smooth((.115-y)/.03)*smooth((z+.075)/.03);
// knot: how far a place is from where the strands meet, from 0 to 1. edge: where hair begins. lift: how thick it is. across: which strand a place belongs to. more: what hangs or is tied.
const PART=.030,HAIRS=[
  // Men: side parting, swept back, short, thin on top, long and wavy
  {edge:hairline(.170,.112,.034),lift:(x,y,z,k)=>(.008+.014*smooth((y-.135)/.05))*(1-.55*k*bump(x,PART,.006)*smooth((y-.15)/.03)*smooth((z+.05)/.03))+.012*bump(x,-.018,.040)*smooth((z-.020)/.05)*smooth((y-.15)/.03),across:(x,y,z)=>y<.150?down(x,y,z):z*.9+Math.abs(x-PART)*.35},
  {edge:hairline(.172,.114,.032),lift:(x,y,z,k)=>.008+.015*smooth((y-.140)/.05)+.007*smooth((z-.02)/.05)*smooth((y-.165)/.02),across:back,knot:(x,y,z)=>meet(x,y-low(z))},
  {edge:hairline(.168,.112,.036),lift:(x,y,z,k)=>.0065+.0065*smooth((y-.150)/.05)+.0016*Math.sin(x*330+z*90)*Math.sin(z*310-x*60),across:down,knot:(x,y,z)=>meet(x,z+.018),flat:.4},
  {edge:(x,y,z)=>hairline(.40,.112,.034)(x,y,z),lift:(x,y,z,k)=>.0075*(1-smooth((y-.148)/.022))-.006*smooth((y-.150)/.018),across:down},
  {edge:hairline(.173,.108,.004),lift:(x,y,z,k)=>.012+.014*smooth((y-.140)/.05)+.008*smooth(-(z+.03)/.05)+.003*Math.sin(y*150+z*60),across:(x,y,z)=>back(x,y,z)+.006*Math.sin(y*70+z*50),knot:(x,y,z)=>meet(x,y-low(z))},
  // Women: low bun, long, chin length, pony tail, curls
  {edge:hairline(.170,.106,.026),lift:(x,y,z,k)=>.0085+.0045*smooth((y-.15)/.04)-.005*k*bump(x,.012,.004)*smooth((z-.0)/.04),across:to(.080,-.105),knot:(x,y,z)=>meet(x,Math.hypot(y-.080,z+.105)),more:(x,y,z)=>egg(x,y-.082,z+.130,.034,.034,.027)},
  {edge:hairline(.172,.100,.010),lift:(x,y,z,k)=>.0135+.005*smooth((y-.15)/.04)-.007*k*bump(x,.014,.005)*smooth((y-.13)/.05),across:down,knot:loose,fringe:true,more:(x,y,z)=>{const X=Math.abs(x);let d=stick(X,y,z,.064,.120,-.026,.068,.020,-.040,.022,.025);d=melt(d,stick(X,y,z,.068,.020,-.040,.050,-.105,-.086,.025,.012),.03);return melt(d,egg(x,y-.015,z+.082,.074,.135,.034),.035)}},
  {edge:hairline(.172,.100,.018),lift:(x,y,z,k)=>.0145+.006*smooth((y-.15)/.04)-.007*k*bump(x,-.014,.005)*smooth((y-.13)/.05),across:down,knot:loose,fringe:true,more:(x,y,z)=>{const X=Math.abs(x);let d=stick(X,y,z,.066,.120,-.020,.071,.030,-.012,.024,.025);d=melt(d,egg(x,y-.055,z+.062,.080,.062,.048),.03);return Math.max(d,.004-y)}},
  {edge:hairline(.170,.108,.030),lift:(x,y,z,k)=>.0085+.004*smooth((y-.15)/.04),across:to(.150,-.108),knot:(x,y,z)=>meet(x,Math.hypot(y-.150,z+.108)),more:(x,y,z)=>{let d=stick(x,y,z,0,.150,-.100,0,.156,-.128,.013,.019);d=melt(d,stick(x,y,z,0,.156,-.128,0,.105,-.160,.020,.027),.012);d=melt(d,stick(x,y,z,0,.105,-.160,.004,.030,-.158,.027,.023),.012);return melt(d,stick(x,y,z,.004,.030,-.158,.008,-.035,-.140,.022,.005),.012)}},
  {edge:hairline(.170,.098,.004),lift:(x,y,z,k)=>{const s=.0065*Math.sin(x*205+1)*Math.sin(y*205)*Math.sin(z*205+2)+.003*Math.sin(x*390+y*90)*Math.sin(y*380+z*120);return .024+.012*smooth((y-.12)/.06)+s},across:(x,y,z)=>x*.7+y*.4+z*.6+.010*Math.sin(y*160+x*90)*Math.sin(z*150),flat:.35,over:.013},
];
// Hair is one smooth solid with the strands pressed into it.
const waves=u=>.5+.32*Math.sin(u*330+1.6*Math.sin(u*90))+.18*Math.sin(u*610+2*Math.sin(u*130));
function hairAt(s,deep=.0022){
  return (x,y,z)=>{
    const c=skull(x,y,z);const m=s.more?s.more(x,y,z):1,far=Math.min(c-.042,m-.008);if(far>.004)return far;const u=s.across(x,y,z),e=s.edge(x,y,z)+.0022*Math.sin(u*420+Math.sin(u*170)*2);
    // It ends in a round edge, just over the skin.
    const cover=clamp((y-e+.005)/(s.over||.022)),deepest=.016;let d=c+deepest-(s.lift(x,y,z,deep?1:0)+deepest)*(1-(1-cover)**3.2);d=Math.max(d,(e-.022-y)*.5);
    if(s.more)d=melt(d,m,s.fringe?.018:.006);
    // Hair is kept out of the face.
    if(s.fringe)d=press(d,egg(x,y-.070,z-.085,.0615,.0985,.0800),.010);
    return deep&&d<.02?d+deep*(s.flat??1)*(s.knot?s.knot(x,y,z):1)*(1-waves(u)):d;
  };
}
// Turn a solid into a surface that keeps its finest lines, in how it catches the light and in its tone.
function solid(at,size,h,across,tone=()=>1){
  const g=cast(at,...size,h),p=g.attributes.position,q=g.attributes.normal,uv=new Float32Array(p.count*2),n=V(),v=V();
  for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);slope(at,v,n);if(Number.isFinite(n.x)&&n.lengthSq()>.5)q.setXYZ(i,n.x,n.y,n.z);uv[i*2]=across(v.x,v.y,v.z)*14;uv[i*2+1]=.5}
  g.setAttribute('uv',new T.BufferAttribute(uv,2));return painted(g,tone);
}
function growHair(k,fine){
  const s=HAIRS[k],at=hairAt(s,fine?.0022:0),low=s.more&&s.fringe?-.135:-.045;
  return merge([[solid(at,[[-.125,.125],[low,.262],[-.215,.112]],fine?.0036:.0098,s.across,(x,y,z)=>{const l=mix(.90,mix(.72,1.10,waves(s.across(x,y,z))),s.knot?s.knot(x,y,z):1)*mix(.72,1,smooth((y-low)/.14));return[l,l,l]}),'#fff']]);
}
// Eyebrows, and a beard for one of them, in the colour of the hair
function browShape(f,at){
  const front=(x,y)=>{let z=.125;for(let i=0;i<22;i++)z-=at(x,y,z)*.8;return V(x,y,z)},n=V(),list=[];
  for(const s of [1,-1]){
    const mid=u=>front(s*(.0135+.0360*u),.1262+.0050*Math.sin(u*2.6)-.0045*u*u);
    const g=sheet(16,8,(u,j)=>{const p=mid(u),d=mid(Math.min(1,u+.05)).sub(mid(Math.max(0,u-.05))).normalize();slope(at,p,n);const b=n.clone().cross(d).normalize(),a=j*6.2832,k=Math.sqrt(clamp(u*9+.05))*(1-u**2.6*.92);return p.addScaledVector(b,Math.cos(a)*.0033*f.brow*k).addScaledVector(n,.0002+Math.sin(a)*.0021*k)},true);
    const p=g.attributes.position,q=g.attributes.normal,m=mid(.5);let w=0;for(let i=0;i<p.count;i++)w+=q.getZ(i)*(p.getZ(i)-m.z)+q.getY(i)*(p.getY(i)-m.y);if(w<0)flipped(g);
    g.setAttribute('uv',new T.BufferAttribute(new Float32Array(p.count*2).fill(.5),2));list.push([painted(g,()=>[.85,.85,.85]),'#fff']);
  }
  if(f.beard){
    const across=(x,y,z)=>Math.atan2(x,z)*.07,beard=(x,y,z)=>{
      const X=Math.abs(x),d=at(x,y,z);if(d>.03)return d-.01;
      // Up to the ears at the side, round the mouth in front
      const top=X<.034?.0600-.012*smooth((X-.012)/.020):mix(.0470,.1200,smooth((X-.046)/.026)**1.5),lips=smooth((Math.min(lipsAt(X,y,z,f),stick(X,y,z,0,.0402,.0900,.0225,.0420,.0800,.0030,.0022))-.0024)/.0040),k=Math.min(clamp((top-y)/.007),clamp((y+.018)/.014),clamp((z+.004)/.012),lips);
      return d+.004-(.0078+.003*smooth((.02-y)/.03))*(1-(1-k)**1.5)+.0008*(1-waves(across(x,y,z)));
    };
    list.push([solid(beard,[[-.085,.085],[-.045,.130],[-.020,.115]],.0036,across,(x,y,z)=>{const l=mix(.70,1.05,waves(across(x,y,z)));return[l,l,l]}),'#fff']);
  }
  return merge(list);
}

// A solid turned into a surface: one point in each cell it passes through
function cast(at,[x0,x1],[y0,y1],[z0,z1],h){
  const nx=Math.ceil((x1-x0)/h)+1,ny=Math.ceil((y1-y0)/h)+1,nz=Math.ceil((z1-z0)/h)+1,f=new Float32Array(nx*ny*nz),cell=new Int32Array(nx*ny*nz).fill(-1),p=[],index=[],id=(i,j,k)=>i+nx*(j+ny*k);
  for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;){
    // Far from the surface, the next few cells must be on the same side.
    const d=at(x0+i*h,y0+j*h,z0+k*h);let skip=Math.max(1,Math.floor(Math.abs(d)*.8/h));while(skip-->0&&i<nx)f[id(i++,j,k)]=d;
  }
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){
    // Most cells are all on one side.
    const q=id(i,j,k),o=f[q]<0,J=nx,K=nx*ny;
    if(f[q+1]<0===o&&f[q+J]<0===o&&f[q+J+1]<0===o&&f[q+K]<0===o&&f[q+K+1]<0===o&&f[q+K+J]<0===o&&f[q+K+J+1]<0===o)continue;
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
  const skin=std({roughness:.62,envMapIntensity:.9});
  // Light goes a little way into skin and comes out red, most of all where light turns to shade.
  skin.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nfloat soft=clamp(1.-dot(reflectedLight.directDiffuse,vec3(1.4)),0.,1.);reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(.170,.075,.045)*soft;')};
  return{skin,hair:std({roughness:.52,envMapIntensity:.9,map:on?strands():null}),eye:std({roughness:.12,envMapIntensity:1})};
}
