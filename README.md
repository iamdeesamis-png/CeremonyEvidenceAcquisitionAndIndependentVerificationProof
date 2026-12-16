# CeremonyEvidenceAcquisitionAndIndependentVerificationProof — Repo39

## Purpose

Repo39 supplies an offline evidence-intake and independent-verification workflow for the exact 151-item Repo38 ledger. It records evidence metadata, provenance, role-separated review, freshness, rejection/appeal and tamper-evident audit receipts. It does not acquire real evidence, authenticate physical sources, verify identities, or change Repo38 or any upstream repository.

## Live baseline

- Repo38 ledger: 151 unique items.
- Submitted: 0.
- Authenticity checked: 0.
- Independently verified: 0.
- Accepted live: 0.
- Accepted synthetic: 0.
- Remaining live: 151.
- Ceremony: NO_GO unchanged.
- Production: BLOCKED_L0.

## Evidence lifecycle

SUBMITTED -> AUTHENTICITY_CHECKED -> INDEPENDENTLY_VERIFIED -> ACCEPTED

Any review stage may transition to REJECTED under the rejection policy. Rejected items can receive an appeal record and an independent appeal disposition. Appeal does not directly accept evidence or elevate the ceremony verdict.

Four distinct role seats are required in the successful path:
1. Submitter records the evidence reference and provenance.
2. Authenticity checker independently compares the observed source fingerprint and source reference with the submitted provenance.
3. Verifier independently validates the category-specific evidence and records PASS.
4. Acceptor is a separate authority that accepts the verified evidence.

No actor may occupy two seats on one evidence record. A role label is not proof of a real person's identity or authority; external appointment and authorization evidence remains required.

## Provenance and custody

Every submission binds:
- SHA-256 source fingerprint (fingerprint only; no source file or PII).
- Acquisition timestamp with timezone.
- Acquisition method from a closed vocabulary.
- Opaque source reference.
- Ordered chain-of-custody receipt references and digests.

The observed source fingerprint/reference must match the submitted provenance. Broken custody links, invalid fingerprints, missing timestamps, future timestamps and expired evidence fail closed. The default freshness window is 90 days; accepted records receive a re-verification due time. This offline validator checks metadata shape and chain continuity; it does not prove that a fingerprint came from a real artifact.

## Category-specific validation

- Facility/hardware: eight Repo34 readiness criteria; facility inspection and hardware readiness receipts.
- Publication channels: fourteen Repo34 publication/retrieval criteria; administrator, publication and independent retrieval references.
- Repo35 participant evidence: appointment/authority, in-person identity, independence/conflict, role criteria, witness organization and monitor-domain evidence.
- Repo36 supplemental gate validators: issuer registry, revocation receipts and authority chain. Repo36 is a mandatory external gate, not an extra Repo38 ledger row.
- Repo37 supplemental gate validators: trust-anchor custody, dual-control enrollment and two-channel fingerprint confirmation. Repo37 is a mandatory external gate, not an extra Repo38 ledger row.
- Preparation controls: facility date, preparation task completion and participant attendance.

Every Repo38 ledger item is categorized exactly once. The dashboard reconciles unsubmitted + intake_total = 151; accepted synthetic evidence is never included in accepted live totals.

## Rejection, appeal and no-elevation rule

Rejection requires a separate reviewer and a reason code. Appeals are submitted by the original submitter using an opaque reference and remain pending independent review. A reviewer distinct from submitter, authenticity checker, verifier, acceptor and rejector may uphold or reopen for resubmission. Reopening permits a new intake revision; it does not accept evidence or change the ceremony/production verdict. Rejection reasons are controlled codes, not free text. Repo39 does not issue ceremony GO.

## Synthetic simulation

python3 -m cpp simulate runs the full pipeline for all 151 ledger rows using synthetic-only references and four distinct synthetic roles. Expected result:
- 151 accepted synthetic.
- 0 accepted live.
- 151 remaining live.
- 604 hash-chained workflow events.
- Production BLOCKED_L0.
- Ceremony effect NONE.

This is a deterministic workflow test, not evidence acquisition or approval.

## Dependency-ordered acquisition plan

1. Facility and hardware readiness: inspect facility controls and each of the eight hardware items; record opaque evidence references, provenance and custody receipts.
2. Publication channels: publish/retrieve through the two independent channels; validate administrator authority and independent retrieval.
3. Repo35 participants: obtain nine appointment/authority records, independent in-person identity checks, independence/conflict declarations and role-specific verification.
4. Repo36 authority: verify issuer registry, authority chain and authenticated revocation receipts.
5. Repo37 custody: verify anchor custody, dual-control enrollment and matching fingerprints through two independent channels.
6. Repo39 intake: submit each Repo38 item, independently check source provenance, independently verify category evidence, and separately accept or reject.
7. Repo38 reconciliation: confirm all 151 unique items, live-only closure counts, and cross-repository gates. Ceremony remains NO-GO until the governed authority independently authorizes a new decision.

No acquisition step was performed by this build.

## CLI

- python3 -m cpp initialize
- python3 -m cpp dashboard
- python3 -m cpp live-evaluate
- python3 -m cpp simulate
- python3 -m cpp verify-audit
- python3 -m unittest discover -s tests -v
- ./ci.sh

Python standard library only. Default input is the read-only Repo38 ledger at ~/work/IndependentCeremonyReadinessAndEvidenceReconciliationProof/examples/repo34-missing-item-ledger.json.

## Limitations

No external evidence source is connected. The current live evaluation is a fixed no-evidence baseline, not a claim that any evidence source was queried. Real-world authenticity, identity, authority, facility inspection and physical custody require independent human/source verification outside this offline code.
