// Order = carousel order. Each slide has its own composition: t = text blocks (s: position, h: text, c: ink), v = tonal veil in the picture's own colour, svg = drawn type.
// contact.js (not committed): const ME={name,company,phone}
const card=(line,note)=>[
  {c:'#1f2937',s:'left:90px;width:900px;top:150px;text-align:center',h:`<h2 style="font-size:116px;line-height:1.08">${ME.name.replace(' ','<br>')}</h2><p style="font-size:36px;margin-top:26px">${ME.company}</p>`},
  {c:'#1f2937',s:'left:90px;width:900px;top:610px;text-align:center',h:`<h2 style="font-size:78px">${ME.phone}</h2><p>${line}</p>`},
  ...(note?[{c:'#e6d5b8',s:'left:150px;width:780px;bottom:56px;text-align:center',h:`<small style="margin:0;opacity:1">${note}</small>`}]:[])];
const S={
 // Fahid: asymmetric, organic
 f1:{c:'#f3ead8',svg:`<path id=shore d="M212 792 C 330 700, 390 560, 500 440 S 690 270, 800 190" fill=none /><text font-size=35 fill=#f3ead8 letter-spacing=1.5><textPath href=#shore>an island between Yas and Saadiyat</textPath></text>`,t:[]},
 f2:{c:'#f4eedd',v:'linear-gradient(transparent 80%,#1f2b17c0)',t:[{s:'left:72px;bottom:60px;width:936px;display:flex;justify-content:space-between;align-items:flex-end',h:'<h2 style="font-size:76px">kilometres<br>of coastline</h2><p style="width:330px">Mangroves on one side, open beach on the other.</p>'}]},
 f7:{c:'#544d3a',t:[{s:'left:72px;top:72px;width:760px',h:'<h2 style="font-size:84px">of the island,<br>left to nature</h2>'},{c:'#f4eedd',s:'left:72px;bottom:56px',h:'<small style="margin:0;opacity:1">Planned share of natural space in the masterplan. Aldar, June 2025</small>'}]},
 f6:{c:'#f4eedd',v:'radial-gradient(420px 300px at 20% 95%,#26382bd0,transparent)',t:[{s:'left:72px;bottom:60px;width:440px',h:'<h2 style="font-size:70px">minutes,<br>then water</h2><p>The longest walk planned from anywhere on the island.</p>'}]},
 f4:{c:'#f4eedd',v:'radial-gradient(760px 420px at 12% 100%,#0d2233d0,transparent)',t:[{s:'left:72px;bottom:60px;width:560px',h:'<h2 style="font-size:78px">million<br>square metres</h2><p>One island, with a 10 km park planned along its length.</p>'}]},
 f5:{c:'#544d3a',t:[{s:'left:72px;bottom:72px;width:330px',h:'<h2 style="font-size:78px">homes,<br>and one<br>address</h2><p>Planned from beach apartments to villas.</p>'}]},
 f3:{c:'#544d3a',t:[{s:'right:72px;bottom:72px;width:560px;text-align:right',h:'<h2 style="font-size:88px">kilometres<br>of beach</h2>'}]},
 f8:{c:'#fbf4e6',t:[{s:'left:72px;top:84px;width:800px',h:'<h2 style="font-size:96px;line-height:1.06">See it on a map, then on the water.</h2><p style="margin-top:30px;width:520px">Message me and I will walk you through Fahid.</p>'},{c:'#fbf4e6',s:'left:72px;bottom:56px;width:560px',h:'<small style="margin:0;opacity:1">Off-plan by Aldar. Facts: Aldar, June 2025. Artwork made with AI, partly from Aldar renders. Plans may change.</small>'}]},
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
