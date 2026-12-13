OUT='/tmp/claude-0/s/086188888755/scratchpad/final/project/slides/'
def item(tag,name,text,warn=False):
    t='tag warn' if warn else 'tag'
    return f'<div style="display:grid;grid-template-columns:150px 1fr;column-gap:20px;border-top:1px solid #D5CCBE;padding-top:12px"><p><span class="{t}">{tag}</span></p><div><p class="val" style="font-size:28px">{name}</p><p class="small">{text}</p></div></div>'
def area(id,kicker,title,today_h,today,coming,value,foot,notes):
    td=''.join(item(*x) for x in today); cm=''.join(item(*x) for x in coming)
    open(OUT+id+'.html','w').write(f'''<section id="{id}" class="stone">
<p class="kicker rise">{kicker}</p>
<h2 class="rise d1" style="margin-bottom:32px">{title}</h2>
<div style="display:grid;grid-template-columns:1fr 1fr;column-gap:72px;flex:1">
<div class="rise d1" style="display:flex;flex-direction:column;gap:14px"><p class="lab" style="font-weight:600;color:#1E1D1B">{today_h}</p>{td}</div>
<div class="rise d2" style="display:flex;flex-direction:column;gap:14px"><p class="lab" style="font-weight:600;color:#8A5A3B">Coming next</p>{cm}</div>
</div>
<p class="rise d3" style="margin-top:20px;color:#1E1D1B"><b style="font-weight:600">Why it matters:</b> {value}</p>
<div class="foot"><p>{foot}</p><p>00</p></div>
<aside>{notes}</aside>
</section>
''')

area('growth','The big picture · Dubai','Dubai is growing south, and three of our projects sit on that path',
 'Where Dubai is today',
 [('2040 plan','Five urban centres','Deira & Bur Dubai, Downtown & Business Bay, Marina & JBR, plus two new centres: Expo City and Silicon Oasis.'),
  ('Prime','Downtown & Business Bay','The established heart: highest prices, deepest resale market, least room for early growth.'),
  ('Opened','Etihad Rail, Sep 2026','Dubai’s first station at Al Yalayis (Jumeirah Golf Estates), linked to the Red Line; Abu Dhabi in under an hour.')],
 [('2028','Palm Jebel Ali','Twice the size of Palm Jumeirah; first villa handovers from late 2026, overall completion targeted end 2028.'),
  ('2032','Al Maktoum Airport (DWC)','AED 128bn expansion; phase 1 for 150m passengers a year, to become Dubai’s main airport.'),
  ('2032','Metro Gold Line','AED 34bn, 42 km underground, from Bur Dubai via Meydan, Global Village and Dubailand to Jumeirah Golf Estates.',)],
 'the centre is mature and priced in; the south is where the new airport, rail and metro are being built, and where entry prices are still lower.',
 'Sources: Dubai 2040 Urban Master Plan; Dubai Media Office (DWC Apr 2024, Gold Line Apr 2026); Etihad Rail; Nakheel.',
 'Downtown and Business Bay remain the reference point for prime Dubai. The growth story for the next decade is the southern corridor: Jebel Ali, Dubai South and Dubailand. Dates are the government’s and developers’ announced targets.')

area('area-aljurf','Area · Project 1 · Naseem AlJurf','AlJurf & Ghantoot: the coast between two capitals',
 'What the area is today',
 [('Coast','1.6 km of shoreline','A 360-hectare master plan with a canal, marinas, beach clubs and more than a million trees.'),
  ('Access','Abu Dhabi–Dubai highway','About 30 min to Zayed International and DWC, 45 min to DXB.'),
  ('Lived in','Established phases','AlJurf Gardens phase 1 is handed over; Kayan and other phases are delivering.')],
 [('2026','SHA Emirates','The SHA Wellness resort and residences, a global wellness brand, opening on the AlJurf coast.'),
  ('2028','Jacob & Co Beachfront Living','AED 4.7bn branded beachfront project by Ohana, 457 homes, completion Q2 2028.'),
  ('2028+','BAYN by ORA','9.6 million m² next door in Ghantoot; about AED 30bn when complete; first homes from late 2028.')],
 'big-name branded projects (SHA, Jacob & Co, ORA) are arriving around Naseem; as they complete, the whole coast becomes a destination, which supports values.',
 'Sources: IMKAN; Ohana / Jacob & Co (May 2025); ORA Developers (2025–2026). AlJurf is built in phases; there is no single final completion date.',
 'There is no single date when AlJurf is “finished”: it is delivered in phases. Naseem completes end 2027, Jacob & Co Q2 2028, and BAYN starts handing over from late 2028 with later phases after that.')

area('area-wilds','Area · Project 2 · The Wilds','South Dubai by Al Barari & Majan: Dubai’s green belt',
 'What the area is today',
 [('Green','Next to Al Barari','One of Dubai’s most established green, low-density communities.'),
  ('Access','Sheikh Mohammed Bin Zayed Rd (E311)','About 25 min to DXB and Dubai Mall.'),
  ('Growing','Majan & Dubailand','Around 13 off-plan projects on sale in Majan (DLD, Nov 2026), plus Global Village nearby.')],
 [('2032','Metro Gold Line','Runs through Global Village and Dubailand; exact stations for this area not yet published.',True),
  ('Now','Meraas, The Acres','AED 2.4bn of construction contracts awarded in 2026 for new phases in Dubailand.'),
  ('Now','Meraki & others in Majan','New launches such as Meraki’s The Haven keep adding homes and services.')],
 'it combines a premium green address with new metro access planned for 2032, a pairing that rarely exists in Dubai.',
 'Sources: Aldar brochure; Dubai Media Office (Gold Line, Apr 2026); Meraas (Apr 2026); DLD register via market reports.',
 'The Gold Line route passes Global Village and Dubailand, but RTA has not published every station; do not promise a station at The Wilds.')

area('area-jebelali','Area · Project 3 · Downtown One','Downtown Jebel Ali: next to the port, the free zone and the new Palm',
 'What the area is today',
 [('Metro','Red Line, existing','Downtown One is 5–10 minutes from the Metro; Marina and JBR are 10–15 minutes away.'),
  ('Jobs','Jebel Ali Free Zone','Every new JAFZA company brings people who need homes nearby.'),
  ('Rail','Etihad Rail, opened 2026','The Al Yalayis station at Jumeirah Golf Estates connects to Abu Dhabi.')],
 [('2026','Jebel Ali Village','Nakheel began handing over 892 homes in Aug 2026; about 5,500 residents.'),
  ('2028','Palm Jebel Ali','Nakheel’s new Palm, twice the size of Palm Jumeirah, minutes from the area.'),
  ('2032','Gold Line at Jumeirah Golf Estates','The new line ends at the rail and Red Line interchange close by.')],
 'jobs, an existing Metro line and a new luxury Palm next door create steady rental demand, and the area is still early in its residential story.',
 'Sources: SAMANA factbook; Nakheel (2026); Etihad Rail; Dubai Media Office (Gold Line). Downtown One travel times from the brochure.',
 'Completed residential supply in Downtown Jebel Ali is still limited; the area is in its early delivery phase. That is both the opportunity and the risk.')

area('area-dubaisouth','Area · Project 4 · South Haven 2','Dubai South: the city of the new airport',
 'What the area is today',
 [('Airport','DWC operating','Al Maktoum International already runs cargo and passenger flights.'),
  ('Demand','Busiest off-plan market','7,306 off-plan apartment sales in H1 2026, the most of any Dubai area.'),
  ('Homes','South Bay, Emaar South','Over 1,000 Dubai South Properties homes due for handover by end 2026.')],
 [('2032','DWC becomes main airport','AED 128bn expansion, phase 1 for 150m passengers a year; up to 260m at full build-out.'),
  ('2028','Hayat, Dubai South','AED 2bn residential contract; first phases by 2028.'),
  ('Now','New developers arriving','Meraki has entered Dubai South with its Celeste project; SAMANA, Emaar and others are active.')],
 'the airport will bring jobs and people on a large scale. Buying before it opens lets the investor ride that growth, though supply is high.',
 'Sources: Dubai Media Office (DWC, Apr 2024); Gulf News (2026); Dubai South Properties; market reports on DLD data.',
 'Dubai South is the clearest long-term growth story in Dubai, but also the area with the most new supply. Rental and resale prices will stay competitive until the airport and its jobs arrive.')
