# Stage 5 Initial Zoom Out Review: [design_draft.md](file:///home/ani/Desktop/TMP/result_web/design_draft.md)

## Summary Verdict

**Needs major revision before implementation.** The draft clearly states the core problem (consolidating 7 two-page PDFs for ~38 students), but it leaves a critical privacy/architecture contradiction unresolved, omits three required design sections, and lacks data-integrity checks for PDF extraction.

---

## Blockers

### 1. Unresolved Privacy & Access Model Contradicts the Proposed Static Architecture
* **Reference:** [design_draft.md#L17](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L17), [L27](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L27), [L38](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L38), [L50-L54](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L50-L54)
* **Issue:** [Open Questions](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L38) asks whether the portal should be an open static site or gated behind a registration number + PIN/DOB check via a Next.js API route.
  * Shipping student grades as a static JSON file (or in a client bundle) on a public Vercel URL exposes every student's academic records to the public internet.
  * Conversely, adding a per-student PIN/DOB check conflicts with `CUJ 2` ([L50-L54](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L50-L54)), which displays a sortable student roster for each subject, and assumes PIN/DOB data exists when the source PDFs only contain grades.
  * Hosting institutional student records on a personal Vercel Hobby account also carries data-governance risk.
* **Recommendation:** Decide the access model now and align the architecture to it:
  * If **cohort-internal**: keep the JSON server-side only (never in `public/` or client bundles), gate the entire app behind a single cohort-level auth mechanism (e.g., server-side session/password gate or institutional SSO), and verify whether Vercel Hobby is permitted for institutional student data.
  * If **public**: remove individual student names and registration numbers from `CUJ 2` (show only anonymized distributions/metrics) and gate `CUJ 1` on the server.

### 2. Missing Required Document Sections
* **Reference:** [design_draft.md#L1-L54](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L1-L54)
* **Issue:** The document ends after `Critical User Journeys (CUJs)` and is missing:
  1. **Technical Plan:** No normalized JSON schema, no framework choice (Next.js vs. static SPA), no PDF parsing/normalization design, and no charting/UI implementation approach.
  2. **Alternatives Considered:** No comparison of simpler options (e.g., a shared Google Sheet / Excel workbook, a single generated static HTML report, or server-rendered pages vs. client-side JSON).
  3. **Detailed Implementation Plan:** No phased breakdown, file structure, or verification/test plan.
* **Recommendation:** Add `## Technical Plan`, `## Alternatives Considered`, and `## Detailed Implementation Plan` before writing code.

---

## Major Findings

### 3. No Data-Integrity or Reconciliation Plan for `pdfplumber` Extraction
* **Reference:** [design_draft.md#L15](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L15), [L17](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L17), [L24](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L24), [L26](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L26), [L39](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L39)
* **Issue:** Each of the 7 PDFs is two pages with varying assessment components per course, and *Organisational Behaviour.pdf* has 37 rows while the other 6 have 38. Automated PDF table extraction frequently breaks on multi-page splits, merged headers, or slight differences in student names/IDs across files. The draft has no validation step to catch silent extraction errors.
* **Recommendation:** Specify automated assertions in the Python extraction script:
  * Join students across PDFs strictly by normalized registration number (not name).
  * Assert that extracted component marks sum to `Total (100)` for every row.
  * Cross-check extracted per-grade row counts against the page-1 grade distribution table in each PDF, and define which source is authoritative if they differ.
  * Explicitly model missing subjects as `null` (`N/A` in UI) and exclude `N/A` entries from subject mean/median calculations.

### 4. Premature Optimization and Speculative Scope (YAGNI)
* **Reference:** [design_draft.md#L25](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L25), [L38](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L38), [L46](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L46)
* **Issue:**
  * **"Sub-50ms Autolookup" and `⌘K` / `/` shortcut plumbing:** Filtering ~38 student records in memory is trivial (<1ms) and does not warrant a latency target or custom command-palette/keyboard-shortcut infrastructure.
  * **Per-student PIN/DOB API route:** Building custom credential verification for 38 static rows adds backend complexity and requires sourcing/storing PII (DOBs/PINs) that does not exist in the PDFs.
* **Recommendation:** Cut custom command-palette shortcuts and latency SLAs; use a standard search input with simple substring matching. If authentication is required, use a single shared/platform gate rather than building a custom PIN/DOB store.

---

## Nits

### 5. Inconsistent Cohort Size Numbers
* **Reference:** [design_draft.md#L24](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L24), [L39](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L39)
* **Issue:** `Goals` says `~36 students per course`, while `Open Questions` states `37 table rows` and `38` in the other 6 PDFs.
* **Recommendation:** Update `Goals` to match the observed counts (37–38 students).

### 6. Ambiguous "Position Relative to the Cohort"
* **Reference:** [design_draft.md#L19](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L19), [L48](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L48)
* **Issue:** `The Problem` ([L19](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L19)) says "position relative to the cohort" (which implies rank/percentile), while `CUJ 1` ([L48](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L48)) says "how each score compares to the subject mean/distribution".
* **Recommendation:** Clarify that only comparison to subject mean/distribution is in scope, or explicitly state if rank/percentile is computed and whether it is visible to other students.

### 7. Unneeded Open Question on Grade Point Scale
* **Reference:** [design_draft.md#L40](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L40)
* **Issue:** Confirming letter-to-grade-point mapping (`A PLUS` = 10, etc.) is unnecessary if the source PDFs do not include it and official SGPA is already a Non-Goal ([L31](file:///home/ani/Desktop/TMP/result_web/design_draft.md#L31)).
* **Recommendation:** Move grade-point mapping to `Non-Goals` unless it is present in the source PDFs.
