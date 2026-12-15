"""Make a dedicated Desktop profile without editing the ordinary user's profile."""
from pathlib import Path
import os
import shutil
import sys
from common import HERE, LAB, LIVE, PROJECT, PROFILE, RUNTIME, NATIVE, PORT, put

def prepare():
    for p in (LIVE,PROJECT,PROFILE,RUNTIME,LAB/"commands",LAB/"answers",LAB/"runtime/node",LAB/"runtime/lib"):
        p.mkdir(parents=True,exist_ok=True)
    source=NATIVE/"runtime/qwen-code"
    node=LAB/"runtime/node/node.exe"
    if not node.exists():
        os.link(source/"node/node.exe",node)
    shutil.copyfile(HERE/"native-entry.cjs",LAB/"runtime/lib/cli-entry.js")
    put(PROFILE/"trustedFolders.json",{str(LIVE):"TRUST_FOLDER"})
    normal=["read_file","list_directory","glob","grep_search","edit","write_file"]
    excluded=["run_shell_command","web_fetch","web_search","agent","send_message","enter_worktree",
              "EnterWorktree","read_mcp_resource","activate_skill","save_memory","todo_write","exit_plan_mode","enter_plan_mode"]
    settings={"model":{"name":"qwen4-local","catalogRefresh":False,"maxSessionTurns":20,"maxToolCalls":40},
              "security":{"auth":{"selectedType":"openai"},"folderTrust":{"enabled":True}},
              "modelProviders":{"openai":[{"id":"qwen4-local","name":"Local Qwen study","envKey":"OPENAI_API_KEY",
                  "baseUrl":f"http://127.0.0.1:{PORT}/v1","generationConfig":{"contextWindowSize":135168,"maxRetries":0,
                  "samplingParams":{"temperature":0,"seed":731204,"max_tokens":2048}}}]},
              "tools":{"core":normal,"exclude":excluded,"visible":["mcp__verifier__check"]},
              "permissions":{"allow":[*normal,"mcp__verifier__check"],"deny":excluded},
              "telemetry":{"enabled":False,"logPrompts":False},"privacy":{"usageStatisticsEnabled":False},
              "memory":{"enableManagedAutoMemory":False,"enableAutoDream":False,"enableAutoSkill":False,"maxAgentTurns":0},
              "mcpServers":{}}
    put(PROFILE/"settings.json",settings)
    put(LAB/"active.json",{"until":0})
    print(sys.executable)

if __name__=="__main__":
    prepare()
