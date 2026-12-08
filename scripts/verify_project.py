"""Run and persist actual bounded verification; browser visual QA is a separate check."""
import argparse
import hashlib
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen
import xml.etree.ElementTree as ET
from finsight.contracts import ROOT
from finsight.datasets import write_json


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", help="Optional already-running local app URL to health-check")
    args = parser.parse_args()
    evidence = {"verified_at_utc": datetime.now(timezone.utc).isoformat(), "python": sys.version, "checks": []}
    commands = [["-m", "compileall", "-q", "src", "app", "scripts"], ["-m", "pip", "check"],
                ["scripts/evaluate_models.py"], ["-m", "pytest", "-q", "--junitxml=experiments/pytest-results.xml"]]
    for command in commands:
        result = subprocess.run([sys.executable, *command], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        evidence["checks"].append({"command": "python " + " ".join(command), "exit_code": result.returncode,
                                   "stdout": result.stdout, "stderr": result.stderr})
        print(result.stdout, end="", flush=True)
        if result.returncode:
            write_json(ROOT / "experiments/verification.json", evidence)
            raise SystemExit(result.returncode)
    suite = ET.parse(ROOT / "experiments/pytest-results.xml").getroot().find("testsuite")
    evidence["pytest"] = {key: suite.attrib[key] for key in ["tests", "failures", "errors", "skipped", "time"]}
    if args.url:
        with urlopen(args.url.rstrip("/") + "/_stcore/health", timeout=15) as response:
            evidence["http_health"] = {"url": args.url, "status": response.status, "body": response.read().decode()}
    browser_path = ROOT / "experiments/ui-prediction-first/browser-results.json"
    browser = json.loads(browser_path.read_text(encoding="utf-8")) if browser_path.exists() else {}
    hashes = browser.get("ui_source_sha256", {})
    current = bool(hashes) and all((ROOT / name).exists() and hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected for name, expected in hashes.items())
    evidence["browser_visual"] = {"status": "PASSED" if browser.get("status") == "PASSED" and current else "NOT_VERIFIED",
        "artifact": "experiments/ui-prediction-first/browser-results.json", "current_ui_hashes_match": current,
        "scope": "Real headless desktop Chrome upload/source supplementation/prediction/model switch/evidence/research workflow, with saved screenshots. Mobile, exact reference parity and native OS file dialog are outside this check."}
    evidence["clean_machine"] = "NOT_EXECUTED: fresh local Windows venv and idempotent setup were executed, but no independent clean clone/Linux machine."
    write_json(ROOT / "experiments/verification.json", evidence)
    print("Saved experiments/verification.json")


if __name__ == "__main__":
    main()
