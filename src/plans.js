// The measures of each hall, shared by the live view, the stage seen from above and the mixer, so that they always agree.
// x runs to the right and y away from the audience, in metres from the conductor. The stage is at height 0.

// The usual hall of src/hall.py: 28 m wide and 17 m high, with the back wall 14.5 m behind the conductor.
const HALL={left:-14,right:14,ceiling:17,back:14.5,far:-29,floor:-1.1};
const RISERS=[[7,.2],[8.35,.42],[9.75,.68],[11.15,.94]];
function riser(x,y){
  const r=Math.hypot(x,y),a=Math.atan2(y,x)*180/Math.PI;
  return a<44||a>136?0:RISERS.reduce((h,[from,to])=>r>=from?to:h,0);
}
// Where the audience sits: x, y, height and which way they turn
function hallPlaces(){
  const places=[];
  for(let y=-4.1;y>-27.5;y-=1.02)for(let x=-10.6;x<=10.7;x+=.62){
    if(Math.abs(x)<.75||Math.abs(Math.abs(x)-7.1)<.35)continue;
    places.push([x+(Math.round(y)%2?.14:-.14),y,HALL.floor+Math.max(0,-y-12)*.035,0]);
  }
  for(const side of [-1,1])for(let y=5.6;y>-23;y-=.68)for(const [k,x] of [12.0,12.95].entries())places.push([side*x,y,4.75+k*.28,-side*(1.25-(y<0?.45:0))]);
  for(let row=0;row<4;row++)for(let x=-10.8;x<11;x+=.62)places.push([x,HALL.far+4.4-row*1.0,4.75+row*.3,0]);
  return places;
}

// The Golden Hall of the Musikverein in Vienna, from its published size, its stage plan and photographs of it.
// 48.9 m long, 19.1 m wide and 17.75 m high. The stage is a metre above the stalls. src/halls.py has the same walls.
// face is the front of the organ, deck the floor of the balcony, and bay the distance between two caryatids.
const GOLDEN={wide:9.55,ceiling:16.75,back:13.43,face:11.08,far:-35.5,floor:-1,deck:5.4,rail:6.4,bay:2.31,first:10.6,edge:-1.25,box:6.9,boxes:.4,rear:-25};
// Wooden steps across the whole stage, straight in the middle and coming forward at the sides
const STEPS=[[6.78,.28],[8.03,.56],[9.28,.84]],SLANT=.63;
const goldenRiser=(x,y)=>STEPS.reduce((h,[from,to])=>y+SLANT*Math.max(0,Math.abs(x)-4)>=from?to:h,0);
// The stage goes across the whole hall behind, and forward between the boxes.
const goldenStage=()=>{const {wide:W,box:B,boxes,edge,back}=GOLDEN;return [[-W,boxes],[-B,boxes],[-B,edge],[B,edge],[B,boxes],[W,boxes],[W,back],[-W,back]]};
const goldenStep=y=>{const W=GOLDEN.wide,side=y-SLANT*(W-4);return [[-W,side],[-4,y],[4,y],[W,side]]};
// Three blocks in the stalls, the boxes, and the balcony on three sides
function goldenPlaces(){
  const {floor,deck,boxes,rear}=GOLDEN,places=[];
  for(let y=-4.1;y>rear+1;y-=.93)for(const x of [...Array(10).keys()].map(i=>(i-4.5)*.57).concat([...Array(5).keys()].flatMap(i=>[3.95+i*.57,-3.95-i*.57])))places.push([x,y,floor,0]);
  for(const s of [-1,1]){
    for(let y=boxes-.45;y>rear+.6;y-=.72)for(const x of [7.55,8.3])places.push([s*x,y,-.35,-s*.45]);
    for(let y=9;y>rear+.6;y-=.66)for(const [k,x] of [7.5,8.25].entries())places.push([s*x,y,deck+k*.25,-s*(1.25-(y<0?.45:0))]);
  }
  for(let row=0;row<9;row++)for(let x=-8.6;x<8.7;x+=.6)if(Math.abs(Math.abs(x)-4.4)>.4)places.push([x,rear-.95-row,deck+.02+row*.36,0]);
  return places;
}

// The Main Hall of the Concertgebouw in Amsterdam, from its published size, the architect's floor plan and photographs of it.
// 44 m long, 27.75 m wide and 17 m high. src/halls.py has the same walls. The wall is round at both sides of the organ, with this radius.
// face is the front of the organ and side half its width. deck is the floor of the balcony, front its edge over the stalls and rear its edge at the far end.
const GEBOUW={wide:13.87,ceiling:15.5,back:14.5,far:-29.5,floor:-1.5,round:6,face:9.6,side:3.95,deck:3.35,rail:4.2,front:11.2,rear:-26.1,end:1.1,edge:9.9,seats:10.3,stairs:64};
// Steps that go around the strings in half circles
const TIERS=[[6.12,.22],[7.22,.46],[8.12,.72]],WINGS=.75;
const gebouwRiser=(x,y)=>y<WINGS?0:TIERS.reduce((h,[from,to])=>Math.hypot(x,y)>=from?to:h,0);
const gebouwEdge=x=>-1.6+2.5*(x/GEBOUW.edge)**2;
const gebouwArc=(r,from,to,n=40)=>Array.from({length:n+1},(_,i)=>{const a=(from+(to-from)*i/n)*Math.PI/180;return [r*Math.cos(a),r*Math.sin(a)]});
// The front bends towards the audience. Behind, the platform ends where the seats begin, and at the organ.
function gebouwStage(){
  const {edge,seats,side,face}=GEBOUW,line=[];for(let i=0;i<=40;i++){const x=-edge+2*edge*i/40;line.push([x,gebouwEdge(x)])}
  const low=Math.asin(gebouwEdge(edge)/seats)*180/Math.PI,high=Math.acos(side/seats)*180/Math.PI;
  return [...line,...gebouwArc(seats,low,high),[side,face],[-side,face],...gebouwArc(seats,180-high,180-low)];
}
// The wall all around as pieces: where each starts, its length, and how it turns. Inside is on the left when you walk along it.
// at(u) gives the place, and the direction that points into the hall.
function gebouwWall(){
  const {wide:W,back,far,round:R}=GEBOUW,straight=(a,b,bays)=>{const long=Math.hypot(b[0]-a[0],b[1]-a[1]),d=[(b[0]-a[0])/long,(b[1]-a[1])/long];return{long,bays,at:u=>[a[0]+d[0]*u,a[1]+d[1]*u,-d[1],d[0]]}};
  const bend=(x,y,from)=>({long:R*Math.PI/2,bays:2,bend:true,at:u=>{const a=from+u/R;return [x+R*Math.cos(a),y+R*Math.sin(a),-Math.cos(a),-Math.sin(a)]}});
  return [straight([W,far],[W,back-R],9),bend(W-R,back-R,0),straight([W-R,back],[R-W,back],4),bend(R-W,back-R,Math.PI/2),straight([-W,back-R],[-W,far],9),straight([-W,far],[W,far],6)];
}
// The stalls with their aisles, the balcony on three sides, and the seats behind the orchestra
function gebouwPlaces(){
  const {wide:W,floor,deck,rear,far,back,round:R,seats}=GEBOUW,places=[];
  for(let y=-4.1;y>-25.6;y-=1)for(let i=0;i<17;i++)for(const s of [-1,1]){const x=.98+i*.6;if(x<7.2||x>8.1)places.push([s*x,y,floor,0])}
  for(const s of [-1,1])for(let y=.2;y>rear+.6;y-=.66)for(let k=0;k<3;k++)places.push([s*(11.72+k*.76),y,deck+k*.26,-s*(1.25-(y<0?.45:0))]);
  for(let k=0;k<4;k++)for(let x=-11;x<11.1;x+=.6)if(Math.abs(Math.abs(x)-5.5)>.4)places.push([x,rear-.8-k*.78,deck+k*.26,0]);
  for(let k=0;k<8;k++){
    const r=seats+.65+k*.84,inside=(x,y)=>Math.abs(x)<W-.7&&y<back-.7&&(Math.abs(x)<W-R||y<back-R||Math.hypot(Math.abs(x)-W+R,y-back+R)<R-.7);
    for(let a=.6/r;a<1.5;a+=.58/r){
      const x=r*Math.cos(a),y=r*Math.sin(a),off=r*Math.sin(GEBOUW.stairs*Math.PI/180-a);
      if(y>2.1&&off>1.15&&inside(x,y))for(const s of [-1,1])places.push([s*x,y,1.02+k*.31,Math.atan2(-s*x,-y)]);
    }
  }
  return places;
}

// The same stages seen from above, by the names of src/halls.py. half is how far to the sides a narrow window shows, and top how far back.
// floor is the platform, steps the front of each step on it, and organ the block behind the players: half its width, its front and its back.
// gilt are lines of gold, and dots the pillars or statues.
const PLANS={
  hall(){
    const front=[],{left,right,back}=HALL;for(let i=0;i<=40;i++){const u=i/40;front.push([-11.8+23.6*u,-1.5-3.2*u*(1-u)])}
    const arc=r=>{const p=[];for(let i=0;i<=40;i++){const a=Math.PI*(.75-.5*i/40);p.push([r*Math.cos(a),r*Math.sin(a)])}const k=Math.SQRT1_2*14;return [[-k,k],...p,[k,k]]};
    const pillars=[];for(let i=0;i<4;i++)for(const x of [left,right])pillars.push([x,back-i*(back-HALL.far)/9]);
    return{half:12.2,top:15,floor:[...front,[11.8,back],[-11.8,back]],steps:RISERS.map(([r])=>arc(r)),
      walls:[[[left,-7],[left,back],[right,back],[right,-7]]],organ:[6.2,back-.9,back],gilt:[front],dots:pillars,people:hallPlaces()};
  },
  vienna(){
    const {wide:W,face,back,box:B,boxes,edge,first,bay}=GOLDEN,women=[];
    for(let y=first;y>-7;y-=bay)women.push([-9.15,y],[9.15,y]);
    return{half:10,top:13.9,floor:goldenStage(),steps:STEPS.map(([y])=>goldenStep(y)),
      walls:[[[-W,-7],[-W,back],[W,back],[W,-7]]],organ:[5,face,back],gilt:[[[-W,boxes],[-B,boxes],[-B,edge],[B,edge],[B,boxes],[W,boxes]],[[-B,edge],[-B,-7]],[[B,edge],[B,-7]]],dots:women,people:goldenPlaces(),
      // The usual place of this name is on the edge of the boxes.
      names:{'Violins':[-5.4,-.8]}};
  },
  amsterdam(){
    const {face,back,side,edge,front,rear,wide:W}=GEBOUW,line=[],walls=[],columns=[];
    for(let i=0;i<=40;i++){const x=-edge+2*edge*i/40;line.push([x,gebouwEdge(x)])}
    const y=gebouwEdge(edge),round=gebouwWall();walls.push([W,-7]);
    for(const [i,n] of [[1,16],[3,16]])for(let k=0;k<=n;k++)walls.push(round[i].at(round[i].long*k/n).slice(0,2));walls.push([-W,-7]);
    for(let v=.6;v>-7;v-=4.22)columns.push([-front,v],[front,v]);
    return{half:12.2,top:14.9,floor:gebouwStage(),steps:TIERS.map(([r])=>{const a=Math.asin(WINGS/r)*180/Math.PI;return [[edge+1,WINGS],...gebouwArc(r,a,180-a),[-edge-1,WINGS]]}),
      walls:[walls],organ:[side,face,back],gilt:[[[-W,y],...line,[W,y]],[[-front,y],[-front,-7]],[[front,y],[front,-7]]],dots:columns,people:gebouwPlaces()};
  },
};
