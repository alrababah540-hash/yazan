import json
OUT='/tmp/claude-0/s/086188888755/scratchpad/final/project/slides/'
def A(id,n,kicker,name,lead,img,alt,pos,facts,thumbs,foot,notes,avail):
    f=''.join(f'<div><p class="lab">{a}</p><p class="val">{b}</p></div>' for a,b in facts)
    tw=900 if len(thumbs)==1 else 446
    th=''.join(f'<img src="/_blob/{s}" alt="{a}" style="width:{tw}px;height:356px;{st.replace("height:190px;","")}">' for s,a,w,st in thumbs)
    h=f'''<section id="{id}">
<div class="show">
<div class="ph fadein"><img src="/_blob/{img}" alt="{alt}" style="width:900px;height:716px;object-fit:cover;object-position:{pos}"><div style="display:flex;gap:8px;margin-top:8px">{th}</div></div>
<div class="tx">
<p class="kicker rise">{kicker}</p>
<h2 class="rise d1" style="margin-bottom:24px">{name}</h2>
<p class="rise d1">{lead}</p>
<p class="rise d2" style="margin-top:20px">{avail}</p>
<div class="facts rise d2">{f}</div>
</div>
</div>
<div class="foot" style="left:996px;width:796px"><p>{foot}</p><p>{n}</p></div>
<aside>{notes}</aside>
</section>
'''
    open(OUT+id+'.html','w').write(h)

def B(id,n,kicker,title,nums,bar,barnote,verdict_h,verdict,warn,plan,planalt,foot,notes):
    ns=''.join(f'<div><p class="lab">{a}</p><p class="fig mid">{b}</p><p class="small">{c}</p></div>' for a,b,c in nums)
    bs=''.join(f'<div class="{c}" style="width:{w}%"><p>{t}</p></div>' for c,w,t in bar)
    h=f'''<section id="{id}">
<p class="kicker rise">{kicker}</p>
<h2 class="rise d1" style="margin-bottom:40px">{title}</h2>
<div style="display:flex;gap:64px;flex:1">
<div style="width:1100px;display:flex;flex-direction:column;gap:30px">
<div class="nums rise d1">{ns}</div>
<div class="rise d2" style="display:flex;flex-direction:column;gap:10px"><p class="lab">How the price is paid (100%)</p><div class="bar">{bs}</div><p class="small">{barnote}</p></div>
<div class="verdict rise d3" style="margin-top:auto"><p class="kicker" style="margin:0">{verdict_h}</p><p style="color:#1E1D1B">{verdict}</p><p class="small"><span class="tag warn" style="margin-right:12px">Watch</span>{warn}</p></div>
</div>
<img class="planimg fadein" src="/_blob/{plan}" alt="{planalt}" style="width:500px;height:620px">
</div>
<div class="foot"><p>{foot}</p><p>{n}</p></div>
<aside>{notes}</aside>
</section>
'''
    open(OUT+id+'.html','w').write(h)

# ---------- Naseem
A('naseem-a','06','Project 1 · IMKAN · Abu Dhabi','Naseem AlJurf',
 'A beachfront master community on the AlJurf coast, between Abu Dhabi and Dubai: villas and low-rise apartment buildings set in parks.',
 'ee7075dad4d5d31118c350ad3ceec76d','Aerial view of Naseem AlJurf with a canal running to the beach','62% 50%',
 [('Unit','1-bedroom apartment'),('Size range','807–1,141 sq ft'),('Indicative price','AED 1.20m (listing)'),('Payment plan','60% before keys, 40% on keys'),('Handover','December 2027'),('Availability','Release 2 on sale')],
 [('4978c5e742786d44c7dc1b0184dc205d','Naseem AlJurf apartment building among trees',331,'height:190px;object-fit:cover'),('94c75e22e6611690041965c86d27c83b','Naseem AlJurf living room interior',331,'height:190px;object-fit:cover')],
 'Images: IMKAN brochure. Price: market listing.', 'Naseem is the only project here with keys within a year. Release 1 sold out; Release 2 is on sale. The price is a listing price, not a developer offer; confirm the unit and price with IMKAN.',
 '<span class="tag solid">Best for</span>&nbsp; rent and hold')
B('naseem-b','07','Project 1 · Numbers','Naseem: paid off and rented within a year',
 [('Price','1.20m','AED 1,325 per sq ft'),('Fees on booking','24k','2% registration (est.)'),('Cash today','145k','10% + fees'),('Paid by keys','100%','December 2027')],
 [('b1',10,'10%'),('b2',50,'50% in 4 instalments, 2027'),('b3',40,'40% on keys')],
 'All payments end at handover. Nothing is owed after keys.',
 'Best use: rent and hold',
 'Rent from early 2028. Base case: about AED 72k a year, a 6.0% gross and 4.0% net yield.',
 'Selling at keys needs a 4.5% price rise just to cover fees and costs. The rental market at AlJurf is still small, so allow time to find tenants.',
 '8516b97c35716efc8a811ce5c6eef527','Floor plan of a one-bedroom apartment at Naseem AlJurf',
 'Yield: our base case, rent range AED 60k–84k. Net = after vacancy, management and service charges.',
 'Gross yield = annual rent divided by price. Net yield also deducts vacancy, management and service charges (estimated AED 15 per sq ft). Rent range: AED 60k conservative, 72k base, 84k optimistic.')

# ---------- Wilds
A('wilds-a','08','Project 2 · Aldar × Dubai Holding · Dubai','The Wilds Residences',
 'A nature-led residential district in South Dubai, next to Majan and Al Barari, built around a central park and landscaped streams.',
 '23d3119242e4ad437b6df543af66f11b','The Wilds Residences: terraced buildings above a lagoon pool','50% 50%',
 [('Unit','1-bedroom, 86.40 m²'),('Price (Aldar offer)','AED 1,673,700'),('Payment plan','50% before keys, 50% on keys'),('Handover','June 2030'),('Amenities','Central Park, The Nest, spa, gym, pools'),('Access','≈25 min to DXB and Dubai Mall')],
 [('d4a290ec77bcc60b34672f6bcca85f43','Landscaped stream between buildings at The Wilds',678,'height:190px;object-fit:cover')],
 'Images: Aldar brochure. Offer: Aldar, 9 Nov 2026.', 'Offer from Aldar dated 9 November 2026, subject to availability and not binding until the SPA. 740 homes, launched February 2026.',
 '<span class="tag solid">Best for</span>&nbsp; capital growth')
B('wilds-b','09','Project 2 · Numbers','The Wilds: low entry cost, half due at keys',
 [('Price','1.67m','AED 1,800 per sq ft'),('Fees on booking','4k','4% DLD waived; admin only'),('Cash today','172k','10% + admin fee'),('Paid by keys','100%','June 2030')],
 [('b1',10,'10%'),('b2',40,'40% in 8 instalments to 2029'),('b3',50,'50% on keys, Jun 2030')],
 'The 50% at handover is AED 836,850, paid in cash or with a mortgage.',
 'Best use: capital growth',
 'Break-even on a sale at keys needs only a 0.6% price rise. Base case (+4% a year): about AED 226k profit if sold at handover.',
 'Plan now for the AED 837k due at handover. Gross yield is lower, about 5.1%.',
 'ef08a6ca78464cb20c0127bd5744dab9','Floor plan of a one-bedroom apartment at The Wilds Residences',
 'Price, plan, fee waiver and 2% rebate: Aldar sales offer, 9 Nov 2026. Profit and yield: our base case.',
 'The low break-even comes from the promotion: no 4% DLD fee and a 2% rebate at handover. Profit at keys assumes 4% a year growth, 2% selling costs plus AED 5,000. In a flat market the result is a small loss of about AED 9k.')

# ---------- DT1
A('dt1-a','11','Project 3 · SAMANA · Dubai','SAMANA Downtown One',
 'A 20-storey residential tower in Jabal Ali Industrial 2, with access to Sheikh Zayed Road and the Metro Red Line. Studios, one- and two-bedroom smart homes.',
 '99000132b95591347daf252de60e31d2','SAMANA Downtown One tower lit at dusk','50% 40%',
 [('Unit offered','2-bedroom, unit 1605'),('Size','943.67 sq ft, 1 parking'),('Price (offer)','AED 1,549,000'),('Discount','15% off AED 1.82m list'),('Completion','December 2029'),('Plan','10% + 1% a month')],
 [('67861e1017d0d1f1b9ed61253da49f13','SAMANA Downtown One tower at street level',678,'height:190px;object-fit:cover;object-position:50% 65%')],
 'Images: SAMANA brochure. Offer: SO-563279, 11 Dec 2026.', 'The sales offer was valid for one day, so the 15% discount must be reconfirmed. Completion December 2029 per the factbook.',
 '<span class="tag solid">Best for</span>&nbsp; long-term hold')
B('dt1-b','12','Project 3 · Numbers','Downtown One: small payments over six years',
 [('Price','1.55m','AED 1,641 per sq ft'),('Fees on booking','66k','4% DLD + AED 4,200'),('Cash today','221k','10% + fees'),('Paid by keys','65%','December 2029')],
 [('b1',10,'10%'),('b2',55,'55% monthly to keys (1% + four 5%)'),('b3',35,'35% after keys')],
 'After keys: AED 542k over about three years, roughly AED 15.5k a month.',
 'Best use: long-term hold',
 'Low entry for a two-bedroom. Base case rent about AED 100k a year, a 6.5% gross yield.',
 'Rent covers only about half the payments after keys (54% gross, 39% net). You need a steady income of your own until late 2032.',
 '35ea67bab50d69bf6337589cd657bca7','Floor plan of two-bedroom unit 1605 at SAMANA Downtown One',
 'Offer: SAMANA SO-563279. Rent: our estimate, AED 85k–115k. Rent cover = rent ÷ payments due after keys.',
 'This corrects the earlier claim that rent covers most of the instalments. It does not: base-case rent of about AED 100k against about AED 186k a year of payments after keys. Rent is an estimate because there is no completed stock nearby to compare with yet.')

# ---------- SH2
A('sh2-a','13','Project 4 · SAMANA · Dubai','SAMANA South Haven 2',
 'A six-storey residential building in Dubai South, beside Al Maktoum International Airport, with studios, one- and two-bedroom homes.',
 '4ace08370fb23514cb1ad84eb14369ee','SAMANA South Haven 2 pool deck and building','30% 50%',
 [('Unit','Studio (from-price)'),('Price','from AED 644,000'),('Payment plan','15% + 1% a month (typical)'),('Handover','about late 2029 (est.)'),('Amenities','pools, rooftop gym, sauna'),('Also','co-working, outdoor cinema')],
 [('40da31d2c79b84ba725fb590f16f1637','South Haven 2 at night, aerial view',331,'height:190px;object-fit:cover'),('168cf2be8898561c2693ab57086b194a','South Haven 2 building in daylight',331,'height:190px;object-fit:cover')],
 'Images: SAMANA brochure. Price: launch “from” price.', 'The brochure has no price, plan or handover date: these are the launch “from” price and SAMANA’s usual plan. The brochure’s “8%+ returns” is a marketing claim; our base-case gross yield is about 6.5%.',
 '<span class="tag solid">Best for</span>&nbsp; rental yield, small budget')
B('sh2-b','14','Project 4 · Numbers','South Haven 2: smallest ticket, highest yield',
 [('Price','644k','≈AED 1,610 per sq ft'),('Fees on booking','30k','4% DLD + AED 4,200'),('Cash today','127k','15% + fees'),('Paid by keys','60%','about late 2029')],
 [('b1',15,'15%'),('b2',45,'45% to keys'),('b3',40,'40% after keys')],
 'After keys: AED 258k over about three years, roughly AED 6.4k a month.',
 'Best use: rent for yield',
 'Base case rent about AED 42k a year: 6.5% gross, 4.6% net. The lowest cash commitment of the four.',
 'Not a flip. Ready units in Dubai South sell well below off-plan prices, and a lot of new supply is coming. Rent covers about 54% of payments after keys.',
 'e5606c7a65d74e7991412535cc803a27','Floor plan of a one-bedroom apartment at SAMANA South Haven 2',
 'Price, plan, size (400 sq ft) and handover are estimates. Plan shown: one-bedroom type from the brochure.',
 'The studio size is assumed at 400 sq ft; the brochure plan shown is for a one-bedroom, for layout only. Confirm the unit, price and plan with SAMANA before presenting numbers as final.')
