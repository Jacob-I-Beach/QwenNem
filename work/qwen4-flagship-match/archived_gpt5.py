"""The identical frozen public math items, also looked up in MathArena's GPT-5 High records."""
import json
from archives import mathdb
from projects import OUT,HERE
from run import read,put,sha
if __name__=="__main__":
    lock=read(OUT/"public-math-lock.json");tasks=read(HERE/"archives/math-tasks.json");c=mathdb()
    ids=lock["six_preselected_ids"]
    rec=c.execute("select problem_idx,model_name,idx_answer,user_message,gold_answer,correct,input_tokens,output_tokens from read_parquet(?) where model_config=? and problem_idx in (select unnest(?)) order by problem_idx,idx_answer",
                  [lock["outputs"]["url"],"openai/gpt-5",ids]).fetchall()
    out={}
    for key,display,draw,prompt,answer,good,inp,generated in rec:
        k=str(key);assert type(good) is bool and display=="GPT-5 (high)" and int(answer)==tasks[k]["answer"]
        out.setdefault(k,[]).append({"display":display,"draw":draw,"correct":good,"input_tokens":inp,"output_tokens":generated,
                                      "same_archived_user_text":sha(prompt)==tasks[k]["prompt_sha256"]})
    assert set(out)==set(map(str,ids)) and all(out.values())
    put(OUT/"archived-gpt5-math.json",out);print("GPT-5 High archived score rows",sum(map(len,out.values())),"same prompt:",
        sum(x["same_archived_user_text"] for rs in out.values() for x in rs))
