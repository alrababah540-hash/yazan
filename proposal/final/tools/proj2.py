OUT='/tmp/claude-0/s/086188888755/scratchpad/final/project/slides/'
def A(id,n,kicker,name,lead,img,alt,pos,facts,thumbs,foot,notes,best):
    f=''.join(f'<div><p class="lab">{a}</p><p class="val">{b}</p></div>' for a,b in facts)
    tw=900 if len(thumbs)==1 else 446
    th=''.join(f'<img src="/_blob/{s}" alt="{a}" style="width:{tw}px;height:356px;object-fit:cover;{st}">' for s,a,st in thumbs)
    open(OUT+id+'.html','w').write(f'''<section id="{id}">
<div class="show">
<div class="ph fadein"><img src="/_blob/{img}" alt="{alt}" style="width:900px;height:716px;object-fit:cover;object-position:{pos}"><div style="display:flex;gap:8px;margin-top:8px">{th}</div></div>
<div class="tx">
<p class="kicker rise">{kicker}</p>
<h2 class="rise d1" style="margin-bottom:24px">{name}</h2>
<p class="rise d1">{lead}</p>
<p class="rise d2" style="margin-top:20px"><span class="tag solid">Best for</span>&nbsp; {best}</p>
<div class="facts tight rise d2">{f}</div>
</div>
</div>
<div class="foot" style="left:996px;width:796px"><p>{foot}</p><p>{n}</p></div>
<aside>{notes}</aside>
</section>
''')

def B(id,n,kicker,title,reasons,completion,plan_bar,plan_note,best,watch,foot,notes):
    rs=''.join(f'<div class="rise d{i+1}" style="border-top:1px solid #D5CCBE;padding-top:16px;display:flex;flex-direction:column;gap:8px"><p class="num" style="font-size:32px">{i+1:02d}</p><p class="val">{a}</p><p style="font-size:26px;line-height:1.35">{b}</p></div>' for i,(a,b) in enumerate(reasons))
    bar=''.join(f'<div class="{c}" style="width:{w}%"><p>{t}</p></div>' for c,w,t in plan_bar) if plan_bar else '<div style="border:1px dashed #A89A86;width:100%;display:flex;align-items:center;padding-left:14px;box-sizing:border-box"><p class="small">To be confirmed by the developer</p></div>'
    open(OUT+id+'.html','w').write(f'''<section id="{id}">
<p class="kicker rise">{kicker}</p>
<h2 class="rise d1" style="margin-bottom:36px">{title}</h2>
<div style="display:flex;gap:72px;flex:1">
<div style="width:1000px;display:grid;grid-template-columns:1fr 1fr;column-gap:48px;row-gap:28px;align-content:start">{rs}</div>
<div class="rise d3" style="flex:1;display:flex;flex-direction:column;gap:22px">
<div style="display:flex;flex-direction:column;gap:8px"><p class="lab">Completion</p><p class="fig mid">{completion}</p></div>
<div style="display:flex;flex-direction:column;gap:10px"><p class="lab">Payment plan</p><div class="bar">{bar}</div><p class="small">{plan_note}</p></div>
<div class="verdict" style="margin-top:auto"><p class="kicker" style="margin:0">Best investment plan</p><p style="color:#1E1D1B">{best}</p><p class="small"><span class="tag warn" style="margin-right:12px">Watch</span>{watch}</p></div>
</div>
</div>
<div class="foot"><p>{foot}</p><p>{n}</p></div>
<aside>{notes}</aside>
</section>
''')

# Naseem
A('naseem-a','06','Project 1 · IMKAN · Abu Dhabi','Naseem AlJurf',
 'A beachfront community in the AlJurf master plan, between Abu Dhabi and Dubai: villas, townhouses and low-rise apartment buildings among parks and water.',
 'ee7075dad4d5d31118c350ad3ceec76d','Aerial view of AlJurf with the canal running to the beach','62% 50%',
 [('Homes','1–4 BR apartments, townhouses, villas'),('Community','Private beach, private marina, 4.3 km canal'),('Parks and retail','Ghazal Park, Naseem Plaza, pools'),('Nearby','SHA Wellness resort, beach clubs, boutique hotels'),('Access','30 min to Zayed Intl and DWC; 45 min to DXB'),('Availability','Release 2 on sale (Release 1 sold out)')],
 [('4978c5e742786d44c7dc1b0184dc205d','Naseem AlJurf apartment building among trees',''),('94c75e22e6611690041965c86d27c83b','Naseem AlJurf living room interior','')],
 'Source: IMKAN, Naseem AlJurf brochure.','AlJurf covers 360 hectares with more than a million trees planted. Naseem is one community inside it. Facts from the IMKAN brochure.','rent and hold, a second home')
B('naseem-b','07','Project 1 · Why invest','Why Naseem AlJurf works as an investment',
 [('Ready first','Completes before the other three, so rent can start soonest.'),('Rare beachfront address','Private beach, marina and canal frontage inside a gated coastal master plan.'),('Between two capitals','Equally reachable from Abu Dhabi and Dubai, with three airports within 45 minutes.'),('Proven demand','Release 1 sold out; Release 2 is now on sale from an established Abu Dhabi developer.')],
 'End 2027',[('b2',60,'60% construction'),('b3',40,'40% handover')],'60/40: fully paid by handover.',
 'Rent from handover and hold for growth as AlJurf matures, or keep it as a family beach home.',
 'The rental market is still small and far from both city centres; allow time to find tenants.',
 'Sources: IMKAN brochure and website (60/40 plan, release status).','The 60/40 plan means most of the price is paid within about a year. This suits a client who has the cash now and wants a finished, income-producing home soon.')
# Wilds
A('wilds-a','08','Project 2 · Aldar × Dubai Holding · Dubai','The Wilds Residences',
 'A nature-led district in South Dubai, next to Majan and Al Barari, built around a Central Park with streams, nature trails and groves.',
 '23d3119242e4ad437b6df543af66f11b','The Wilds Residences: terraced buildings above a lagoon pool','50% 50%',
 [('Homes','1–3 BR apartments and 2–3 BR duplexes'),('Residents only','Spa, gym, pool, cinema, co-working'),('Community','Central Park, The Nest pavilion, nature trails, cycle track'),('Sport','Padel, tennis, basketball, yoga deck, health club'),('Also','School, organic market, community garden'),('Access','25 min to DXB and Dubai Mall')],
 [('d4a290ec77bcc60b34672f6bcca85f43','Landscaped stream between buildings at The Wilds','')],
 'Source: Aldar, The Wilds Residences brochure.','A joint project of Aldar and Dubai Holding. Facilities as listed in the brochure; residents-only amenities are inside The Wilds Residences.','capital growth')
B('wilds-b','09','Project 2 · Why invest','Why The Wilds works as an investment',
 [('Blue-chip developers','Aldar with Dubai Holding: strong delivery record and resale confidence.'),('A concept Dubai lacks','A whole district designed around nature, parks and wellbeing.'),('Light during construction','Only half the price is paid before completion.'),('Current Aldar promotion','DLD fee waiver, 2% rebate at handover and a service-charge waiver (subject to availability).')],
 'June 2030',[('b2',50,'50% construction'),('b3',50,'50% handover')],'Booking 10%, then instalments to 2029, then 50% at handover.',
 'Buy now for capital growth. Sell around completion, or rent and hold if the market rewards it.',
 'Half the price falls due at handover in 2030: plan cash or a mortgage early.',
 'Sources: Aldar brochure; Aldar promotions sheet, Nov 2026 (subject to availability, non-binding until SPA).','The promotion lowers the real cost of entry, which is what makes a growth or resale plan attractive here. The large final payment is the one thing the client must plan for.')
# DT1
A('dt1-a','10','Project 3 · SAMANA · Dubai','SAMANA Downtown One',
 'A 20-storey smart-home tower in Downtown Jebel Ali (Jabal Ali Industrial 2), with direct access to Sheikh Zayed Road and the Metro Red Line.',
 '99000132b95591347daf252de60e31d2','SAMANA Downtown One tower lit at dusk','50% 40%',
 [('Homes','Studios, 1 and 2 BR'),('Building','20 floors, 3 podium floors, AI smart home'),('Pools','Adult, kids’ and splash pools, jacuzzi, lazy lounge'),('Leisure','Outdoor cinema, golf simulator, mini golf, game zone'),('Fitness','Immersive fitness studio, yoga lawn'),('Access','5–10 min Metro; 10–15 min Marina, JBR, JAFZA')],
 [('67861e1017d0d1f1b9ed61253da49f13','SAMANA Downtown One tower at street level','object-position:50% 65%')],
 'Source: SAMANA Downtown One brochure and factbook.','15–20 minutes to Expo City, Dubai Investment Park and Mall of the Emirates, per the brochure.','long-term hold and rent')
B('dt1-b','11','Project 3 · Why invest','Why Downtown One works as an investment',
 [('Easy to carry','1% a month for most of the plan, continuing after handover.'),('Connected location','Sheikh Zayed Road and the Metro Red Line, near JAFZA and Dubai Marina.'),('Built-in tenant demand','Close to Jebel Ali’s business hubs, where many people work and rent.'),('Amenity-rich tower','Pools, cinema, golf simulator and smart-home features help it rent well.')],
 'Dec 2029',[('b1',20,'20%'),('b2',35,'35% to keys'),('b3',45,'45% after')],'10% + 5% + 5%, then 1% a month for 80 months. Split shown for booking now.',
 'Hold long term and rent it out; the long monthly plan keeps cash needs low.',
 'Payments run for years after handover and rent will not cover them all.',
 'Source: SAMANA Downtown One factbook (plan with post-dated cheques).','A factbook alternative without post-dated cheques: 15% + 5% + 5%, then 1% a month for 75 months.')
# SH2
A('sh2-a','12','Project 4 · SAMANA · Dubai','SAMANA South Haven 2',
 'A resort-style residential building in Dubai South, in the city’s southern growth corridor beside Al Maktoum International Airport.',
 '4ace08370fb23514cb1ad84eb14369ee','SAMANA South Haven 2 pool deck and building','30% 50%',
 [('Homes','Studios, 1 BR (four types), 2 BR with store'),('Pools','Adult and kids’ pools, pool deck'),('Wellness','Rooftop indoor gym, steam and sauna, outdoor gym'),('Leisure','Outdoor cinema, gaming arcade, kids’ play area'),('Work','Co-working lounge'),('Access','15–20 min to DWC, Expo City, Marina, JAFZA')],
 [('40da31d2c79b84ba725fb590f16f1637','South Haven 2 at night, aerial view',''),('168cf2be8898561c2693ab57086b194a','South Haven 2 building in daylight','')],
 'Source: SAMANA South Haven 2 brochure.','The brochure’s “8%+ returns” is a marketing claim; it is not used in this proposal.','rental yield, smaller budgets')
B('sh2-b','13','Project 4 · Why invest','Why South Haven 2 works as an investment',
 [('Growth corridor','DWC is planned to become Dubai’s main airport by 2032, with Etihad Rail and The Loop nearby.'),('Smallest entry ticket','Studios and one-bedrooms keep the investment amount low.'),('Rental appeal','Resort-style amenities at a mid-market price point suit tenants who work in the south.'),('Early in the cycle','Buying while the area is still forming leaves room for growth.')],
 'TBC',None,'SAMANA usually offers a long monthly plan; confirm the plan and completion date.',
 'Buy for rental income and hold through the infrastructure build-out; not a quick resale.',
 'Heavy new supply in Dubai South keeps rents and resale prices competitive.',
 'Source: SAMANA South Haven 2 brochure (airport, rail and road plans as stated by the developer).','The airport, rail and road projects are announced plans; their timing is set by the government. Treat them as upside rather than the reason to buy.')
