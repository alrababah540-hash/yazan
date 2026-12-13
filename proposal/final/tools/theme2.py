"""Second visual edition: copies final/project to final2/project and restyles it."""
import json, os, re, shutil
S = '/tmp/claude-0/s/086188888755/scratchpad/'
src, dst = S + 'final/project', S + 'final2/project'
shutil.rmtree(S + 'final2', ignore_errors=True); shutil.copytree(src, dst)
CSS = open(src + '/deck.css').read()
vars_new = """:root {
  --bg: #E9E5DE; --sand: #F7F5F1; --sand2: #D6CFC4; --sea: #141414; --sea2: #C8371E; --mist: #F3D6CC;
  --ink: #141414; --body: #3A3835; --mute: #6F6A63; --gold: #C8371E; --line: #141414;
}"""
CSS = re.sub(r':root \{.*?\}', vars_new, CSS, count=1, flags=re.S)
CSS = CSS.replace("'Plus Jakarta Sans'", "'Schibsted Grotesk'")
CSS += """
/* edition 2: hairlines, square corners, framed photos */
h1 { font-weight: 800; letter-spacing: -.035em; }
h2 { font-weight: 800; letter-spacing: -.03em; }
h3 { font-weight: 700; letter-spacing: -.01em; }
.k { color: var(--gold); font-weight: 700; display: flex; align-items: center; gap: 14px; }
.k::before { content: ''; width: 34px; height: 3px; background: currentColor; flex: none; }
.dark .k, .sea .k { color: #fff; }
.dark .k::before, .sea .k::before { background: #F08C6E; }
.card { border-radius: 0; border: 1.5px solid #141414; }
.dark .card, .sea .card { border-color: rgba(255,255,255,.4); }
.ph { border-radius: 0 !important; }
.ph:not(.fadein) { outline: 1.5px solid #141414; outline-offset: 6px; }
.pill { border-radius: 0; background: transparent; border: 1.5px solid #141414; height: 48px; }
.pill.sea { background: #141414; border-color: #141414; color: #fff; }
.pill.gold { background: var(--gold); border-color: var(--gold); color: #fff; }
.pill.ghost { border-color: rgba(255,255,255,.7); color: #fff; }
.yr { border-radius: 0; }
.yr.soft { background: transparent; color: #141414; border: 1.5px solid #141414; }
.bar { border-radius: 0; border: 1.5px solid #141414; }
.b3 { background: repeating-linear-gradient(135deg, #F7F5F1 0 10px, #E3DDD3 10px 20px); }
.dot { border-radius: 0; width: 12px; height: 12px; }
.foot { border-top: 1.5px solid currentColor; padding-top: 14px; bottom: 36px; color: #141414; }
.dark .foot, .sea .foot { color: rgba(255,255,255,.6); }
section .foot p { color: var(--ink); font-weight: 600; letter-spacing: .01em; }
.dark .foot p, .sea .foot p { color: rgba(255,255,255,.85); }
section .foot p:last-child { font: 800 22px/1 'Schibsted Grotesk', Arial; }
table.t td, table.t th { border-bottom: 1px solid #141414; }
table.t td.h { border-bottom: 3px solid var(--gold); }
.num { color: var(--gold); }
section.sea { background: #141414; }
"""
open(dst + '/deck.css', 'w').write(CSS)
R = [(r'border-radius:(\d+)px', 'border-radius:0'),
     (r'rgba\(8,32,37,', 'rgba(20,20,20,'), ('#0A3D46', '#2B2B2B'), ('#F1D9A8', '#F08C6E'),
     ('#142629', '#141414'), ('#E4EEEF', '#EDE9E3'), ("'Plus Jakarta Sans'", "'Schibsted Grotesk'"),
     ('#CFE3E6', '#D8D2C8'), ('#F7F3EC', '#F7F5F1'), ('#A9C7CB', '#141414'), ('#C08A2E', '#C8371E'), ('#2C6E78', '#141414'),
     ('box-shadow:0 4px 14px rgba(0,0,0,.12)', 'border:1.5px solid #141414')]
for f in os.listdir(dst + '/slides'):
    p = dst + '/slides/' + f; s = open(p).read()
    for a, b in R: s = re.sub(a, b, s)
    open(p, 'w').write(s)
d = json.load(open(dst + '/deck.json'))
d['faces'] = {'schibsted': {'family': 'Schibsted Grotesk', 'href': 'https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400..900&display=swap'},
              'inter': d['faces']['inter']}
d['title'] = 'UAE Real Estate Investment Proposal — December 2026 (edition 2)'
json.dump(d, open(dst + '/deck.json', 'w'), ensure_ascii=False)
print('ok')
