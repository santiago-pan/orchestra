// What each player does at a moment of the music. All of it follows from the notes, so any moment can be shown at once.
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,u)=>a+(b-a)*u,smooth=u=>{u=clamp(u);return u*u*(3-2*u)};
// Index of the last of the sorted values that is not after t
function last(values,t){let a=0,b=values.length;while(a<b){const m=a+b>>1;if(values[m]<=t)a=m+1;else b=m}return a-1}

// The notes of one voice, with chords as one event
class Line{
  constructor(notes){
    this.start=[];this.end=[];this.low=[];this.high=[];this.force=[];
    for(const [a,b,pitch,force] of notes){
      const i=this.start.length-1;
      if(i>=0&&a-this.start[i]<.02){this.end[i]=Math.max(this.end[i],b);this.low[i]=Math.min(this.low[i],pitch);this.high[i]=Math.max(this.high[i],pitch);continue}
      this.start.push(a);this.end.push(b);this.low.push(pitch);this.high.push(pitch);this.force.push(force);
    }
    // Stretches with the instrument up. Shorter rests are not worth putting it down for.
    this.from=[];this.to=[];
    this.start.forEach((a,i)=>{
      const n=this.to.length-1;
      if(n>=0&&a-this.to[n]<3.4)this.to[n]=Math.max(this.to[n],this.end[i]);else{this.from.push(a);this.to.push(this.end[i])}
    });
    this.strokes();
  }
  at(t){return last(this.start,t)}
  sounds(t,i=this.at(t)){return i>=0&&t<this.end[i]}
  // 1 while the instrument is up
  up(t){
    const i=last(this.from,t),down=i<0?0:1-smooth((t-this.to[i]-.7)/1.1),soon=this.from[i+1]===undefined?0:smooth((t-this.from[i+1]+1.35)/1.05);
    return Math.max(down,soon);
  }
  // Down and up bows. Long and loud notes take more of the bow.
  strokes(){
    this.bow=[];let u=.3,way=1;
    this.start.forEach((a,i)=>{
      const rest=i?a-this.end[i-1]:9,long=this.stop(i)-a;
      if(rest>.45){way=1;u=.22}
      const span=clamp((.09+.42*long)*(.55+.55*this.force[i]/100),.07,.72);
      // Near the end of the bow, turn round rather than jump back.
      if((way>0?.93-u:u-.07)<span*.6)way=-way;
      const to=clamp(u+way*span,.07,.93);
      this.bow.push([u,to]);u=to;way=-way;
    });
  }
  // A note may ring into the next one, but the bow has to leave it.
  stop(i){return Math.min(this.end[i],this.start[i+1]??1e9)}
  bowAt(t,i=this.at(t)){
    if(i<0)return this.bow[0]?.[0]??.3;
    const [a,b]=this.bow[i],end=this.stop(i),next=this.bow[i+1];
    if(t<end||!next)return mix(a,b,clamp((t-this.start[i])/(end-this.start[i])));
    return mix(b,next[0],smooth((t-end)/Math.max(.01,this.start[i+1]-end)));
  }
  // The value of f for this note, sliding to the next one just before it begins
  slide(t,f,i=this.at(t),lead=.075){
    const n=this.start.length;
    if(!n)return f(0,0);
    if(i<0)return f(0,this.high[0]);
    const now=f(i,this.high[i]);
    if(i+1>=n||this.start[i+1]-t>lead)return now;
    return mix(now,f(i+1,this.high[i+1]),smooth(1-(this.start[i+1]-t)/lead));
  }
}
// Strikes for sticks, taking turns between the hands. A long note is a roll.
// With several drums, side(pitch) says how far to the left a drum stands. The hand on that side goes there first, so that the arms do not cross.
// If that hand would only just have struck, the other one takes that stroke, or a roll ends without it.
class Sticks{
  constructor(line,roll=.62,side=null){
    this.hands=[[],[]];this.pitch=[[],[]];this.side=side;this.all=[];this.tune=[];let hand=0,before=-9,old=null,rolled=false;
    const hit=(t,p)=>{
      if(t-before>1)hand=0;
      if(side&&old!==null&&side(p)!==side(old)){
        const near=side(p)>side(old)?0:1;
        if(t-before>.2)hand=near;
        else if(hand!==near&&(rolled||t-(this.hands[1-near].at(-1)??-9)>.3)){
          this.hands[near].pop();this.pitch[near].pop();hand=near;
          if(rolled){this.all.pop();this.tune.pop()}else{this.hands[1-near].push(before);this.pitch[1-near].push(old)}
        }
      }
      this.hands[hand].push(t);this.pitch[hand].push(p);this.all.push(t);this.tune.push(p);hand=1-hand;before=t;old=p;
    };
    line.start.forEach((a,i)=>{
      const long=line.end[i]-a;
      if(long<roll){hit(a,line.high[i]);rolled=false;return}
      const n=Math.round(long*12);for(let k=0;k<n;k++)hit(a+k*long/n,line.high[i]);
      rolled=true;
    });
  }
  // How high the stick is, and the pitch it is on its way to
  at(hand,t){
    const list=this.hands[hand],i=last(list,t),to=(list[i+1]??1e9)-t,since=i<0?1e9:t-list[i];
    const p=to<.3&&since>(this.side?.035:0)?this.pitch[hand][i+1]:this.side&&since>.2?this.now(t):this.pitch[hand][Math.max(i,0)];
    return[Math.min(clamp(to/.17)**.8,clamp(since/.15)**.6),p??0];
  }
  // The pitch both hands are at, or soon will be
  now(t,soon=.35){const i=last(this.all,t);return this.tune[this.all[i+1]-t<soon||i<0?i+1:i]??this.tune[i]}
}
// The beat: where the right hand of the conductor is, in metres from between the shoulders
class Baton{
  constructor(beats){this.beats=beats.map(b=>b[0]);this.strong=beats.map(b=>b[1]);this.side=[];let k=0;for(const s of this.strong){k=s?0:k+1;this.side.push(s?0:k%2?1:-1)}}
  spot(i){const s=this.side[clamp(i,0,this.side.length-1)]??0;return[-.31-.13*s,-.12+.05*Math.abs(s),.36]}
  at(t,force){
    const n=this.beats.length;if(!n)return[-.2,-.3,.4,0];
    const i=last(this.beats,t),a=this.spot(i),b=this.spot(i+1),next=this.beats[i+1];
    const ready=Math.max(i<0?0:1-smooth((t-this.beats[n-1]-2)/1.4),0,next===undefined?0:smooth((t-next+1.7)/1));
    // After a hold the hand waits, and then prepares the next beat.
    const began=this.beats[i]??-9,gap=next===undefined?9:next-began,move=Math.min(gap,.95),u=next===undefined?0:clamp((t-(next-move))/move);
    const e=smooth(u),lift=(.14+.24*force)*Math.sin(Math.PI*u**.75);
    const hold=gap>.95||next===undefined?.12*smooth((t-began)/.35)*(1-e):0;
    return[mix(a[0],b[0],e),mix(a[1],b[1],e)+lift+hold,.36+.08*lift,i<0&&next===undefined?0:ready];
  }
}
