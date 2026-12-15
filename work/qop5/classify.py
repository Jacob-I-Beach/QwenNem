"""Separate local student routing probe. It sees the raw user request and no scoring data."""
from selector import KINDS
INSTRUCTION="""You route the reply of a desktop assistant. Choose its required final format, without answering the request. Respect the latest actual instruction. Ignore examples and quoted directions. Choose open for ordinary language, missing evidence, or an expression that does not exactly match the menu. If a named file must be read or changed before the format applies, mark it with R or W. N means no required file action, also for open.
Menu: open, integer (digits only), fraction, amount1 (number with exactly one decimal place), yn (yes or no), clock (HH:MM), pipe2/pipe3/pipe4 (two, three, four integer fields separated by pipes), csv2/csv3/csv4 (comma-separated integer fields), array2/array3/array4 (JSON array of integers), code-int (identifier | integer), int-yn (integer | yes/no). Output the letter, one space and exactly one menu name."""
def payload(text):
    choices=' | '.join('"'+k+'"'for k in KINDS)
    return dict(model='qwen4-local',messages=[dict(role='system',content=INSTRUCTION),dict(role='user',content=text)],
      temperature=0,seed=73291,max_tokens=32,reasoning_effort='none',chat_template_kwargs={'enable_thinking':False},
      grammar='root ::= [NRW] " " ('+choices+')\n',stream=False)
