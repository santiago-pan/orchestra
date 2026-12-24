// Building blocks for the live view. Everything is in metres. A place on stage (x, y) with a height h is (x, h, -y) here.
const T=THREE,V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),UP=V(0,1,0);
const spot=(x,y,h=0)=>V(x,h,-y);

// Join coloured shapes into one, so that a whole violin or a chair is drawn at once.
function merge(list){
  // The list may hold lists. Flat, it is shape, colour, shape, colour. A shape may bring colours of its own.
  const flat=list.flat(9),parts=[];
  for(let i=0;i<flat.length;i+=2)parts.push([flat[i],new T.Color(flat[i+1])]);
  const n=parts.reduce((a,[g])=>a+g.attributes.position.count,0),m=parts.reduce((a,[g])=>a+(g.index||g.attributes.position).count,0),out=new T.BufferGeometry();
  const p=new Float32Array(n*3),q=new Float32Array(n*3),c=new Float32Array(n*3),index=new Uint32Array(m),uv=parts.some(([g])=>g.attributes.color&&g.attributes.uv)?new Float32Array(n*2):null;
  let i=0,k=0;
  for(const [g,tone] of parts){
    const a=g.attributes,size=a.position.count,own=a.color?.array,rgb=[tone.r,tone.g,tone.b];
    p.set(a.position.array,i*3);q.set(a.normal.array,i*3);
    for(let v=0;v<size*3;v++)c[i*3+v]=rgb[v%3]*(own?own[v]:1);
    if(uv&&a.uv)uv.set(a.uv.array,i*2);
    if(g.index)for(const v of g.index.array)index[k++]=v+i;else for(let v=0;v<size;v++)index[k++]=v+i;
    i+=size;
  }
  for(const [name,a] of [['position',p],['normal',q],['color',c]])out.setAttribute(name,new T.BufferAttribute(a,3));
  if(uv)out.setAttribute('uv',new T.BufferAttribute(uv,2));
  out.setIndex(new T.BufferAttribute(index,1));
  return out;
}
const placed=(g,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>g.applyMatrix4(new T.Matrix4().compose(V(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz)),V(1,1,1)));
const box=(w,h,d,x,y,z,rx,ry,rz)=>placed(new T.BoxGeometry(w,h,d),x,y,z,rx,ry,rz);
const ball=(r,x=0,y=0,z=0,sx=1,sy=1,sz=1,a=18,b=12)=>new T.SphereGeometry(r,a,b).applyMatrix4(new T.Matrix4().makeScale(sx,sy,sz)).translate(x,y,z);
const ring=(r,tube,x=0,y=0,z=0,rx=0,ry=0,rz=0,arc=6.2832,s=28)=>placed(new T.TorusGeometry(r,tube,8,s,arc),x,y,z,rx,ry,rz);
const turned=(points,seg=24)=>new T.LatheGeometry(points.map(([r,y])=>new T.Vector2(r,y)),seg);
// A rod from a to b, r1 thick at a and r2 at b
function rod(a,b,r1,r2=r1,seg=10){
  const d=b.clone().sub(a),g=new T.CylinderGeometry(r2,r1,d.length(),seg);
  g.translate(0,d.length()/2,0);
  return g.applyMatrix4(new T.Matrix4().compose(a,new T.Quaternion().setFromUnitVectors(UP,d.normalize()),V(1,1,1)));
}
const limb=(a,b,r1,r2,seg=12)=>[rod(a,b,r1,r2,seg),ball(r1,a.x,a.y,a.z,1,1,1,seg,8),ball(r2,b.x,b.y,b.z,1,1,1,seg,8)];
const tint=(c,...gs)=>gs.flat(9).map(g=>[g,c]);
// A bent tube through points given as [x, y, z]
const pipe=(points,r,seg=40)=>new T.TubeGeometry(new T.CatmullRomCurve3(points.map(p=>V(...p))),seg,r,8);

// A texture drawn once on a small canvas
function drawn(w,h,paint,repeat){
  const c=document.createElement('canvas');c.width=w;c.height=h;paint(c.getContext('2d'),w,h);
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;
  if(repeat){t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(...repeat)}
  return t;
}
function chance(seed){return()=>{seed=seed*1664525+1013904223>>>0;return seed/4294967296}}
function boards(hue,light,contrast,seed){
  return (g,w,h)=>{
    const r=chance(seed),rows=8,tall=h/rows;
    for(let i=0;i<rows;i++){
      // A board over the edge goes on at the other side, so that no seam shows where the pattern repeats.
      let x=-r()*w*.5;const end=x+w;
      while(x<end-1){
        let wide=w*(.3+.35*r());const l=light+(r()-.5)*contrast,fill=`hsl(${hue+(r()-.5)*5} 48% ${l}%)`,grain=[];
        if(end-x-wide<w*.3)wide=end-x;
        for(let k=0;k<26;k++)grain.push([`hsla(${hue-6} 50% ${l*(r()<.5?.7:1.15)}% / ${.10+.16*r()})`,.6+r(),i*tall+r()*tall,r()*5-2.5,r()*5-2.5]);
        for(const a of [x,x+w]){
          g.fillStyle=fill;g.fillRect(a,i*tall,wide,tall);
          for(const [ink,line,y,b,c] of grain){g.strokeStyle=ink;g.lineWidth=line;g.beginPath();g.moveTo(a,y);g.bezierCurveTo(a+wide*.3,y+b,a+wide*.6,y+c,a+wide,y);g.stroke()}
          g.fillStyle='#0007';g.fillRect(a,i*tall,1.5,tall);
        }
        x+=wide;
      }
      g.fillStyle='#0008';g.fillRect(0,i*tall,w,1.5);
    }
  };
}
