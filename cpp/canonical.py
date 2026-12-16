import hashlib,json,re
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def ref(x):
 return isinstance(x,str) and re.fullmatch(r"(?:REF|EVIDENCE|DOC|METHOD|SYNTHETIC|AUTH|RECEIPT|APPROVAL|WITNESS|AUDIT|REPO34|REPO35|REPO36|REPO37|REPO38):[A-Za-z0-9._:/-]{1,180}",x) is not None
def role(x):
 return isinstance(x,str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{1,63}",x) is not None
def fingerprint(x):
 return isinstance(x,str) and re.fullmatch(r"[0-9a-f]{64}",x) is not None
