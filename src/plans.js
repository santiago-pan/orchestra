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
};
