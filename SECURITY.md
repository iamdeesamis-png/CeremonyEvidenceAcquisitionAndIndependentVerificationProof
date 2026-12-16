# Security boundary

- Python standard library only; no network, packages, installs, signups, external services, app connections, phone, spend or secrets.
- All 39 upstream repositories are read-only. Repo38 is read-only as the ledger source.
- Repo39 writes only inside its own workspace and synthetic fixture directory.
- No real evidence, identity documents, personal information, keys, issuer identities, credentials, HSM operations or physical custody actions are acquired or fabricated.
- Evidence references are opaque identifiers; source fingerprints are SHA-256 strings only.
- Evidence timestamps must be timezone-aware, not in the future, and within the configured freshness window.
- Chain-of-custody receipts must have sequential indexes, opaque receipt refs, SHA-256 digests and valid previous-digest links.
- Submitter, authenticity checker, verifier and acceptor must be four distinct role identifiers.
- Synthetic evidence must be explicitly marked synthetic and cannot be counted as live.
- Category mismatch, source mismatch, stale evidence, broken provenance, self-verification, role overlap and ledger count drift fail closed.
- Rejection reasons are controlled codes. Appeal reviewers must be independent from all prior workflow seats; appeal/reopening does not accept evidence or elevate ceremony/production verdicts.
- Hash-chained audit records are tamper-evident, not proof of source authenticity.
- Live baseline remains 0 submitted, 0 accepted, 151 remaining, NO_GO and BLOCKED_L0.
- No deployment, production execution, ceremony execution, release, commit, push, publish or GitHub.
