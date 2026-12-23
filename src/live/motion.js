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
class Sticks{
  constructor(line,roll=.62){
    this.hands=[[],[]];this.pitch=[[],[]];let hand=0,before=-9;
    const hit=(t,p)=>{if(t-before>1)hand=0;this.hands[hand].push(t);this.pitch[hand].push(p);hand=1-hand;before=t};
    line.start.forEach((a,i)=>{
      const long=line.end[i]-a;
      if(long<roll)return hit(a,line.high[i]);
      const n=Math.round(long*12);for(let k=0;k<n;k++)hit(a+k*long/n,line.high[i]);
    });
  }
  // How high the stick is, and the pitch it is on its way to
  at(hand,t){
    const list=this.hands[hand],i=last(list,t),to=(list[i+1]??1e9)-t,since=i<0?1e9:t-list[i];
    return[Math.min(clamp(to/.17)**.8,clamp(since/.15)**.6),this.pitch[hand][to<.3?i+1:Math.max(i,0)]??0];
  }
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
