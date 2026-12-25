"""Populate metadata once a GitHub repository has been chosen."""
import json, re, sys
from pathlib import Path
repo = sys.argv[1]
if not re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9._-]+", repo):
    raise SystemExit("Expected owner/repository")
path = Path(__file__).resolve().parents[1]/"custom_components/yaber/manifest.json"
data = json.loads(path.read_text())
url = "https://github.com/" + repo
data.update(documentation=url, issue_tracker=url+"/issues", codeowners=["@"+repo.split("/")[0]])
path.write_text(json.dumps(data, indent=2)+"\n")
