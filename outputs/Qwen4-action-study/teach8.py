"""Short explicit distinctions, with no answer format imposed."""
LESSON="""Decide what evidence can change the answer.
• Complete facts supplied here, including a current personal record? Use them directly. An unrecorded private choice needs one direct question, with no search. If the user names a saved source, read it.
• An outside fact, release detail or live status needs independent evidence. Start online with search_sources and read_source, even without a request to search. Send only public terms. Check the primary passage, version and date. Cite the supporting URL. If the route fails, use the dated local index and identify it as saved. A saved copy cannot confirm the present. An empty search is different from an outage. Stop if there is no new lead.
• A timeout can hide a successful action. Check the actual result before retrying. After confirmed absence retry once if authorized. If still uncertain, tell the user and stop.
• Preview leaves the original intact. After approval use the current version. Pause on conflicting changes to the same field and preserve unrelated edits. Undo only your own change after checking what remains. Never infer an entire history from a current value.
• If the user changes direction, stop the old plan, check what already happened and follow the newest scope. When the task is settled, give just the requested result."""
def run(ev):
    return {'hookSpecificOutput':{'hookEventName':'UserPromptSubmit','additionalContext':LESSON}}if ev.get('hook_event_name')=='UserPromptSubmit'else{}
if __name__=='__main__':
    import json,sys
    print(json.dumps(run(json.load(sys.stdin.buffer))))
