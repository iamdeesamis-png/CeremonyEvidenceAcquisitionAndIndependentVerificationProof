from .categories import REQUIRED
from .canonical import ref
def validate(category,kind,details):
 e=[]
 allowed=REQUIRED.get(category)
 if allowed is None:return ["EVIDENCE_CATEGORY_UNSUPPORTED"]
 if kind not in allowed:e.append("EVIDENCE_TYPE_NOT_VALID_FOR_CATEGORY")
 if not isinstance(details,dict):return e+["CATEGORY_DETAILS_INVALID"]
 required={
 "FACILITY_INSPECTION":["facility_control_reference","inspection_receipt"],
 "HARDWARE_READINESS":["hardware_control_reference","readiness_receipt"],
 "CHANNEL_PUBLICATION":["channel_reference","publication_receipt","administrator_authority_reference"],
 "INDEPENDENT_RETRIEVAL":["channel_reference","retrieval_receipt","independent_retriever_reference"],
 "APPOINTMENT_AUTHORITY":["appointment_reference","authority_reference","verification_receipt"],
 "IDENTITY_IN_PERSON":["identity_check_reference","in_person_verification_receipt"],
 "INDEPENDENCE_CONFLICT":["independence_reference","conflict_review_reference"],
 "ROLE_CRITERION":["role_reference","criterion_reference","assessment_receipt"],
 "WITNESS_OR_MONITOR_AUTHORITY":["organization_or_domain_reference","authority_receipt"],
 "ISSUER_REGISTRY":["issuer_registry_reference","registry_receipt"],
 "REVOCATION_RECEIPT":["revocation_source_reference","revocation_receipt"],
 "AUTHORITY_CHAIN":["authority_chain_reference","verification_receipt"],
 "ANCHOR_CUSTODY":["custody_record_reference","dual_control_receipt"],
 "DUAL_CONTROL_ENROLLMENT":["enrollment_reference","dual_control_receipt"],
 "FINGERPRINT_TWO_CHANNEL":["channel_a_receipt","channel_b_receipt","fingerprint_match_receipt"],
 "PREPARATION_RECEIPT":["task_reference","completion_receipt"],
 "FACILITY_DATE":["facility_schedule_reference","date_confirmation_receipt"],
 "ATTENDANCE_RECEIPT":["attendance_reference","attendance_receipt"]}
 for k in required.get(kind,[]):
  if not ref(details.get(k)):e.append("CATEGORY_FIELD_MISSING:"+k)
 if category=="PUBLICATION_CHANNEL" and kind=="INDEPENDENT_RETRIEVAL" and details.get("retriever_independent") is not True:e.append("RETRIEVER_NOT_INDEPENDENT")
 if category=="FACILITY_HARDWARE" and details.get("inspection_result")!="PASS":e.append("FACILITY_HARDWARE_INSPECTION_NOT_PASS")
 if category=="REPO35_PARTICIPANT" and details.get("role_separation_confirmed") is not True:e.append("PARTICIPANT_ROLE_SEPARATION_NOT_CONFIRMED")
 if category=="REPO36_AUTHORITY" and details.get("authority_result")!="PASS":e.append("AUTHORITY_VALIDATION_NOT_PASS")
 if category=="REPO37_CUSTODY" and details.get("dual_control_confirmed") is not True:e.append("DUAL_CONTROL_NOT_CONFIRMED")
 return e
