// Instruments. Strings lie along +z from the lower end to the scroll, with +y out of the front.
// Winds are drawn around the player's mouth at (0, 0, 0): +x is the player's left and +z is forward.
const BLACK='#121011',SILVER='#d9dbe0',BRASS='#d8a94b';
function outline(){
  const side=[[[0,0],[.17,.012],[.275,.10],[.292,.22],[.25,.385]],[[.25,.385],[.175,.45],[.165,.55],[.212,.655]],[[.212,.655],[.24,.76],[.225,.875],[.14,.975],[0,1]]];
  const half=side.flatMap((s,i)=>new T.SplineCurve(s.map(p=>new T.Vector2(...p))).getPoints(12).slice(i?1:0));
  return [...half,...half.slice(1,-1).reverse().map(p=>new T.Vector2(-p.x,p.y))];
}
// body is the length of the wooden body and nut the distance to the end of the strings.
function bowed(body,nut,deep,wood,slim=1,rest=false){
  const k=body/.355,s=new T.Shape(outline().map(p=>new T.Vector2(p.x*body*slim,p.y*body)));
  const lay=g=>g.rotateX(-Math.PI/2).rotateY(Math.PI),line='#5b2a10';
  const g=new T.ExtrudeGeometry(s,{depth:deep,bevelEnabled:true,bevelThickness:.007*k,bevelSize:.004*k,bevelSegments:3,curveSegments:4});
  const list=[...tint(wood,lay(g).translate(0,-deep,0))];
  const f=(x,turn)=>tint(BLACK,box(.0055*k,.002*k,.052*k,x*k,.0078*k,.19*k,0,turn),ball(.005*k,(x+.004*Math.sign(x)*-1)*k,.0072*k,.163*k,1,.4,1,8,6),ball(.004*k,x*k,.0072*k,.218*k,1,.4,1,8,6));
  list.push(...f(.041,.16),...f(-.041,-.16),
    ...tint(BLACK,box(.026*k,.007*k,nut-.215*k,0,.021*k,(nut+.215*k)/2,-.018),box(.032*k,.008*k,.115*k,0,.018*k,.082*k)),
    ...tint('#d9b27a',box(.040*k,.030*k,.004*k,0,.017*k,.195*k)),
    ...tint(line,rod(V(0,-.004*k,body-.01*k),V(0,.008*k,nut),.013*k,.0095*k),box(.022*k,.022*k,.075*k,0,.004*k,nut+.036*k)),
    ...tint(line,ring(.013*k,.0075*k,0,-.004*k,nut+.082*k,0,Math.PI/2),ball(.011*k,0,-.004*k,nut+.082*k,1.5,1,1,10,8)),
    ...tint(BLACK,...[0,1,2,3].map(i=>rod(V((i%2?-.030:.030)*k,.004*k,nut+(.014+.016*i)*k),V((i%2?.012:-.012)*k,.004*k,nut+(.014+.016*i)*k),.0035*k,.0035*k,6))),
    ...tint('#cfcac0',...[-1.5,-.5,.5,1.5].map(i=>rod(V(i*.0075*k,.022*k,.135*k),V(i*.0098*k,.034*k,.195*k),.0008*k,.0008*k,4)),...[-1.5,-.5,.5,1.5].map(i=>rod(V(i*.0098*k,.034*k,.195*k),V(i*.0052*k,.026*k,nut),.0008*k,.0008*k,4))));
  if(rest)list.push(...tint(BLACK,ball(.03,.035,.012,.022,1.1,.45,.9,12,8)));
  return merge(list);
}
const bowStick=(l,thick=1)=>merge([...tint('#6b3114',rod(V(0,.022*thick,-.01),V(0,.014,l*.5),.0045*thick,.004*thick,6),rod(V(0,.014,l*.5),V(0,.022,l),.004*thick,.0032*thick,6)),
  ...tint('#f3ecdc',box(.009*thick,.0016,l-.05,0,.001,l/2+.02)),...tint(BLACK,box(.012*thick,.024*thick,.05,0,.012,.025)),...tint('#efe8da',box(.007,.024,.008,0,.012,l))]);
const along=(a,b,u)=>[0,1,2].map(i=>a[i]+(b[i]-a[i])*u);
const keys=(a,b,from,to,n,r,off=[0,.012,.004])=>Array.from({length:n},(_,i)=>{const p=along(a,b,from+(to-from)*i/(n-1));return ball(r,p[0]+off[0],p[1]+off[1],p[2]+off[2],1,.6,1,8,6)});
const tube=(points,...a)=>rod(V(...points[0]),V(...points[1]),...a);
const bell=(points,at,dir)=>turned(points,28).applyMatrix4(new T.Matrix4().compose(V(...at),new T.Quaternion().setFromUnitVectors(UP,V(...dir).normalize()),V(1,1,1)));

// Each wind: what is dark or wooden, what is metal, where the hands go, and where it rests between entries.
const WINDS={
  Flute(){const a=[.075,-.012,.022],b=[-.585,-.10,.105];return{metal:tint(SILVER,tube([a,b],.0098),ball(.0125,.0,-.02,.03,1.5,.8,1,10,8),keys(a,b,.33,.93,13,.0085)),hands:[along(a,b,.30),along(a,b,.62)],rest:[[.16,-.42,.20],[0,-.5,.75]]}},
  Piccolo(){const a=[.04,-.012,.022],b=[-.27,-.055,.055];return{lacquer:tint(BLACK,tube([a,b],.0085)),metal:tint(SILVER,keys(a,b,.3,.92,8,.006)),hands:[along(a,b,.38),along(a,b,.75)],rest:[[.05,-.45,.22],[0,-.4,.5]]}},
  Oboe(){const a=[0,-.012,.03],b=[0,-.43,.40];return{lacquer:[...tint(BLACK,tube([a,b],.0085,.0125),tube([along(a,b,.94),along(a,b,1.06)],.013,.027)),...tint('#d8b981',tube([[0,0,.005],a],.003,.0035))],metal:tint(SILVER,keys(a,b,.15,.88,14,.0075,[0,.009,.010])),hands:[along(a,b,.36),along(a,b,.63)],rest:[[.04,-.32,.13],[.84,0,.1]]}},
  Clarinet(){const a=[0,-.008,.012],b=[0,-.50,.37];return{lacquer:tint(BLACK,tube([a,b],.011,.0145),tube([a,along(a,b,.13)],.006,.013),tube([along(a,b,.94),along(a,b,1.06)],.016,.037)),metal:tint(SILVER,keys(a,b,.2,.88,14,.008,[0,.011,.012]),tube([along(a,b,.13),along(a,b,.145)],.0145)),hands:[along(a,b,.36),along(a,b,.64)],rest:[[.04,-.29,.12],[.78,0,.1]]}},
  Bassoon(){const a=[-.23,-.76,.17],b=[.17,.43,.09],p=along(a,b,.60),w='#5c1f12';return{lacquer:[...tint(w,tube([a,along(a,b,.94)],.029,.021),tube([along(a,b,.94),b],.021,.026),rod(V(a[0]-.035,a[1]+.02,a[2]+.012),V(p[0]-.035,p[1],p[2]+.012),.026,.017)),...tint('#efe6d2',tube([along(a,b,.965),along(a,b,1)],.0275))],
    metal:tint(SILVER,pipe([[0,0,.008],[.012,.028,.065],[.0,.03,.12],[p[0]-.035,p[1]+.0,p[2]+.012]],.0045),keys(a,b,.12,.8,12,.011,[-.005,0,.03]),tube([a,along(a,b,.04)],.0315)),hands:[along(a,b,.58),along(a,b,.31)],rest:[[.02,-.10,.10],[.12,0,-.12]]}},
  Trumpet(){return{metal:tint(BRASS,tube([[0,0,.0],[0,-.02,.36]],.0062),bell([[.0065,0],[.0085,.05],[.013,.10],[.026,.145],[.061,.172],[.0625,.174],[.024,.143],[.006,.09]],[0,-.02,.34],[0,-.05,1]),bell([[.012,0],[.013,.004],[.005,.02],[.004,.07]],[0,0,-.002],[0,-.05,1]),
      pipe([[0,-.02,.33],[0,-.045,.37],[0,-.085,.35],[0,-.092,.27],[0,-.092,.12],[0,-.07,.085],[0,-.028,.11]],.0062),...[-1,0,1].map(i=>tube([[0,-.115,.20+i*.026],[0,.018,.20+i*.026]],.0105)),...[-1,0,1].map(i=>tube([[0,.018,.20+i*.026],[0,.045,.20+i*.026]],.003)),pipe([[-.01,-.05,.22],[-.055,-.05,.235],[-.055,-.05,.265],[-.01,-.05,.27]],.0055)),hands:[[.02,-.055,.19],[-.022,-.005,.185]],rest:[[.02,-.46,.20],[-.9,0,0]]}},
  Horn(){const c=[-.075,-.285,.19],n=[.45,.0,.9];const coil=(r,t,o)=>new T.TorusGeometry(r,t,8,36).applyMatrix4(new T.Matrix4().compose(V(c[0]+o*n[0],c[1],c[2]+o*n[2]),new T.Quaternion().setFromUnitVectors(V(0,0,1),V(...n).normalize()),V(1,1,1)));
    return{metal:tint(BRASS,coil(.138,.0095,0),coil(.112,.0085,.018),coil(.088,.0075,-.014),pipe([[0,0,0],[.015,-.05,.07],[.03,-.13,.14],[.045,-.21,.19]],.005),pipe([[-.17,-.38,.24],[-.21,-.41,.17],[-.215,-.415,.11]],.018),
      bell([[.017,0],[.027,.06],[.052,.12],[.098,.165],[.152,.185],[.154,.187],[.094,.160],[.045,.11],[.015,.02]],[-.212,-.412,.125],[-.42,-.12,-.9]),...[0,1,2].map(i=>tube([[-.01+i*.026,-.30,.235-i*.013],[-.01+i*.026,-.24,.25-i*.013]],.0125))),hands:[[.035,-.245,.255],[-.245,-.43,.035]],rest:[[.0,-.17,.10],[.15,0,.15]]}},
  Trombone(){return{metal:tint(BRASS,tube([[0,0,0],[0,-.025,.56]],.006),tube([[0,-.105,.08],[0,-.125,.56]],.006),pipe([[0,-.105,.08],[.03,-.09,-.02],[.075,.03,-.20],[.085,.085,-.22],[.09,.115,-.16],[.09,.10,.12]],.0085,60),
      bell([[.0085,0],[.012,.16],[.019,.30],[.034,.38],[.068,.43],[.107,.452],[.109,.454],[.064,.426],[.028,.37],[.008,.25]],[.09,.10,.10],[0,-.05,1]),tube([[0,-.004,.075],[0,-.108,.082]],.006),tube([[0,-.02,.10],[.09,.10,.11]],.005)),slide:tint('#e3c98a',tube([[0,-.008,.10],[0,-.032,.66]],.0082),tube([[0,-.110,.10],[0,-.132,.66]],.0082),pipe([[0,-.032,.655],[0,-.045,.695],[0,-.12,.695],[0,-.132,.655]],.0082),tube([[0,-.012,.13],[0,-.112,.13]],.006)),hands:[[.02,-.045,.085],[-.008,-.06,.13]],rest:[[.10,-.40,.18],[-.95,0,0]]}},
  // The bell looks up past the player's left ear.
  Tuba(){const z=.27;return{metal:tint(BRASS,bell([[.036,0],[.043,.12],[.056,.24],[.078,.34],[.118,.42],[.178,.468],[.181,.471],[.110,.414],[.066,.30],[.03,.05]],[.21,-.16,z],[.10,1,.02]),
      pipe([[.21,-.15,z],[.20,-.32,z],[.17,-.46,z],[.08,-.535,z],[-.02,-.50,z],[-.055,-.38,z]],.037,50),pipe([[-.055,-.39,z],[-.055,-.24,z],[-.03,-.15,z+.01],[.03,-.115,z+.02],[.085,-.15,z+.02],[.10,-.25,z+.02],[.09,-.37,z+.02]],.024,50),
      pipe([[.09,-.36,z+.02],[.07,-.44,z+.03],[.03,-.45,z+.05],[.005,-.40,z+.06]],.015,30),pipe([[0,0,.012],[-.01,-.012,.07],[-.045,-.04,.15],[-.075,-.09,.22],[-.07,-.17,z+.04],[-.03,-.22,z+.065]],.0075,40),
      bell([[.0175,0],[.0185,.005],[.008,.03],[.006,.07]],[0,0,-.002],[0,-.05,1]),...[0,1,2,3].map(i=>tube([[-.035+i*.034,-.40,z+.062],[-.035+i*.034,-.22,z+.062]],.0145)),...[0,1,2,3].map(i=>tube([[-.035+i*.034,-.22,z+.062],[-.035+i*.034,-.19,z+.062]],.0045)),
      ...[0,1,2].map(i=>pipe([[-.02+i*.034,-.28,z+.07],[-.02+i*.034,-.29,z+.10],[-.02+i*.034,-.36,z+.10],[-.02+i*.034,-.37,z+.07]],.007,20))),hands:[[.215,-.30,z+.01],[.012,-.20,z+.062]],rest:[[.02,-.07,.05],[.12,0,.05]]}},
};
// Drums and keyboards stand on the floor in front of the player.
function kettle(r){
  return{metal:[...tint('#c9743c',turned([[.0,-.34],[r*.35,-.32],[r*.75,-.21],[r*.96,-.08],[r,0]],30)),...tint(SILVER,ring(r+.006,.012,0,0,0,Math.PI/2,0,0,6.2832,36),...Array.from({length:7},(_,i)=>{const a=i*6.2832/7;return rod(V(Math.cos(a)*(r+.02),.03,Math.sin(a)*(r+.02)),V(Math.cos(a)*(r+.02),-.12,Math.sin(a)*(r+.02)),.006,.006,6)}))],
    lacquer:[...tint('#efe6d4',new T.CylinderGeometry(r,r,.012,36).translate(0,.004,0)),...tint(BLACK,...[0,1,2].map(i=>{const a=i*2.0944+.5;return rod(V(Math.cos(a)*r*.8,-.16,Math.sin(a)*r*.8),V(Math.cos(a)*r*.95,-.80,Math.sin(a)*r*.95),.014,.014,8)}),ring(r*.8,.012,0,-.66,0,Math.PI/2))]};
}
// Upright on its stand, with a head to the left and one to the right
function bigDrum(){
  const r=.41,w=.19,feet=[[-1,-1],[-1,1],[1,-1],[1,1]];
  return merge([...tint('#6b1f1a',rod(V(-w,0,0),V(w,0,0),r-.012,r-.012,44)),...tint('#efe6d4',rod(V(-w-.006,0,0),V(w+.006,0,0),r-.02,r-.02,44)),...tint('#2a1512',...[-1,1].map(s=>ring(r,.017,s*(w-.004),0,0,0,Math.PI/2,0,6.2832,44))),
    ...tint(SILVER,...Array.from({length:10},(_,i)=>{const a=i*.62832;return rod(V(-w,Math.cos(a)*(r+.012),Math.sin(a)*(r+.012)),V(w,Math.cos(a)*(r+.012),Math.sin(a)*(r+.012)),.004,.004,6)})),
    ...tint(BLACK,...feet.map(([s,f])=>rod(V(s*.15,-.30,f*.33),V(s*.21,-1.0,f*.36),.013,.013)),...[-1,1].map(f=>rod(V(-.15,-.30,f*.33),V(.15,-.30,f*.33),.013,.013)),...[-1,1].map(s=>rod(V(s*.18,-.72,-.345),V(s*.18,-.72,.345),.010,.010)))]);
}
// On its stand, with the head at y = 0
function snareDrum(){
  const r=.178,deep=.13,around=(n,f)=>Array.from({length:n},(_,i)=>f(Math.cos(i*6.2832/n),Math.sin(i*6.2832/n)));
  return merge([...tint('#b9853f',rod(V(0,-deep,0),V(0,-.004,0),r,r,36)),...tint('#f3eee2',new T.CylinderGeometry(r-.004,r-.004,.006,36).translate(0,-.001,0)),
    ...tint(SILVER,ring(r+.004,.006,0,.004,0,Math.PI/2),ring(r+.004,.006,0,-deep-.002,0,Math.PI/2),...around(8,(x,z)=>rod(V(x*(r+.009),0,z*(r+.009)),V(x*(r+.009),-deep,z*(r+.009)),.0045,.0045,6))),
    ...tint(BLACK,rod(V(0,-deep-.04,0),V(0,-.62,0),.012,.012,8),...around(3,(x,z)=>rod(V(0,-deep-.06,0),V(x*(r+.004),-deep+.01,z*(r+.004)),.008,.008,6)),...around(3,(x,z)=>rod(V(0,-.52,0),V(x*.27,-.88,z*.27),.010,.010,6)))]);
}
const drumstick=()=>merge(tint('#d9b783',rod(V(0,0,-.05),V(0,0,.33),.0072,.0045,8),ball(.0065,0,0,.342,1,1,1.6,8,6)));
// The outside, with the dome and the strap, is +y.
const plate=()=>merge([...tint('#e2bb62',turned([[0,.034],[.036,.025],[.052,.008],[.14,.001],[.227,-.008],[.226,-.006],[.14,.004],[.052,.012],[.038,.030],[.018,.039],[0,.040]],44)),...tint('#3a1a12',ball(.028,0,.052,0,1,.5,1.5,12,8))]);
const beater=()=>merge([...tint('#b98d5a',rod(V(0,0,-.06),V(0,0,.33),.008,.007,8)),...tint('#ece4d2',ball(.045,0,0,.36,1,1,.95,14,10))]);
// It hangs from the hand at (0, 0, 0) and is open at the lower left corner.
const TRIANGLE=[.092,-.055,-.215];
function triangle(){
  const [w,top,low]=TRIANGLE,bar=(a,b)=>rod(V(...a,0),V(...b,0),.0055,.0055,8);
  return merge([...tint(SILVER,bar([0,top],[w,low]),bar([w,low],[-w+.022,low]),bar([-w,low+.012],[0,top]),ball(.0055,0,top,0,1,1,1,8,6),ball(.0055,w,low,0,1,1,1,8,6)),...tint(BLACK,ring(.030,.0016,0,-.028,0,0,Math.PI/2))]);
}
const striker=()=>merge(tint(SILVER,rod(V(0,0,-.05),V(0,0,.17),.0032,.0032,6)));
const mallet=()=>merge([...tint('#c9a878',rod(V(0,0,-.05),V(0,0,.34),.006,.005,6)),...tint('#f2ede2',ball(.024,0,0,.35,1,1,.9,12,8))]);
function harpsichord(){
  const s=new T.Shape();s.moveTo(-.47,0);s.lineTo(.47,0);s.lineTo(.47,.75);s.bezierCurveTo(.44,1.3,.12,1.35,-.12,2.05);s.lineTo(-.47,2.1);s.closePath();
  const g=(d,b)=>new T.ExtrudeGeometry(s,{depth:d,bevelEnabled:false,curveSegments:20}).rotateX(-Math.PI/2).rotateY(Math.PI).translate(0,b,0);
  const w='#234438',list=[...tint(w,g(.2,.62)),...tint('#caa15a',g(.012,.80).scale(1.01,1,1.004)),...tint('#d8b27a',g(.004,.822).scale(.95,1,.98)),...tint('#2a1c14',box(.86,.02,.15,0,.70,-.07)),...tint('#efe6d2',box(.80,.02,.11,0,.715,-.085))];
  for(const [x,z] of [[-.42,.12],[.42,.12],[.40,1.95],[-.38,.8]])list.push(...tint('#caa15a',rod(V(x,.62,z),V(x,0,z),.035,.02)));
  for(let i=0;i<30;i++)if(![2,6,9,13,16,20,23,27].includes(i))list.push(...tint(BLACK,box(.012,.014,.065,-.385+i*.0265,.73,-.06)));
  return merge(list);
}
function harp(){
  const g='#c79a48',list=tint(g,pipe([[0,.12,.04],[0,.7,.18],[0,1.25,.33],[0,1.42,.36]],.055,30),pipe([[0,1.42,.36],[0,1.60,.52],[0,1.50,.72],[0,1.62,.92],[0,1.78,.98]],.035,40),rod(V(0,.10,.72),V(0,1.78,.98),.033,.030),box(.34,.12,.72,0,.06,.4),ball(.055,0,1.80,.985));
  for(let i=0;i<34;i++){const u=i/33,y0=.22+1.12*(1-u),z0=.075+.27*(1-u)+.02,z1=.42+.5*u,y1=1.50+.12*Math.sin(u*3.1)+.13*u;list.push(...tint(i%7===0?'#b03a2e':i%7===3?'#26282c':'#efe6d2',rod(V(0,y0,z0),V(0,y1,z1),.0014,.0014,4)))}
  return merge(list);
}
const bars=()=>merge([...tint('#3a2417',box(1.0,.07,.42,0,.86,.0)),...tint(BLACK,...[[-.42,-.15],[.42,-.15],[-.42,.15],[.42,.15]].map(([x,z])=>rod(V(x,.84,z),V(x,0,z),.018,.018))),...tint('#dfe3ea',...Array.from({length:19},(_,i)=>box(.036,.012,.30-.007*i,.42-i*.0465,.905,.03)))]);
