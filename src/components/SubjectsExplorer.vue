<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { ArrowUpDown, FilterX, Printer } from '@lucide/vue'
import type { StudentRecord, SubjectSummary } from '../types/grades'
import { formatScore, gradeBadgeClass, gradeBarClass, shortGrade } from '../lib/gradeFormat'

const props = defineProps<{
  subjects: SubjectSummary[]
  students: StudentRecord[]
  activeSubjectId: string
}>()

const emit = defineEmits<{
  (e: 'update:activeSubjectId', id: string): void
  (e: 'open-student', regNo: string): void
}>()

type SortField = 'total' | 'name' | 'regNo'
const sortField = ref<SortField>('total')
const sortAsc = ref(false)
const gradeFilter = ref<string | null>(null)

watch(
  () => props.activeSubjectId,
  () => {
    gradeFilter.value = null
  },
)

const activeSubject = computed(
  () => props.subjects.find((s) => s.id === props.activeSubjectId) ?? props.subjects[0],
)

const maxBandCount = computed(() =>
  Math.max(1, ...activeSubject.value.distribution.map((b) => b.count)),
)

const activeBands = computed(() =>
  activeSubject.value.distribution.filter((b) => b.count > 0),
)

const zeroBands = computed(() =>
  activeSubject.value.distribution.filter((b) => b.count === 0),
)

const roster = computed(() => {
  const subjId = activeSubject.value.id
  const rows = props.students
    .map((s) => ({
      regNo: s.regNo,
      name: s.name,
      result: s.results[subjId] ?? null,
    }))
    .filter((row) => {
      if (!gradeFilter.value) return true
      return row.result?.finalGrade === gradeFilter.value
    })

  rows.sort((a, b) => {
    let cmp = 0
    if (sortField.value === 'total') {
      cmp = (a.result?.total ?? -1) - (b.result?.total ?? -1)
    } else if (sortField.value === 'name') {
      cmp = a.name.localeCompare(b.name)
    } else {
      cmp = a.regNo.localeCompare(b.regNo)
    }
    return sortAsc.value ? cmp : -cmp
  })

  return rows
})

function toggleSort(field: SortField) {
  if (sortField.value === field) {
    sortAsc.value = !sortAsc.value
  } else {
    sortField.value = field
    sortAsc.value = field !== 'total'
  }
}

function toggleGradeFilter(grade: string) {
  gradeFilter.value = gradeFilter.value === grade ? null : grade
}

function printReport() {
  window.print()
}
</script>

<template>
  <section class="space-y-6">
    <!-- Subject Selector: horizontal snap strip on mobile, grid on sm+ -->
    <div class="no-print -mx-4 flex snap-x snap-mandatory gap-3 overflow-x-auto px-4 pb-2 sm:mx-0 sm:grid sm:grid-cols-2 sm:overflow-visible sm:px-0 sm:pb-0 lg:grid-cols-4">
      <button
        v-for="subj in subjects"
        :key="subj.id"
        type="button"
        class="min-h-[44px] w-[72vw] shrink-0 snap-start rounded-xl border p-4 text-left transition-[transform,border-color,background-color] duration-150 ease-[var(--ease-out)] active:scale-[0.97] sm:w-auto"
        :class="
          subj.id === activeSubject.id
            ? 'border-[#162d4c] bg-[#162d4c] text-white shadow-sm dark:border-blue-500 dark:bg-blue-600'
            : 'border-stone-200 bg-white text-stone-900 hover:border-stone-400 dark:border-stone-800 dark:bg-stone-900 dark:text-stone-100 dark:hover:border-stone-600'
        "
        @click="emit('update:activeSubjectId', subj.id)"
      >
        <p class="truncate text-sm font-semibold">{{ subj.name }}</p>
        <p
          class="mt-0.5 truncate text-xs"
          :class="subj.id === activeSubject.id ? 'text-stone-300 dark:text-blue-100' : 'text-stone-500 dark:text-stone-400'"
        >
          {{ subj.instructor }}
        </p>
        <div
          class="font-mono-num mt-3 flex items-center justify-between text-xs"
          :class="subj.id === activeSubject.id ? 'text-stone-200 dark:text-blue-50' : 'text-stone-600 dark:text-stone-300'"
        >
          <span>Mean {{ subj.stats.mean }}</span>
          <span>Top {{ subj.stats.max }}</span>
        </div>
      </button>
    </div>

    <!-- Subject Detail + Grade Distribution -->
    <div class="rounded-2xl border border-stone-200 bg-white p-4 shadow-xs sm:p-6 dark:border-stone-800 dark:bg-stone-900">
      <div class="flex flex-col justify-between gap-3 border-b border-stone-100 pb-4 sm:flex-row sm:items-end dark:border-stone-800">
        <div class="flex items-start justify-between gap-3">
          <div class="min-w-0">
            <p class="text-xs font-medium text-[#162d4c] dark:text-sky-400">
              Course Overview · {{ activeSubject.stats.count }} Students
            </p>
            <h2 class="font-serif-display mt-0.5 text-2xl text-stone-950 sm:text-3xl dark:text-stone-100">
              {{ activeSubject.name }}
            </h2>
            <p class="mt-0.5 text-xs text-stone-600 sm:text-sm dark:text-stone-300">Coordinator: {{ activeSubject.instructor }}</p>
          </div>
          <button
            type="button"
            aria-label="Print or save PDF"
            class="no-print inline-flex min-h-[36px] shrink-0 items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-2.5 py-1.5 text-xs font-medium text-stone-700 transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] hover:bg-stone-50 hover:text-stone-950 active:scale-[0.97] sm:hidden dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200 dark:hover:bg-stone-700"
            @click="printReport"
          >
            <Printer class="h-3.5 w-3.5" />
            Print
          </button>
        </div>

        <div class="flex flex-col items-stretch gap-2.5 sm:items-end">
          <button
            type="button"
            class="no-print hidden min-h-[40px] items-center gap-2 rounded-lg border border-stone-300 bg-white px-3.5 py-2 text-xs font-medium text-stone-700 transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] hover:bg-stone-50 hover:text-stone-950 active:scale-[0.97] sm:inline-flex dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200 dark:hover:bg-stone-700"
            @click="printReport"
          >
            <Printer class="h-3.5 w-3.5" />
            Print / Save PDF
          </button>
          <div class="font-mono-num grid grid-cols-4 gap-3 text-left text-xs sm:gap-4 sm:text-right">
            <div>
              <p class="text-stone-500 dark:text-stone-400">Mean</p>
              <p class="mt-0.5 text-sm font-semibold text-stone-900 sm:text-base dark:text-stone-100">{{ activeSubject.stats.mean }}</p>
            </div>
            <div>
              <p class="text-stone-500 dark:text-stone-400">Median</p>
              <p class="mt-0.5 text-sm font-semibold text-stone-900 sm:text-base dark:text-stone-100">{{ activeSubject.stats.median }}</p>
            </div>
            <div>
              <p class="text-stone-500 dark:text-stone-400">High</p>
              <p class="mt-0.5 text-sm font-semibold text-emerald-700 sm:text-base dark:text-emerald-400">{{ activeSubject.stats.max }}</p>
            </div>
            <div>
              <p class="text-stone-500 dark:text-stone-400">Low</p>
              <p class="mt-0.5 text-sm font-semibold text-stone-700 sm:text-base dark:text-stone-300">{{ activeSubject.stats.min }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Grade Distribution Chart -->
      <div class="mt-3.5 sm:mt-5">
        <div class="flex items-center justify-between gap-2">
          <h3 class="text-xs font-medium text-stone-600 dark:text-stone-300">
            Grade distribution (tap bar to filter)
          </h3>
          <button
            v-if="gradeFilter"
            type="button"
            class="inline-flex items-center gap-1 rounded-md bg-stone-100 px-2.5 py-1 text-xs font-medium text-stone-700 hover:bg-stone-200 dark:bg-stone-800 dark:text-stone-200 dark:hover:bg-stone-700"
            @click="gradeFilter = null"
          >
            <FilterX class="h-3.5 w-3.5" />
            Clear {{ shortGrade(gradeFilter) }}
          </button>
        </div>

        <div class="mt-2.5 space-y-1 sm:mt-3 sm:space-y-1.5">
          <button
            v-for="band in activeBands"
            :key="band.grade"
            type="button"
            class="grid min-h-[36px] w-full grid-cols-12 items-center gap-2.5 rounded-lg px-1.5 py-1 text-left transition-colors duration-150 ease-out sm:min-h-[40px] sm:gap-3 sm:px-2"
            :class="
              gradeFilter === band.grade
                ? 'bg-stone-100 ring-1 ring-stone-400 dark:bg-stone-800 dark:ring-stone-500'
                : 'hover:bg-stone-50 dark:hover:bg-stone-800/60'
            "
            @click="toggleGradeFilter(band.grade)"
          >
            <span class="col-span-2 flex items-center">
              <span
                class="inline-block w-9 shrink-0 rounded border px-1.5 py-0.5 text-center text-xs font-semibold"
                :class="gradeBadgeClass(band.grade)"
              >
                {{ shortGrade(band.grade) }}
              </span>
            </span>
            <span class="font-mono-num hidden text-xs text-stone-500 sm:col-span-3 sm:block dark:text-stone-400">
              {{ band.range || '—' }}
            </span>
            <div class="col-span-8 h-3.5 overflow-hidden rounded bg-stone-100 sm:col-span-6 sm:h-4 dark:bg-stone-800">
              <div
                class="h-full w-full origin-left rounded transition-transform duration-200 ease-[var(--ease-out)]"
                :class="gradeBarClass(band.grade)"
                :style="{ transform: `scaleX(${band.count / maxBandCount})` }"
              ></div>
            </div>
            <span class="font-mono-num col-span-2 shrink-0 text-right text-xs font-semibold text-stone-900 sm:col-span-1 dark:text-stone-100">
              {{ band.count }}
            </span>
          </button>
        </div>

        <p v-if="zeroBands.length > 0" class="mt-2.5 border-t border-stone-100 pt-2.5 text-xs text-stone-500 dark:border-stone-800 dark:text-stone-400">
          0 students in:
          <span class="font-mono-num text-stone-500 dark:text-stone-400">
            {{ zeroBands.map((b) => shortGrade(b.grade)).join(', ') }}
          </span>
        </p>
      </div>
    </div>

    <!-- Sortable Roster -->
    <div class="overflow-hidden rounded-2xl border border-stone-200 bg-white shadow-xs dark:border-stone-800 dark:bg-stone-900">
      <div class="flex flex-col justify-between gap-2 border-b border-stone-100 px-4 py-3.5 sm:flex-row sm:items-center sm:px-5 dark:border-stone-800">
        <h3 class="text-sm font-semibold text-stone-900 dark:text-stone-100">
          Subject Roster ({{ roster.length }})
        </h3>
        <div class="flex flex-wrap items-center gap-1.5 sm:hidden">
          <button
            v-for="field in (['total', 'name', 'regNo'] as const)"
            :key="field"
            type="button"
            class="min-h-[36px] rounded-lg border px-2.5 py-1 text-xs font-medium transition-[transform,background-color,border-color] duration-150 ease-[var(--ease-out)] active:scale-[0.97]"
            :class="
              sortField === field
                ? 'border-stone-900 bg-stone-900 text-white dark:border-blue-500 dark:bg-blue-600'
                : 'border-stone-200 bg-stone-50 text-stone-600 dark:border-stone-700 dark:bg-stone-800 dark:text-stone-300'
            "
            @click="toggleSort(field)"
          >
            {{ field === 'total' ? 'Score' : field === 'name' ? 'Name' : 'Reg No' }}
          </button>
        </div>
        <span class="hidden text-xs text-stone-500 sm:inline dark:text-stone-400">Click any student to open full Term I view</span>
      </div>

      <!-- Mobile Card List (<640px) -->
      <div class="divide-y divide-stone-100 sm:hidden dark:divide-stone-800">
        <button
          v-for="row in roster"
          :key="row.regNo"
          type="button"
          class="flex min-h-[56px] w-full items-center justify-between gap-3 px-4 py-3 text-left transition-colors duration-150 ease-out active:bg-stone-50 dark:active:bg-stone-800"
          @click="emit('open-student', row.regNo)"
        >
          <div class="min-w-0">
            <p class="truncate text-sm font-medium text-stone-900 dark:text-stone-100">{{ row.name }}</p>
            <p class="font-mono-num mt-0.5 text-xs text-stone-500 dark:text-stone-400">{{ row.regNo }}</p>
          </div>
          <div class="flex shrink-0 items-center gap-2.5">
            <span class="font-mono-num text-sm font-semibold text-stone-950 dark:text-stone-100">
              {{ row.result ? formatScore(row.result.total) : 'N/A' }}
            </span>
            <span
              v-if="row.result"
              class="inline-block w-8 rounded border px-1.5 py-0.5 text-center text-xs font-semibold"
              :class="gradeBadgeClass(row.result.finalGrade)"
            >
              {{ shortGrade(row.result.finalGrade) }}
            </span>
          </div>
        </button>
      </div>

      <!-- Desktop Table (sm+) -->
      <div class="hidden overflow-x-auto sm:block">
        <table class="w-full text-left text-sm">
          <thead class="border-b border-stone-100 bg-stone-50/80 text-xs font-medium tracking-wider text-stone-500 uppercase dark:border-stone-800 dark:bg-stone-800/70 dark:text-stone-400">
            <tr>
              <th class="px-5 py-3">
                <button type="button" class="inline-flex items-center gap-1 hover:text-stone-900 dark:hover:text-stone-100" @click="toggleSort('regNo')">
                  Reg No <ArrowUpDown class="h-3 w-3" />
                </button>
              </th>
              <th class="px-5 py-3">
                <button type="button" class="inline-flex items-center gap-1 hover:text-stone-900 dark:hover:text-stone-100" @click="toggleSort('name')">
                  Student <ArrowUpDown class="h-3 w-3" />
                </button>
              </th>
              <th class="px-5 py-3 text-right">
                <button type="button" class="inline-flex items-center gap-1 hover:text-stone-900 dark:hover:text-stone-100" @click="toggleSort('total')">
                  Total (100) <ArrowUpDown class="h-3 w-3" />
                </button>
              </th>
              <th class="px-5 py-3 text-right">Grade</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-stone-100 dark:divide-stone-800">
            <tr
              v-for="row in roster"
              :key="row.regNo"
              class="transition-colors duration-150 ease-out hover:bg-stone-50 dark:hover:bg-stone-800/60"
            >
              <td class="font-mono-num px-5 py-3 text-xs text-stone-500 dark:text-stone-400">{{ row.regNo }}</td>
              <td class="px-5 py-3 font-medium text-stone-900 dark:text-stone-100">
                <button
                  type="button"
                  class="text-left font-medium text-stone-900 hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-stone-900 dark:text-stone-100 dark:focus-visible:outline-sky-400"
                  @click="emit('open-student', row.regNo)"
                >
                  {{ row.name }}
                </button>
              </td>
              <td class="font-mono-num px-5 py-3 text-right font-semibold text-stone-900 dark:text-stone-100">
                {{ row.result ? formatScore(row.result.total) : 'N/A' }}
              </td>
              <td class="px-5 py-3 text-right">
                <span
                  v-if="row.result"
                  class="inline-block rounded border px-2 py-0.5 text-xs font-semibold"
                  :class="gradeBadgeClass(row.result.finalGrade)"
                >
                  {{ shortGrade(row.result.finalGrade) }}
                </span>
                <span v-else class="text-xs text-stone-500 dark:text-stone-400">N/A</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</template>
