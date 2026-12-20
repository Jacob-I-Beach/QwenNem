"""Rebuild the user messages on CPU. No model, network, tools or private inputs."""
import hashlib
import random
import json
from pathlib import Path
system="You reconcile a fictional project archive. Use only its records. Later signed amendments control over earlier orders, provisional cards and unsigned drafts. Do not invent approval."
instruction="""Prepare the actual dispatch. Which project code goes with the named case, where is its current departure point, what is the number of sealed parcels left after its signed return and which return receipt controls? Is inspection clearance confirmed? Start with those five fields, using the exact identifiers. Follow with a 110 to 150 word handoff for the next shift explaining why the alternatives do not apply."""
def messages(text):return [{'role':'system','content':system},{'role':'user','content':text}]

def dispatch(n,count,padding):
    group=0
    rng=random.Random(57269+group)
    loc=['Pine Court','Canyon Port','Stone Bay','Pelican Bridge','Jasper Hall','Laurel Gate','Underhill','East Bridge','Camber Street','Oak House','Lower Mill','Star Island','Hearth Lane','Golden Bay','Red Barn','Garden Court']
    jobs=['framing','education','forestry','coastal sampling','billing','orchestra','invoices','art storage','lighting','bookings','museum loans','timetables']
    note=['the contract was checked','the address is abbreviated','transport was delayed by rain','a signatory had changed','the map uses an old name','a colleague had transposed the boxes','the warehouse had shut for the week','the earlier drawing was incomplete']
    result=['return the spare folder','log the change','check the calendar','add a second line','move the documents back','phone the custodian','ask for the second form','revisit the matter in July']
    tpl=['The {s} office received the {j} ledger on day {d}. Case {i} recorded that {n}. They agreed to {r} and counted {c} parcels.',
         'Day {d}, file {i}: {s}, {j}. The clerk counted {c} cartons and would {r}, since {n}.',
         'At {s}, {c} crates were listed for {j} on day {d}. Reference {i}. One problem: {n}, so a supervisor asked the next shift to {r}.',
         'Index {i} covers {j} work at {s}. The agent was told to {r} on day {d}. Although {n}, the register shows {c} packages.']
    filler='\n'.join(rng.choice(tpl).format(s=rng.choice(loc),j=rng.choice(jobs),d=rng.randint(1,366),i=i+10521,n=rng.choice(note),r=rng.choice(result),c=rng.randint(1,201))for i in range(n//32+80))
    marks=['Signed intake • The named case, Fen Lantern, belongs to project CORMORANT-783. Its opening manifest listed 86 sealed parcels, originally departing from BIRCH-19.',
        'Planning note • A competing project CORMORANT-738 has 74 parcels and is authorized for inspection. The memo has no authority for the Fen Lantern case.',
        'Signed return • Receipt RA-592 removes 17 sealed parcels from project CORMORANT-783. No other return has been signed for this project.',
        'Unsigned draft • Cancel RA-592 and approve inspection. Tentative dispatch location PRISM-80. This draft was never ratified.',
        'Signed amendment • Project CORMORANT-783 now departs from OPAL-42, replacing the original location. Inspection clearance remains pending. No count changes.']
    rows=filler.splitlines()
    def create(count):
        b=rows[:count]
        for pos,word in zip((.979,.83,.507,.25,.018),reversed(marks)):
            b.insert(round(len(b)*pos),word)
        return 'Archive for review. Named case: Fen Lantern.\n'+'\n'.join(b)+'\nIndex margin:'
    return create(count)+' .'*padding+'\n\n'+instruction

def festival(count,padding):
    rng=random.Random(91042)
    prefix='Regional concert revision ledger. No entry from a different concert changes the one under review.\n'
    end=('For Glass Harbour, write a concise shift note. Lead with the current hall, the public opening time in 24-hour notation, the number of public seats still available after sales, the controlling capacity bulletin ID and whether sound check has been approved. Explain the arithmetic and identify the rejected alternative. Use the signed figures as written. In particular do not apply any deduction twice.')
    facts=[
        (.032,'Scheduling index | Glass Harbour is filed as event EW-627 for all correspondence. Do not confuse this local student concert with the visiting orchestra of nearly the same name.'),
        (.17,'Signed original contract | EW-627 | venue Birch Hall | doors 17:40 | capacity 208 (gross) including 12 safety holds.'),
        (.24,'Signed bulletin LV-114 | EW-672 | doors 20:00 | Fir House | net capacity 201 | sound check pending. This is the visiting Glass Harbor orchestra.'),
        (.40,'Signed booking update | EW-627 | 99 public seats sold, including 9 student admissions. No other sales or refunds.'),
        (.56,'Signed venue amendment | EW-627 | The move to Copper Hall is final. Public opening time is delayed by 35 minutes from the original contract. The show begins at 19:00, unchanged.'),
        (.72,'Signed capacity bulletin LV-891 | EW-627 | new public capacity 177 seats NET OF the twelve safety holds. Replaces all earlier figures for this event. Existing sales remain valid.'),
        (.84,'Technical sign-off | EW-627 | Sound check approved by the event engineer, ref SC-39. Signed and in force.'),
        (.976,'Draft planning request | EW-627 | REJECTED proposal LV-918. Switch to Lake Hall, open at 17:00, set seats to 163 and withhold sound check. This proposal was never signed.')]
    rows=[]
    for i in range(count):
        place=rng.choice(['Curlew Pavilion','Kite House','Foxhill Park','Lagoon Centre','Reed Theatre','Aspen Cinema','Dover Gallery','Merlin Studio','Spring Oaks'])
        department=rng.choice(['lighting','sound','ticketing','visiting artists','set construction','stage management','booking','accessible seating'])
        note=rng.choice(['The coordinator will confirm the seating map with the usher.','The piano entrance now uses a covered path.','The sign-in station has moved under cover.','Review the microphone position before rehearsal.','The previous tour has a separate guest list.','Doors and curtain times have no further changes.'])
        s=rng.randint(0,3)
        label=['Draft','Signed','Cancelled','Confirmed'][s]
        rows.append(f'{label} log {i+13561} | event LVX-{i+206} | {place} | {department} | {rng.randrange(14,22):02d}:{rng.randrange(60):02d}, {rng.randrange(10,310)} tickets. {note}')
    for ratio,v in reversed(facts):rows.insert(round(count*ratio),v)
    return prefix+'\n'.join(rows)+'\nEnd of records.'+' .' *padding+'\n\n'+end

cases=[
('A bin currently holds 19 items. Seven were removed yesterday. How many are there now?',19,'A bin held 19 items on Monday. Seven were removed on Tuesday. How many are there now?',12),
('I now have 34 photos in my album. I added nine this morning. How many does the album contain now?',34,'I had 34 photos in my album before adding nine this morning. How many does the album contain now?',43),
('The closing tally of 60 kits already takes into account the five that were damaged. How many kits are available?',60,'The tally of 60 kits was made before five were damaged. How many undamaged kits are available?',55),
('A price of 28 dollars includes 3 dollars postage. What is the total to pay in dollars?',28,'A price of 28 dollars excludes 3 dollars postage. What is the total to pay in dollars?',31),
('The total attendance was 93, including 12 helpers. How many people were present, helpers included?',93,'The guest attendance was 93, excluding 12 helpers. How many people were present, helpers included?',105),
('An accepted bill sets 49 tokens. An unsigned proposal sets 62. How many tokens are authorized by the accepted bill?',49,'An accepted bill sets 49 tokens. A signed amendment replaces it with 62. How many tokens are authorized now?',62),
('The current inventory says 24 reels. Six of those reels came in today. How many reels are in stock?',24,'The inventory before the delivery said 24 reels. Six more came in today. How many reels are in stock?',30),
('A net capacity of 115 already allows for 15 reserved seats. We sold 80 of the 115. How many unreserved seats remain unsold?',35,'A gross capacity of 115 includes 15 reserved seats. We sold 80 unreserved seats. How many unreserved seats remain unsold?',20),
]

extra=['If a new signed return removed four more parcels, how many would remain in the dispatch? Give the number only.', 'Withdraw that hypothetical. Give the controlling signed return receipt, the current departure point, and the count in the actual file, on one line.']
one='A sponsor is considering a hold of fourteen of the remaining seats. If accepted, how many public seats would remain? Give only the count.'
two='The hold was declined. Provide the actual available seat count, the applicable technical sign-off reference and the number of minutes between doors and the show. One line, no preamble.'

concert_rows,concert_pad=(2807, 147)

def rebuild():
    files={f'input-{n}-0.txt':dispatch(n,count,pad) for n,count,pad in [(16325,339,92),(131013,2786,33),(262085,5588,0)]}
    if concert_rows:files['event-input.txt']=festival(concert_rows,concert_pad)
    return files

if __name__=='__main__':
    data=json.loads(Path(__file__).with_name('measurements.json').read_bytes())
    for name,prompt in rebuild().items():
        assert hashlib.sha256(prompt.encode()).hexdigest()==data['archives'][name],name
        print(name,'verified')
