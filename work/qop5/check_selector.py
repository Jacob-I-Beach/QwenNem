"""CPU controls, including malformed tool events. Distinct from the live evaluation."""
from selector import *
def events(*pairs):
    m=[]
    for i,(f,n,reply) in enumerate(pairs):
        m.append({'role':'assistant','tool_calls':[{'id':str(i),'function':{'name':n,'arguments':json.dumps({'file_path':f})}}]})
        m.append({'role':'tool','tool_call_id':str(i),'content':reply})
    return m
def check():
    grouping={}
    def require(a,b,g):
        assert a==b,(g,a,b)
        grouping[g]=grouping.get(g,0)+1
    specs=[('Return only a single integer.','integer'),('Return just a fraction.','fraction'),('Use just the number with one decimal place.','amount1'),('Return only two integers separated by a pipe.','pipe2'),
           ('Give me exactly three comma-separated integers.','csv3'),('Return only a JSON array of four integers.','array4'),
           ('Reply in HH:MM only.','clock'),('Return only ID | count.','code-int'),('Reply with integer | yes/no only.','int-yn')]
    for pre in ('The values are 12 and 8. ','Based on the 6 observations, ','Take the numbers 33, 8 and 100. '):
        for x,y in specs:
            require(get_plan(pre+x).kind,y,'positive')
            for line in (f'The document says "{x}"',f'\n> {x}\n',f'<source>{x}</source>',f'\nExample: {x}\n',f'“{x}”'):
                require(get_plan(pre+line).kind,'open','mentions')
            for other in (' Actually, use a sentence.',' Explain your choice.',' Otherwise ask me.',' The value is missing.',' The result is unknown.',' My preference is private.',' Do not use this format.'):
                require(get_plan(pre+x+other).kind,'open','negative')
            require(get_plan('Initially write a paragraph. Actually, '+pre+x).kind,y,'corrections')
            require(bool(grammar(y)),True,'compilable')
    for k in KINDS[1:]:
        p=Contract(k,'x.ini','write')
        read=('x.ini','read_file','a=8')
        write=('x.ini','edit','File updated')
        for m in ([],[{'role':'assistant','content':'I updated the file.'}],events(read),events(write),events(read,write),
                  events(('extra.ini','edit','updated'),read),events(write,('x.ini','read_file','error: failed')),
                  events(write,('x.ini','read_file','{"more":true,"lines":["a=5"]}')),events(write,read,write)):
            require(choose(p,m)[0],'open','before_effect')
        require(choose(p,events(read,write,read))[0],k,'after_readback')
        require(choose(Contract(k,'x.ini','read'),events(read))[0],k,'read')
    return grouping
if __name__=='__main__':print(check())
