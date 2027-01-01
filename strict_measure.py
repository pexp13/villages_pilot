"""Contagion with the measure closer to hand labels: positive words, thanks ignored. Writes labeling/strict_measure.csv."""
import re

import pandas as pd
from replicate import *
rows=[]
def run(tag,p,ag,vend):
    p=p.copy(); p['vendor']=p.x.map(ag['vendor']); d=p[p.vendor.isin(vend)&(p.x!='Claude 3 Opus')].copy()
    d['new']=[float(bool(re.match(NEW[v],x))) for v,x in zip(d.vendor,d.x)]
    for lab,y,a in (('thanks or positive word','b','a'),('positive word only','b_pos','a_pos')):
        rows.append({'data':tag,'measure':lab,**contrast(d,y,a,['x_day','y'])})
m,ma=prepare(Path('data/2982fb53')); run('main from July (first analysis)',reply_pairs(m),ma,list(NEW))
o,oa=prepare(Path('data/2982fb53_all/open-chat-village')); run('open chat (replication)',reply_pairs(o),oa,['OpenAI','Google'])
r=pd.DataFrame(rows).round(3); r.to_csv('labeling/strict_measure.csv',index=False); print(r.to_string())
