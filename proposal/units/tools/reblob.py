import json, os, glob, sys
M = {'1d0e7f31e9ea201ef60191ca1a742a78':'76d8e8ee188ad5cf5e33f71f84a174bf','2c92a5b52d8f2f1c87813563691064b8':'da42fcb31f626c645f9d48ada353f12c',
'86219241df245256f8830025cef49224':'3f3fcea0b15f1b2431f0e6a1d92e04c2','acf419257fd94e60d3dc01b156c8499b':'f19791783fd20575d482283e7696536d',
'd0a1cea666f3ebeeb55c9f55f26068c7':'7b491357ac28309fa04009b52fc252e2'}
P = 'final/project_units/'
for f in glob.glob(P+'slides/*.html')+[P+'deck.css']:
    t = open(f).read()
    for a,b in M.items(): t = t.replace(a,b)
    open(f,'w').write(t)
d = json.load(open(P+'deck.json')); d['createdOnFiles']['at']='2026-12-14T05:46:36Z'
json.dump(d, open(P+'deck.json','w'), ensure_ascii=False)
bm = json.load(open('blobmap.json'))
for a,b in M.items(): bm[b]=bm[a]
json.dump(bm, open('blobmap.json','w'))
