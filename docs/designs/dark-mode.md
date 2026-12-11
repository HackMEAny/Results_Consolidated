# Dark Mode Theme Toggler & Contrast-Verified Palette

*   **Author:** ani
*   **Status:** Proposed
*   **Date:** 2026-12-11

--------------------------------------------------------------------------------

## Overview

Add a persistent light/dark theme toggle to the IIM Bodh Gaya E-MBA Term-1 Grade Portal header, using a single `.dark` class strategy in Tailwind CSS v4 with every dark-mode text, badge, bar, and border pair measured to pass WCAG 1.4.3 AA (`>= 4.5:1`) and 1.4.11 AA (`>= 3:1`).

## The Problem

The portal currently renders only in light mode (`#faf9f6` paper, `#ffffff` cards, `#162d4c` navy accent). Simply inverting light classes in dark mode breaks legibility: `#162d4c` text becomes unreadable on `#1c1917` surfaces, pastel grade badges (`emerald-50`, `sky-50`, `amber-50`, `rose-50`) glare against dark cards, and `stone-500` (`#78716c`) drops below `4.5:1` on dark stone backgrounds.

**Proposed Solution:** Configure Tailwind v4's class-based dark variant (`@custom-variant dark (&:where(.dark, .dark *));`) in [style.css](file:///home/ani/Desktop/TMP/result_web/src/style.css), add an inline pre-paint script in [index.html](file:///home/ani/Desktop/TMP/result_web/index.html) to prevent flash of light theme, add a compact theme toggle button in [App.vue](file:///home/ani/Desktop/TMP/result_web/src/App.vue), and adapt every surface, grade badge, bar track, and accent token with measured dark-mode contrast.

## Goals

*   **Instant, Flash-Free Theme Switching:** Toggle between light and dark modes in one tap/click, persisted in `localStorage` (`theme: 'light' | 'dark'`), defaulting to OS preference when unset.
*   **Single Switching Mechanism:** Use only the `.dark` class on `document.documentElement` (no conflicting CSS `prefers-color-scheme` blocks).
*   **Verified Dark Contrast:** Every dark-mode text/background pair (neutral text, grade badges, delta badges, `#162d4c` accent replacements, and `Class Mean` rose tick) must measure `>= 4.5:1` (text) and `>= 3:1` (UI graphics/borders).
*   **Mobile Chrome Sync:** Update `<meta name="theme-color">` on toggle (`#ffffff` light / `#1c1917` dark) so mobile browser status bars match the header.

## Non-Goals

*   **Three-Way System/Light/Dark Menu:** Keep a simple 2-state toggle (Light / Dark) initialized from OS preference, rather than a multi-option dropdown.
*   **Print-Mode Dark Theme:** `@media print` continues to force white paper and black ink regardless of active screen theme.

## Open Questions

*   **Header Toggle Placement on `<640px` Mobile:** Confirm placing a compact `40×40px` icon button (`Sun` / `Moon` with `aria-label`) on the top-right of the header row next to the logo, keeping the 3-tab navigation row cleanly below.

## Critical User Journeys (CUJs)

### CUJ 1: Toggle Theme & Persist Across Reloads

*   **Given**: A user opens the portal in light mode (or OS dark mode).
*   **When**: They click the theme toggle button in the header.
*   **Then**: `document.documentElement` toggles `.dark`, `<meta name="theme-color">` updates, `localStorage` saves the choice, and reloading the page renders the chosen theme immediately with zero light-mode flash.

### CUJ 2: Inspect Grades, Charts & Badges in Dark Mode

*   **Given**: Dark mode is active.
*   **When**: The user browses Student Lookup, Group Comparison, All Subjects, and Rankings.
*   **Then**: All surfaces, muted captions, grade badges (`A+` through `W`), class-mean ticks, and focus rings remain clearly legible with zero washed-out or glaring light-mode remnants.

--------------------------------------------------------------------------------

## Technical Plan (Architecture)

### 1. Theme Initialization & Toggle Flow

```text
[index.html <head> inline script (before paint)]
  ├─ reads localStorage.getItem('theme')
  ├─ falls back to matchMedia('(prefers-color-scheme: dark)').matches
  └─ sets/removes .dark on <html> + updates <meta name="theme-color">

[useTheme.ts composable]
  ├─ reactive isDark ref synced with <html>.classList
  ├─ toggleTheme() flips .dark, writes localStorage('theme'), updates <meta name="theme-color">
  └─ consumed by ThemeToggle button in App.vue header
```

### 2. Tailwind v4 Dark Variant & Surface Tokens (`src/style.css`)

*   Register class-based dark mode in `src/style.css`:
    `@custom-variant dark (&:where(.dark, .dark *));`
*   Force light colors inside `@media print` (`.dark` overrides never darken printed PDFs).
*   Update `index.html` `<body>` base classes:
    `bg-[#faf9f6] text-stone-900 dark:bg-stone-950 dark:text-stone-100`

### 3. Contrast-Verified Dark Palette Mapping

All dark pairs measured against `#0c0a09` (`stone-950` page), `#1c1917` (`stone-900` card), and `#292524` (`stone-800` elevated/track):

| Role | Light Class | Dark Class | Measured Dark Contrast |
| --- | --- | --- | --- |
| Primary text | `text-stone-950` / `900` | `dark:text-stone-100` | `16.03:1` on `stone-900` |
| Secondary text | `text-stone-600` / `700` | `dark:text-stone-300` | `11.74:1` on `stone-900` |
| Muted captions | `text-stone-500` | `dark:text-stone-400` | `6.93:1` (`6.01:1` on `stone-800`) |
| Card / borders | `bg-white border-stone-200` | `dark:bg-stone-900 dark:border-stone-800` | — |
| Elevated / tracks | `bg-stone-50` / `bg-stone-100` | `dark:bg-stone-800/80` / `dark:bg-stone-800` | — |
| Accent text | `text-[#162d4c]` | `dark:text-sky-400` | `8.16:1` on `stone-900` |
| Primary CTA / active card | `bg-[#162d4c] text-white` | `dark:bg-blue-600 dark:border-blue-500` | `5.17:1` (`white` on `blue-600`) |
| A-Tier badge | `bg-emerald-50 text-emerald-800` | `dark:bg-emerald-950 dark:text-emerald-300 dark:border-emerald-800` | `9.94:1` |
| B-Tier badge | `bg-sky-50 text-sky-800` | `dark:bg-sky-950 dark:text-sky-300 dark:border-sky-800` | `8.32:1` |
| C-Tier badge | `bg-amber-50 text-amber-800` | `dark:bg-amber-950 dark:text-amber-300 dark:border-amber-800` | `10.39:1` |
| D/F/W badge | `bg-rose-50 text-rose-800` | `dark:bg-rose-950 dark:text-rose-300 dark:border-rose-800` | `8.27:1` |
| Mean tick (1.4.11) | `bg-rose-600 ring-white` | `dark:bg-rose-500 dark:ring-stone-900` | `4.13:1` on `stone-800` |

### 4. Accessibility & Focus Rings

*   Update `focus-visible` ring utilities (`focus-visible:ring-stone-900`, `focus-visible:outline-stone-900`) with `dark:focus-visible:ring-sky-400` / `dark:focus-visible:outline-sky-400` so keyboard focus indicators stay `>= 3:1` in dark mode.
*   Header toggle button (`min-h-[40px] min-w-[40px]`) exposes dynamic `aria-label` (`"Switch to dark mode"` / `"Switch to light mode"`) and `aria-pressed="isDark"`.

--------------------------------------------------------------------------------

## Alternatives Considered

### Alternative A: OS-Only `prefers-color-scheme` (No Toggle)

*   **Pros:** Zero JavaScript state, no `localStorage`, and no header control.
*   **Cons:** Users cannot override the theme inside the portal.
*   **Reason for Rejection:** Does not satisfy the explicit request for a theme toggler.

### Alternative B: Global CSS `filter: invert(1)`

*   **Pros:** Single-line dark mode with no per-component classes.
*   **Cons:** Inverts semantic grade hues (green `A` turns magenta, blue `B` turns orange) and produces unverified contrast.
*   **Reason for Rejection:** Breaks color meaning and WCAG contrast guarantees.

### Alternative C: 3-Way `System / Light / Dark` Switcher

*   **Pros:** Allows explicit reset to OS preference after manual toggling.
*   **Cons:** Adds a dropdown or 3-segment control to an already compact mobile header.
*   **Reason for Rejection:** Extra chrome for little gain; defaulting to OS preference on first load and using a 1-tap toggle keeps the header clean.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

### Target Files to Create/Modify

#### 1. `index.html` (Modify)
*   **Type / Scope:** Pre-paint theme initialization and body base classes.
*   **Proposed Changes:** Add an inline `<script>` in `<head>` to read `localStorage.getItem('theme')` (or `prefers-color-scheme: dark`), toggle `.dark` on `document.documentElement`, and set `<meta name="theme-color">` to `#ffffff` or `#1c1917` before first paint. Add `dark:bg-stone-950 dark:text-stone-100` to `<body>`.

#### 2. `src/style.css` (Modify)
*   **Type / Scope:** Tailwind v4 dark variant and print reset.
*   **Proposed Changes:** Add `@custom-variant dark (&:where(.dark, .dark *));` after `@import "tailwindcss";` and ensure `@media print` forces light text/background regardless of `.dark`.

#### 3. `src/composables/useTheme.ts` (Create)
*   **Type / Scope:** Vue composable for theme state.
*   **Proposed Changes:** Export `useTheme()` returning `{ isDark, toggleTheme }`. Syncs `.dark` on `document.documentElement`, persists `'light' | 'dark'` in `localStorage`, and updates `<meta name="theme-color">`.

#### 4. `src/lib/gradeFormat.ts` (Modify)
*   **Type / Scope:** Shared badge color utilities.
*   **Proposed Changes:** Update `gradeBadgeClass()` to return contrast-verified dark variants alongside existing light classes (`dark:bg-emerald-950 dark:text-emerald-300 dark:border-emerald-800`, `sky`, `amber`, `rose`).

#### 5. `src/App.vue` (Modify)
*   **Type / Scope:** Root shell, header toggle button, and footer.
*   **Proposed Changes:** Add dark classes to header, nav pill container, active/inactive tabs, and footer. Add a `40×40px` `Sun` / `Moon` toggle button next to the logo with `aria-label`, `aria-pressed`, `active:scale-[0.97]`, and `dark:focus-visible:ring-sky-400`.

#### 6. `src/components/StudentSearchInput.vue` (Modify)
*   **Type / Scope:** Shared combobox input and dropdown.
*   **Proposed Changes:** Add dark surface, border, placeholder, disabled, highlight (`<mark>`), and listbox option styles (`dark:bg-stone-900`, `dark:border-stone-700`, `dark:bg-stone-800` active option, `dark:bg-amber-500/30 dark:text-amber-200` highlight).

#### 7. `src/components/StudentLookup.vue` (Modify)
*   **Type / Scope:** Landing snapshot, single-student view, and subject cards.
*   **Proposed Changes:** Apply dark surface/border/text/track/accent classes across the KPI strip, Course Means & Score Spread chart, student header, `All-Subjects Score vs. Class Mean` chart (`dark:bg-rose-500 dark:ring-stone-900` tick), and 7 course breakdown cards.

#### 8. `src/components/ComparisonPanel.vue` (Modify)
*   **Type / Scope:** Multi-member comparison cards and expanded component table.
*   **Proposed Changes:** Add dark variants for `SLOT_COLORS` (`bg-sky-400`/`bg-stone-100` or dark-safe card tints `dark:bg-stone-800/70`, `dark:bg-amber-950/30`, `dark:bg-sky-950/30`, `dark:bg-emerald-950/30`), summary cards, bar tracks, `deltaBadgeClass`, and expanded component table.

#### 9. `src/components/SubjectsExplorer.vue` (Modify)
*   **Type / Scope:** Subject selector, grade distribution, and roster.
*   **Proposed Changes:** Add dark variants for subject cards (inactive `dark:bg-stone-900`, active `dark:bg-blue-600`), distribution bars, filter chip, mobile cards, and desktop table.

#### 10. `src/components/RankingsView.vue` (Modify)
*   **Type / Scope:** Podium cards, filter input, and standings table.
*   **Proposed Changes:** Add dark variants for `rankBadgeClass` (`#1` `dark:bg-amber-950 dark:text-amber-300 dark:border-amber-700`), podium cards, filter input, mobile cards, and desktop table.

### Verification Plan

*   **Build & Typecheck:** Run `pnpm build` (`vue-tsc -b && vite build`) with zero errors.
*   **Playwright E2E (`pnpm preview`):**
    *   Click the theme toggle button, verify `<html>` gains `.dark`, `<meta name="theme-color">` updates to `#1c1917`, and `localStorage.getItem('theme') === 'dark'`.
    *   Reload the page and verify `.dark` persists immediately.
    *   Walk all 4 views (Landing, Student Lookup, Group Comparison with expanded table, All Subjects, Rankings) in dark mode with `0` console errors and `0` horizontal overflow at `375×812`.

--------------------------------------------------------------------------------

*Drafted with EGM*
