# Decision Log - HarvestIQ

## Decision 001: Transaction Type Classification

**Date:** 25 December 2026  
**Source:** Client clarification from Karthikeyan

Based on the client's understanding of the transaction records:

- PUR/Purchase and Kharid represent purchases from farmers.
- SALE and Desp represent sales by Bhavani Turmeric Traders to buyers.

**Qualification:** The client stated that this classification reflects his current understanding and has not yet been independently confirmed.

## Decision 002: Farmer and Buyer Anonymisation

**Farmer identifiers:**
- Farmer identifiers must be anonymised in clean datasets and other applicable outputs, in accordance with the BRD.
- The final farmer-code mapping must be consistent.

**Buyer identifiers:**
- Leave buyer identifiers unchanged for now, following the client's instruction.
- Buyer anonymisation is not specified in the current documents and remains undecided.

**Assumption:** Buyer identifiers will remain unchanged until the client provides a revised requirement.

**Status:** Client clarification received. Implementation pending identity-mapping checks.

## Decision 003: Farmer Identity Conflicts

**Date:** 25 December 2026

The client could not provide a resolution for conflicting farmer identities.

The following cases require data review:
- 101 farmer names associated with multiple party codes.
- 15 party codes associated with multiple farmer names.
- 80 farmer transaction rows with missing party codes.

**Status:** Pending data review. No automatic identity-matching rule approved.

## Decision 004: Submission Deliverables

**Date:** 25 December 2026  
**Deadline:** 12 January 2027

The client requested confirmation of readiness for the project report and demo video.

- Project report: Readiness not yet confirmed.
- Demo video: Readiness not yet confirmed.

**Status:** Pending verification. Neither deliverable is marked as met or missed at this stage.

## Decision 005: Implementation and Verification Status

**Date:** 25 December 2026

- Quantity standardisation to Quintals completed.
- Quantity conversion tests: 4 passed.
- Existing validation tests: 19 passed.
- Total automated tests: 23 passed.
- Privacy scan: no farmer-name or phone-number matches found in 74 scanned CSV files.
- Raw and clean CSV files are excluded from Git tracking.

**Outstanding items:**
- Farmer identity mapping requires data-review approval.
- Farmer anonymised codes have not yet been generated.
- Buyer identifiers remain unchanged according to client instruction.

**Status:** Partially completed. Farmer anonymisation is blocked pending identity-resolution guidance.