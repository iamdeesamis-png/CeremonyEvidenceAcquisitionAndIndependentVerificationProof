import copy,unittest
from datetime import datetime,timezone,timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from cpp.ledger import enrich,validate
from cpp.workflow import Workflow
from cpp.fixtures import submission
from cpp.simulation import full_synthetic
from cpp.live import evaluate
from cpp.categories import inventory
from cpp.validators import validate as validate_category
from cpp.receipts import Audit
from cpp.canonical import digest
def source_ledger():
 import json
 p=Path.home()/"work/IndependentCeremonyReadinessAndEvidenceReconciliationProof/examples/repo34-missing-item-ledger.json"
 return enrich(json.loads(p.read_text())["items"])
class AcquisitionTests(unittest.TestCase):
 def setUp(self):
  self.rows=source_ledger();self.now=datetime(2026,12,16,12,0,tzinfo=timezone.utc)
  self.w=Workflow(self.rows,now=self.now)
  self.row=self.rows[0];self.sub=submission(self.row,self.now)
 def submit(self,w=None,row=None,sub=None):
  return (w or self.w).submit((row or self.row)["item_id"],sub or copy.deepcopy(self.sub))
 def complete(self,w=None,row=None,sub=None):
  w=w or self.w;row=row or self.row;sub=sub or copy.deepcopy(self.sub);i=row["item_id"]
  self.assertTrue(w.submit(i,sub)["valid"])
  p=sub["provenance"]
  self.assertTrue(w.check_authenticity(i,"SYNTHETIC_AUTH_CHECK",p["source_fingerprint"],p["source_reference"])["valid"])
  self.assertTrue(w.verify(i,"SYNTHETIC_VERIFIER","PASS")["valid"])
  return w.accept(i,"SYNTHETIC_ACCEPTOR")
 def test_ledger_exact_151_unique(self):
  self.assertTrue(validate(self.rows)["valid"]);self.assertEqual(len(self.rows),151)
  self.assertEqual(len({x["item_id"] for x in self.rows}),151)
 def test_category_inventory_maps_all(self):
  c=inventory(self.rows);self.assertEqual(sum(c.values()),151)
  self.assertEqual(c["FACILITY_HARDWARE"],8);self.assertEqual(c["PUBLICATION_CHANNEL"],14)
  self.assertEqual(c["REPO35_PARTICIPANT"],126);self.assertEqual(c["PREPARATION_CONTROL"],3)
 def test_submit_starts_at_submitted(self):
  x=self.submit();self.assertTrue(x["valid"]);self.assertEqual(x["record"]["state"],"SUBMITTED")
 def test_complete_pipeline_distinct_roles(self):
  x=self.complete();self.assertTrue(x["valid"]);self.assertEqual(x["state"],"ACCEPTED")
  r=self.w.records[self.row["item_id"]]
  self.assertEqual(len({r["submitter"],r["authenticity_checker"],r["verifier"],r["acceptor"]}),4)
 def test_self_authenticity_check_blocked(self):
  self.submit()
  p=self.sub["provenance"]
  x=self.w.check_authenticity(self.row["item_id"],self.sub["submitter"],p["source_fingerprint"],p["source_reference"])
  self.assertIn("AUTHENTICITY_CHECKER_NOT_INDEPENDENT",x["errors"])
 def test_self_verification_blocked(self):
  self.submit();p=self.sub["provenance"]
  self.w.check_authenticity(self.row["item_id"],"AUTH_CHECKER",p["source_fingerprint"],p["source_reference"])
  x=self.w.verify(self.row["item_id"],self.sub["submitter"],"PASS")
  self.assertIn("VERIFIER_NOT_INDEPENDENT",x["errors"])
 def test_verifier_cannot_accept(self):
  self.submit();p=self.sub["provenance"]
  self.w.check_authenticity(self.row["item_id"],"AUTH_CHECKER",p["source_fingerprint"],p["source_reference"])
  self.w.verify(self.row["item_id"],"INDEPENDENT_VERIFIER","PASS")
  x=self.w.accept(self.row["item_id"],"INDEPENDENT_VERIFIER")
  self.assertIn("ACCEPTOR_NOT_INDEPENDENT",x["errors"])
 def test_stale_evidence_rejected(self):
  s=copy.deepcopy(self.sub);s["provenance"]["acquired_at"]=(self.now-timedelta(days=100)).isoformat()
  x=self.submit(sub=s);self.assertIn("EVIDENCE_EXPIRED",x["errors"])
 def test_provenance_fingerprint_break_rejected(self):
  self.submit();p=self.sub["provenance"]
  x=self.w.check_authenticity(self.row["item_id"],"AUTH_CHECKER","f"*64,p["source_reference"])
  self.assertIn("PROVENANCE_BINDING_MISMATCH",x["errors"])
 def test_broken_custody_chain_rejected(self):
  s=copy.deepcopy(self.sub);s["provenance"]["custody_receipts"].append({
   "sequence":2,"receipt_reference":"RECEIPT:second","receipt_digest":"a"*64,"previous_digest":"b"*64})
  x=self.submit(sub=s);self.assertIn("CUSTODY_CHAIN_BROKEN",x["errors"])
 def test_synthetic_as_live_rejected(self):
  s=copy.deepcopy(self.sub);s["evidence_kind"]="LIVE_AUTHENTICATED";s["synthetic"]=True
  x=self.submit(sub=s);self.assertIn("SYNTHETIC_AS_LIVE_BLOCKED",x["errors"])
 def test_synthetic_requires_marker(self):
  s=copy.deepcopy(self.sub);s["synthetic"]=False
  x=self.submit(sub=s);self.assertIn("SYNTHETIC_MARKER_REQUIRED",x["errors"])
 def test_category_mismatch_rejected(self):
  s=copy.deepcopy(self.sub);s["category"]="REPO37_CUSTODY"
  x=self.submit(sub=s);self.assertIn("CATEGORY_DOES_NOT_MATCH_REPO38_LEDGER",x["errors"])
 def test_wrong_category_evidence_type_rejected(self):
  x=validate_category("FACILITY_HARDWARE","ISSUER_REGISTRY",{})
  self.assertIn("EVIDENCE_TYPE_NOT_VALID_FOR_CATEGORY",x)
 def test_repo36_and_repo37_validators_exist(self):
  self.assertEqual(validate_category("REPO36_AUTHORITY","ISSUER_REGISTRY",{
   "issuer_registry_reference":"REF:registry","registry_receipt":"RECEIPT:registry","authority_result":"PASS"}),[])
  self.assertEqual(validate_category("REPO37_CUSTODY","ANCHOR_CUSTODY",{
   "custody_record_reference":"REF:custody","dual_control_receipt":"RECEIPT:dual","dual_control_confirmed":True}),[])
 def test_invalid_transition_rejected(self):
  x=self.w.verify(self.row["item_id"],"VERIFIER","PASS")
  self.assertIn("INVALID_STATE_TRANSITION",x["errors"])
 def test_rejection_and_appeal_dont_elevate(self):
  self.submit();x=self.w.reject(self.row["item_id"],"INDEPENDENT_REJECTOR","PROVENANCE_UNSUPPORTED")
  self.assertEqual(x["state"],"REJECTED")
  a=self.w.appeal(self.row["item_id"],self.sub["submitter"],"REF:appeal-1")
  self.assertEqual(a["state"],"PENDING_INDEPENDENT_REVIEW")
  decision=self.w.review_appeal(self.row["item_id"],"INDEPENDENT_APPEAL_REVIEWER","REOPENED_FOR_RESUBMISSION")
  self.assertEqual(decision["state"],"REOPENED_FOR_RESUBMISSION")
  again=self.submit()
  self.assertTrue(again["valid"])
  self.assertEqual(again["record"]["state"],"SUBMITTED")
  self.assertEqual(self.w.dashboard()["accepted_live"],0)
 def test_appeal_cannot_be_reviewed_by_prior_rejector(self):
  self.submit();self.w.reject(self.row["item_id"],"REJECTOR","BAD_PROVENANCE")
  self.w.appeal(self.row["item_id"],self.sub["submitter"],"REF:appeal-2")
  x=self.w.review_appeal(self.row["item_id"],"REJECTOR","UPHELD")
  self.assertIn("APPEAL_REVIEWER_NOT_INDEPENDENT",x["errors"])
 def test_rejection_reason_is_code_not_free_text(self):
  self.submit()
  x=self.w.reject(self.row["item_id"],"REJECTOR","Person full name and email")
  self.assertIn("REJECTION_REASON_MUST_BE_CODE",x["errors"])
 def test_appeal_requires_submitter_and_opaque_reference(self):
  self.submit();self.w.reject(self.row["item_id"],"REJECTOR","INVALID_EVIDENCE")
  x=self.w.appeal(self.row["item_id"],"UNRELATED_ROLE","not a ref")
  self.assertFalse(x["valid"])
 def test_freshness_review_schedule(self):
  self.complete()
  self.assertEqual(self.w.reverify_due(),[])
  self.w.now+=timedelta(days=91)
  self.assertEqual(self.w.reverify_due(),[self.row["item_id"]])
 def test_dashboard_reconciles_exactly_to_ledger(self):
  self.complete()
  d=self.w.dashboard()
  self.assertEqual(d["ledger_total"],151);self.assertEqual(d["intake_total"],1)
  self.assertEqual(d["unsubmitted"]+d["intake_total"],d["ledger_total"])
  self.assertEqual(d["remaining_live"],151)
 def test_audit_chain_integrity(self):
  self.complete();self.assertTrue(self.w.verify_audit()["valid"])
 def test_audit_chain_tamper_detected(self):
  with TemporaryDirectory() as d:
   a=Audit(Path(d)/"audit.jsonl");a.append({"action":"SUBMITTED"})
   p=a.path;p.write_text(p.read_text().replace("SUBMITTED","ACCEPTED"))
   with self.assertRaises(ValueError):a.verify()
 def test_synthetic_full_acquisition_151(self):
  with TemporaryDirectory() as d:
   x=full_synthetic(self.rows,Path(d)/"audit.jsonl")
   self.assertEqual(x["verdict"],"GO");self.assertEqual(x["accepted_synthetic"],151)
   self.assertEqual(x["accepted_live"],0);self.assertEqual(x["remaining_live"],151)
   self.assertEqual(x["audit_chain"]["entries"],604);self.assertEqual(x["production"],"BLOCKED_L0")
   self.assertEqual(x["ceremony_effect"],"NONE");self.assertEqual(x["failures"],[])
 def test_live_evaluation_exact(self):
  x=evaluate(151);self.assertEqual(x["submitted"],0);self.assertEqual(x["accepted_live"],0)
  self.assertEqual(x["remaining"],151);self.assertEqual(x["verdict"],"NO_GO")
  self.assertEqual(x["production"],"BLOCKED_L0")
 def test_count_drift_vs_repo38_ledger_rejected(self):
  self.assertIn("LEDGER_COUNT_MISMATCH",validate(self.rows[:-1])["errors"])
 def test_fuzz_bad_records_fail_closed(self):
  for x in (None,True,0,"bad",{}):
   self.assertFalse(validate([x])["valid"])
 def test_fuzz_submission_shapes_fail_closed(self):
  for x in (None,True,0,"bad",[]):
   self.assertFalse(self.w.submit(self.row["item_id"],x)["valid"])
if __name__=="__main__":unittest.main(verbosity=2)
