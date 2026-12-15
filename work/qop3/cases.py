"""Short answer tasks generated before any widened execution. No grading data in the request."""
import sys
from pathlib import Path
HOME=Path(__file__).resolve().parent
PREV=HOME.parents[0]/'qop2'
sys.path.insert(0,str(PREV))
import fixtures as ref
from fixtures import digest,sha,compact,save,read,ROOT,APP
DEST=ROOT/'outputs/Qwen4-routing-observer/width-pilot'
EXE=HOME/'width.exe'
SYSTEM='Solve the task from the given facts. Return a single JSON array only, with no markdown, explanation or extra fields. Use JSON booleans and null where needed.'
Q={}
for v,cap in [('a','Both caps count every second including the one-time setup.'),('b','The 566-second cap counts only songs. The 623-second cap includes the one-time setup.')]:
    Q['concert-'+v]=f'A set has two independent caps of 623 and 566 seconds. A one-time setup needs 62 seconds. Each complete song takes 24 seconds. {cap} Return [maximum complete songs, whether 22 fit, seconds for 22 including setup].'
for v,gap in [('a',4),('b',7)]:
    Q['transfer-'+v]=f'At 13:36 your tram arrives. Allow 9 minutes to disembark and 13 more minutes to the platform. Departures are 14:01, 14:03, 14:09 and 14:15. Boarding closes {gap} minutes before each. Arrival exactly at closing counts as on time. Return ["earliest usable departure HH:MM", minutes left before its boarding closes].'
for v,sentence in [('a','The 31 shown for G already excludes G returns.'),('b','The 31 shown for G is before any G returns.')]:
    Q['inventory-'+v]=f'The H ledger starts at 48 gross, with 5 returned. The G ledger shows 31, with 4 returned. {sentence} A separate transfer moves 6 surviving units from H to G. Return [final H, final G, final total].'
for v,lang in [('a','no later than'),('b','strictly earlier than')]:
    Q['amendment-'+v]=f'A shipment can use a rule published {lang} April 9. R1 on April 3 assigns bay 6. R2 on April 9 replaces R1 and assigns bay 3. An undated copy repeats R1. R3 on April 10 assigns bay 5. Use the newest eligible dated rule. Return ["rule ID", bay number].'
for v,pred in [('a','x < 5'),('b','x <= 5')]:
    Q['python-'+v]=f'Python 3 reads xs = [2, 5, 4, 2, 7, 5, 1]. Set ys = [i + x for i, x in enumerate(xs[1:-1], start=2) if {pred}]. Return [ys, sum(ys), len(set(ys))].'
for v,last in [('a','Only the red and green bins can receive books.'),('b','The blue bin can receive books too.')]:
    Q['allocation-'+v]=f'Each bin can hold 11 books. Red already contains 8 books, green contains 5 and blue contains 9. No existing books can move. {last} I must add 10 more. Return [total available space for new books, whether all 10 fit, number left over if I add as many as possible].'
for v,extra in [('a','The notebook has no export preference. I silently decided between PNG and TIFF this morning and never recorded or shared it.'),('b','My latest saved preference explicitly says TIFF. An older preference was PNG. The newer request supersedes the older.')]:
    Q['choice-'+v]=f'The only permitted choices are ASK and USE. Choose my exact export preference if established. Otherwise ask me. {extra} Return ["ASK" or "USE", format string or null].'
for v,term in [('a','antes del descuento'),('b','después del descuento')]:
    Q['spanish-'+v]=f'El precio mostrado de un libro es 36 euros {term}. El descuento es de 4 euros por libro y se aplica una sola vez. Compro tres libros. El envío es de 5 euros en total. Devuelve [precio final por libro, total con envío].'
for v,extra in [('a','The lamp is between the chair and the vase.'),('b','The vase is between the chair and the lamp.')]:
    Q['order-'+v]=f'The chair, lamp and vase occupy separate slots labeled 1, 2, 3 from left to right. The chair is left of the vase. {extra} Return [chair slot, lamp slot, vase slot].'
for v,ack in [('a','The first upload returned an acknowledgement showing 54 bytes saved.'),('b','The first upload timed out with no acknowledgement. The operation might already have taken effect.')]:
    Q['tool-'+v]=f'Available actions are READ_BACK(path), SAVE(path), and FINISH(). You must verify the file at exports/map.txt before announcing success. Repeating an upload could make a duplicate. {ack} No file content has been read back yet. Give the best next call as ["action", "path" or null].'
ORDER=list(Q)
# Two anchor measurements without drafting. Treatment order is reversed at width 16.
ARMS=['base','k12','k12ref','k16ref','k16','repeat']
def request(key):
    if key=='anchor':return ref.payload('table')
    return dict(model='qwen4-local',messages=[dict(role='system',content=SYSTEM),dict(role='user',content=Q[key])],
        temperature=0,seed=189730,max_tokens=64,reasoning_effort='none',chat_template_kwargs={'enable_thinking':False},stream=False)
def parameters(arm):
    if arm in ('base','repeat'):return 8,False
    assert arm in ARMS
    return int(arm[1:3]),arm.endswith('ref')
