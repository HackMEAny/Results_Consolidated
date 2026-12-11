# Multi-Member Student Comparison (2–4 Students)

*   **Author:** ani
*   **Status:** Proposed
*   **Date:** 2026-12-11

--------------------------------------------------------------------------------

## Overview

Extend the existing 1-on-1 peer comparison in [ComparisonPanel.vue](file:///home/ani/Desktop/TMP/result_web/src/components/ComparisonPanel.vue) to support comparing **2 to 4 students simultaneously** across all seven Term-1 courses, using stacked per-course comparison cards that stay readable on mobile without horizontal table scrolling.

## The Problem

The current comparison mode only supports two students (`A` vs `B`). Study groups, project teams, or faculty advisors often want to compare 3 or 4 students together across all Term-1 courses. Without multi-member comparison, users must run repeated 1-on-1 swaps and manually track scores across pairs.

**Proposed Solution:** Replace the single `compareRegNo` peer slot in [StudentLookup.vue](file:///home/ani/Desktop/TMP/result_web/src/components/StudentLookup.vue) with a bounded list of comparison peers (`compareRegNos`, max 3 additional peers for 4 total students), and generalize [ComparisonPanel.vue](file:///home/ani/Desktop/TMP/result_web/src/components/ComparisonPanel.vue) to render color-coded multi-student summary chips, per-course stacked bars, and side-by-side component diffs.

## Goals

*   **Multi-Peer Selection (2–4 Students):** Allow adding up to 3 peers alongside the primary student using the existing real-time [StudentSearchInput.vue](file:///home/ani/Desktop/TMP/result_web/src/components/StudentSearchInput.vue), preventing duplicates.
*   **Group-Wide Term Overview:** Display each member's unweighted Term-1 average, courses completed, and strongest course in a unified summary strip.
*   **Mobile-Safe Course Breakdown:** Render each of the 7 courses as a stacked card with one horizontal bar, score, and grade badge per member (plus the class-mean marker), avoiding wide multi-column tables on `<640px` viewports.
*   **Expandable Component Comparison:** Tap any course card to compare assessment component scores across all selected members.

## Non-Goals

*   **Unbounded Group Size (5+ Students):** Capping at 4 students keeps bar colors distinguishable and prevents mobile cards from becoming excessively tall. Users needing all 36 students already have [SubjectsExplorer.vue](file:///home/ani/Desktop/TMP/result_web/src/components/SubjectsExplorer.vue).
*   **Pairwise `N × N` Delta Matrix:** Computing every pair's delta (`A-B`, `A-C`, `B-C`) adds noise; instead, show each member's rank/gap relative to the group leader or primary student.
*   **Persistent Saved Groups / URL Sharing:** Comparison selections remain in session memory unless requested later.

## Open Questions

*   **Group Cap (4 vs 5):** Confirm whether a maximum of **4 students total** (1 primary + 3 peers) is sufficient, or if study groups typically have 5 members.
*   **Row Ordering Inside Each Course:** Should bars inside each course card stay in the user's **fixed selection order** (consistent color/position top-to-bottom) or **auto-sort highest-to-lowest** per course?
*   **Baseline Reference:** When comparing 3–4 students, should deltas (if shown) be relative to the **Primary Student (`A`)** or the **Course Mean**?

## Critical User Journeys (CUJs)

### CUJ 1: Build a 3-to-4 Member Comparison Group

*   **Given**: A user has selected a primary student in `StudentLookup.vue` and opened Compare mode.
*   **When**: They add 2 or 3 peers via the peer autolookup input (or quick-add `"Cohort Topper"`).
*   **Then**: Selected peers appear as removable color-coded chips, and `ComparisonPanel.vue` updates immediately to show all selected members across the summary strip and all 7 courses.

### CUJ 2: Inspect Course & Component Differences Across the Group

*   **Given**: A user is viewing a 3- or 4-member comparison.
*   **When**: They tap any of the 7 course cards.
*   **Then**: The card expands to show each assessment component (`Quiz`, `Mid Term`, `End Term`, etc.) with every selected member's score aligned in `tabular-nums` against the component's max marks.

### CUJ 3: Remove or Promote a Group Member

*   **Given**: A user is viewing a 3- or 4-member comparison.
*   **When**: They click `×` on a peer chip (or promote a peer to primary).
*   **Then**: The peer is removed immediately; if 1 peer remains, the view stays in comparison mode; if 0 peers remain, it returns cleanly to the single-student transcript.

--------------------------------------------------------------------------------

## Technical Plan (Architecture)

### 1. Component & State Flow

```text
StudentLookup.vue (selectedRegNo, compareRegNos[0..2])
  ├── StudentSearchInput.vue (Primary picker; excludeRegNos = compareRegNos)
  ├── Peer Toolbar (when isComparing)
  │     ├── StudentSearchInput.vue (clearOnSelect = true, disabled when members == 4)
  │     ├── "Cohort Topper" quick-add button
  │     └── Selected Peer Chips (color dot + name + remove ×)
  └── ComparisonPanel.vue (members = [primary, ...peers], max 4)
        ├── Member Summary Strip (2-col mobile / 4-col desktop)
        ├── 7-Course Stacked Bar Cards (1 color-coded bar per member + mean tick)
        └── Expandable Component Diffs (per-component scores across all members)
```

### 2. Color & Identity Assignment

*   Assign a deterministic 4-slot palette by member index:
    *   Slot 0 (Primary): `stone-900`
    *   Slot 1 (Peer 1): `amber-500`
    *   Slot 2 (Peer 2): `sky-600`
    *   Slot 3 (Peer 3): `emerald-600`
*   Every member chip, summary card, course bar, and component score uses its slot color dot so users can track each student visually without repeating full names inside every row.

### 3. Generalizing `StudentSearchInput.vue`

*   Replace `excludeRegNo?: string | null` with `excludeRegNos?: string[]` so neither the primary student nor any already-added peer appears in the peer dropdown.
*   Add `clearOnSelect?: boolean` (default `false`): when `true` for the peer picker, selecting a student emits `update:modelValue` and clears the input so the user can immediately type the next peer's name.

### 4. Multi-Member Course & Component Layout

*   **Course Card Header:** Course name + highest-scoring member badge (or `"Tied"`), plus chevron to expand component breakdown.
*   **Course Bars:** One horizontal track per member (`total` width `0–100%`, `class mean` vertical tick), `shrink-0` numeric `total`, and `Grade` badge (`N/A` if missing).
*   **Expanded Component Breakdown:** For each component in `subj.components`, display the component label + `maxMarks`, followed by a compact `2×2` (or `flex-wrap`) grid of member scores with their slot color dot and `tabular-nums` value—keeping `<640px` mobile screens free of horizontal scrolling.

### 5. Edge Cases & Controls

*   **Cap Enforcement:** Once `compareRegNos.length === 3` (4 total students), disable the peer input and `"Cohort Topper"` button with a `"Max 4 students"` label.
*   **Remove / Promote:** Clicking `×` on a peer chip removes it from `compareRegNos` (if empty, exits comparison mode cleanly). Clicking `"Make Primary"` on a peer swaps it into `selectedRegNo`.

--------------------------------------------------------------------------------

## Alternatives Considered

### Alternative A: Multi-Column Table Matrix (1 Column per Student)

*   **Pros:** Familiar spreadsheet-style side-by-side columns on desktop.
*   **Cons:** Forces horizontal scrolling on `<640px` mobile viewports when 3–4 students + course name + grade columns are shown.
*   **Reason for Rejection:** Breaks mobile scannability (`Cards Over Wide Tables`).

### Alternative B: Radar / Spider Chart Across 7 Courses

*   **Pros:** Fits 3–4 student profiles into one compact polygon graphic.
*   **Cons:** Overlapping lines for 4 students become cluttered on phones, obscures exact `Total (100)` and `Grade` values, and requires an external charting library.
*   **Reason for Rejection:** Stacked horizontal bars preserve exact numeric legibility with zero new dependencies.

### Alternative C: Unlimited Member Selection

*   **Pros:** No 4-student cap.
*   **Cons:** Distinct slot colors break down past 4–5 members and stacked course cards become too tall; full-cohort ranking is already handled by `SubjectsExplorer.vue`.
*   **Reason for Rejection:** Duplicates the subject roster while hurting visual clarity.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

### Target Files to Create/Modify

#### 1. `src/components/StudentSearchInput.vue` (Modify)
*   **Type / Scope:** Reusable real-time autolookup input.
*   **Proposed Changes:** Replace `excludeRegNo?: string | null` with `excludeRegNos?: string[]` so multiple already-selected students can be filtered out of the dropdown. Add `clearOnSelect?: boolean` (default `false`) and `disabled?: boolean` (default `false`) so the peer picker clears immediately after adding a member and disables once 4 total students are reached.

#### 2. `src/components/ComparisonPanel.vue` (Modify)
*   **Type / Scope:** Multi-member comparison view (2–4 students).
*   **Proposed Changes:** Replace `primaryStudent` + `peerStudent` props with `members: StudentRecord[]` (2 to 4 items, `members[0]` is primary) and `subjects: SubjectSummary[]`. Emits `remove-peer(regNo: string)`, `promote-peer(regNo: string)`, `close`, and `open-subject(subjectId: string)`. Updates:
    *   Assign fixed slot colors (`stone-900`, `amber-500`, `sky-600`, `emerald-600`) per member index.
    *   Render responsive `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4` member summary cards with unweighted term average, delta vs. primary (`members[0]`), and per-peer `Make Primary` / `Remove` actions.
    *   Render 7-course stacked bar rows (one bar per member + class mean tick + `Total (100)` + `Grade` badge) and show the leading student's badge in the course header.
    *   Expandable component diffs render each component as a compact wrapped grid of slot-colored scores (`label`, member scores, `/ maxMarks`).

#### 3. `src/components/StudentLookup.vue` (Modify)
*   **Type / Scope:** Student lookup and multi-member group state manager.
*   **Proposed Changes:** Replace `compareRegNo: ref<string | null>(null)` with `compareRegNos: ref<string[]>([])` (max length 3). Update peer `StudentSearchInput.vue` to use `excludeRegNos = [selectedRegNo, ...compareRegNos]`, `clearOnSelect = true`, and `disabled = compareRegNos.length >= 3`. Render removable color-coded peer chips below the peer input, update `"Cohort Topper"` to add the highest-averaging non-selected student, and pass `comparisonMembers = [selectedStudent, ...peerStudents]` to `ComparisonPanel.vue` when `peerStudents.length >= 1`.

### Verification Plan

*   **Build & Typecheck:** Run `pnpm build` (`vue-tsc -b && vite build`) with zero TypeScript or bundler errors.
*   **Mobile & Desktop E2E (Playwright against `pnpm preview`):**
    *   Select primary student, open Compare mode, add 3 peers (4 total) including `"Cohort Topper"`.
    *   Confirm duplicate students are excluded from `#peer-search` and the peer input disables at 4 members.
    *   Expand a course card to verify all 4 members' component scores render cleanly.
    *   Remove peers via chip `×` until 0 peers remain and confirm clean return to single-student view.
    *   Verify `document.documentElement.scrollWidth <= 375` at `375×812` and `0` console errors.

--------------------------------------------------------------------------------

*Drafted with EGM*
