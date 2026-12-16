from datetime import datetime,timezone
from .canonical import fingerprint,ref
from .model import METHODS
def validate(p,now,expiry):
 e=[]
 if not isinstance(p,dict):return ["PROVENANCE_INVALID"]
 if not fingerprint(p.get("source_fingerprint")):e.append("SOURCE_FINGERPRINT_INVALID")
 ts=p.get("acquired_at")
 try:
  d=datetime.fromisoformat(ts.replace("Z","+00:00"))
  if d.tzinfo is None:raise ValueError()
  if d.astimezone(timezone.utc)>now.astimezone(timezone.utc):e.append("ACQUISITION_TIME_IN_FUTURE")
  if now.astimezone(timezone.utc)-d.astimezone(timezone.utc)>expiry:e.append("EVIDENCE_EXPIRED")
 except Exception:e.append("ACQUISITION_TIMESTAMP_INVALID")
 if p.get("acquisition_method") not in METHODS:e.append("ACQUISITION_METHOD_INVALID")
 if not ref(p.get("source_reference")):e.append("SOURCE_REFERENCE_INVALID")
 receipts=p.get("custody_receipts")
 if not isinstance(receipts,list) or not receipts:e.append("CUSTODY_RECEIPTS_MISSING")
 else:
  prev=None
  for i,r in enumerate(receipts):
   if not isinstance(r,dict) or not ref(r.get("receipt_reference")) or not fingerprint(r.get("receipt_digest")) or not isinstance(r.get("sequence"),int) or r.get("sequence")!=i+1:
    e.append("CUSTODY_RECEIPT_INVALID");continue
   if i and r.get("previous_digest")!=prev:e.append("CUSTODY_CHAIN_BROKEN")
   prev=r.get("receipt_digest")
 return list(dict.fromkeys(e))
