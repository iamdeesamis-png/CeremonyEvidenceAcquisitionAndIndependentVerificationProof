from datetime import datetime,timezone
from .model import SYNTHETIC
from .fixtures import submission
from .workflow import Workflow
from .receipts import Audit
def full_synthetic(ledger,audit_path=None):
 if audit_path:
  from pathlib import Path
  Path(audit_path).parent.mkdir(parents=True,exist_ok=True)
  Path(audit_path).unlink(missing_ok=True)
 audit=Audit(audit_path) if audit_path else None
 w=Workflow(ledger,now=datetime.now(timezone.utc),audit=audit)
 failures=[]
 for row in ledger:
  item=row["item_id"];s=submission(row,w.now,SYNTHETIC)
  a=w.submit(item,s)
  if not a["valid"]:failures.append([item,"SUBMITTED",a["errors"]]);continue
  p=s["provenance"]
  a=w.check_authenticity(item,"SYNTHETIC_AUTHENTICITY_CHECKER",p["source_fingerprint"],p["source_reference"])
  if not a["valid"]:failures.append([item,"AUTHENTICITY_CHECKED",a["errors"]]);continue
  a=w.verify(item,"SYNTHETIC_INDEPENDENT_VERIFIER","PASS")
  if not a["valid"]:failures.append([item,"INDEPENDENTLY_VERIFIED",a["errors"]]);continue
  a=w.accept(item,"SYNTHETIC_INDEPENDENT_ACCEPTOR")
  if not a["valid"]:failures.append([item,"ACCEPTED",a["errors"]])
 dash=w.dashboard();chain=w.verify_audit()
 if audit:chain=audit.verify()
 return {"decision":"SYNTHETIC_FULL_ACQUISITION_SIMULATION","verdict":"GO" if not failures and dash["accepted_synthetic"]==len(ledger) else "NO_GO",
  "synthetic":True,"accepted_synthetic":dash["accepted_synthetic"],"accepted_live":dash["accepted_live"],
  "remaining_live":len(ledger),"submitted":dash["state_counts"]["SUBMITTED"],
  "authenticity_checked":dash["state_counts"]["AUTHENTICITY_CHECKED"],
  "independently_verified":dash["state_counts"]["INDEPENDENTLY_VERIFIED"],
  "rejected":dash["state_counts"]["REJECTED"],"audit_events":dash["audit_events"],
  "audit_chain":chain,"failures":failures,"production":"BLOCKED_L0",
  "production_effect":"NONE","ceremony_effect":"NONE","workflow_state":"SIMULATION_ONLY"}
