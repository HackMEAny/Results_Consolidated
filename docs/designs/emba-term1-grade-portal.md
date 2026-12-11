# IIM Bodh Gaya EMBA Term-1 Grade Portal

*   **Author:** ani
*   **Status:** Proposed
*   **Date:** 2026-12-11

--------------------------------------------------------------------------------

## Overview

A static Vue 3 web application for IIM Bodh Gaya E-MBA Batch II (2026–28) Term I that turns seven separate per-subject PDF grade sheets into a single searchable portal. Users can look up any student in real time by name or registration number and inspect performance and grade distributions across all seven Term-1 subjects.

## The Problem

Term-1 grades are currently distributed as seven separate, two-page PDF files (one per course: *Advanced Information Technology*, *Design Thinking*, *Managerial Accounting*, *Marketing Management 1*, *Microeconomics*, *Organisational Behaviour*, and *Statistics for Management*). To see how a student performed across the term—or to compare a student's score against the class—someone has to open seven different PDFs, locate the student's row in each, and manually cross-reference the grade distribution table on page 1.

**Proposed Solution:** Run a one-time offline Python script (`pdfplumber`) to extract and validate all seven PDFs into a single normalized JSON dataset (`src/data/grades.json`), and serve a static Vite + Vue 3 + TypeScript application on Vercel Hobby (free tier) with:
1. Instant client-side typeahead autolookup by student name or registration number.
2. A consolidated student view showing all seven subjects, assessment component breakdowns, final grades, and comparison against each subject's mean and distribution.
3. An all-subjects explorer displaying official grade distributions, class summary metrics, and sortable subject rosters.

## Goals

*   **Unified Lookup:** Consolidate all 7 Term-1 subject PDFs (37–38 students per course) into one normalized, validated JSON dataset with zero manual transcription.
*   **Real-Time Autolookup:** Filter and display matching students on every keystroke by registration number or name, with keyboard navigation (`ArrowUp`, `ArrowDown`, `Enter`, `Escape`).
*   **All-Subjects Visual Clarity:** Show per-subject component scores (varying by course), total marks out of 100, final grade, and cohort grade distribution charts for all 7 courses.
*   **Zero-Cost Static Hosting:** Deploy as a pure static Vite + Vue 3 SPA on Vercel Hobby (free tier) with no backend server or database.

## Non-Goals

*   **Authentication / Access Gating:** By owner decision, the portal is an open static SPA with no login or passphrase gate.
*   **Official SGPA / Credit Calculation:** The source PDFs do not include course credits, grade-point mappings, or official SGPA. Computing an unofficial GPA or letter-to-point mapping is out of scope unless official credit weights are supplied later.
*   **Runtime PDF Upload / Admin CMS:** Users will not upload new PDFs through the browser; updates happen by re-running the local extraction script and redeploying.
*   **Multi-Term / Historical Comparison:** Only Term I of E-MBA Batch II (2026–28) is in scope.
*   **Grade Editing or Dispute Workflows:** The portal is read-only.

## Open Questions

*   **Cohort Discrepancy in Organisational Behaviour:** *Organisational Behaviour.pdf* contains 37 table rows while the other 6 PDFs contain 38. Confirm whether one student dropped/was omitted; until confirmed, the missing subject entry renders as `N/A` and is excluded from that subject's mean/median.

## Critical User Journeys (CUJs)

### CUJ 1: Real-Time Student Lookup

*   **Given**: A user opens the portal on desktop or mobile and focuses the search input.
*   **When**: They type part of a student's name or registration number and select a result from the live dropdown.
*   **Then**: The page immediately renders that student's consolidated Term-1 view across all 7 subjects, showing component marks, total out of 100, final grade, and how each score compares to the subject mean and distribution.

### CUJ 2: All-Subjects Cohort Inspection

*   **Given**: A user switches to the "All Subjects" view.
*   **When**: They select any of the 7 Term-1 courses.
*   **Then**: The view displays the official grade distribution chart (counts per grade band from page 1 of the PDF), class summary metrics (mean, median, highest), and a sortable student roster for that subject.

--------------------------------------------------------------------------------

## Technical Plan (Architecture)

### 1. System Architecture & Data Flow

```text
[7 Term-1 PDFs (local)]
        │
        ▼  (one-time offline Python script: scripts/extract_grades.py)
[src/data/grades.json]  ──► imported at build time by Vite
        │
        ▼  (Vite + Vue 3 + TypeScript Static SPA on Vercel Hobby)
┌──────────────────────────────────────────────────────────┐
│ App.vue (in-memory store over ~38 students, 7 subjects)  │
└───────┬──────────────────────────────────────────────────┘
        ├──► StudentLookup.vue (typeahead + 7-subject cards + comparison chart)
        └──► SubjectsExplorer.vue (7-subject selector + distribution chart + roster)
```

### 2. Offline PDF Extraction & Validation (`scripts/extract_grades.py`)

Each PDF has 2 pages:
*   **Page 1, Table 1:** Official Grade Distribution (`Grade`, `Range of Marks/Points*`, `No of Students`).
*   **Page 1, Table 2 + Page 2, Table 1:** Student rows (`Sr No`, `Reg No`, `Name`, variable assessment component columns, `Total (100)`, `Grade`, `Attendance`, `Re-evaluation`, `Make-up Exam.`, `Final Grade`, `Remarks`).

**Extraction & Integrity Rules:**
*   **Join Key:** Normalize `Reg No` (trim whitespace, uppercase) across all 7 PDFs. Never join by student name.
*   **Dynamic Components:** Parse each subject's header row to capture its specific assessment columns and max marks (e.g., `CP (20)`, `Quiz (20)`) as an ordered array of `{ key, label, maxMarks }`.
*   **Validation Assertions (fail-fast on error):**
    1. Every student row's component scores must sum to `Total (100)` within floating-point tolerance (`0.01`).
    2. For each subject, the count of students per `Final Grade` (or `Grade` when `Final Grade` is blank) must match the Page-1 Grade Distribution table counts; if any mismatch occurs, log a hard error and halt.
    3. Students present in some PDFs but absent in another (e.g., the 38th student in *Organisational Behaviour*) get `null` for that subject and are excluded from mean/median calculations.

### 3. Normalized Data Schema (`src/data/grades.json`)

```json
{
  "metadata": {
    "institution": "IIM Bodh Gaya",
    "program": "E-MBA Batch II (2026-28)",
    "term": "Term I",
    "generatedAt": "2026-12-11T00:00:00Z"
  },
  "subjects": [
    {
      "id": "ait",
      "name": "Advanced Information Technology",
      "instructor": "Dr. Charu Naithani",
      "components": [{ "key": "cp", "label": "CP", "maxMarks": 20 }],
      "distribution": [{ "grade": "A PLUS", "range": "90.00 - 100.00", "count": 1 }],
      "stats": { "count": 36, "mean": 78.4, "median": 79.0, "max": 92.0, "min": 58.0 }
    }
  ],
  "students": [
    {
      "regNo": "EMBA...",
      "name": "Student Name",
      "results": {
        "ait": {
          "scores": { "cp": 18.0 },
          "total": 85.0,
          "grade": "A MINUS",
          "finalGrade": "A MINUS",
          "attendance": "P",
          "remarks": ""
        }
      }
    }
  ]
}
```

### 4. UI / UX Design (Vue 3 + Tailwind CSS)

*   **Typography & Layout:** Clean academic-editorial light theme with tabular monospace numerals (`tabular-nums`) for marks, totals, and counts, plus responsive mobile cards.
*   **Autolookup Search (`StudentLookup.vue`):** Single search input with instant client-side substring matching (over ~38 records in memory) on `name` and `regNo`, highlighted match text, and keyboard navigation (`ArrowUp`/`ArrowDown`/`Enter`/`Esc`).
*   **Visualizations (`Chart.js` via `vue-chartjs` or lightweight SVG charts):**
    *   *Student View:* Horizontal comparison bars per subject showing student `Total (100)` against subject `mean` and `max`.
    *   *All-Subjects View:* Bar chart of the official grade distribution bands with hover counts, plus a sortable student roster.
*   **Print / Save PDF:** `@media print` CSS rules so `window.print()` produces a clean single-page student grade summary.

--------------------------------------------------------------------------------

## Alternatives Considered

### Alternative A: Nuxt (Vue 3) with Server-Gated JSON

*   **Pros:** Keeps `grades.json` server-side behind an HTTP-only session cookie.
*   **Cons:** Requires server routes, environment secrets, and a shared cohort passphrase step.
*   **Reason for Rejection:** Owner selected a pure static Vite + Vue 3 SPA without authentication.

### Alternative B: Vite + Vue 3 + Firebase (Firestore + Firebase Auth)

*   **Pros:** Supports per-student logins and live database edits without redeploying.
*   **Cons:** Requires Firebase project setup, Auth onboarding for 38 students, and Firestore security rules for a ~40 KB read-only dataset.
*   **Reason for Rejection:** Unnecessary operational overhead for a static single-term cohort dataset.

### Alternative C: Shared Google Sheet / Static HTML Export

*   **Pros:** Zero code or hosting setup.
*   **Cons:** No real-time autolookup, poor mobile readability, and no interactive subject distribution charts.
*   **Reason for Rejection:** Does not meet the UI/UX, autolookup, or visual exploration requirements.

--------------------------------------------------------------------------------

## Non-Functional Requirements

*   **Privacy Trade-off (Accepted Risk):** Because this is a pure static SPA with no authentication, all ~38 students' names, registration numbers, and marks are bundled into the client build and publicly readable if hosted on a public URL.
*   **Performance & Latency:** With ~38 students and 7 subjects (~40 KB JSON), in-memory filtering and chart rendering execute in <5 ms with zero network round-trips after initial page load.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

### Target Files to Create/Modify

#### 1. `scripts/extract_grades.py` (Create)
*   **Type / Scope:** Python CLI extraction and validation script (`pdfplumber`).
*   **Proposed Changes:** Parse all 7 PDFs from `/home/ani/Documents/IIM_Bodhgaya/Classes/Term_1/EMBA BATCH-II,TERM-1 ,Gradesheet Pdf`, normalize `Reg No` and variable component columns, run sum-to-total and grade-distribution reconciliation assertions, compute subject stats (`mean`, `median`, `max`, `min`, `count`), and write `src/data/grades.json`.

#### 2. `src/data/grades.json` (Create — generated)
*   **Type / Scope:** Static JSON dataset imported by Vue components.
*   **Proposed Changes:** Generated output from `scripts/extract_grades.py`.

#### 3. `package.json`, `tsconfig.json`, `vite.config.ts`, `index.html`, `vercel.json` (Create)
*   **Type / Scope:** Vite + Vue 3 + TypeScript + Tailwind CSS + Lucide Vue Next configuration.
*   **Proposed Changes:** Initialize Vite project dependencies and Vercel SPA build config.

#### 4. `src/types/grades.ts` & `src/data/index.ts` (Create)
*   **Type / Scope:** TypeScript interfaces and typed data export.
*   **Proposed Changes:** Define `PortalData`, `SubjectSummary`, `StudentRecord`, `SubjectResult` interfaces and export typed `grades.json`.

#### 5. `src/App.vue` & `src/style.css` (Create)
*   **Type / Scope:** Root Vue shell, navigation tabs ("Student Lookup" / "All Subjects"), and Tailwind + `@media print` styles.
*   **Proposed Changes:** Manage active tab and selected student/subject state; render header with batch metadata and view switcher.

#### 6. `src/components/StudentLookup.vue` (Create)
*   **Type / Scope:** Real-time autolookup and student transcript view.
*   **Proposed Changes:** Typeahead search input (`Reg No` / `Name`, keyboard nav, highlighted matches), 7-subject breakdown cards with dynamic component scores, score-vs-mean visual comparison bars, and print button.

#### 7. `src/components/SubjectsExplorer.vue` (Create)
*   **Type / Scope:** All-subjects cohort analytics view.
*   **Proposed Changes:** 7-subject selector cards, interactive grade distribution bar chart, class summary stats, and sortable student roster (clicking a student opens their view in `StudentLookup.vue`).

### Verification Plan

*   **PDF Extraction Validation:** Run `python3 scripts/extract_grades.py` and verify zero assertion errors (component sums match `Total (100)`, grade counts match Page-1 distribution tables, missing OB student recorded as `null`).
*   **Build & Typecheck:** Run `npm run build` and `vue-tsc --noEmit` with zero errors.
*   **Manual UI/UX Check:** Test autolookup keyboard navigation (`ArrowDown`, `Enter`, `Esc`), missing subject rendering (`N/A`), responsive layout on mobile/desktop, and `window.print()` layout.

--------------------------------------------------------------------------------

*Drafted with EGM*