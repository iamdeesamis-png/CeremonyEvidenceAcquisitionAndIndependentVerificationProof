import argparse,json
from pathlib import Path
from datetime import datetime,timezone
from .ledger import enrich,validate
from .workflow import Workflow
from .live import evaluate
from .simulation import full_synthetic
from .fixtures import submission
from .receipts import Audit
ROOT=Path(__file__).resolve().parents[1]
DEFAULT=Path.home()/"work/IndependentCeremonyReadinessAndEvidenceReconciliationProof/examples/repo34-missing-item-ledger.json"
def dump(p,x):
 q=Path(p);q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n")
def load():
 x=json.loads(DEFAULT.read_text());return enrich(x["items"])
def main():
 ap=argparse.ArgumentParser(prog="ceremony-evidence-acquisition")
 ap.add_argument("--ledger",default=str(DEFAULT));sp=ap.add_subparsers(dest="cmd",required=True)
 for c in ("initialize","live-evaluate","simulate","verify-audit","dashboard"):sp.add_parser(c)
 a=ap.parse_args();src=json.loads(Path(a.ledger).read_text());rows=enrich(src["items"])
 v=validate(rows);dump(ROOT/"examples/ledger-inventory.json",{"schema":"Repo38EvidenceIntakeLedger/1","validation":v,"items":rows})
 w=Workflow(rows);dash=w.dashboard()
 if a.cmd in ("initialize","dashboard"):
  out={"ledger_validation":v,"dashboard":dash,"live":evaluate(len(rows))}
  dump(ROOT/"examples/live-dashboard.json",out);print(json.dumps(out,indent=2))
 elif a.cmd=="live-evaluate":
  out=evaluate(len(rows));dump(ROOT/"examples/live-evaluation.json",out);print(json.dumps(out,indent=2))
 elif a.cmd=="simulate":
  out=full_synthetic(rows,ROOT/"fixtures/synthetic/acquisition-audit.jsonl");dump(ROOT/"examples/synthetic-full-acquisition-decision.json",out);print(json.dumps(out,indent=2))
 elif a.cmd=="verify-audit":
  out=Audit(ROOT/"fixtures/synthetic/acquisition-audit.jsonl").verify();print(json.dumps(out,indent=2))
if __name__=="__main__":main()
