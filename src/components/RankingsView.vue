<script setup lang="ts">
import { computed, ref } from 'vue'
import { Award, Printer, Search, Trophy } from '@lucide/vue'
import type { StudentRecord, SubjectSummary } from '../types/grades'
import { computeCohortRankings, formatScore } from '../lib/gradeFormat'

const props = defineProps<{
  students: StudentRecord[]
  subjects: SubjectSummary[]
}>()

const emit = defineEmits<{
  (e: 'open-student', regNo: string): void
}>()

const filterQuery = ref('')

const rankings = computed(() => computeCohortRankings(props.students, props.subjects))

const topThree = computed(() => rankings.value.slice(0, 3))

const filteredRankings = computed(() => {
  const q = filterQuery.value.trim().toLowerCase()
  if (!q) return rankings.value
  return rankings.value.filter(
    (r) =>
      r.student.name.toLowerCase().includes(q) ||
      r.student.regNo.toLowerCase().includes(q) ||
      String(r.rank) === q,
  )
})

function rankBadgeClass(rank: number): string {
  if (rank === 1) {
    return 'border-amber-300 bg-amber-100 text-amber-900 dark:border-yellow-400/70 dark:bg-yellow-500/15 dark:text-yellow-300'
  }
  if (rank === 2) {
    return 'border-stone-300 bg-stone-200 text-stone-900 dark:border-zinc-300/60 dark:bg-zinc-400/15 dark:text-zinc-100'
  }
  if (rank === 3) {
    return 'border-orange-200 bg-orange-100 text-orange-900 dark:border-amber-400/60 dark:bg-amber-500/15 dark:text-amber-300'
  }
  return 'border-stone-200 bg-stone-50 text-stone-700 dark:border-stone-700 dark:bg-stone-800 dark:text-stone-300'
}
function printReport() {
  window.print()
}
</script>

<template>
  <section class="space-y-6">
    <!-- Top-3 Podium -->
    <div class="rounded-2xl border border-stone-200 bg-white p-5 shadow-xs sm:p-6 dark:border-stone-800 dark:bg-stone-900">
      <div class="flex items-start justify-between gap-3">
        <div class="min-w-0">
          <p class="text-xs font-medium text-[#162d4c] dark:text-sky-400">
            Consolidated Term I Standings
          </p>
          <h2 class="font-serif-display mt-1 text-2xl text-stone-950 sm:text-3xl dark:text-stone-100">
            Term I Rank Holders
          </h2>
          <p class="mt-1 text-xs leading-relaxed text-pretty text-stone-600 sm:text-sm dark:text-stone-300">
            Ranked by unweighted average across all {{ subjects.length }} courses.
          </p>
        </div>
        <button
          type="button"
          aria-label="Print or save PDF"
          class="no-print inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-stone-300 bg-white text-stone-700 transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] hover:bg-stone-50 hover:text-stone-950 active:scale-[0.97] sm:hidden dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200 dark:hover:bg-stone-700"
          @click="printReport"
        >
          <Printer aria-hidden="true" class="h-4 w-4" />
        </button>
        <button
          type="button"
          class="no-print hidden min-h-[40px] shrink-0 items-center gap-2 self-start rounded-lg border border-stone-300 bg-white px-3.5 py-2 text-xs font-medium text-stone-700 transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] hover:bg-stone-50 hover:text-stone-950 active:scale-[0.97] sm:inline-flex dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200 dark:hover:bg-stone-700 dark:hover:text-stone-100"
          @click="printReport"
        >
          <Printer aria-hidden="true" class="h-3.5 w-3.5" />
          Print / Save PDF
        </button>
      </div>

      <div class="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-3 sm:gap-4">
        <button
          v-for="item in topThree"
          :key="item.student.regNo"
          type="button"
          class="flex flex-col justify-between rounded-xl border p-4 text-left transition-[transform,border-color] duration-150 ease-[var(--ease-out)] hover:border-stone-400 active:scale-[0.97] dark:hover:border-stone-500"
          :class="
            item.rank === 1
              ? 'border-amber-300 bg-amber-50/50 dark:border-yellow-400/60 dark:bg-yellow-500/10'
              : item.rank === 2
                ? 'border-stone-200 bg-stone-50/60 dark:border-zinc-400/40 dark:bg-zinc-400/10'
                : 'border-stone-200 bg-stone-50/60 dark:border-amber-400/40 dark:bg-amber-500/10'
          "
          @click="emit('open-student', item.student.regNo)"
        >
          <div>
            <div class="flex items-center justify-between gap-2">
              <span
                class="font-mono-num inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-xs font-semibold"
                :class="rankBadgeClass(item.rank)"
              >
                <Trophy v-if="item.rank === 1" class="h-3 w-3" />
                <Award v-else class="h-3 w-3" />
                #{{ item.rank }}
              </span>
              <span class="font-mono-num text-xs text-stone-500 dark:text-stone-400">
                {{ item.student.regNo }}
              </span>
            </div>
            <p class="mt-2.5 truncate text-base font-semibold text-stone-950 dark:text-stone-100">
              {{ item.student.name }}
            </p>
          </div>

          <div class="mt-4 flex items-baseline justify-between border-t border-stone-200/70 pt-3 dark:border-stone-700/70">
            <div>
              <p class="text-xs text-stone-500 dark:text-stone-400">Unweighted Avg</p>
              <p class="font-mono-num text-xl font-semibold text-stone-950 dark:text-stone-100">
                {{ item.average.toFixed(2) }}
              </p>
            </div>
            <div class="text-right">
              <p class="text-xs text-stone-500 dark:text-stone-400">Total</p>
              <p class="font-mono-num text-sm font-medium text-stone-700 dark:text-stone-300">
                {{ formatScore(item.totalScore) }} / {{ item.maxPossible }}
              </p>
            </div>
          </div>
        </button>
      </div>
    </div>

    <!-- Full Consolidated Standings -->
    <div class="overflow-hidden rounded-2xl border border-stone-200 bg-white shadow-xs dark:border-stone-800 dark:bg-stone-900">
      <div class="flex flex-col justify-between gap-3 border-b border-stone-100 px-4 py-4 sm:flex-row sm:items-center sm:px-5 dark:border-stone-800">
        <h3 class="text-sm font-semibold text-stone-900 dark:text-stone-100">
          All Students ({{ filteredRankings.length }})
        </h3>
        <div class="no-print relative w-full sm:w-72">
          <label for="rankings-filter" class="sr-only">
            Filter students by name, registration number, or rank
          </label>
          <Search aria-hidden="true" class="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-stone-500 dark:text-stone-400" />
          <input
            id="rankings-filter"
            v-model="filterQuery"
            type="text"
            autocapitalize="none"
            autocorrect="off"
            enterkeyhint="search"
            placeholder="Filter by name, reg no, or rank…"
            class="min-h-[40px] w-full rounded-lg border border-stone-300 bg-white py-2 pr-3 pl-9 text-base text-stone-900 outline-none placeholder:text-stone-500 focus-visible:border-stone-900 focus-visible:ring-2 focus-visible:ring-stone-900/20 sm:text-sm dark:border-stone-700 dark:bg-stone-800 dark:text-stone-100 dark:placeholder:text-stone-400 dark:focus-visible:border-sky-400 dark:focus-visible:ring-sky-400/25"
          />
        </div>
      </div>

      <!-- Mobile Card List (<640px) -->
      <div class="divide-y divide-stone-100 sm:hidden dark:divide-stone-800">
        <button
          v-for="row in filteredRankings"
          :key="row.student.regNo"
          type="button"
          class="flex min-h-[56px] w-full items-center justify-between gap-3 px-4 py-3 text-left transition-colors duration-150 ease-out active:bg-stone-50 dark:active:bg-stone-800"
          @click="emit('open-student', row.student.regNo)"
        >
          <div class="flex min-w-0 items-center gap-3">
            <span
              class="font-mono-num inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border text-xs font-semibold"
              :class="rankBadgeClass(row.rank)"
            >
              #{{ row.rank }}
            </span>
            <div class="min-w-0">
              <p class="truncate text-sm font-medium text-stone-900 dark:text-stone-100">{{ row.student.name }}</p>
              <p class="font-mono-num mt-0.5 text-xs text-stone-500 dark:text-stone-400">
                {{ row.student.regNo }} · {{ row.aTierCount }} A
              </p>
            </div>
          </div>
          <div class="shrink-0 text-right">
            <p class="font-mono-num text-sm font-semibold text-stone-950 dark:text-stone-100">
              {{ row.average.toFixed(2) }}
            </p>
            <p class="font-mono-num text-xs text-stone-500 dark:text-stone-400">
              {{ formatScore(row.totalScore) }}
            </p>
          </div>
        </button>
      </div>

      <!-- Desktop Table (sm+) -->
      <div class="hidden overflow-x-auto sm:block">
        <table class="w-full text-left text-sm">
          <thead class="border-b border-stone-100 bg-stone-50/80 text-xs font-medium tracking-wider text-stone-500 uppercase dark:border-stone-800 dark:bg-stone-800/70 dark:text-stone-400">
            <tr>
              <th class="px-5 py-3">Rank</th>
              <th class="px-5 py-3">Reg No</th>
              <th class="px-5 py-3">Student</th>
              <th class="px-5 py-3 text-right">A-Tier</th>
              <th class="px-5 py-3 text-right">Total</th>
              <th class="px-5 py-3 text-right">Unweighted Avg</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-stone-100 dark:divide-stone-800">
            <tr
              v-for="row in filteredRankings"
              :key="row.student.regNo"
              class="transition-colors duration-150 ease-out hover:bg-stone-50 dark:hover:bg-stone-800/60"
            >
              <td class="px-5 py-3">
                <span
                  class="font-mono-num inline-block rounded border px-2 py-0.5 text-xs font-semibold"
                  :class="rankBadgeClass(row.rank)"
                >
                  #{{ row.rank }}
                </span>
              </td>
              <td class="font-mono-num px-5 py-3 text-xs text-stone-500 dark:text-stone-400">{{ row.student.regNo }}</td>
              <td class="px-5 py-3 font-medium text-stone-900 dark:text-stone-100">
                <button
                  type="button"
                  class="text-left font-medium text-stone-900 hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-stone-900 dark:text-stone-100 dark:focus-visible:outline-sky-400"
                  @click="emit('open-student', row.student.regNo)"
                >
                  {{ row.student.name }}
                </button>
              </td>
              <td class="font-mono-num px-5 py-3 text-right text-xs text-emerald-700 dark:text-emerald-400">
                {{ row.aTierCount }} / {{ row.completed }}
              </td>
              <td class="font-mono-num px-5 py-3 text-right text-stone-700 dark:text-stone-300">
                {{ formatScore(row.totalScore) }} / {{ row.maxPossible }}
              </td>
              <td class="font-mono-num px-5 py-3 text-right font-semibold text-stone-950 dark:text-stone-100">
                {{ row.average.toFixed(2) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</template>
