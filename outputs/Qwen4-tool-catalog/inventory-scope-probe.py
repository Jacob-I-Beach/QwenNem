"""Candidate receipt treatment for a future behavioral comparison.

This file is intentionally separate from the measured profile. Run it without arguments
to verify the treatment on temporary local files. It does not start a model or modify the daily tool.
"""
from pathlib import Path
import json
import sys
import tempfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"Qwen4-local/tools"))
from workbench import inventory

def annotate(result,directory,name_contains):
    if not isinstance(result.get("files"),list):raise ValueError("Expected a workspace inventory receipt.")
    return {**result,"selection":{"relative_directory":directory,"filename_contains":name_contains,
                 "comparison":"case-insensitive substring","returned_matching_paths":len(result["files"]),
                 "scan_status":result.get("status")},
            "coverage":"Only paths matching the displayed selection are listed. An unlisted different name has not been tested by this selection." if name_contains
            else "The listed files are within the requested directory and the scanner's bounds. Check the scan status before relying on absence."}

def check():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);(root/"jello.json").write_text('{"daily_digest":false}',encoding="utf8")
        (root/"hello.json").write_text('{"daily_digest":true}',encoding="utf8")
        checks=[]
        for filter_text in ("jello.json","hello.json","not-listed.txt",""):
            actual=inventory(root,".",filter_text);tagged=annotate(actual,".",filter_text)
            assert actual["files"]==tagged["files"]
            assert tagged["selection"]["filename_contains"]==filter_text
            assert tagged["selection"]["returned_matching_paths"]==len(actual["files"])
            if filter_text=="jello.json":assert actual["files"]==["jello.json"] and (root/"hello.json").is_file()
            checks.append({"filter":filter_text,"returned":list(actual["files"]),"selection":tagged["selection"]})
    return {"status":"CPU fixture verified","registered_in_tested_profile":False,"behavioral_effect_measured":False,"cases":checks}

if __name__=="__main__":
    print(json.dumps(check(),ensure_ascii=False,indent=2))
