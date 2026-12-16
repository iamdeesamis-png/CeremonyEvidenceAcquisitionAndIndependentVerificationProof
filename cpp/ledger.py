from .categories import category
def enrich(rows):
 out=[]
 for r in rows:
  x=dict(r);x["evidence_category"]=category(x);out.append(x)
 return out
def validate(rows,expected=151):
 e=[]
 if not isinstance(rows,list):return {"valid":False,"errors":["LEDGER_NOT_LIST"],"total":0}
 ids=[r.get("item_id") for r in rows if isinstance(r,dict)]
 if len(rows)!=expected:e.append("LEDGER_COUNT_MISMATCH")
 if len(ids)!=len(set(ids)):e.append("DUPLICATE_ITEM_ID")
 ords=[r.get("source_ordinal") for r in rows if isinstance(r,dict)]
 if len(ords)!=len(set(ords)) or set(ords)!=set(range(1,expected+1)):e.append("SOURCE_ORDINAL_DRIFT")
 for r in rows:
  if not isinstance(r,dict):e.append("LEDGER_RECORD_INVALID");continue
  if r.get("evidence_category") in (None,"UNMAPPED"):e.append("EVIDENCE_CATEGORY_UNMAPPED:"+str(r.get("item_id")))
  if r.get("owner_repo") in (None,"UNMAPPED") or r.get("verifier_seat") in (None,"UNASSIGNED"):e.append("OWNER_OR_VERIFIER_MISSING:"+str(r.get("item_id")))
 return {"valid":not e,"errors":list(dict.fromkeys(e)),"total":len(rows)}
