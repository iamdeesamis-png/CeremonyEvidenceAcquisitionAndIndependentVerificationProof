from datetime import datetime,timezone
from .model import SYNTHETIC
from .canonical import digest
def type_and_details(row):
 c=row["criterion"].split(":",1)[0];cat=row["evidence_category"]
 if cat=="FACILITY_HARDWARE":
  if c=="HARDWARE_NOT_READY":return "HARDWARE_READINESS",{"hardware_control_reference":"REF:hardware-control","readiness_receipt":"RECEIPT:hardware-ready","inspection_result":"PASS"}
  return "FACILITY_INSPECTION",{"facility_control_reference":"REF:facility-control","inspection_receipt":"RECEIPT:facility-inspection","inspection_result":"PASS"}
 if cat=="PUBLICATION_CHANNEL":
  if c=="CHANNEL_FIELD_MISSING":return "CHANNEL_PUBLICATION",{"channel_reference":"REF:channel","publication_receipt":"RECEIPT:publication","administrator_authority_reference":"AUTH:channel-admin"}
  return "INDEPENDENT_RETRIEVAL",{"channel_reference":"REF:channel","retrieval_receipt":"RECEIPT:retrieval","independent_retriever_reference":"AUTH:independent-retriever","retriever_independent":True}
 if cat=="PREPARATION_CONTROL":
  if c=="FACILITY_DATE_NOT_CONFIRMED":return "FACILITY_DATE",{"facility_schedule_reference":"REF:facility-schedule","date_confirmation_receipt":"RECEIPT:date"}
  if c=="PARTICIPANT_ATTENDANCE_NOT_CONFIRMED":return "ATTENDANCE_RECEIPT",{"attendance_reference":"REF:attendance","attendance_receipt":"RECEIPT:attendance"}
  return "PREPARATION_RECEIPT",{"task_reference":"REF:preparation-task","completion_receipt":"RECEIPT:task"}
 if c=="APPOINTMENT_PROOF_REFERENCE_MISSING" or c=="PARTICIPANT_REFERENCE_MISSING" or c=="SEAT_NOT_APPOINTED":return "APPOINTMENT_AUTHORITY",{"appointment_reference":"REF:appointment","authority_reference":"AUTH:appointment","verification_receipt":"RECEIPT:appointment"}
 if c=="IDENTITY_NOT_VERIFIED":return "IDENTITY_IN_PERSON",{"identity_check_reference":"REF:identity-check","in_person_verification_receipt":"RECEIPT:identity"}
 if c in {"INDEPENDENCE_NOT_VERIFIED","CONFLICT_DECLARATION_MISSING"}:return "INDEPENDENCE_CONFLICT",{"independence_reference":"REF:independence","conflict_review_reference":"RECEIPT:conflict"}
 if c in {"WITNESS_ORGANIZATION_REFERENCE_MISSING","MONITOR_DOMAIN_REFERENCE_MISSING"}:return "WITNESS_OR_MONITOR_AUTHORITY",{"organization_or_domain_reference":"AUTH:org-domain","authority_receipt":"RECEIPT:org-authority"}
 return "ROLE_CRITERION",{"role_reference":"REF:role","criterion_reference":"REF:criterion","assessment_receipt":"RECEIPT:assessment","role_separation_confirmed":True}
def submission(row,now,evidence_kind=SYNTHETIC):
 kind,details=type_and_details(row)
 if row["evidence_category"]=="REPO35_PARTICIPANT":details["role_separation_confirmed"]=True
 fp=digest({"item_id":row["item_id"],"synthetic":True})
 return {"evidence_kind":evidence_kind,"synthetic":evidence_kind==SYNTHETIC,
  "evidence_reference":"SYNTHETIC:evidence-"+row["item_id"] if evidence_kind==SYNTHETIC else "EVIDENCE:evidence-"+row["item_id"],
  "submitter":"SYNTHETIC_SUBMITTER","category":row["evidence_category"],"evidence_type":kind,
  "category_details":details,"provenance":{"source_fingerprint":fp,"acquired_at":now.isoformat(),
  "acquisition_method":"DOCUMENTARY_REVIEW","source_reference":"SYNTHETIC:source-"+row["item_id"],
  "custody_receipts":[{"sequence":1,"receipt_reference":"SYNTHETIC:custody-"+row["item_id"],"receipt_digest":digest({"item_id":row["item_id"]})}]}}
