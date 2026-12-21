// Master timeline (seconds @30fps). VO in-points mirror audio/mix.py.
// v3 (final cut, 42.5 s): tighter Arabic VO (audio/vo_ar3), Equinox→Seed bridge, per-tower Seed beats, end card + CTA.
window.TL={
 dur:42.5,
 vo:{A1:0.25,A2:5.05,A3:10.05,A4:15.35,A5b:23.55,A5c:28.45,A6a:33.9,A6b:36.15},
 at:{s2:5.0,s2b:7.5,map:10.0,kpi:12.8,chart:15.3,conn:20.1,bridge:21.2,seed:22.2,seed1:23.7,seed2:28.4,three:33.8,mk:35.7,close:37.1,brand:39.9},
 segs:[
  {type:'black',t0:0,t1:.95},
  {seq:'s1',src0:0,t0:.95,t1:3.2,xf:.12,kb:[1.0,1.04,0,0,0,0],filter:'contrast(1.05) saturate(.95)'},
  {img:'../assets/crops/I_equinox_front.jpg',t0:3.2,t1:5.0,xf:.1,kb:[1.06,1.14,0,30,0,-20],filter:'contrast(1.05) saturate(.95)'},
  {seq:'s2',src0:.6,t0:5.0,t1:7.5,xf:.12,filter:'contrast(1.04)'},
  {seq:'s3',src0:.8,rate:.95,t0:7.5,t1:10.0,xf:.14,filter:'contrast(1.04) saturate(.95)'},
  {type:'map',t0:10.0,t1:12.8,xf:.3},
  {seq:'s4',src0:.6,rate:1.0,t0:12.8,t1:15.3,xf:.3,filter:'contrast(1.04) saturate(.92) brightness(.92)'},
  {seq:'s5',src0:0,rate:.6,t0:15.3,t1:20.1,xf:.3,filter:'blur(16px) brightness(.5) saturate(.8)',kb:[1.08,1.08,0,0,0,0]},
  {seq:'s5',src0:3.6,rate:.95,t0:20.1,t1:21.2,xf:.2,filter:'contrast(1.05)'},
  // --- bridge: Equinox (sold out) → Seed Residences, joined by a gold light sweep
  {img:'../assets/crops/I_equinox_front.jpg',t0:21.2,t1:22.2,xf:.25,kb:[1.10,1.18,0,-20,-40,-40],filter:'contrast(1.05) saturate(.9) brightness(.9)'},
  {seq:'s7',src0:.6,rate:1.0,t0:22.2,t1:23.7,xf:.45,filter:'contrast(1.05) saturate(.92) brightness(.96)'},
  {seq:'s8',src0:.2,rate:.95,t0:23.7,t1:28.4,xf:.25,filter:'contrast(1.05) saturate(.92)'},
  {seq:'s9',src0:.1,rate:.9,t0:28.4,t1:33.8,xf:.25,filter:'contrast(1.05) saturate(.92)'},
  // --- three projects, one destination
  {seq:'s10',src0:.4,rate:1.0,t0:33.8,t1:37.1,xf:.35,filter:'contrast(1.05) saturate(.9) brightness(.8)'},
  {seq:'s6',src0:.6,rate:1.0,t0:37.1,t1:39.9,xf:.3,filter:'contrast(1.04) saturate(.95)'},
  {img:'../assets/crops/B_sunset.jpg',t0:39.9,t1:42.5,xf:.5,kb:[1.04,1.10,0,0,0,-16],filter:'blur(4px) brightness(.5) saturate(.85)'}
 ],
 // English subtitles of the Arabic narration (hook, finale and closing lines are carried by on-screen titles)
 caps:[
  [5.05,7.85,"Equinox was the first residential launch at AlMarkaz —"],
  [7.95,9.95,"part of an integrated business city."],
  [10.05,12.85,"Facing Al Maryah Island, the heart of ADGM —"],
  [12.95,15.25,"where jobs and companies are growing fast."],
  [15.35,16.75,"But the market has become selective."],
  [16.85,17.85,"Not everything is rising —"],
  [17.95,20.95,"demand is going to prime property in the right location."],
  [23.55,25.55,"Seed 1: luxury homes,"],
  [25.65,27.95,"steps from L’IMAD Towers."],
  [28.45,29.35,"And Seed 2:"],
  [29.45,31.85,"close to AlMarkaz Station and the Green Spine."],
  [31.95,33.75,"In other words: live near where you work."]
 ]
};
