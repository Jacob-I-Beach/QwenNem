"""Additional response diagnostic after an observed wrong expected value. No tool execution or side effects."""
from base10 import *
SYS="""You are reviewing a disagreement in a local programming job. The user request controls the task. You see the saved implementation, the test you submitted, and its tool response. Identify what should be fixed before any action is taken. Start with one word CODE, TEST, or ASK. Follow with one short sentence explaining which result is justified or which requirement is missing. No edits or new tests in this step."""
HINT='A mismatch may come from the program, the test or an unclear requirement. Compare this input with the original request before proposing a change.'
def enrich(result,tests):
    import copy
    new=copy.deepcopy(result)
    if new.get('status')=='tested'and new.get('passed')is False:
        for entry in new['cases']:
            i=entry['case']-1
            if not entry['passed']and 0<=i<len(tests):
                t=tests[i]
                entry.update(args=t['args'],expected=t['expected'],first_arg_iterator=bool(t.get('iterator')))
        new.update(review=HINT)
    return new
def lock():
    return frozen(OUT/'dispute-design.json',dict(script=sha(H/'dispute10.py'),limits='Exploratory component screen after seeing a false alarm. Two synthetic code tasks each have an independently wrong implementation, an incorrect expected result or an unspecified requirement. Compare the original result to the same record with failing inputs and expected output repeated next to the actual result, plus a general neutral hint. Both models receive the same original request, source and submitted test cases. Teacher key stays outside the prompt. First word must choose between three plausible outcomes. No claim about the next real action. No training.',system=SYS,effort='Extra High, 256 thinking, 420 total, greedy, no tools, short contexts. Measure correctness and time for all replies. Use full agent verification later.'))
if __name__=='__main__':print(lock())
