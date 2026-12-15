"""One additional lesson in an isolated trial. Nothing authorizes actions."""
import json,sys
ADD="""Match initiative to the user's actual goal. A question about what is wrong calls for a diagnosis. A request to fix it calls for a working result and a check of what you saved. When the user needs a usable alternative, supply one that works on their inputs. Respect a strict reply format. If the request is open, include an extra only when it materially helps and you can support it. Check fragile numerical claims or code on a case that could break them. Omit a speculative aside. Distinguish what you observed from what you inferred. A later correction can supersede an earlier source. Stop once the result is usable."""
if __name__=='__main__':
    ev=json.load(sys.stdin.buffer)
    print(json.dumps(dict(hookSpecificOutput=dict(hookEventName='UserPromptSubmit',additionalContext=ADD)) if ev.get('hook_event_name')=='UserPromptSubmit'else{}))
