"""Offline Model Studio Chat Completions response inspector. No network or prompt copying.

Reads one exported JSON response or server-sent event stream. Prints counts only.
Do not commit live exports, API request headers, prompts or emitted reasoning.
"""
import argparse
import json
from pathlib import Path


def frames(text):
    if text.lstrip().startswith('{'):
        yield json.loads(text)
        return
    for line in text.splitlines():
        if not line.startswith('data:'):
            continue
        part = line[5:].strip()
        if part and part != '[DONE]':
            yield json.loads(part)


def inspect(text, summarized=False):
    models = set()
    seen, thought, visible, encrypted = 0, 0, 0, 0
    tools, fields, ending = set(), set(), None
    tokens = {}
    for obj in frames(text):
        if 'error' in obj:
            raise ValueError('Error response. Check provider status locally.')
        seen += 1
        if obj.get('model'):
            models.add(obj['model'])
        if obj.get('usage'):
            tokens = {k: obj['usage'][k] for k in ('prompt_tokens', 'completion_tokens', 'total_tokens')
                      if type(obj['usage'].get(k)) is int}
        for c in obj.get('choices', []):
            if c.get('index', 0) != 0:
                continue
            if c.get('finish_reason'):
                ending = c['finish_reason']
            msg = c.get('delta') or c.get('message') or {}
            fields.update(k for k in msg if k in ('reasoning_content','content','encrypted_content','tool_calls'))
            for key in ['reasoning_content', 'content']:
                val = msg.get(key)
                if val is not None and not isinstance(val, str):
                    raise ValueError('This inspector accepts text Chat Completions format only.')
            thought += len(msg.get('reasoning_content') or '')
            visible += len(msg.get('content') or '')
            encrypted += int(bool(msg.get('encrypted_content')))
            for i, tool in enumerate(msg.get('tool_calls') or []):
                tools.add(tool.get('index', i))
    if not seen or not fields:
        raise ValueError('No recognized choice-zero frames. Use a Chat Completions JSON or SSE export.')
    if summarized or encrypted:
        mode = 'summary setting or encrypted frame detected'
    elif thought:
        mode = 'reasoning text present, completeness not established'
    else:
        mode = 'no reasoning text observed'
    # A wrapper may summarize, strip, truncate or omit fields. Never infer hidden activations.
    return dict(model=sorted(models), frames=seen, finish=ending, fields=sorted(fields),
                reasoning_characters=thought, answer_characters=visible, tool_call_indices=len(tools),
                encrypted_frames=encrypted, classification=mode, usage=tokens)


def tests():
    msg = '{"choices":[{"message":{"content":"ok","reasoning_content":"example"},"finish_reason":"stop"}]}'
    assert inspect(msg)['reasoning_characters'] == 7
    assert inspect(msg, True)['classification'].startswith('summary')
    events = [
        {'choices':[{'delta':{'reasoning_content':'a'}}]},
        {'choices':[{'delta':{'encrypted_content':'test'}}]},
        {'choices':[{'delta':{'tool_calls':[{'index':0}]}}]},
        {'choices':[{'delta':{'tool_calls':[{'index':0}]},'finish_reason':'tool_calls'}]},
        {'choices':[], 'usage':{'completion_tokens':42}}]
    data = '\n\n'.join('data: '+json.dumps(x)for x in events)+'\n\ndata: [DONE]'
    record = inspect(data)
    assert record['encrypted_frames']==1 and record['classification'].startswith('summary')
    assert record['tool_call_indices']==1 and record['usage']['completion_tokens']==42
    assert inspect('{"choices":[{"message":{"content":"ok"}}]}')['reasoning_characters']==0
    try:
        inspect('data: [DONE]')
    except ValueError:
        return 6
    raise AssertionError('Expected an invalid export to be rejected.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('export', nargs='?', type=Path)
    p.add_argument('--summarized',action='store_true',help='The request used summarized display.')
    p.add_argument('--test',action='store_true')
    a = p.parse_args()
    if a.test:
        print('Offline checks passed',tests())
    elif a.export:
        try:
            print(json.dumps(inspect(a.export.read_text(encoding='utf-8-sig'),a.summarized),indent=2))
        except (ValueError,TypeError,AttributeError,OSError):
            p.error('Check the file and format. Expected Chat Completions JSON or SSE.')
    else:
        p.error('Supply a local export or --test.')
