// Order = carousel order. Each slide has its own composition: t = text blocks (s: position, h: text, c: ink), v = tonal veil in the picture's own colour, svg = drawn type.
// contact.js (not committed): const ME={name,company,phone}
const card=(line,note,c='#1f2937',dy=0)=>[
  {c,s:`left:90px;width:900px;top:${150+dy}px;text-align:center`,h:`<h2 style="font-size:116px;line-height:1.08">${ME.name.replace(' ','<br>')}</h2><p style="font-size:36px;margin-top:26px">${ME.company}</p>`},
  {c,s:`left:90px;width:900px;top:${610+1.9*dy}px;text-align:center`,h:`<h2 style="font-size:78px">${ME.phone}</h2><p>${line}</p>`},
  ...(note?[{c:'#e6d5b8',s:'left:150px;width:780px;bottom:56px;text-align:center',h:`<small style="margin:0;opacity:1">${note}</small>`}]:[])];
const S={
 // Fahid, the island itself. Figures: Aldar's Fahid Island page and masterplan; kayaking today: Visit Abu Dhabi
 fiA:{c:'#e6d5b8',g:.2,v:'linear-gradient(transparent 62%,#1f2937e0)',t:[{s:'left:64px;bottom:54px;width:640px',h:'<h2 style="font-size:66px">The island between<br>Yas and Saadiyat</h2><p>The first island in the world with Fitwel health certification</p>'}]},
 fiB:{c:'#e6d5b8',g:.15,v:'linear-gradient(#374151d8,transparent 34%)',t:[{s:'left:64px;top:64px;width:800px',h:'<h2 style="font-size:66px">kilometres of coastline</h2><p>4.6 km of it planned as beach</p>'}]},
 fiC:{c:'#e6d5b8',g:.25,v:'linear-gradient(transparent 62%,#1f2937e0)',t:[{s:'left:64px;bottom:54px;width:640px',h:'<h2 style="font-size:66px">Kayaking is already here</h2><p>Water sports are open to the public while the island is built</p>'}]},
 fiD:{c:'#e6d5b8',g:.15,v:'linear-gradient(transparent 62%,#1f2937e0)',t:[{s:'left:64px;bottom:54px;width:640px',h:'<h2 style="font-size:66px">kilometres of boardwalk</h2><p>The planned Mangrove Boardwalk</p>'}]},
 fiE:{c:'#e6d5b8',g:.1,v:'linear-gradient(#1f2937f0,#1f2937b8 15%,#1f293700 36%)',t:[{s:'left:64px;top:64px;width:760px',h:'<h2 style="font-size:66px">metres to green space</h2><p>The furthest any home should be from a park or garden</p>'}]},
 fiF:{c:'#e6d5b8',g:.15,v:'linear-gradient(transparent 62%,#1f2937e0)',t:[{s:'left:64px;bottom:54px;width:640px',h:'<h2 style="font-size:66px">minutes to a saltwater swim</h2><p>The most it should take, from anywhere on the island</p>'}]},
 fiG:{c:'#e6d5b8',v:'linear-gradient(transparent 62%,#1f2937e0)',t:[{s:'left:64px;bottom:54px;width:640px',h:'<h2 style="font-size:66px">kilometres to run</h2><p>A planned loop, plus cycling routes for families, speed and mountain bikes</p>'}]},
 fiH:{c:'#e6d5b8',g:.15,v:'linear-gradient(transparent 70%,#1f2937e8)',t:[{s:'left:64px;bottom:54px;width:640px',h:'<h2 style="font-size:66px">places planned</h2><p>A marina, a beach resort, a heritage park, a school, a shopping boulevard and more</p>'}]},
 f8:{end:1,g:.25,v:'linear-gradient(#374151e8,#4b5563c8 48%,transparent 66% 76%,#1f2937f0 97%)',t:card('Call me about Fahid Island','Off-plan by Aldar. Facts: Aldar and Visit Abu Dhabi. Aldar renders with AI artwork. Plans may change.','#e6d5b8',-90)},
 // Marsa: client renders, brand Sand #e6d5b8, Slate #4b5563 (g = how much of it is pulled through the picture), Dark #1f2937 (l = how far night tones are lifted towards it)
 mA:{c:'#e6d5b8',g:.22,v:'linear-gradient(transparent 72%,#1f2937c0)',t:[{s:'left:64px;bottom:60px',h:'<h2 style="font-size:86px;line-height:1">Al Saadiyat</h2>'}]},
 m2:{c:'#e6d5b8',g:.6,l:.6,t:[{s:'left:140px;width:800px;bottom:190px;text-align:center',h:'<h2 style="font-size:62px">berths, in what will be<br>Abu Dhabi’s largest marina</h2><p>From sailing boats to superyachts</p>'}]},
 mB:{c:'#e6d5b8',g:.22,t:[{s:'left:90px;width:900px;top:52px;text-align:center',h:'<h2>kilometres of planned beach</h2>'}]},
 mC:{c:'#e6d5b8',g:.2,v:'linear-gradient(#1f2937 0,transparent 30%)',t:[{s:'left:90px;width:900px;top:72px;text-align:center',h:'<h2>Clubhouses with outdoor pools,<br>planned across Marsa</h2>'}]},
 mD:{c:'#e6d5b8',g:.3,v:'linear-gradient(transparent 74%,#1f2937e0)',t:[{s:'left:64px;bottom:60px;width:700px',h:'<h2 style="font-size:66px">villas, the first homes</h2><p>Talay and Talay Beach</p>'}]},
 mE:{c:'#e6d5b8',g:.22,v:'radial-gradient(620px 520px at 12% 14%,#374151d0,transparent)',t:[{s:'left:64px;top:96px;width:480px',h:'<h2 style="font-size:66px">kilometres<br>of planned<br>waterfront</h2>'}]},
 mF:{img:'../merge/src/u-terrace.jpg',c:'#1f2937',g:.25,is:'inset:auto;left:-1360px;top:0;width:2440px;height:auto',t:[{s:'left:64px;top:84px;width:760px',h:'<h2 style="font-size:140px;line-height:.98">Dar al<br>Funoon</h2><p style="width:430px;margin-top:26px">Frank Gehry’s theatre for more than 6,000 guests, expected in 2030.</p>'}]},
 m5:{c:'#e6d5b8',g:.3,l:.7,t:[{s:'left:100px;width:880px;top:104px;text-align:center',h:'<h2 style="font-size:72px">billion dirhams of planned development value</h2><p style="font-size:26px">As announced by Aldar, July 2026</p>'}]},
 mH:{end:1,v:'linear-gradient(transparent 56%,#4b556370 76%,#1f2937d8)',t:card('Call me about Marsa Al Saadiyat','Off-plan by Aldar. Facts: Aldar, July and September 2026. Aldar renders with AI artwork. Plans may change.')},
 mI:{end:1,v:'linear-gradient(transparent 56%,#4b556370 76%,#1f2937d8)',file:'contact',img:'gen/mH.png',t:card('Real estate in Abu Dhabi')},
};
