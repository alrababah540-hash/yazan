// Order = carousel order. Each slide has its own composition: t = text blocks (s: position, h: text, c: ink), v = tonal veil in the picture's own colour, svg = drawn type.
// contact.js (not committed): const ME={name,company,phone}
const card=(line,note,c='#1f2937',dy=0)=>[
  {c,s:`left:90px;width:900px;top:${150+dy}px;text-align:center`,h:`<h2 style="font-size:116px;line-height:1.08">${ME.name.replace(' ','<br>')}</h2><p style="font-size:36px;margin-top:26px">${ME.company}</p>`},
  {c,s:`left:90px;width:900px;top:${610+1.4*dy}px;text-align:center`,h:`<h2 style="font-size:78px">${ME.phone}</h2><p>${line}</p>`},
  ...(note?[{c:'#e6d5b8',s:'left:150px;width:780px;bottom:56px;text-align:center',h:`<small style="margin:0;opacity:1">${note}</small>`}]:[])];
const S={
 // Fahid: asymmetric, organic. sig = signature ink on light slides (no fade behind it)
 f1:{c:'#e6d5b8',sig:'#e6d5b8',is:'top:-85px',v:'linear-gradient(transparent 82%,#1f2937 93.5%)',svg:`<g transform="translate(0 -85)"><path id=shore d="M212 792 C 330 700, 390 560, 500 440 S 690 270, 800 190" fill=none /><text font-size=38 fill=#e6d5b8 letter-spacing=1.5><textPath href=#shore>an island between Yas and Saadiyat</textPath></text></g>`,t:[]},
 f2:{c:'#e6d5b8',t:[{s:'left:64px;bottom:54px;width:660px',h:'<h2 style="font-size:66px">kilometres of coastline</h2><p style="margin-top:12px">Mangroves on one side, beach on the other</p>'}]},
 f7:{c:'#1f2937',t:[{s:'left:72px;top:72px;width:760px',h:'<h2 style="font-size:84px">of the island,<br>left to nature</h2><p>Planned share of natural space</p>'}]},
 f6:{c:'#e6d5b8',v:'radial-gradient(520px 330px at 10% 96%,#1f2937e0,transparent)',t:[{s:'left:64px;bottom:54px;width:420px',h:'<h2 style="font-size:62px">minutes,<br>then water</h2><p style="font-size:28px">The longest walk planned from anywhere on the island</p>'}]},
 f4:{c:'#e6d5b8',v:'radial-gradient(760px 420px at 12% 100%,#1f2937d0,transparent)',t:[{s:'left:64px;bottom:54px;width:540px',h:'<h2 style="font-size:78px">million<br>square metres</h2><p>With a 10 km park planned along the island</p>'}]},
 f5:{c:'#1f2937',sig:'#1f2937;right:auto;left:64px;text-align:left',t:[{s:'left:64px;top:96px;width:330px',h:'<h2 style="font-size:84px">homes<br>planned</h2><p>First to launch: beachfront apartments</p>'}]},
 f3:{c:'#1f2937',sig:'#1f2937',t:[{s:'left:64px;bottom:54px;width:560px',h:'<h2 style="font-size:88px">kilometres<br>of planned beach</h2>'}]},
 f8:{end:1,g:.25,v:'linear-gradient(#374151e8,#4b5563c8 48%,transparent 66% 76%,#1f2937f0 97%)',t:card('Call me about Fahid Island','Off-plan by Aldar. Facts: Aldar, June 2025. Aldar renders with AI artwork. Plans may change.','#e6d5b8',-90)},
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
