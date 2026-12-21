// Master timeline (seconds @30fps). VO in-points mirror audio/mix.py.
// v2: Arabic (Jordanian) VO A1–A6, Seed Residences 1 & 2 sequence, three-project finale. On-screen text: English only.
window.TL={
 dur:51.0,
 vo:{A1:0.30,A2:6.90,A3:14.20,A4:21.65,A5:30.40,A6:40.90},
 at:{s2:6.8,s2b:10.4,map:14.1,kpi:17.3,chart:21.55,conn:28.55,seed:30.2,seed1:33.6,seed2:36.6,three:39.6,mk:41.75,close:43.4,brand:48.0},
 segs:[
  {type:'black',t0:0,t1:1.05},
  {seq:'s1',src0:0,t0:1.05,t1:4.35,xf:.12,kb:[1.0,1.05,0,0,0,0],filter:'contrast(1.05) saturate(.95)'},
  {img:'../assets/crops/I_equinox_front.jpg',t0:4.35,t1:6.8,xf:.1,kb:[1.06,1.17,0,30,0,-30],filter:'contrast(1.05) saturate(.95)'},
  {seq:'s2',src0:.3,t0:6.8,t1:10.4,xf:.12,filter:'contrast(1.04)'},
  {seq:'s3',src0:.5,rate:.95,t0:10.4,t1:14.1,xf:.14,filter:'contrast(1.04) saturate(.95)'},
  {type:'map',t0:14.1,t1:17.3,xf:.35},
  {seq:'s4',src0:.4,rate:.95,t0:17.3,t1:21.55,xf:.35,filter:'contrast(1.04) saturate(.92) brightness(.92)'},
  {seq:'s5',src0:0,rate:.62,t0:21.55,t1:28.55,xf:.35,filter:'blur(16px) brightness(.5) saturate(.8)',kb:[1.08,1.08,0,0,0,0]},
  {seq:'s5',src0:3.4,rate:.95,t0:28.55,t1:30.2,xf:.2,filter:'contrast(1.05)'},
  // --- Seed Residences (new)
  {seq:'s7',src0:.2,rate:1.0,t0:30.2,t1:33.6,xf:.3,filter:'contrast(1.05) saturate(.92) brightness(.96)'},
  {seq:'s8',src0:.6,rate:1.0,t0:33.6,t1:36.6,xf:.18,filter:'contrast(1.05) saturate(.92)'},
  {seq:'s9',src0:.6,rate:1.0,t0:36.6,t1:39.6,xf:.18,filter:'contrast(1.05) saturate(.92)'},
  // --- three projects, one destination (district aerial)
  {seq:'s10',src0:0,rate:1.0,t0:39.6,t1:43.4,xf:.35,filter:'contrast(1.05) saturate(.9) brightness(.8)'},
  {seq:'s6',src0:.3,rate:.95,t0:43.4,t1:48.0,xf:.3,filter:'contrast(1.04) saturate(.95)'},
  {img:'../assets/crops/B_sunset.jpg',t0:48.0,t1:51.0,xf:.6,kb:[1.04,1.12,0,0,0,-20],filter:'blur(3px) brightness(.62) saturate(.9)'}
 ],
 // English subtitles of the Arabic narration (hook, finale and closing lines are carried by on-screen titles)
 caps:[
  [6.90,10.50,"This is Equinox Residences — the first residential launch at AlMarkaz."],
  [10.75,13.55,"The full masterplan? An integrated business city."],
  [14.20,18.00,"AlMarkaz faces Al Maryah Island, the heart of ADGM."],
  [18.35,21.40,"And there, jobs and companies are growing fast."],
  [21.65,24.70,"But let’s be realistic: the market has become selective."],
  [24.90,25.95,"Not everything is rising."],
  [26.10,29.85,"Prime property in the right location is where the demand is."],
  [30.40,33.00,"After Equinox comes Seed Residences:"],
  [33.20,35.55,"two towers — Seed 1 and Seed 2 —"],
  [35.80,38.90,"steps from L’IMAD Towers and AlMarkaz Station."],
  [39.10,40.75,"In other words: live next to where you work."]
 ]
};
