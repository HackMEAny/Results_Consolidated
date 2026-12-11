# Student-to-Peer Comparison Feature

*   **Author:** ani
*   **Status:** Proposed
*   **Date:** 2026-12-11

--------------------------------------------------------------------------------

## Overview

Add a side-by-side comparison mode to the IIM Bodh Gaya E-MBA Term-1 Grade Portal so a user inspecting a student can compare that student's marks and grades across all seven Term-1 courses against one selected peer (or benchmark such as class mean and top score) in a single responsive view.

## The Problem

Currently, [StudentLookup.vue](file:///home/ani/Desktop/TMP/result_web/src/components/StudentLookup.vue) displays only one student at a time against each course's class mean. If a student wants to see how their scores compare against a specific peer (e.g., a study-group partner) across all seven subjects—or compare component-level strengths in a specific course—they must switch back and forth in the search box and memorize numbers.

**Proposed Solution:** Add a lightweight "Compare with…" picker directly inside the active student view in [StudentLookup.vue](file:///home/ani/Desktop/TMP/result_web/src/components/StudentLookup.vue) (using the same real-time autolookup list over `portalData.students`) to render a 2-student side-by-side breakdown across all 7 courses, plus an expandable per-course component comparison.

## Goals

*   **1-on-1 Peer Comparison:** Allow selecting one comparison student from the existing 36-student dataset using real-time autolookup by name or registration number.
*   **7-Course Delta Clarity:** Show both students' `Total (100)`, `Final Grade`, and exact point difference (`+4.5` / `-2.0`) for every Term-1 course, plus unweighted term average delta.
*   **Mobile-First Scannability:** Keep comparison rows readable on `375px` viewports without horizontal table scrolling, preserving `tabular-nums` alignment and `shrink-0` badges.
*   **Zero New Dependencies:** Build using existing Vue 3, Tailwind CSS, and `portalData` in memory.

## Non-Goals

*   **Multi-Student Matrix (3+ Peers):** Comparing more than 2 students simultaneously is out of scope because it breaks mobile readability and adds UI clutter for little gain.
*   **Anonymous / Blind Mode Toggle:** Since the portal is already an open static SPA with all 36 names visible, adding separate anonymization rules only for comparison is out of scope unless requested.
*   **Cross-Term Comparison:** Only Term I of E-MBA Batch II (2026–28) is in scope.

## Open Questions

*   **Default Comparison Benchmark:** When a user enables comparison before picking a peer, should it show an empty peer picker only, or also offer quick presets like "Cohort Topper (by term average)"?
*   **Component-Level Drilldown:** Should component-level comparison (e.g., `Quiz`, `Mid Term`, `End Term`) appear inline on every course card or only when a user expands/taps a course?

## Critical User Journeys (CUJs)

### CUJ 1: Compare Two Students Across All 7 Courses

*   **Given**: A user has selected Student A in `StudentLookup.vue`.
*   **When**: They click "Compare with…" and pick Student B from the real-time autolookup dropdown.
*   **Then**: The view displays a summary comparison header (unweighted term average for A vs. B and net difference) followed by a 7-course visual bar comparison and delta badges (`A - B`) for each subject.

### CUJ 2: Clear or Swap Comparison Peer

*   **Given**: A user is viewing Student A vs. Student B.
*   **When**: They click "Swap" to make Student B the primary student, or click "Exit Compare" (`X`).
*   **Then**: Either Student B becomes the primary student (with A as peer, or cleared), or the view returns cleanly to Student A's single-student transcript.

--------------------------------------------------------------------------------

## Technical Plan (Architecture)

### 1. Component Structure & Data Flow

To avoid duplicating typeahead filtering, keyboard navigation (`ArrowUp`/`ArrowDown`/`Enter`/`Esc`), and match highlighting, extract the search dropdown into a shared input component (`StudentSearchInput.vue`) used by both primary lookup and the peer picker:

```text
App.vue
  └── StudentLookup.vue (selectedRegNo, compareRegNo)
        ├── StudentSearchInput.vue (Primary student picker)
        ├── StudentSearchInput.vue (Peer picker — excludes selectedRegNo)
        └── ComparisonPanel.vue (shown when selectedStudent && compareStudent)
              ├── Term Average Summary (A avg vs B avg, net delta)
              ├── 7-Course Dual-Bar Chart (A vs B + Class Mean tick + delta)
              └── Expandable Course Component Diffs (tap course to inspect)
```

### 2. State & Interaction Rules

*   **State:** `compareRegNo: ref<string | null>(null)` inside `StudentLookup.vue` (reset to `null` if `selectedRegNo` becomes `null`).
*   **Self-Compare Prevention:** Filter `students` passed to the peer `StudentSearchInput` to exclude `selectedRegNo`.
*   **Quick Actions:**
    *   **Swap:** Swaps `selectedRegNo` and `compareRegNo` in one click.
    *   **Exit Compare:** Sets `compareRegNo = null`, returning to the single-student transcript without losing `selectedRegNo`.
    *   **Topper Preset:** Optional 1-click button next to the peer input to select the student with the highest unweighted Term-1 average (excluding `selectedRegNo`).

### 3. Comparison Calculation & Edge Cases

*   **Course Delta:** `delta = scoreA - scoreB` formatted with explicit sign (`+4.5`, `-2.0`, `0.0`).
*   **Missing Subject (`undefined` result):** If either student has no recorded result for a course, render `N/A` for that student's score/grade and `—` for the delta; exclude that course from the head-to-head win/loss count.
*   **Unweighted Term Average:** Computed independently per student over their recorded courses, with net difference `avgA - avgB`.

### 4. Mobile & Print Layout

*   **Mobile (`<640px`):** Each of the 7 courses renders as a stacked card (Course Name + Delta badge on row 1; Student A bar/score/grade on row 2; Student B bar/score/grade on row 3) with `tabular-nums` and `shrink-0` on all scores and badges.
*   **Expandable Component Diff:** Clicking any course card toggles an inline list of that course's components (`label`, `A score`, `B score`, `/ maxMarks`), keeping the default view compact on mobile.
*   **Print:** `@media print` hides the peer search box and action buttons while keeping the side-by-side comparison cards intact.

--------------------------------------------------------------------------------

## Alternatives Considered

### Alternative A: Multi-Student Comparison Matrix (3–5 Peers)

*   **Pros:** Lets a small group compare scores in one table.
*   **Cons:** Requires wide multi-column tables that force horizontal scrolling on `<640px` mobile screens and overcrowd bar charts.
*   **Reason for Rejection:** Breaks mobile scannability (`Cards Over Wide Tables`) for an uncommon workflow.

### Alternative B: Separate Top-Level "Compare" Tab

*   **Pros:** Keeps `StudentLookup.vue` focused strictly on single-student viewing.
*   **Cons:** Forces users who already found a student to switch tabs and re-select that student before picking a peer.
*   **Reason for Rejection:** Extra navigation step with no benefit; launching comparison directly inside the active student view preserves context.

### Alternative C: All Component Diffs Expanded by Default

*   **Pros:** Displays every assessment component (`Quiz`, `Mid Term`, `End Term`) without an extra click.
*   **Cons:** Turns the page into 30+ comparison rows on mobile, hiding the 7-course overview.
*   **Reason for Rejection:** Keeping component diffs collapsed until a course is tapped preserves a compact 7-course summary.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

### Target Files to Create/Modify

#### 1. `src/lib/gradeFormat.ts` (Modify)
*   **Type / Scope:** Shared formatting and calculation helpers.
*   **Proposed Changes:** Add `formatDelta(diff: number): string` (returns `+X.X`, `-X.X`, or `0.0`) and `computeStudentSummary(student: StudentRecord, subjects: SubjectSummary[])` (returns `{ average: number; completed: number; bestSubjectName: string; bestGrade: string }`) so `StudentLookup.vue` and `ComparisonPanel.vue` share identical math with zero duplicated logic.

#### 2. `src/components/StudentSearchInput.vue` (Create)
*   **Type / Scope:** Reusable real-time autolookup component.
*   **Proposed Changes:** Extract the typeahead input, match-highlighting (`highlightParts`), keyboard navigation (`ArrowUp`, `ArrowDown`, `Enter`, `Escape`), select-all-on-focus, and click-outside dismissal from `StudentLookup.vue`. Props: `students`, `modelValue: string | null`, `excludeRegNo?: string | null`, `label`, `placeholder`, `keepQueryOnSelect?: boolean`. Emits `update:modelValue` and `clear`.

#### 3. `src/components/ComparisonPanel.vue` (Create)
*   **Type / Scope:** 1-on-1 peer comparison UI component.
*   **Proposed Changes:** Props: `primaryStudent`, `peerStudent`, `subjects`. Emits `swap`, `close`, `open-subject`. Renders:
    *   Header summary card comparing unweighted term average (`A` vs `B` and net delta), courses completed, and head-to-head course wins (`A ahead / B ahead / Tied`, excluding courses where either student is `N/A`).
    *   7-course comparison list (mobile stacked cards `<640px`, aligned rows `sm+`) showing Student A bar/score/grade, Student B bar/score/grade, class-mean tick, and `A - B` delta badge.
    *   Click-to-expand per-course component breakdown showing each component's label, max marks, Student A score, and Student B score side by side.

#### 4. `src/components/StudentLookup.vue` (Modify)
*   **Type / Scope:** Student lookup and comparison container.
*   **Proposed Changes:** Replace inline search markup with `StudentSearchInput.vue`. Add `isComparing` and `compareRegNo` state (reset when `selectedRegNo` is cleared). Add a `"Compare with…"` button in the selected student header; when active, show a second `StudentSearchInput.vue` (excluding `selectedRegNo`) plus a `"Cohort Topper"` quick-select button. When `compareStudent` is selected, render `ComparisonPanel.vue` in place of the single-student breakdown.

### Verification Plan

*   **Build & Typecheck:** Run `pnpm build` (`vue-tsc -b && vite build`) with zero errors.
*   **Desktop & Mobile E2E (Playwright against `pnpm preview`):**
    *   Select Student A, open `"Compare with…"`, confirm Student A is excluded from peer suggestions, and select Student B.
    *   Verify 7 course comparison rows render, click one course to expand component diffs, test `"Swap"`, and test `"Exit Compare"`.
    *   Verify `document.documentElement.scrollWidth <= 375` at `375×812` mobile viewport and `0` console errors.

--------------------------------------------------------------------------------

*Drafted with EGM*
