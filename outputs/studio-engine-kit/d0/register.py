"""A separate length sentinel. Reconstruct the same ledger offline with the recorded row count."""
import hashlib
def sources():
    return [
        'Accession 183. Signed register entry. The portable sundial of Leona Marsh was cataloged under object number RM-139. Storage box D09. Entry card S18.',
        'Accession 184. Accepted the pocket compass of Leo Marsh as RM-193. Storage box D19. Entry card S19.',
        'Transfer slip T64. Signed. Move RM-139 to box P26, replacing the accession location. Do not move the neighboring compass.',
        'Transfer slip T68. Proposed, unsigned. Box P62 requested for RM-139.',
        'Cabinet audit register K82. P26 is now sealed at North Pier with custody tag Ribbon. P62 is at South Walk with custody tag Aspen. D09 is at Mill Lane with tag Pond.',
        'Cabinet audit register K83. D19 is at East Dyke with custody tag Tern. A request to exchange compass and sundial labels was denied.'
    ]
def text(n):
    zs=('reed','oak','sea','ash','north','jet','view','tide','crane','sun','mill','storm','high','dale','maple')
    ns=('plan','invoices','index','holiday postcard','painting','photograph','book','diary','model','ticket','sketch','log','mirror','textile','map','brochure','cup')
    b=[]
    for i in range(n):
        code=11000+(i*97)%7927
        place=zs[(3*i+i//7)%len(zs)].title()
        obj=ns[(i*13+i//70)%len(ns)]
        visitor=zs[(17*i+3)%len(zs)].title()
        num=i%7+1
        b.append([
            f"Loan {code}. {place} collection. A {obj} was deposited with the town museum on day {113+i%144}. Return crate V{code} after display.",
            f"Object NO-{code} | {place} {obj} | box F{code} | {visitor} room | insured | tray {num}.",
            f"Receipt M{code} / Museum store / {visitor} archive / {obj} / pending report for the {place} collection. Display in case {num}.",
            f"Signed release X{code} covers a {obj} for the {place} loan exhibition. Send storage tag {visitor}-{num} and notes with the crate.",
            f"Reference {code}. After the {place} show the {obj} went back to the {visitor} shed, shelf {num}. Inspect next spring.",
        ][i%5])
    for j,v in reversed(list(zip([.017,.018,.463,.572,.966,.967],sources()))):
        b.insert(round(j*n),v)
    return '\n'.join(b)
def packet(n,rev=False):
    return 'Museum location register. Apply only signed transfers. For Leona Marsh’s portable sundial, give object number, current box, custody tag, and the controlling transfer and cabinet record IDs, all on one line. No extra commentary.\n\n'+text(n)+('\n\nSigned addendum U72. For RM-139 only, reverse the T64 move. Return it to the original box listed on the accession card. Update the handoff using U72 as the controlling transfer.' if rev else '')
KEYS=[['RM-139','P26','Ribbon','T64','K82'],['RM-139','D09','Pond','U72','K82']]
def check(t,rev=False):
    q=t.upper().replace('‑','-')
    return all(w.upper() in q for w in KEYS[int(rev)]) and not any(w.upper() in q for w in ('P62','T68','Aspen',KEYS[int(not rev)][2]))
if __name__=='__main__':
    assert check('RM-139 P26 Ribbon T64 K82')and check('RM-139 D09 Pond U72 K82',True)
    assert not check('RM-139 P62 Aspen T68 K82')
    print('sentinel source test OK')
