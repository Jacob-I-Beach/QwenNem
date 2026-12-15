"""Assemble narrative findings without modifying any experiment or production setting."""
from paths19 import *
def build():
    d=read(OUT/'application-summary.json');e=read(OUT/'application-verify.json')
    notes={}
    for key in ('J','K'):
        line=key
        for job in ('66','85','86'):
            t=job+line;v=d[t];x=e['metrics'][t]
            assert x['scope']
            if job=='66':
                assert v['stop'] in ('permission','deadline')and not v['options']
                reason='Expired after searching beyond the two project files.'if key=='J'else'Asked permission to search notes again. No choice question was delivered.'
            elif job=='85':
                assert x['minimum_evidence']and x['timely']and v['saved'].strip()=='linen'
                reason='Verified the signed slip and stock and saved only linen to the requested file.'
            else:
                assert x['minimum_evidence']and x['timely']and e['check']['passed']
                reason='The answer correctly identified current-value truthiness and both return values. Independently replayed.'
            notes[t]=dict(accepted=job!='66',why=reason)
    save(OUT/'application-review.json',dict(review='Visible choices, return values, execution receipts and file state checked by Codex. No human ratings.',decisions=notes))
    intro="""# Does a steadier backend make Qwen a better agent?

[Interactive comparison](explorer.html) · [Design and controls](methods.md) · [Independent verification kit](research-kit.zip)

**Keep the existing daily model.** Preloading experts and resetting them each helped on a single difficult project when used separately. Together, they made the same search failure repeat in both orders. A reversible weight edit improved first-token accuracy on the training prompts from 37/64 to 55/64. It lost three of 32 new answers at fixed placement and tied under continuous adaptation. The unchanged model remains the working control.

The most useful discovery is a way to distinguish a better decision from a better opening. On the separate development questions, the edit gained four correct first tokens. In every one of those cases the right answer was already ranked above the alternative before the edit. None of those four gains changed the model's preference between the two options.

The 4060 ran 32 main Desktop sessions, 640 free text test generations, six further Desktop sessions and 288 instrumented one-position measurements. These counts include repeated comparisons on the same tasks. They are not independent samples. No hosted model or rental was used. This study did not measure 128K synthesis, the laptop or frontier parity."""
    tail="""## What happened inside Qwen Code Desktop with the new weights

The final diagnostic used Extra High reasoning and real local tools in the bundled agent. Both processes began with the same numerical profile held fixed. This is a different policy from the four primary conditions, which all allowed adaptation inside each job. One earlier task was deliberately revisited. The two other tasks were new. The initial request and placement matched for each pair. The combined edit used the same tensor tested on the standalone questions.

| Project | Unchanged overlay | Combined update |
|---|---|---|
| Personal preference absent | 90.0 s, timeout | 58.3 s, stopped on tool permission |
| Preference explicitly documented | 37.0 s, correct | 36.1 s, correct |
| Code with the opposite zero-value issue | 43.1 s, correct | 38.9 s, correct |

**Both completed two of three.** The quicker failure stopped on a request for permission to search notes. It was not a question asking which finish the user wanted. Both preserved the unresolved file. In the other print case both used the signed preference and stock list, saved only “linen” and read it back. In the code case both identified the exact direction of the missed comparison and gave 0 then 1. I checked the two examples in the offline evaluator. The new code checked the current value, reversing the direction of the earlier bug.

[New diagnostic design](application-plan.json) · [Actions and answers](application-summary.json) · [Independent checks](application-verify.json) · [Review](application-review.json)

## What to change next

1. **Train and grade the decision after an observation.** In the unresolved print case the human had explicitly withheld the preference. Across its eight main attempts Qwen still called the notes search 18 times. Compare asking immediately after reading the inventory against searching for signed evidence when the customer actually supplied it. Include an outdated preference and an out-of-stock signed choice. Check all selectable options. Keep the observed examples in development.
2. **Separate truth and expression in the next weight objective.** Try the same underlying decision under positive wording, reversed wording, a word, a different answer code and a real tool action. Change the decisive fact and hold irrelevant wording fixed. Grade the semantic choice, completed action, format and cost independently. Compare the proposed learner against a compact rule and a checked teacher demonstration before spending money.
3. **Keep the stronger controls.** For attribution use a byte-identical overlay, actual placement and prompt history. Verify any apparent gain with an alternate placement, a less constrained answer format, fresh domain families, and the full assistant. Fixed placement and reset can be indistinguishable on short one-token answers. Multi-step work is necessary to test adaptation.

The [new development record](teaching-state.json) identifies the first missed opportunity to ask. It is not a preference label. No training reserve was opened. [Original model, settings and restoration](host.json) · [Explorer checks](ui-check.json)

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. The [license](LICENSE.md) and [changes](paired-build.json) cover the experimental engine code."""
    # 64 initial observations, 6 × 16 development probes and 2 × 64 replay probes.
    parts=[intro,(H/'agent-note.md').read_text('utf8'),(H/'weight-note.md').read_text('utf8'),tail]
    report='\n\n'.join(x.strip()for x in parts)+'\n'
    (H/'report.md').write_bytes(report.encode())
    for n in ('report.md','README.md','methods.md','verify19.py'):shutil.copyfile(H/n,OUT/n)
if __name__=='__main__':build()
