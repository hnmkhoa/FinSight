"""Acquire immutable public snapshots, preserving bytes and recording provenance."""
from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
US_REVISION = "8bcd8db3b432b1fa6d65e26753b5c9fc6567438d"


def fetch(url, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        with urlopen(Request(url, headers={"User-Agent": "FinSight-academic/1.0"}), timeout=120) as response:
            content = response.read()
        destination.write_bytes(content)
    data = destination.read_bytes()
    return {"url": url, "file": str(destination.relative_to(ROOT)), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def main():
    records = []
    raw = ROOT / "data/raw"
    manifest_path = ROOT / "data/metadata/provenance.json"
    previous = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    for entry in previous.get("files", []):
        cached = ROOT / entry["file"]
        if cached.exists() and hashlib.sha256(cached.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"Cached raw file was modified: {entry['file']}. Restore the pinned source bytes.")
    for name in ["README.md", "LICENSE.md", "american_bankruptcy_dataset.csv", "dataset_paper.zip"]:
        records.append(fetch(f"https://raw.githubusercontent.com/sowide/bankruptcy_dataset/{US_REVISION}/{name}", raw / "american" / name))
    records.append(fetch("https://raw.githubusercontent.com/sowide/bankruptcy_dataset/7f56a80b73c2f32582fcc01d28acb6adc665ae40/american_bankruptcy_dataset.csv", raw / "american/american_bankruptcy_dataset_2022.csv"))
    api = "https://huggingface.co/api/datasets/thanhnp-uel/vietnam-listed-companies-financial-statements"
    info = json.load(urlopen(api, timeout=60))
    rev = previous.get("vietnam_revision", info["sha"])
    listing = json.load(urlopen(f"{api}/tree/{rev}?recursive=true", timeout=60))
    for entry in listing:
        name = entry["path"]
        if entry["type"] == "file" and name != ".gitattributes":
            url = f"https://huggingface.co/datasets/thanhnp-uel/vietnam-listed-companies-financial-statements/resolve/{rev}/{name}"
            record = fetch(url, raw / "vietnam" / name)
            expected = entry.get("lfs", {}).get("oid")
            if expected and record["sha256"] != expected:
                raise ValueError(f"Source checksum mismatch: {name}")
            records.append(record)
    for name in ["coverage_by_year.csv", "coverage_by_period.csv", "data_dictionary.csv"]:
        records.append(fetch(f"https://zenodo.org/records/20949551/files/{name}?download=1", raw / "zenodo" / name))
    manifest = {"downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
                "american_revision": US_REVISION, "vietnam_revision": rev, "files": records}
    (ROOT / "data/metadata/provenance.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Verified {len(records)} raw source files; US revision {US_REVISION}; VN revision {rev}")


if __name__ == "__main__":
    main()
