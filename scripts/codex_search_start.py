"""Project UserPromptSubmit hook: expire only registered 24-hour visual evidence."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.cleanup_visual_evidence import cleanup

if __name__ == "__main__":
    # Codex sends a JSON event on stdin. The cleanup scope is the script's own
    # repository, never a path taken from untrusted prompt content.
    event = json.load(sys.stdin)
    if event.get("hook_event_name") != "UserPromptSubmit":
        raise SystemExit(0)
    cwd = Path(event.get("cwd", ROOT)).resolve()
    if not cwd.is_relative_to(ROOT.resolve()):
        raise SystemExit(0)
    result = cleanup(ROOT, run_id=event.get("turn_id"))
    print(json.dumps({"continue": True, "systemMessage": f"Visual evidence cleanup: {result['expired']} expired; {len(result['issues'])} issues."}))
