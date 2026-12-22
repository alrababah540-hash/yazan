import sys;sys.path.insert(0,'.')
from marks2 import *
from comp import svg
C=[None,('#B4512F','#7A2F1A'),('#1238C9','#111'),('#0B1B33','#5b9bc0'),('#12382B',),('#5A0F24','#e58f8a','#1d0410'),('#241537','#9b93b5'),('#2A1510',),('#232528',),('#5A5B2C','#c25a2a')]
only=[int(x) for x in sys.argv[2].split(',')]
o=''.join(f'<div style="display:inline-flex;width:800px;height:330px;align-items:center;justify-content:space-around;border:1px solid #eee;box-sizing:border-box">{svg(full(n),C[n],w=470 if n not in(4,2,6) else 330)}{svg(mark(n),C[n],h=200) if n!=8 else svg(mark(n),C[n],w=230)}{svg(small(n),C[n],h=32)}</div>' for n in only)
open(sys.argv[1],'w').write('<body style="margin:0;font-size:0">'+o)
