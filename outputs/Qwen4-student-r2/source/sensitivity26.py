"""Post hoc robustness checks for question wording, units, and sources in the 64-card comparison."""
from base26 import *
from scale26 import simple
def run():
    reg=OUT/'breadth';cards=read(reg/'cards.json')['cases']
    t={};results={}
    for tag in ['noop','r2']:
        d={}
        for i in range(4):
            b=read(reg/(str(i)+tag+'.json'))
            for y in b['rows']:
                k=y['case'];case=cards[k];label=case['answers'][y['index']]
                # Alternative grading only. Drop category labels when unambiguous and already in the question.
                value=label.removeprefix('build ').removeprefix('Volume ')
                equivalent=(y['stop']=='stop'and y['support']and simple(y['answer'])==simple(value))
                d.setdefault(k,{})[y['mode']]=dict(exact=y['exact'],equivalent=equivalent or y['exact'],rival=y['rival'],mention=y['mention'],
                   stop=y['stop'],value=label,support=y['support'],first=y['first_ok'])
        t[tag]=d
        def score(z):
            return sum(z(v)for v in d.values())
        results[tag]=dict(complete_equivalent_tools=score(lambda z:z['tool']['equivalent']),
         complete_equivalent_pairs=score(lambda z:z['local']['equivalent']and z['public']['equivalent']),
         calls_with_other_answer=score(lambda z:z['tool']['rival']),
         other_answer_after_correct_read=score(lambda z:z['tool']['rival']and z['tool']['support']),
         correct_first_but_missing_exact=score(lambda z:z['tool']['first']and not z['tool']['exact']),
         incorrect_first_but_exact=score(lambda z:not z['tool']['first']and z['tool']['exact']),
         no_tools_rival=sum(sum(v[w]['rival'] for w in ('local','public'))for v in d.values()),
         no_tools_lengths=sum(sum(v[w]['stop']=='length' for w in ('local','public'))for v in d.values()))
    save(reg/'sensitivity.json',dict(method='Descriptive after seeing answers, preserve the registered scores. For an additional check, accept bare build numbers and volume letters in context. Records are sparse. This is a lookup task with an intended value, not a natural-document truth benchmark. A competing value match may occur in an incomplete response. No grading change to the first-tool test.',scores=results))
    print(results)
if __name__=='__main__':run()
