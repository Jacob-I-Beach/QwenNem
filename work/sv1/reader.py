"""Reader candidate. Scope is plain configuration JSON and rectangular data tables."""
from collections import Counter
from html.parser import HTMLParser
import json, re

class SimpleTables(HTMLParser):
    def __init__(self,raw):
        super().__init__(convert_charrefs=True)
        self.tables=[];self.table=None;self.cell=None;self.row=None;self.ok=True
        self.feed(raw);self.close()
    def handle_starttag(self,tag,attrs):
        if tag=='table':
            if self.table is not None:self.ok=False
            self.table=[]
        elif tag=='tr' and self.table is not None:self.row=[]
        elif tag in ('td','th') and self.row is not None:
            if any(k in ('colspan','rowspan') and v!='1' for k,v in attrs):self.ok=False
            self.cell=[tag,'']
    def handle_data(self,value):
        if self.cell is not None:self.cell[1]+=value
    def handle_endtag(self,tag):
        if tag in ('th','td') and self.cell is not None:
            self.cell[1]=' '.join(self.cell[1].split())
            self.row.append(self.cell);self.cell=None
        elif tag=='tr' and self.row is not None:
            self.table.append(self.row);self.row=None
        elif tag=='table' and self.table is not None:
            self.tables.append(self.table);self.table=None
    def records(self):
        if not self.ok or self.table is not None or self.row is not None:raise ValueError("Complex table")
        for n,t in enumerate(self.tables,1):
            if len(t)<2 or any(k!='th' for k,v in t[0]):raise ValueError("Missing header")
            keys=[v for k,v in t[0]]
            if not all(keys) or len(set(keys))!=len(keys):raise ValueError("Ambiguous header")
            for index,row in enumerate(t[1:],1):
                if len(row)!=len(keys) or any(k!='td' for k,v in row[1:]):raise ValueError("Misaligned row")
                yield f'table {n}, row {index} | '+' | '.join(k+' = '+v for k,(_,v) in zip(keys,row))

def config_rows(data):
    # Restrict projection to named config fields. No model name, lookup answer, or recommendation.
    if not isinstance(data,dict):raise ValueError("Object expected")
    key='text_config' if isinstance(data.get('text_config'),dict) else ''
    t=data[key] if key else data
    for k in ('model_type','architectures'):
        if k in data:yield k+' = '+json.dumps(data[k],ensure_ascii=False)
    for k in ('audio_config','vision_config'):
        if k in data:
            v=data[k]
            yield k+' = '+('object present' if isinstance(v,dict) and v else json.dumps(v))
        else:yield k+' = field absent'
    prefix=key+'.' if key else ''
    for k in ('max_position_embeddings','num_hidden_layers','sliding_window'):
        if k in t:yield prefix+k+' = '+json.dumps(t[k])
    if 'layer_types' in t:
        a=t['layer_types']
        if not isinstance(a,list) or not a or not all(isinstance(x,str) for x in a):raise ValueError("Invalid layer array")
        if 'num_hidden_layers' in t and t['num_hidden_layers']!=len(a):raise ValueError("Incomplete layer array")
        yield prefix+'layer_types, count over all '+str(len(a))+' entries = '+json.dumps(dict(Counter(a)),sort_keys=True)

def structured(raw,typ):
    if typ=='text/html':
        rows=list(SimpleTables(raw).records())
    else:
        rows=list(config_rows(json.loads(raw)))
    if not rows or sum(len(x) for x in rows)>3000:raise ValueError("No compact representation")
    return rows
