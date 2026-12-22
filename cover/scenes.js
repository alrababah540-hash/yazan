const SAND='#E6D5B8',SLATE='#4B5563',DARK='#1F2937';
// img: cut-out layer; s: scale; x,y: position of its top-left; z: word size; wy: word top; b: where the picture ends
const W={'a-189':1920,'m-couple':1016,'m-pool':1920,'m-marina':1920,'m-majlis':1918,'m-theatre':1600,'m-garden':1920,'f-villa':2048,'f-boardwalk':2048,'f-residences':1750};
const DECKS={
 marsa:[
  {bg:DARK,ink:SAND,w:'Marsa',z:392,wy:120,img:'m-couple',s:1.063,x:0,y:120,t:'Life on Saadiyat Island’s new marina, <br>one day at a time.'},
  {bg:SAND,ink:DARK,w:'Wake',z:425,wy:78,img:'a-189',s:.9,x:-385,y:200,t:'Breakfast in your own garden. Talay villas have four, five or six bedrooms.'},
  {bg:SAND,ink:SLATE,w:'Swim',z:430,wy:130,img:'m-pool',s:1.04,x:-262,y:-4,t:'The community pool before lunch, or 5.6 km of beaches nearby.'},
  {bg:SLATE,ink:SAND,w:'Sail',z:560,wy:20,img:'m-marina',s:1.05,x:-936,y:90,t:'Lunch by the water, beside a yacht club and 350+ berths.'},
  {bg:SLATE,ink:SAND,w:'Gather',z:352,wy:110,img:'m-majlis',s:.8,x:-330,y:310,t:'Tea with friends in the outdoor majlis, beside water channels inspired by the falaj.'},
  {bg:DARK,ink:SAND,w:'Applaud',z:276,wy:206,img:'m-theatre',s:.92,x:-213,y:30,t:'Opening night at Dar al Funoon, designed by Frank Gehry and expected in 2030.'},
  {bg:DARK,ink:SAND,w:'Stay',z:500,wy:40,wx:46,img:'m-garden',s:1.15,x:-285,y:-10,b:1110,t:'<b style="font-weight:500">Ask me about life at Marsa.</b><br>Abu Dhabi real estate investment advisory',f:'Off-plan project by Aldar. Renders: Aldar, DCT Abu Dhabi. Skies replaced with colour. Plans may change.'}],
 fahid:[
  {bg:SAND,ink:DARK,w:'Fahid',z:424,wy:56,img:'f-villa',s:1.02,x:-862,y:222,t:'Life on Abu Dhabi’s wellness island, <br>one day at a time.'},
  {bg:SAND,ink:SLATE,w:'Walk',z:446,wy:170,img:'f-boardwalk',s:1.01,x:-880,y:-3,t:'Mangroves before breakfast. The water is never more than five minutes on foot.'},
  {bg:SAND,ink:DARK,w:'Run',z:425,wy:742,ground:'f-park',top:'rock',s:1.01,x:-820,y:-3,t:'A 10 km park with running tracks, water stations and shaded places to rest.'},
  {bg:SLATE,ink:SAND,w:'Bask',z:470,wy:104,img:'f-residences',s:1.15,x:-440,y:156,t:'Midday on 4.6 km of beaches, with paddle boarding and volleyball.'},
  {bg:SLATE,ink:SAND,w:'Glide',z:448,wy:530,photo:'f-beach',top:'kite',s:1.36,x:-1500,y:-20,t:'Afternoons on the wind. Kite surfing is among the water sports planned for residents.'},
  {bg:DARK,ink:SAND,w:'Glow',z:440,wy:170,reflect:1,t:'Illuminated night swimming, then dinner on the 2 km promenade.'},
  {bg:DARK,ink:SAND,w:'Stay',z:520,wy:60,img:'f-villa',s:1.12,x:-150,y:120,b:1110,t:'<b style="font-weight:500">Ask me about life on Fahid.</b><br>Abu Dhabi real estate investment advisory',f:'Off-plan project by Aldar. Renders: Aldar. Skies replaced with colour. Plans may change.'}]
};
const NW={'f-beach':2048,'f-park':2048,kite:2048,rock:2048};
function scene(c){
 const b=c.b||1160,pic=(n,dir,ext,o='')=>`<img class="pic" src="${dir}/${n}.${ext}" style="left:${c.x}px;top:${c.y}px;width:${(W[n]||NW[n])*c.s}px;${o}">`;
 const word=`<div class="w" style="left:${c.wx||0}px;top:${c.wy}px;font-size:${c.z}px;color:${c.ink}">${c.w}</div>`;
 let v;
 if(c.reflect)v=`${word}<svg width="0" height="0"><filter id="rip" x="-10%" width="120%"><feTurbulence type="fractalNoise" baseFrequency=".006 .045" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="46"/></filter></svg>
  <div style="position:absolute;inset:0;filter:url(#rip)"><div class="w" style="top:${c.wy+c.z*.735}px;font-size:${c.z}px;transform:scaleY(-1);color:transparent;background:url(photos/pool.jpg) center/100% 100%;-webkit-background-clip:text;background-clip:text">${c.w}</div></div>`;
 else if(c.ground)v=pic(c.ground,'photos','jpg')+`<div style="position:absolute;left:-165px;top:${c.wy}px;width:1080px;height:${c.z}px;perspective:900px;perspective-origin:50% -60%;mix-blend-mode:multiply;opacity:.93"><div class="w" style="font-size:${c.z}px;color:${c.ink};transform-origin:50% 90%;transform:rotateX(38deg)">${c.w}</div></div>`+pic(c.top,'cut','png');
 else if(c.photo)v=pic(c.photo,'photos','jpg')+word+pic(c.top,'cut','png');
 else v=word+pic(c.img,'cut','png');
 return `<div style="position:absolute;inset:0;background:${c.bg}"></div><div class="v" style="height:${b}px">${v}</div><div class="t" style="top:${b+34}px;color:${c.ink==SLATE?DARK:c.ink}">${c.t}</div>${c.f?`<div class="f" style="bottom:34px;color:${c.ink}">${c.f}</div>`:''}`;
}
