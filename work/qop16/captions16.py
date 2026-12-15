"""Save user-oriented interpretation separately from all numerical results."""
from paths16 import *
def captions():
    r=read(OUT/'repeat-results.json');f=read(OUT/'fixed-results.json');a=read(OUT/'answers-results.json')
    assert [x['table']['learned']['transfer']['correct']for x in (a,f)]==[35,25]
    assert r['table']['learned']['correct']==r['table']['noop']['correct']==25
    assert f['change']['stock']['all']['equal_replies']==92
    facts=dict(
       intro='The learned edit delivered nine extra answers on the first adaptive pass, one with fixed expert placement and none after reshuffling the same questions. The apparent improvement was not reliable enough to deploy.',
       answers='On the first pass, the trained model delivered 35 of 64 against 26 for both unmodified references and 27 for the randomized edit. The two untrained references were wrong on different items. Only 34 of their 64 response texts matched exactly.',
       fixed='With 512 resident slots held fixed, all 92 released and no-op replies matched exactly. The learned edit delivered one more transfer answer, with no net gain in the decision questions. This setting changes the available cache capacity as well as adaptation.',
       repeat='On the second adaptive pass, the learned model and no-op both delivered 25. Six cases improved and six were lost. The randomized version delivered 29. This repeat changed the prompt and process order without changing the chosen weights.',
       interpret='The comparison supports a sensitivity to execution conditions and history. It does not establish that cache adaptation alone caused the initial difference, or that any version matches a frontier model.',
       training='The 80 training prompts formed 40 contrast pairs. Across the four fits a limited mathematical approximation was accurate enough to track direction, especially at block 39. No edited version outperformed the original on development. The best trained candidate was carried forward as a diagnostic under the predeclared rule.',
       probe='The block-24 quantity readout ordered 16 of 16 equal-length pairs. It got 23 of 32 individual classifications right, tying a simple word-position control on that measure. Only seven pairs were correct on both independent classifications. The decision readout got 27 of 32 individual classifications right. These are probes of state differences, not a deployed selection policy.',
       next='Test the same failure on unfamiliar, open-response projects. Separate stale-state errors from arithmetic and formatting with an independently checked target before fitting. Fit any alternative with a task-specific loss on the point of failure, then replicate across prompt order and placement before release. To assess the block-24 hypothesis, compare different pathways or a bounded intervention at the decision token, and require behavioral gains rather than a higher probe score. Keep the separate replication reserve closed until an improvement survives development controls.')
    facts.update(read(H/'interpretation.json'))
    return facts
if __name__=='__main__':save(OUT/'notes.json',captions())
