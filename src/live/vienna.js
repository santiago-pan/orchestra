// The Golden Hall of the Musikverein in Vienna. Its measures are in src/plans.js.

// Gilded scrollwork: a wavy stem with leaves and a spiral ending in a flower in every bend, light above and dark below
function scrolls(ground,gold,turns=2,rows=1,relief=1){
  return (g,w,h)=>{
    g.fillStyle=ground;g.fillRect(0,0,w,h);g.lineCap='round';
    const step=w/turns/2,tall=h*(rows>1?1:.86)/rows,k=tall/190;
    const leaf=(x,y,a,l,b)=>{g.save();g.translate(x,y);g.rotate(a);g.beginPath();g.moveTo(0,0);g.bezierCurveTo(l*.3,-b,l*.8,-b*.9,l,b*.3);g.bezierCurveTo(l*.7,b*.35,l*.3,b*.5,0,0);g.fill();g.restore()};
    for(let row=0;row<rows;row++)for(const [dx,dy,tone,thin] of [[3*k,4*k,'#0008',1],[0,0,gold,1],[-1.4*k,-1.8*k,`rgba(255,243,200,${.5*relief})`,.32]]){
      g.strokeStyle=g.fillStyle=tone;
      for(let i=-1;i<=turns*2;i++){
        const x=i*step+step/2+dx,y=h/2+(row-(rows-1)/2)*h/rows+dy,up=(i+row)%2?1:-1,R=Math.min(tall*.37,step*.46);
        g.beginPath();for(let n=0;n<=40;n++){const u=n/40,a=up*(u*8.4+Math.PI/2),r=R*(1-.80*u);g[n?'lineTo':'moveTo'](x+r*Math.cos(a)*1.08,y+r*Math.sin(a))}g.lineWidth=7*k*thin;g.stroke();
        g.beginPath();g.moveTo(x,y+up*R);g.bezierCurveTo(x+step*.5,y+up*R,x+step*.5,y-up*R,x+step,y-up*R);g.stroke();
        if(thin===1){
          for(let n=0;n<9;n++){const a=up*(.5+n*.62),r=R*(1.0-.055*n);leaf(x+r*Math.cos(a)*1.08,y+r*Math.sin(a),a-up*.9,R*(.42-.02*n),R*.15)}
          for(let n=0;n<6;n++)leaf(x,y,n*1.047,R*.26,R*.11);
          leaf(x+step*.5,y,-up*1.9,R*.8,R*.2);leaf(x+step*.5,y,up*1.2,R*.8,R*.2);
        }else{g.beginPath();g.arc(x,y,R*.07,0,7);g.fill()}
      }
    }
    if(rows>1)return;
    g.fillStyle=gold;g.fillRect(0,0,w,h*.05);g.fillRect(0,h*.95,w,h*.05);g.fillStyle='#0006';g.fillRect(0,h*.05,w,2);g.fillRect(0,h*.94,w,2);
  };
}
// One field of the ceiling, from wall to wall: a painting in the middle, two at the sides and gilded frames between them
function heaven(kind){
  return (g,w,h)=>{
    const r=chance(17+kind*5),gold='#c8963f',dark='#4f2f14';
    g.fillStyle='#8d6428';g.fillRect(0,0,w,h);
    const frame=(path,tone,thick)=>{g.strokeStyle='#0008';g.lineWidth=thick+5;path();g.stroke();g.strokeStyle=tone;g.lineWidth=thick;path();g.stroke();g.strokeStyle='#ffe9b480';g.lineWidth=thick*.25;path();g.stroke()};
    for(let i=0;i<260;i++){g.strokeStyle=r()<.5?'#e2b45c55':'#3c220d66';g.lineWidth=1+2*r();const x=r()*w,y=r()*h,s=4+9*r();g.beginPath();g.arc(x,y,s,r()*6,r()*6+3.5);g.stroke()}
    const sky=(x,y,a,b,round)=>{
      const path=()=>{g.beginPath();round?g.ellipse(x,y,a,b,0,0,7):g.rect(x-a,y-b,2*a,2*b)};
      g.save();path();g.clip();
      const s=g.createLinearGradient(0,y-b,0,y+b);s.addColorStop(0,'#2f6f86');s.addColorStop(.6,'#5b9a9e');s.addColorStop(1,'#b59f74');g.fillStyle=s;g.fillRect(x-a,y-b,2*a,2*b);
      for(let i=0;i<9;i++){g.fillStyle=`rgba(236,214,176,${.10+.12*r()})`;g.beginPath();g.ellipse(x+(r()-.5)*2*a,y+b*(.1+.8*r()),a*(.2+.3*r()),b*.18,0,0,7);g.fill()}
      // Figures in flowing robes: one in the middle, with company where there is room
      const all=['#b5472f','#d9b25c','#7d4a72','#c97e4b','#3f5f93','#e0d3b8'],from=Math.floor(r()*6);
      (round?[[x,y,.9]]:[[x-a*.56,y+b*.16,.62],[x+a*.52,y+b*.2,.6],[x,y,.9]]).forEach(([x,y,size],who)=>{
      const robe=all[(from+who*2+(who>1))%6],k=b*size;
      g.fillStyle=robe;g.beginPath();g.moveTo(x-k*.25,y-k*.3);g.bezierCurveTo(x+k*.35,y-k*.4,x+k*.3,y+k*.1,x+k*.95,y+k*.5);g.bezierCurveTo(x+k*.4,y+k*.75,x-k*.5,y+k*.8,x-k*.75,y+k*.55);g.bezierCurveTo(x-k*.35,y+k*.3,x-k*.4,y,x-k*.25,y-k*.3);g.fill();
      g.strokeStyle='#0004';g.lineWidth=3;for(let i=0;i<4;i++){g.beginPath();g.moveTo(x-k*.1+i*k*.08,y-k*.1);g.quadraticCurveTo(x+i*k*.1,y+k*.3,x-k*.4+i*k*.35,y+k*.6);g.stroke()}
      g.fillStyle='#dcae86';g.beginPath();g.ellipse(x,y-k*.55,k*.13,k*.17,0,0,7);g.fill();g.beginPath();g.ellipse(x+k*.42,y-k*.18,k*.3,k*.07,-.3,0,7);g.fill();
      g.fillStyle='#4a2c18';g.beginPath();g.ellipse(x-k*.02,y-k*.66,k*.15,k*.11,0,0,7);g.fill();
      });g.restore();frame(path,gold,13);
    };
    const lozenge=(x,y,a)=>{
      const path=()=>{g.beginPath();g.moveTo(x-a,y);g.lineTo(x,y-a);g.lineTo(x+a,y);g.lineTo(x,y+a);g.closePath()};
      g.fillStyle=dark;path();g.fill();frame(path,gold,9);g.fillStyle='#d9a94f';for(let i=0;i<8;i++){g.beginPath();g.ellipse(x+a*.27*Math.cos(i*.785),y+a*.27*Math.sin(i*.785),a*.17,a*.08,i*.785,0,7);g.fill()}
    };
    const oval=(x,a,b)=>{const path=()=>{g.beginPath();g.ellipse(x,h/2,a,b,0,0,7)};g.fillStyle='#6b451b';path();g.fill();frame(path,gold,12)};
    if(kind){sky(w/2,h/2,w*.105,h*.33);for(const s of [-1,1]){oval(w/2+s*w*.225,w*.075,h*.34);lozenge(w/2+s*w*.225,h/2,h*.17);sky(w/2+s*w*.38,h/2,w*.052,h*.30,true)}}
    else{sky(w/2,h/2,w*.115,h*.30);for(const s of [-1,1]){lozenge(w/2+s*w*.17,h/2,h*.2);oval(w/2+s*w*.33,w*.115,h*.36);lozenge(w/2+s*w*.33,h/2,h*.22);lozenge(w/2+s*w*.465,h/2,h*.16)}}
    frame(()=>{g.beginPath();g.rect(12,12,w-24,h-24)},gold,14);
  };
}
// Strings of crystal beads
function crystal(g,w,h){
  g.fillStyle='#a8763c';g.fillRect(0,0,w,h);const r=chance(9);
  for(let x=0;x<w;x+=8){
    g.fillStyle='#ffedd0';g.globalAlpha=.55;g.fillRect(x+2.5,0,3,h);g.fillStyle='#fff';
    for(let y=r()*6;y<h;y+=6.5){g.globalAlpha=.65+.35*r();g.beginPath();g.ellipse(x+4,y,2.3,2.9,0,0,7);g.fill()}
  }
  g.globalAlpha=1;
}
// The sculptures are made like the faces of the players: solids that melt together, with folds pressed into the cloth.
const marble=(y,turn,size,tilt=0)=>{const f=FACES[1];return sculptHead(f,headAt(f,false),false).applyMatrix4(new T.Matrix4().compose(V(...y),new T.Quaternion().setFromEuler(new T.Euler(0,turn,tilt)),V(size,size,size)))};
const plain=g=>{const c=g.attributes.color;if(c)c.array.fill(1);return g};
// A caryatid on a pedestal, 3.2 m high in all. She faces +z, with one knee forward under the robe.
function caryatid(){
  const at=(x,y,z)=>{
    const X=Math.abs(x),a=Math.atan2(x,z*1.25);
    let robe=stick(x,y,z*1.22,0,.70,0,0,1.75,0,.245,.165);
    robe=melt(robe,stick(x,y,z,.085,1.52,.10,.105,.80,.13,.115,.10),.10);
    robe+=.017*(1-.55*smooth((y-.7)/1.1))*Math.cos(a*11+Math.sin(y*3)*.3);
    // The cloth folded over at the waist
    let d=melt(stick(x,y,z*1.15,0,1.72,0,0,2.16,0,.168,.178),stick(X,y,z,0,2.25,-.005,.185,2.235,0,.075,.072),.07);
    d=melt(d,orb(X-.082,y-2.10,z-.105,.080),.05);
    const hem=1.50+.045*Math.cos(a*5);let apron=stick(x,y,z*1.15,0,1.45,.005,0,1.92,0,.255,.165)+.010*Math.cos(a*11+.6);apron=-melt(-apron,y-hem,.012);
    d=Math.min(melt(d,apron,.03),robe);
    for(const s of [1,-1]){const u=x*s;d=melt(d,Math.min(stick(u,y,z,.232,2.235,0,.292,1.90,-.01,.062,.052),stick(u,y,z,.292,1.90,-.01,.285,1.56,.075,.050,.036),orb(u-.283,y-1.51,z-.09,.045)),.018)}
    // Neck, hair and the long braids on her shoulders
    d=melt(d,stick(x,y,z,0,2.24,-.005,0,2.52,.0,.072,.058),.05);
    const hair=melt(egg(x,y-2.70,z+.030,.128,.125,.122),stick(X,y,z,.085,2.60,-.03,.125,2.22,.095,.036,.024)+.004*Math.cos(y*70),.03);
    return Math.max(melt(d,hair,.012),.60-y);
  };
  return merge(tint('#fff',box(.66,.12,.52,0,.06,0),box(.54,.36,.42,0,.30,0),box(.62,.09,.50,0,.52,0),box(.56,.06,.45,0,.59,0),
    cast(at,[-.38,.38],[.58,2.88],[-.34,.34],.026),plain(marble([0,2.50,.018],0,1.24)),
    turned([[0,2.80],[.10,2.80],[.105,2.86],[.15,2.90],[.20,2.98],[.215,3.01],[0,3.01]],20),box(.52,.10,.46,0,3.06,0),box(.62,.10,.54,0,3.16,0)));
}
// A woman lying on the slope of a gable, leaning on her arm. She rises to the right.
function resting(){
  const at=(x,y,z)=>{
    let d=stick(x,y,z,0,.20,0,.27,.60,.02,.175,.150);
    d=melt(d,melt(stick(x,y,z,0,.21,.04,-.56,.36,.10,.165,.115),stick(x,y,z,-.56,.36,.10,-1.02,.07,.07,.105,.055),.05),.08);
    d=melt(d,melt(stick(x,y,z,0,.17,-.05,-.62,.17,-.01,.150,.10),stick(x,y,z,-.62,.17,-.01,-1.10,.05,.0,.09,.05),.05),.08);
    d+=.014*Math.sin(x*26+y*11+z*9)*smooth((.55-y)/.2);
    d=melt(d,stick(x,y,z,.18,.73,.12,.40,.72,-.08,.072,.072),.06);
    d=melt(d,Math.min(stick(x,y,z,.41,.71,-.08,.60,.40,-.05,.056,.046),stick(x,y,z,.60,.40,-.05,.63,.05,.04,.046,.036)),.03);
    d=melt(d,Math.min(stick(x,y,z,.17,.72,.13,-.05,.52,.24,.054,.045),stick(x,y,z,-.05,.52,.24,-.33,.47,.20,.045,.034)),.03);
    d=melt(d,stick(x,y,z,.30,.72,.02,.35,.96,.03,.062,.05),.04);
    return melt(d,egg(x-.345,y-1.10,z+.012,.115,.110,.112),.012);
  };
  return merge(tint('#fff',cast(at,[-1.2,.75],[-.03,1.26],[-.28,.36],.034),plain(marble([.36,.92,.035],.35,1.1,.05))));
}
// Head and shoulders on a small foot
const bust=()=>merge(tint('#fff',cast((x,y,z)=>{const X=Math.abs(x);return Math.max(melt(melt(stick(X,y,z,0,.02,-.01,.13,-.01,-.02,.085,.075),stick(x,y,z,0,.0,0,0,.16,0,.07,.055),.06),egg(x,y-.30,z+.03,.092,.105,.10),.012),-.09-y)},[-.24,.24],[-.12,.44],[-.16,.16],.024),plain(marble([0,.13,0],0,1)),box(.16,.1,.14,0,-.13,0)));
const fresh=(g,left)=>left?g.clone():g.clone().rotateY(Math.PI);

function makeGolden(){
  const {wide:W,ceiling,back,face,far,floor,deck,rail,bay,first,edge,box:B,boxes,rear}=GOLDEN,long=back-far,middle=(back+far)/2,room=new T.Group();
  const add=(g,m,receive=true)=>{const o=new T.Mesh(g,m);o.receiveShadow=receive;room.add(o);return o};
  const matt=o=>new T.MeshStandardMaterial({roughness:.8,...o}),shine={metalness:.62,roughness:.42};
  const paint=matt({vertexColors:true}),gilt=new T.MeshStandardMaterial({color:'#d8a54a',metalness:.82,roughness:.34}),stone=matt({color:'#efe6d2',roughness:.6});
  const wood=new T.MeshStandardMaterial({map:drawn(1024,512,boards(24,30,8,7),[.22,.34]),roughness:.42,envMapIntensity:.55}),dark=new T.MeshStandardMaterial({map:drawn(512,512,boards(16,15,4,3),[.5,.5]),roughness:.5,envMapIntensity:.5});
  const cream='#c2a873',pale='#cfba8b',crimson='#7d2a20',walnut='#3b2114',plush='#7c211d',list=[],gold=[],white=[];
  // Things on a wall are made facing +z, with height up, and then hung: r and l by their place y, b by x.
  const hang=(g,side,u,out=0)=>{
    g.translate(0,0,out);
    if(side==='b')return g.translate(u,0,-back);if(side==='f')return g.rotateY(Math.PI).translate(u,0,-far);if(side==='o')return g.translate(u,0,-face);
    const s=side==='r'?1:-1;return g.rotateY(-s*Math.PI/2).translate(s*W,0,-u);
  };
  // Flat pieces that carry a picture, all with the same material in one mesh
  const sheet=(w,h,y,u=1,v=1)=>{
    const g=new T.PlaneGeometry(w,h).translate(0,y,0),a=g.attributes.uv;for(let i=0;i<a.count;i++)a.setXY(i,a.getX(i)*u,a.getY(i)*v);
    g.setAttribute('color',new T.BufferAttribute(new Float32Array(a.count*3).fill(1),3));return g;
  };
  const lace=[],frieze=[],velvet=[];

  // The stage: across the whole hall behind, and forward between the boxes
  const flat=new T.Matrix4().makeRotationX(-Math.PI/2),slab=(points,h,from=0)=>{const s=new T.Shape();points.forEach(([x,y],i)=>s[i?'lineTo':'moveTo'](x,y));s.closePath();return new T.ExtrudeGeometry(s,{depth:h,bevelEnabled:false}).applyMatrix4(flat).translate(0,from,0)};
  add(slab(goldenStage(),-floor,floor),[wood,dark]);
  for(const [y,h] of STEPS)add(slab([...goldenStep(y),[W,back],[-W,back]],.28,h-.28),[wood,dark]);
  add(new T.PlaneGeometry(2*W,long).rotateX(-Math.PI/2).translate(0,floor,-middle),matt({map:drawn(512,512,boards(27,24,6,5),[6,14]),roughness:.55}));

  // Plain walls first
  for(const s of ['r','l'])list.push([hang(new T.PlaneGeometry(long,ceiling-floor).translate(0,(ceiling+floor)/2,0),s,middle),cream]);
  for(const s of ['b','f'])list.push([hang(new T.PlaneGeometry(2*W,ceiling-floor).translate(0,(ceiling+floor)/2,0),s,0),cream]);

  // Caryatids along both sides, holding up the balcony, with white panels between them
  const woman=resting(),head=bust(),women=[],statue=(x,y,h,turn,k=1)=>women.push(new T.Matrix4().compose(spot(x,y,h),new T.Quaternion().setFromEuler(new T.Euler(0,turn,0)),V(k,k,k)));
  const tall=deck-1.02;
  for(let y=first;y>rear-1;y-=bay)for(const s of [-1,1]){
    const base=Math.max(.35,y>boxes?goldenRiser(s*9.2,y):0);
    statue(s*9.15,y,base,-s*Math.PI/2,(tall-base)/3.21);
    list.push([hang(box(.62,tall-floor,.1,0,(tall+floor)/2,0),s>0?'r':'l',y),'#a98f63']);
  }
  for(const s of ['r','l']){
    for(let y=first+bay/2;y>rear-1;y-=bay){
      list.push([hang(new T.PlaneGeometry(1.6,3.3).translate(0,2.45,0),s,y,.03),crimson],[hang(new T.PlaneGeometry(1.48,3.18).translate(0,2.45,0),s,y,.04),pale],[hang(new T.PlaneGeometry(.86,2.0).translate(0,1.86,0),s,y,.05),'#b79f74'],[hang(new T.PlaneGeometry(.80,1.94).translate(0,1.86,0),s,y,.06),pale]);
    }
    const from=rear-1,size=back-from,mid=(back+from)/2;
    // The beam over their heads, and the underside of the balcony with its brackets
    frieze.push(hang(sheet(size,.42,tall+.36,size/2.1),s,mid,.56));
    list.push([hang(box(size,.6,.5,0,tall+.35,0),s,mid,.28),'#8a6328']);
    gold.push(hang(box(size,.09,.66,0,tall+.08,0),s,mid,.33),hang(box(size,.12,.74,0,tall+.66,0),s,mid,.36));
    list.push([hang(box(size,.22,W-B-.1,0,deck-.12,0),s,mid,(W-B)/2),'#a67a42']);
    for(let y=first+bay;y>from;y-=bay)gold.push(hang(box(.26,.24,W-B-.35,0,deck-.33,0),s,y,(W-B)/2+.1),hang(box(.32,.12,W-B-.5,0,deck-.5,0),s,y,(W-B)/2-.12));
    // Its front, with piers above the brackets
    lace.push(hang(sheet(size,.62,deck+.5,size/1.6),s,mid,W-B+.135));
    list.push([hang(box(size,1.0,.16,0,deck+.46,0),s,mid,W-B+.05),'#a87b33']);
    gold.push(hang(box(size,.11,.34,0,rail,0),s,mid,W-B+.06),hang(box(size,.14,.34,0,deck,0),s,mid,W-B+.08),hang(box(size,.07,.24,0,deck-.14,0),s,mid,W-B+.02));
    for(let y=first+bay;y>from;y-=bay)gold.push(hang(box(.3,.86,.22,0,deck+.5,0),s,y,W-B+.07));

    // Above the balcony: doors under gables with white figures, or a bust in a red roundel
    for(let k=-1,y=first+bay/2+bay;y>far+1;y-=bay,k++){
      if(k%2===0){
        list.push([hang(box(1.35,2.75,.06,0,deck+1.42,0),s,y,.05),walnut],[hang(box(.03,2.6,.1,0,deck+1.4,0),s,y,.05),'#1c0f08']);
        gold.push(hang(box(.13,2.95,.16,-.75,deck+1.47,0),s,y,.08),hang(box(.13,2.95,.16,.75,deck+1.47,0),s,y,.08),hang(box(2.0,.16,.3,0,deck+3.0,0),s,y,.14));
        const t=new T.Shape();t.moveTo(-1.05,0);t.lineTo(1.05,0);t.lineTo(0,.52);t.closePath();
        gold.push(hang(new T.ExtrudeGeometry(t,{depth:.24,bevelEnabled:false}).translate(0,deck+3.08,0),s,y,.03));
        for(const d of [-1,1])white.push(hang(fresh(woman,d<0).scale(.62,.62,.62).rotateZ(-d*.40).translate(d*.50,deck+3.34,0),s,y,.2));
      }else{
        list.push([hang(new T.CircleGeometry(.44,28).translate(0,deck+3.4,0),s,y,.05),crimson],[hang(new T.PlaneGeometry(1.5,2.5).translate(0,deck+1.45,0),s,y,.03),crimson],[hang(new T.PlaneGeometry(1.4,2.4).translate(0,deck+1.45,0),s,y,.04),pale]);
        gold.push(hang(ring(.45,.05,0,deck+3.4,0),s,y,.06));white.push(hang(head.clone().scale(1.25,1.25,1.25).translate(0,deck+3.2,0),s,y,.2));
      }
      list.push([hang(box(.3,4.2,.1,0,deck+2.1,0),s,y-bay/2,.05),'#b79a63']);
      gold.push(hang(box(.4,.2,.18,0,deck+4.2,0),s,y-bay/2,.08));
    }
  }
  // Round-headed windows all along the top. Behind the organ they are blind.
  const cornice=deck+4.6,sill=cornice+.45,spring=sill+2.3;
  const upper=(side,u,step,blind)=>{
    const arch=(r,h,z)=>{const a=new T.Shape();a.moveTo(-r,sill);a.lineTo(-r,h);a.absarc(0,h,r,Math.PI,0,true);a.lineTo(r,sill);a.closePath();return hang(new T.ShapeGeometry(a,18),side,u,z)};
    list.push([arch(.80,spring,.03),'#e0cb9c'],[arch(.62,spring,.05),crimson],[arch(.54,spring,.06),blind?'#b9a272':'#141c2b']);
    if(!blind){for(const x of [-.18,.18])list.push([hang(box(.035,2.75,.03,x,sill+1.35,0),side,u,.07),walnut]);for(const h of [.8,1.6,2.3])list.push([hang(box(1.08,.035,.03,0,sill+h,0),side,u,.07),walnut])}
    gold.push(hang(ring(.82,.05,0,spring,0,0,0,0,Math.PI,20),side,u,.07),hang(box(.16,.26,.16,0,spring+.86,0),side,u,.08));
    for(const x of [-.82,.82])gold.push(hang(box(.17,.12,.12,x,spring,0),side,u,.06));
    list.push([hang(box(.44,spring+1.1-sill,.12,0,(spring+1.1+sill)/2,0),side,u-step/2,.06),'#b38a42']);
    lace.push(hang(sheet(.26,spring+.7-sill,(spring+.9+sill)/2,.22,2.4),side,u-step/2,.13));
    gold.push(hang(box(.56,.2,.2,0,spring+1.14,0),side,u-step/2,.09),hang(box(.54,.16,.18,0,sill+.02,0),side,u-step/2,.09));
  };
  for(const s of ['r','l'])for(let y=first+bay/2+bay;y>far+1;y-=bay)upper(s,y,bay,false);
  for(let i=0;i<8;i++)for(const s of ['b','f'])upper(s,-W+(i+.5)*2*W/8,2*W/8,true);
  // The cornice below them, and the dark frieze and gilded mouldings under the ceiling
  for(const [s,size,mid] of [['r',long,middle],['l',long,middle],['b',2*W,0],['f',2*W,0]]){
    gold.push(hang(box(size,.12,.42,0,cornice+.3,0),s,mid,.2),hang(box(size,.08,.28,0,cornice-.12,0),s,mid,.13),hang(box(size,.10,.26,0,ceiling-1.6,0),s,mid,.12),hang(box(size,.16,.6,0,ceiling-.55,0),s,mid,.28),hang(box(size,.22,.95,0,ceiling-.22,0),s,mid,.45));
    list.push([hang(box(size,.34,.24,0,cornice+.1,0),s,mid,.1),'#b08a48']);frieze.push(hang(sheet(size,.95,ceiling-1.08,size/2.6),s,mid,.08));
  }

  // The ceiling: ten painted fields between gilded beams
  const fields=[[],[]],n=10,part=long/n;
  for(let i=0;i<n;i++)fields[i%2].push(sheet(2*W,part,0).rotateX(Math.PI/2).translate(0,ceiling,-(back-(i+.5)*part)));
  for(let i=0;i<=n;i++){const y=back-i*part;list.push([box(2*W,.4,.62,0,ceiling-.18,-y),'#8f6426']);gold.push(box(2*W,.08,.74,0,ceiling-.36,-y),box(2*W,.06,.18,0,ceiling-.42,-y))}
  fields.forEach((f,i)=>{const map=drawn(2048,512,heaven(i));add(merge(f.map(g=>[g,'#fff'])),matt({map,emissive:'#ffffff',emissiveMap:map,emissiveIntensity:.16,roughness:.6}))});

  // The rear balcony, on columns. Its front is lower than at the sides, so that the listener there sees over it.
  list.push([box(2*W,.3,rear-far,0,deck-.15,-(rear+far)/2),'#a67a42'],[box(2*W,.6,.16,0,deck+.24,-rear),'#a87b33']);
  lace.push(sheet(2*W,.42,deck+.29,2*W/1.1).rotateY(Math.PI).translate(0,0,-rear-.1));
  gold.push(box(2*W,.11,.34,0,rail-.42,-rear),box(2*W,.14,.34,0,deck,-rear-.02));
  list.push([box(2*W,.07,.46,0,rail-.36,-rear),'#5a1a15']);
  for(let i=0;i<9;i++)list.push([box(2*W,.36*(i+1),1.0,0,deck+.18*(i+1),-(rear-1.9-i)),'#4a2f1b']);
  for(const x of [-6.9,-2.6,2.6,6.9])list.push([new T.CylinderGeometry(.17,.2,deck-floor,18).translate(x,(deck+floor)/2,-rear+.5),'#8d5a45']),gold.push(box(.52,.3,.52,x,deck-.4,-rear+.5));

  // The boxes beside the stalls: a raised floor behind red hangings
  for(const s of [-1,1]){
    const size=boxes-rear,mid=(boxes+rear)/2;
    list.push([box(W-B,.6,size,s*(W+B)/2,-.65,-mid),'#4a2f1b'],[box(.12,1.35,size,s*(B+.02),-.33,-mid),walnut],[box(.26,.09,size,s*(B+.02),.39,-mid),'#4d1712']);
    for(let y=boxes-bay/2;y>rear+.5;y-=bay){velvet.push(sheet(1.72,.92,-.12).rotateY(-s*Math.PI/2).translate(s*(B-.055),0,-y));list.push([box(.18,1.42,.34,s*B,-.28,-(y-bay/2)),'#54301c']);gold.push(box(.2,.05,.4,s*B,.36,-(y-bay/2)))}
  }

  // The organ, on its curved balcony
  const O='o',tubes=[],flute=(x,from,h,out)=>tubes.push(new T.CylinderGeometry(.075,.075,h,12).translate(x,from+h/2,-face-.55+out),new T.CylinderGeometry(.075,.03,from-7.1,12).translate(x,(from+7.1)/2,-face-.55+out));
  list.push([box(10,ceiling-5-deck+floor+1,back-face-.75,0,(deck+11.3)/2,-(back+face+.75)/2),'#8a6328'],[box(10,deck-floor,back-face,0,(deck+floor)/2,-(back+face)/2),cream]);
  // Below: white panels between gilded pilasters, and four columns in front
  for(const x of [-3.65,0,3.65]){list.push([hang(new T.PlaneGeometry(2.1,3.0).translate(0,2.6,0),O,x,.03),crimson],[hang(new T.PlaneGeometry(1.98,2.88).translate(0,2.6,0),O,x,.04),pale]);lace.push(hang(sheet(1.0,.5,3.4,.6),O,x,.06))}
  for(const x of [-4.8,-2.4,-1.2,1.2,2.4,4.8]){const out=Math.abs(x)<4?.45:.08;list.push([hang(box(.34,deck-.84,.3,0,(deck+.84)/2,0),O,x,out),'#b38a42']);lace.push(hang(sheet(.24,3.0,2.7,.2,2),O,x,out+.16));gold.push(hang(box(.5,.34,.46,0,deck-.85,0),O,x,out),hang(box(.46,.2,.42,0,.96,0),O,x,out))}
  gold.push(hang(box(10.4,.2,.95,0,deck-.6,0),O,0,.35));
  for(const s of [-1,1]){
    const x=s*7.35;
    for(const [y,h,w] of [[2.55,3.2,3.2],[deck+1.75,2.6,1.9]])list.push([hang(new T.PlaneGeometry(w,h).translate(0,y,0),'b',x,.03),crimson],[hang(new T.PlaneGeometry(w-.14,h-.14).translate(0,y,0),'b',x,.04),pale]);
    list.push([hang(new T.PlaneGeometry(1.2,2.25).translate(0,1.98,0),'b',x,.05),'#b79f74'],[hang(new T.PlaneGeometry(1.12,2.17).translate(0,1.98,0),'b',x,.06),pale],[hang(new T.CircleGeometry(.44,28).translate(0,deck+3.75,0),'b',x,.05),crimson]);
    gold.push(hang(ring(.45,.05,0,deck+3.75,0),'b',x,.06),hang(box(4.3,.16,.24,0,tall+.5,0),'b',x,.1));white.push(hang(head.clone().scale(1.25,1.25,1.25).translate(0,deck+3.55,0),'b',x,.2));
    for(const d of [-1.55,1.55]){list.push([hang(box(.34,4.2,.1,0,deck+2.1,0),'b',x+d,.05),'#b79a63']);gold.push(hang(box(.44,.2,.18,0,deck+4.2,0),'b',x+d,.08))}
  }
  // The front swells out before each group of pipes
  const swell=x=>{const a=Math.abs(x);return .75+(a<2.55?.85*Math.sqrt(1-(a/2.65)**2)*.75+.35:a<5.6?.5*Math.sqrt(Math.max(0,1-((a-4.05)/1.62)**2))+.1:0)},curve=[];
  for(let i=0;i<=96;i++){const x=-B+2*B*i/96;curve.push([x,face-swell(x)])}
  const ribbon=(low,high,push=0,u=1)=>{
    const p=[],uv=[],index=[];curve.forEach(([x,y],i)=>{p.push(x,low,-y+push,x,high,-y+push);uv.push(x/u,0,x/u,1);if(i){const a=2*i-2;index.push(a,a+2,a+1,a+1,a+2,a+3)}});
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(new Array(p.length).fill(1),3));g.setIndex(index);g.computeVertexNormals();return g;
  };
  lace.push(ribbon(deck+.17,deck+.83,.02,1.6));list.push([ribbon(deck-.35,rail),'#a87b33']);
  for(const [h,r] of [[rail,.09],[deck+.87,.045],[deck+.10,.075],[deck-.12,.09],[deck-.34,.06]])gold.push(pipe(curve.map(([x,y])=>[x,h,-y+.03]),r,140));
  const deckTop=new T.Shape();deckTop.moveTo(-B,back);curve.forEach(([x,y])=>deckTop.lineTo(x,y));deckTop.lineTo(B,back);deckTop.closePath();
  list.push([new T.ExtrudeGeometry(deckTop,{depth:.3,bevelEnabled:false}).applyMatrix4(flat).translate(0,deck-.33,0),'#a67a42']);
  // The case: a base, three groups of silver pipes, gilded women between them, and a gable
  const Z=-.62;
  for(const x of [-3.5,0,3.5]){list.push([hang(new T.PlaneGeometry(1.9,.95).translate(0,6.35,0),O,x,Z-.12),crimson],[hang(new T.PlaneGeometry(1.8,.85).translate(0,6.35,0),O,x,Z-.11),pale]);
    for(let i=0;i<11;i++){const u=i-5,h=.28+.42*(1-Math.abs(u)/5)*(x?1:.6)+(i%2)*.05;flute(x+u*.171,7.1+h,3.35-h,.02+.05*(1-Math.abs(u)/5))}
    list.push([hang(new T.PlaneGeometry(2.0,3.5).translate(0,8.75,0),O,x,Z-.13),'#1d120b'])}
  for(const x of [-4.78,-2.42,-1.12,1.12,2.42,4.78]){
    const outer=Math.abs(x)>4;list.push([hang(box(.4,5,.3,0,8.0,0),O,x,Z-.02),'#b38a42']);gold.push(hang(box(.52,.2,.44,0,6.98,0),O,x,Z),hang(box(.52,.26,.44,0,10.32,0),O,x,Z));
    if(outer)lace.push(hang(sheet(.26,3.0,8.7,.2,2),O,x,Z+.15));else statue(x,face-Z-.12,7.05,0,1.0);
  }
  for(const s of [-1,1])list.push([hang(new T.PlaneGeometry(.9,3.3).translate(0,8.7,0),O,s*1.77,Z-.1),crimson],[hang(new T.PlaneGeometry(.78,3.18).translate(0,8.7,0),O,s*1.77,Z-.09),pale]);
  gold.push(hang(box(10.3,.16,.7,0,7.0,0),O,0,Z-.1),hang(box(10.3,.16,.8,0,10.55,0),O,0,Z),hang(box(10.6,.2,1.05,0,11.32,0),O,0,Z));
  list.push([hang(box(10.1,.62,.6,0,10.93,0),O,0,Z),'#8a6328']);frieze.push(hang(sheet(10.1,.52,10.93,10.1/2),O,0,Z+.31));
  const gable=new T.Shape();gable.moveTo(-3.1,0);gable.lineTo(3.1,0);gable.lineTo(0,1.02);gable.closePath();
  list.push([hang(new T.ExtrudeGeometry(gable,{depth:.6,bevelEnabled:false}).translate(0,11.42,-.3),O,0,Z),'#c39a4e']);
  for(const s of [-1,1])gold.push(hang(box(3.35,.15,.86,0,0,0).rotateZ(-s*.318).translate(s*1.55,11.98,0),O,0,Z));
  frieze.push(hang(sheet(2.4,.4,11.68,1.1),O,0,Z+.32));
  for(const s of [-1,1]){white.push(hang(fresh(woman,s<0).scale(1.1,1.1,1.1).rotateZ(-s*.27).translate(s*.98,12.10,.05),O,0,Z));for(const x of [3.15,5.0])white.push(hang(ball(.2,0,11.68,0,.75,1.1,.8),O,s*x,Z),hang(ball(.09,-s*.05,11.98,.05),O,s*x,Z),hang(ball(.26,s*.16,11.76,0,.4,1.1,.6),O,s*x,Z))}

  // Draw it all
  add(merge(list),paint);add(merge(tint('#fff',gold)),gilt);add(merge(tint('#fff',white)),stone);
  add(merge(tint('#fff',tubes)),new T.MeshStandardMaterial({color:'#c3c6c8',metalness:.9,roughness:.3}));
  const pattern=(paint,w,h)=>drawn(w,h,paint,[1,1]);
  add(merge(lace.map(g=>[g,'#fff'])),new T.MeshStandardMaterial({map:pattern(scrolls('#6b4419','#dcab50'),768,300),side:T.DoubleSide,...shine}));
  add(merge(frieze.map(g=>[g,'#fff'])),new T.MeshStandardMaterial({map:pattern(scrolls('#3a1a12','#cf9b42',3),1024,300),side:T.DoubleSide,metalness:.4,roughness:.5}));
  add(merge(velvet.map(g=>[g,'#fff'])),matt({map:pattern(scrolls('#74201c','#a9503f',2,2,.35),512,280),roughness:.95}));
  const figure=new T.InstancedMesh(caryatid(),gilt,women.length);women.forEach((m,i)=>figure.setMatrixAt(i,m));figure.frustumCulled=false;room.add(figure);

  // Two rows of crystal chandeliers, and lamps on the walls and under the balcony
  const halo=drawn(128,128,(g,w)=>{const r=g.createRadialGradient(w/2,w/2,0,w/2,w/2,w/2);r.addColorStop(0,'#fff0d4');r.addColorStop(.2,'#ffd79a77');r.addColorStop(1,'#ffb56000');g.fillStyle=r;g.fillRect(0,0,w,w)}),lit=(c,k)=>new T.Color(c).multiplyScalar(k);
  const beads=drawn(256,512,crystal,[4,1]),glass=new T.MeshBasicMaterial({map:beads,color:lit('#ffe6bf',2.9)}),baskets=[],stems=[];
  const glow=(x,y,z,s,o)=>{const p=new T.Sprite(new T.SpriteMaterial({map:halo,blending:T.AdditiveBlending,depthWrite:false,transparent:true,opacity:o}));p.scale.set(s,s,1);p.position.set(x,y,z);room.add(p)};
  const basket=new T.LatheGeometry([[.0,-.5],[.34,-.44],[.6,-.28],[.74,0],[.70,.06],[.52,.5],[.37,1.0],[.27,1.5],[.25,1.62]].map(([r,y])=>new T.Vector2(r,y)),28);
  for(const y of [4.2,-3.6,-11.4,-19.2,-27])for(const x of [-4.7,4.7]){
    const h=9.3,z=-y;baskets.push(new T.Matrix4().makeTranslation(x,h,z));
    stems.push(rod(V(x,h+2.0,z),V(x,ceiling,z),.022),turned([[0,1.6],[.27,1.6],[.27,1.68],[.1,1.8],[.06,2.1],[0,2.1]],14).translate(x,h,z),ring(.745,.03,x,h+.02,z,Math.PI/2));glow(x,h+.35,z,5.2,.55);
  }
  const lamps=new T.InstancedMesh(basket,glass,baskets.length);baskets.forEach((m,i)=>lamps.setMatrixAt(i,m));lamps.frustumCulled=false;room.add(lamps);
  add(merge(tint('#fff',stems)),gilt);
  const bulbs=[];
  for(const s of [-1,1]){
    for(let y=first;y>far+2;y-=2*bay){bulbs.push([s*(W-.22),deck+2.5,-y,1.5]);glow(s*(W-.3),deck+2.55,-y,1.3,.35)}
    for(let y=first;y>rear;y-=2*bay)bulbs.push([s*(B+.75),deck-.32,-y,.8]);
  }
  for(const x of [-3.6,0,3.6])bulbs.push([x,deck-.42,-face+1.0,.8]);
  const bulb=new T.InstancedMesh(new T.SphereGeometry(.085,10,8),new T.MeshBasicMaterial({color:new T.Color(4,2.9,1.6)}),bulbs.length);bulbs.forEach(([x,y,z,k],i)=>bulb.setMatrixAt(i,new T.Matrix4().makeTranslation(x,y,z).scale(V(1,k,1))));bulb.frustumCulled=false;room.add(bulb);

  crowd(room,goldenPlaces(),GOLDEN_SEATS,'#7d3a20');

  // Warm light from the chandeliers over everything, and more of it on the players
  const aim=(l,x,y,h)=>{l.target.position.copy(spot(x,y,h));room.add(l,l.target);return l};
  const key=aim(new T.SpotLight('#ffe6c4',980,46,.62,.7,2),0,4.8,0);key.position.copy(spot(-4.2,-6.5,14.8));
  key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.camera.near=6;key.shadow.camera.far=32;key.shadow.bias=-.0004;key.shadow.normalBias=.025;key.shadow.radius=3;
  const fill=aim(new T.SpotLight('#ffdcb4',430,46,.7,.8,2),1,5,0);fill.position.copy(spot(7.5,-5,14.2));
  const rim=aim(new T.SpotLight('#ffe2bd',420,40,.8,.8,2),0,3,0);rim.position.copy(spot(1.5,10,14.6));
  const organ=aim(new T.SpotLight('#ffd29a',330,34,.62,.9,2),0,12,8.6);organ.position.copy(spot(0,-3,7.5));
  for(const [y,k] of [[2,62],[-9,95],[-23,95]]){const l=new T.PointLight('#ffd49c',k,40,1.75);l.position.copy(spot(0,y,9.6));room.add(l)}
  room.add(new T.HemisphereLight('#ffdfb0','#8a5a30',.42));
  return room;
}
