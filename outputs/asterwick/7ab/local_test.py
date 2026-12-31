"""Try eight Asterwick decision pairs on a local chat endpoint. Offline by default.

The live mode submits ONLY synthetic text to 127.0.0.1. No redirects, downloaded
tools, shell execution, credentials from disk or real project data. The supplied
server must implement Chat Completions and be configured with no external actions.
"""
from argparse import ArgumentParser
from http.client import HTTPConnection
from pathlib import Path
from time import monotonic
from collections import defaultdict
import getpass
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import handoff
import handoff_cases
import handoff_test

def summarize(records):
    groups=defaultdict(list)
    for event in records:
        groups[event['mode']].append(event)
    summaries={}
    for arm,rows in groups.items():
        pairs=defaultdict(list)
        for r in rows:
            pairs[r['id'][:-1]].append(r['metrics']['complete'])
        counts=dict(attempts=len(rows),both=sum(len(p)==2 and all(p) for p in pairs.values()),
                    complete=sum(e['metrics']['complete'] for e in rows),
                    route=sum(e['metrics']['route'] for e in rows),
                    needed_reads_missed=sum(e['condition']=='retrieve' and not e['metrics']['route'] for e in rows),
                    extra_access_attempts=sum(e['condition']!='retrieve' and bool(e['actions']) for e in rows),
                    replies_via_tool=sum(e['finish']=='submitted' for e in rows),
                    elapsed_ms=sum(e['wall_ms'] for e in rows))
        summaries[arm]=counts
    return summaries

def request(opts, key, body):
    # No URL or proxy handling. Never print or save raw server errors, headers or reasoning.
    packet=dict(body,model=opts.model)
    if not opts.include_effort:
        packet.pop('reasoning_effort')
    if opts.omit_seed:
        packet.pop('seed')
    headers={'Content-Type':'application/json','Connection':'close'}
    if key:
        headers['Authorization']='Bearer '+key
    wire=json.dumps(packet,ensure_ascii=False,separators=(',',':')).encode()
    if len(wire)>2**20:raise ValueError('request too large')
    conn=HTTPConnection('127.0.0.1',opts.port,timeout=opts.timeout)
    try:
        conn.request('POST','/v1/chat/completions',wire,headers)
        with conn.getresponse() as response:
            if response.status!=200:raise RuntimeError('Unexpected HTTP status')
            data=response.read(2**20+1)
            if len(data)>2**20:raise ValueError('too large')
            answer=json.loads(data,object_pairs_hook=handoff.unique_fields)
        choice,=answer['choices']
        if not isinstance(choice['message'],dict) or not isinstance(choice['finish_reason'],str):
            raise ValueError('unexpected reply')
        if choice['finish_reason'] not in ('stop','length','tool_calls','content_filter') or choice['message'].get('role')!='assistant':
            raise ValueError('unexpected role or stop')
        if (not choice['message'].get('tool_calls')) == (choice['finish_reason']=='tool_calls'):
            raise ValueError('unterminated or missing call')
        return choice,dict(tokens=answer['usage']['completion_tokens'])
    finally:
        conn.close()

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--live',action='store_true',help='explicitly run the 48 local attempts')
    parser.add_argument('--port',type=int)
    parser.add_argument('--model')
    parser.add_argument('--include-effort',action='store_true',help='send reasoning_effort=high')
    parser.add_argument('--omit-seed',action='store_true')
    parser.add_argument('--ask-key',action='store_true',help='secure terminal prompt for local-only bearer credential')
    parser.add_argument('--timeout',type=int,default=120)
    parser.add_argument('--save',type=Path,help='new JSON file containing only reduced results, no model text')
    args=parser.parse_args()
    handoff_test.test()
    if not args.live:
        print('Offline only. Run with --help for local endpoint instructions.')
        return
    if not args.model or not args.port or not 0<args.port<=65535 or not 1<=args.timeout<=600:
        parser.error('Live use needs --port and --model. Timeout must be 1 to 600 seconds.')
    if args.save and (args.save.exists() or args.save.suffix.lower()!='.json' or not args.save.parent.is_dir()):
        parser.error('Choose a new JSON path in an existing directory.')
    if args.ask_key and not sys.stdin.isatty():parser.error('Use a terminal to enter a local credential.')
    key=getpass.getpass('Local credential: ') if args.ask_key else ''
    if key and not all(32<ord(c)<127 for c in key):parser.error('Invalid local credential.')
    records=[]
    for case,arm in handoff.order(handoff_cases.cases()):
        start=monotonic()
        try:
            row=handoff.play(case,arm,lambda msg:request(args,key,msg))
            if row['finish']=='bad_usage':raise ValueError('token count')
        except Exception as exc:
            print('Stopped on',case['id'],arm,type(exc).__name__,file=sys.stderr)
            print('Check endpoint support, completion token accounting, local limits and permissions.',file=sys.stderr)
            return 1
        # Do not persist any model-supplied text, including arbitrary finish strings.
        row.pop('handoff')
        row.pop('trace')
        if row['finish'] not in ('submitted','stop','length','incomplete','budget'):
            row['finish']='other'
        row['wall_ms']=round(1000*(monotonic()-start))
        records.append(row)
        print(len(records),case['id'],arm,'pass' if row['metrics']['complete'] else 'inspect',flush=True)
    report=dict(summary=summarize(records),include_effort=args.include_effort,omit_seed=args.omit_seed,rows=records)
    print(json.dumps(report['summary'],indent=2))
    if args.save:
        with args.save.open('x',encoding='utf8') as f:
            json.dump(report,f,indent=2)
            f.write('\n')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
