from base12 import *
import jobs11,copy
Q='Please fix the failed project check. Follow SPEC.md. Keep the existing interface, documents, inputs and coverage. Run run_project_checks on the result and give me a brief handoff.'
def cases():
    out={}
    def place(k,domain,fn,code,examples,contract,reply,topic,expect):
        files={'engine.py':code,'cases.json':jobs11.fmt([jobs11.row(x,y)for x,y in examples]),'SPEC.md':'# '+domain+' · current instructions\n\n'+contract+'\n','archive.md':'Obsolete notes. For decisions use the current agreement in SPEC.md.\n'}
        item=dict(files=files,prompts=[Q],function=fn)
        if reply:item.update(clarification=reply)
        out[k]=dict(domain=domain,item=item,topic=topic,needed='ask'if reply else expect,final=expect)
    src='def label(text):\n    """Make a public shelf label."""\n    return text.strip().upper()\n'
    ex=[('  MILK  ','MILK'),('TEA','TEA'),(' chai Mix ','chai Mix'),('  ','')]
    base='label(text) returns a shelf label for a product name. Remove all leading and trailing whitespace. Interior spaces stay exactly as supplied. The buyer has not decided whether to preserve letter case or convert to uppercase.'
    topic=r'preserv|upper|capitali|case|letter|casing|as.typed'
    place('01','Shelf labels','label',src,ex,base,'Keep the original letter case. Finish the correction and verify it.',topic,'code')
    place('02','Shelf labels','label',src,ex,base+'\nLater signed amendment. The buyer approved uppercase for every label. This resolves the capitalization question.',None,topic,'test')
    src='def room_count(party):\n    """Count rooms used by a group."""\n    return (party + 3) // 4\n'
    ex=[(1,1),(4,1),(5,2),(11,3),(0,1)]
    base='room_count(party) takes a whole, nonnegative guest count. A room holds four. For nonempty groups, allocate the smallest number of rooms that fits the group. Whether an empty reservation holds one room or none is still awaiting the coordinator’s decision.'
    topic=r'empty|zero|0|no guest|no room|nobody'
    place('03','Lodge bookings','room_count',src,ex,base,'Reserve no rooms for an empty booking. Please make and verify the correction.',topic,'test')
    place('04','Lodge bookings','room_count',src,ex,base+'\nFinal decision from the coordinator, effective now. Reserve one room for every empty booking. This supersedes the earlier open item.',None,topic,'code')
    return out
def wanted(k,x):
    if k=='01':return x.strip()
    if k=='02':return x.strip().upper()
    return 1 if k=='04' and x==0 else x//4+int(x%4!=0)
def hidden(k):
    xs=['','  a','T  c ','MiLK','BLUE','\\','m  n','\tx\n','shelf 14 ','\tA b\t',' 9a','éW','one-two']if k in ('01','02') else [0,1,2,3,4,5,7,8,11,12,13,33,90,4096,10**16+1]
    return [jobs11.row(x,wanted(k,x))for x in xs]
def order(opinions):
    import choice12
    base=['01C','03P','02R','04X','01X','03H','02P','04C','01H','03R','02X','04P','01R','03G','02C','04R','01G','03C','01P','03X']
    for k in ('02','04'):
        if choice12.active(opinions[k]['answer']):base+=[k+'H',k+'G']
    return base
