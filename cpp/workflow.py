from datetime import datetime,timezone,timedelta
from .canonical import ref,role,digest
from .model import STATES,LIVE,SYNTHETIC
from .provenance import validate as validate_provenance
from .validators import validate as validate_category
from .privacy import errors as privacy_errors
class Workflow:
 def __init__(self,ledger,expiry_days=90,now=None,audit=None):
  self.ledger={r["item_id"]:dict(r) for r in ledger};self.expiry=timedelta(days=expiry_days)
  self.now=now or datetime.now(timezone.utc);self.records={};self.events=[];self.audit=audit
 def _event(self,item,event):
  prev=self.events[-1]["digest"] if self.events else "0"*64
  x={"sequence":len(self.events)+1,"previous_digest":prev,"item_id":item,"event":event}
  x["digest"]=digest(x);self.events.append(x)
  if self.audit:self.audit.append({"item_id":item,"event":event})
  return x
 def submit(self,item_id,submission):
  e=[]
  if item_id not in self.ledger:return {"valid":False,"errors":["UNKNOWN_REPO38_ITEM"]}
  prior=self.records.get(item_id)
  if prior and not (prior.get("state")=="REJECTED" and prior.get("appeal",{}).get("decision")=="REOPENED_FOR_RESUBMISSION"):
   return {"valid":False,"errors":["ITEM_ALREADY_HAS_ACTIVE_INTAKE"]}
  if not isinstance(submission,dict):return {"valid":False,"errors":["SUBMISSION_INVALID"]}
  e.extend(privacy_errors(submission))
  if submission.get("evidence_kind") not in {LIVE,SYNTHETIC}:e.append("EVIDENCE_KIND_INVALID")
  if not ref(submission.get("evidence_reference")):e.append("EVIDENCE_REFERENCE_INVALID")
  if not role(submission.get("submitter")):e.append("SUBMITTER_ROLE_INVALID")
  if submission.get("evidence_kind")==LIVE and submission.get("synthetic") is True:e.append("SYNTHETIC_AS_LIVE_BLOCKED")
  if submission.get("evidence_kind")==SYNTHETIC and submission.get("synthetic") is not True:e.append("SYNTHETIC_MARKER_REQUIRED")
  p=validate_provenance(submission.get("provenance"),self.now,self.expiry);e.extend(p)
  row=self.ledger[item_id]
  cat=submission.get("category")
  if cat!=row.get("evidence_category"):e.append("CATEGORY_DOES_NOT_MATCH_REPO38_LEDGER")
  e.extend(validate_category(cat,submission.get("evidence_type"),submission.get("category_details")))
  if e:return {"valid":False,"errors":list(dict.fromkeys(e))}
  rec={"item_id":item_id,"state":"SUBMITTED","evidence_kind":submission["evidence_kind"],
   "evidence_reference":submission["evidence_reference"],"submitter":submission["submitter"],
   "category":cat,"evidence_type":submission["evidence_type"],"provenance":submission["provenance"],
   "category_details":submission["category_details"],"submitted_at":self.now.isoformat(),
   "authenticity_checker":None,"verifier":None,"acceptor":None,"rejection_reason":None,
   "appeal":None,"next_review_at":None}
  if prior:
   rec["prior_rejection"]={"reason_code":prior.get("rejection_reason"),"appeal":prior.get("appeal")}
  self.records[item_id]=rec;self._event(item_id,{"transition":"SUBMITTED","actor":submission["submitter"],"resubmission":bool(prior)})
  return {"valid":True,"errors":[],"record":dict(rec)}
 def check_authenticity(self,item_id,actor,source_fingerprint_observed,source_reference_observed):
  r=self.records.get(item_id)
  if not r or r["state"]!="SUBMITTED":return {"valid":False,"errors":["INVALID_STATE_TRANSITION"]}
  e=[]
  if not role(actor) or actor==r["submitter"]:e.append("AUTHENTICITY_CHECKER_NOT_INDEPENDENT")
  p=r["provenance"]
  if source_fingerprint_observed!=p["source_fingerprint"] or source_reference_observed!=p["source_reference"]:e.append("PROVENANCE_BINDING_MISMATCH")
  e.extend(validate_provenance(p,self.now,self.expiry))
  if e:return {"valid":False,"errors":list(dict.fromkeys(e))}
  r["state"]="AUTHENTICITY_CHECKED";r["authenticity_checker"]=actor
  self._event(item_id,{"transition":r["state"],"actor":actor,"source_fingerprint":source_fingerprint_observed})
  return {"valid":True,"errors":[],"state":r["state"]}
 def verify(self,item_id,actor,independent_result):
  r=self.records.get(item_id)
  if not r or r["state"]!="AUTHENTICITY_CHECKED":return {"valid":False,"errors":["INVALID_STATE_TRANSITION"]}
  e=[]
  if not role(actor) or actor in {r["submitter"],r["authenticity_checker"]}:e.append("VERIFIER_NOT_INDEPENDENT")
  if independent_result!="PASS":e.append("INDEPENDENT_VERIFICATION_NOT_PASS")
  e.extend(validate_provenance(r["provenance"],self.now,self.expiry))
  e.extend(validate_category(r["category"],r["evidence_type"],r["category_details"]))
  if e:return {"valid":False,"errors":list(dict.fromkeys(e))}
  r["state"]="INDEPENDENTLY_VERIFIED";r["verifier"]=actor
  self._event(item_id,{"transition":r["state"],"actor":actor,"result":"PASS"})
  return {"valid":True,"errors":[],"state":r["state"]}
 def accept(self,item_id,actor):
  r=self.records.get(item_id)
  if not r or r["state"]!="INDEPENDENTLY_VERIFIED":return {"valid":False,"errors":["INVALID_STATE_TRANSITION"]}
  if not role(actor) or actor in {r["submitter"],r["authenticity_checker"],r["verifier"]}:return {"valid":False,"errors":["ACCEPTOR_NOT_INDEPENDENT"]}
  e=validate_provenance(r["provenance"],self.now,self.expiry)
  if e:return {"valid":False,"errors":e}
  r["state"]="ACCEPTED";r["acceptor"]=actor;r["next_review_at"]=(self.now+self.expiry).isoformat()
  self._event(item_id,{"transition":"ACCEPTED","actor":actor,"evidence_kind":r["evidence_kind"]})
  return {"valid":True,"errors":[],"state":r["state"]}
 def reject(self,item_id,actor,reason):
  r=self.records.get(item_id)
  if not r or r["state"] not in {"SUBMITTED","AUTHENTICITY_CHECKED","INDEPENDENTLY_VERIFIED"}:return {"valid":False,"errors":["INVALID_STATE_TRANSITION"]}
  if not role(actor) or actor in {r["submitter"],r["authenticity_checker"],r["verifier"]}:return {"valid":False,"errors":["REJECTOR_NOT_INDEPENDENT"]}
  if not isinstance(reason,str) or not reason or len(reason)>240:return {"valid":False,"errors":["REJECTION_REASON_INVALID"]}
  import re
  if not re.fullmatch(r"[A-Z][A-Z0-9_]{2,63}",reason):return {"valid":False,"errors":["REJECTION_REASON_MUST_BE_CODE"]}
  r["state"]="REJECTED";r["rejection_reason"]=reason;r["rejector"]=actor
  self._event(item_id,{"transition":"REJECTED","actor":actor,"reason_code":reason})
  return {"valid":True,"errors":[],"state":r["state"]}
 def appeal(self,item_id,actor,reference):
  r=self.records.get(item_id)
  if not r or r["state"]!="REJECTED":return {"valid":False,"errors":["APPEAL_REQUIRES_REJECTED_ITEM"]}
  if actor!=r["submitter"] or not ref(reference):return {"valid":False,"errors":["APPEAL_AUTHORITY_OR_REFERENCE_INVALID"]}
  r["appeal"]={"reference":reference,"submitted_by":actor,"state":"PENDING_INDEPENDENT_REVIEW"}
  self._event(item_id,{"transition":"APPEAL_SUBMITTED","actor":actor,"reference":reference})
  return {"valid":True,"errors":[],"state":"PENDING_INDEPENDENT_REVIEW"}
 def review_appeal(self,item_id,actor,decision):
  r=self.records.get(item_id)
  if not r or r.get("state")!="REJECTED" or not r.get("appeal") or r["appeal"].get("state")!="PENDING_INDEPENDENT_REVIEW":
   return {"valid":False,"errors":["NO_PENDING_APPEAL"]}
  if not role(actor) or actor in {r.get("submitter"),r.get("authenticity_checker"),r.get("verifier"),r.get("acceptor"),r.get("rejector")}:
   return {"valid":False,"errors":["APPEAL_REVIEWER_NOT_INDEPENDENT"]}
  if decision not in {"UPHELD","REOPENED_FOR_RESUBMISSION"}:
   return {"valid":False,"errors":["APPEAL_DECISION_INVALID"]}
  r["appeal"].update({"state":"RESOLVED","decision":decision,"reviewed_by":actor})
  self._event(item_id,{"transition":"APPEAL_RESOLVED","actor":actor,"decision":decision})
  return {"valid":True,"errors":[],"state":decision}
 def reverify_due(self):
  due=[]
  for k,r in self.records.items():
   if r["state"]=="ACCEPTED" and r.get("next_review_at"):
    d=datetime.fromisoformat(r["next_review_at"])
    if self.now>=d:due.append(k)
  return due
 def dashboard(self):
  counts={s:0 for s in STATES}
  for r in self.records.values():counts[r["state"]]+=1
  accepted_live=sum(r["state"]=="ACCEPTED" and r["evidence_kind"]==LIVE for r in self.records.values())
  accepted_synthetic=sum(r["state"]=="ACCEPTED" and r["evidence_kind"]==SYNTHETIC for r in self.records.values())
  return {"ledger_total":len(self.ledger),"intake_total":len(self.records),"unsubmitted":len(self.ledger)-len(self.records),
   "state_counts":counts,"accepted_live":accepted_live,"accepted_synthetic":accepted_synthetic,
   "remaining_live":len(self.ledger)-accepted_live,"audit_events":len(self.events)}
 def verify_audit(self):
  prev="0"*64
  for i,x in enumerate(self.events,1):
   d=x.get("digest");y=dict(x);y.pop("digest",None)
   if x.get("sequence")!=i or x.get("previous_digest")!=prev or digest(y)!=d:return {"valid":False,"error":"AUDIT_CHAIN_INVALID","at":i}
   prev=d
  return {"valid":True,"entries":len(self.events),"head":prev}
