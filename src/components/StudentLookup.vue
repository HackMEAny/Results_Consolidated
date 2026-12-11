<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { ChevronDown, GitCompareArrows, Printer, TrendingDown, TrendingUp } from '@lucide/vue'
import type { StudentRecord, SubjectSummary } from '../types/grades'
import {
  computeCohortRankings,
  computeStudentSummary,
  formatScore,
  gradeBadgeClass,
  gradeBarClass,
  nextGradeGap,
  shortGrade,
} from '../lib/gradeFormat'
import StudentSearchInput from './StudentSearchInput.vue'
import ComparisonPanel from './ComparisonPanel.vue'

const props = defineProps<{
  students: StudentRecord[]
  subjects: SubjectSummary[]
  selectedRegNo: string | null
  initialCompareRegNos?: string[]
}>()

const emit = defineEmits<{
  (e: 'select-student', regNo: string | null): void
  (e: 'update:compare-reg-nos', regNos: string[]): void
  (e: 'open-subject', subjectId: string): void
}>()

const isComparing = ref((props.initialCompareRegNos?.length ?? 0) > 0)
const compareRegNos = ref<string[]>([...(props.initialCompareRegNos ?? [])].slice(0, 3))
const expandedCards = ref<Record<string, boolean>>({})

const allCardsExpanded = computed(
  () => props.subjects.length > 0 && props.subjects.every((s) => expandedCards.value[s.id]),
)

function toggleCard(id: string) {
  expandedCards.value[id] = !expandedCards.value[id]
}

function toggleAllCards() {
  const next = !allCardsExpanded.value
  const map: Record<string, boolean> = {}
  for (const s of props.subjects) map[s.id] = next
  expandedCards.value = map
}

watch(
  compareRegNos,
  (val) => {
    emit('update:compare-reg-nos', val)
  },
  { deep: true },
)

const selectedStudent = computed(
  () => props.students.find((s) => s.regNo === props.selectedRegNo) ?? null,
)

const peerStudents = computed(() =>
  compareRegNos.value
    .map((reg) => props.students.find((s) => s.regNo === reg))
    .filter((s): s is StudentRecord => s !== undefined),
)

const comparisonMembers = computed(() =>
  selectedStudent.value ? [selectedStudent.value, ...peerStudents.value] : [],
)

const isGroupFull = computed(() => compareRegNos.value.length >= 3)

const excludedForPeer = computed(() => {
  const list = [...compareRegNos.value]
  if (props.selectedRegNo) list.unshift(props.selectedRegNo)
  return list
})

watch(
  () => props.selectedRegNo,
  (regNo) => {
    if (!regNo) {
      isComparing.value = false
      compareRegNos.value = []
    } else {
      compareRegNos.value = compareRegNos.value.filter((r) => r !== regNo)
    }
  },
)

function chooseStudent(regNo: string | null) {
  emit('select-student', regNo)
}

function addPeer(regNo: string | null) {
  if (!regNo || regNo === props.selectedRegNo) return
  if (compareRegNos.value.includes(regNo) || compareRegNos.value.length >= 3) return
  compareRegNos.value = [...compareRegNos.value, regNo]
}

function removePeer(regNo: string) {
  compareRegNos.value = compareRegNos.value.filter((r) => r !== regNo)
  if (compareRegNos.value.length === 0) {
    isComparing.value = false
  }
}

function promotePeer(regNo: string) {
  if (!props.selectedRegNo) return
  const prevPrimary = props.selectedRegNo
  compareRegNos.value = compareRegNos.value.map((r) => (r === regNo ? prevPrimary : r))
  emit('select-student', regNo)
}

function backToOverview() {
  isComparing.value = false
  compareRegNos.value = []
  emit('select-student', null)
}

function openCompare() {
  isComparing.value = true
}

function closeCompare() {
  isComparing.value = false
  compareRegNos.value = []
}

const topperRegNo = computed(() => {
  const excluded = new Set(excludedForPeer.value)
  const candidates = props.students.filter((s) => !excluded.has(s.regNo))
  if (candidates.length === 0) return null
  return candidates
    .map((s) => ({
      regNo: s.regNo,
      avg: computeStudentSummary(s, props.subjects).average,
    }))
    .sort((a, b) => b.avg - a.avg)[0]?.regNo ?? null
})

function pickTopper() {
  if (topperRegNo.value) {
    addPeer(topperRegNo.value)
  }
}

const cohortRankings = computed(() => computeCohortRankings(props.students, props.subjects))

const studentOverview = computed(() => {
  if (!selectedStudent.value) return null
  const summary = computeStudentSummary(selectedStudent.value, props.subjects)
  const rankEntry = cohortRankings.value.find((r) => r.student.regNo === selectedStudent.value?.regNo)
  return {
    completed: summary.completed,
    totalSubjects: props.subjects.length,
    average: summary.average.toFixed(2),
    bestSubject: summary.bestSubjectName,
    bestGrade: summary.bestGrade,
    rank: rankEntry?.rank ?? null,
  }
})

const batchStats = computed(() => {
  const count = props.students.length
  const courseCount = props.subjects.length
  const avgMean =
    courseCount > 0
      ? props.subjects.reduce((sum, s) => sum + s.stats.mean, 0) / courseCount
      : 0

  const byMean = [...props.subjects].sort((a, b) => b.stats.mean - a.stats.mean)
  const highest = byMean[0]
  const lowest = byMean[byMean.length - 1]

  const totalA = props.subjects.reduce(
    (sum, s) =>
      sum +
      s.distribution
        .filter((b) => b.grade.startsWith('A'))
        .reduce((acc, b) => acc + b.count, 0),
    0,
  )
  const totalGrades = props.subjects.reduce((sum, s) => sum + s.stats.count, 0)
  const totalAPct = totalGrades > 0 ? ((totalA / totalGrades) * 100).toFixed(1) : '0.0'

  return {
    count,
    courseCount,
    avgMean: avgMean.toFixed(1),
    highest,
    lowest,
    totalA,
    totalGrades,
    totalAPct,
    rankedSubjects: byMean,
  }
})

function aGradeCount(subj: SubjectSummary): number {
  return subj.distribution
    .filter((b) => b.grade.startsWith('A'))
    .reduce((acc, b) => acc + b.count, 0)
}

function printReport() {
  window.print()
}
</script>

<template>
  <section class="space-y-6">
    <!-- Primary Autolookup Search Box + Optional Multi-Peer Picker -->
    <div class="no-print grid grid-cols-1 gap-4 lg:grid-cols-2">
      <StudentSearchInput
        input-id="student-search"
        label="Student Lookup"
        :students="students"
        :model-value="selectedRegNo"
        :exclude-reg-nos="compareRegNos"
        @update:model-value="chooseStudent"
      />

      <div v-if="selectedStudent && isComparing" class="space-y-2">
        <div class="flex flex-col gap-2 sm:flex-row sm:items-end">
          <div class="flex-1">
            <StudentSearchInput
              input-id="peer-search"
              :label="`Compare With Peers (${compareRegNos.length}/3)`"
              :placeholder="isGroupFull ? 'Max 4 members reached' : 'Add up to 3 peers to compare…'"
              :students="students"
              :model-value="null"
              :exclude-reg-nos="excludedForPeer"
              :clear-on-select="true"
              :disabled="isGroupFull"
              @update:model-value="addPeer"
            />
          </div>
          <button
            v-if="topperRegNo && !isGroupFull"
            type="button"
            class="min-h-[44px] shrink-0 rounded-xl border border-stone-300 bg-white px-3.5 py-2.5 text-xs font-semibold text-stone-700 transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] hover:bg-stone-50 hover:text-stone-950 active:scale-[0.97] dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200 dark:hover:bg-stone-700"
            @click="pickTopper"
          >
            + Cohort Topper
          </button>
        </div>

        <div v-if="peerStudents.length > 0" class="flex flex-wrap gap-1.5">
          <span
            v-for="(peer, pIdx) in peerStudents"
            :key="peer.regNo"
            class="inline-flex items-center gap-1.5 rounded-full border border-stone-200 bg-white px-2.5 py-1 text-xs font-medium text-stone-800 dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200"
          >
            <span
              class="h-2 w-2 rounded-full"
              :class="pIdx === 0 ? 'bg-amber-500 dark:bg-amber-400' : pIdx === 1 ? 'bg-sky-600 dark:bg-sky-400' : 'bg-emerald-600 dark:bg-emerald-400'"
            ></span>
            <span class="max-w-[140px] truncate">{{ peer.name }}</span>
            <button
              type="button"
              :aria-label="`Remove ${peer.name}`"
              class="inline-flex h-6 w-6 items-center justify-center rounded-full text-stone-500 hover:bg-stone-100 hover:text-stone-900 dark:text-stone-400 dark:hover:bg-stone-700 dark:hover:text-stone-100"
              @click="removePeer(peer.regNo)"
            >
              ×
            </button>
          </span>
        </div>
      </div>
    </div>

    <!-- Empty State: Cohort Landing Statistics -->
    <div v-if="!selectedStudent" class="space-y-5">
      <div class="rounded-2xl border border-stone-200 bg-white p-5 shadow-xs sm:p-7 dark:border-stone-800 dark:bg-stone-900">
        <div class="flex flex-col justify-between gap-3 sm:flex-row sm:items-end">
          <div>
            <p class="text-xs font-medium text-[#162d4c] dark:text-sky-400">
              Term I Cohort Snapshot
            </p>
            <h2 class="font-serif-display mt-0.5 text-2xl text-stone-950 sm:text-3xl dark:text-stone-100">
              {{ batchStats.count }} Students across {{ batchStats.courseCount }} Courses
            </h2>
          </div>
          <div class="flex flex-wrap gap-1.5">
            <button
              v-for="sample in students.slice(0, 3)"
              :key="sample.regNo"
              type="button"
              class="rounded-full border border-stone-200 bg-stone-50 px-3 py-1 text-xs font-medium text-stone-700 transition-[transform,background-color,border-color,color] duration-150 ease-[var(--ease-out)] hover:border-stone-400 hover:bg-white hover:text-stone-950 active:scale-[0.97] dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200 dark:hover:border-stone-500 dark:hover:bg-stone-700"
              @click="chooseStudent(sample.regNo)"
            >
              {{ sample.name }}
            </button>
          </div>
        </div>

        <!-- 2x2 Compact Metric Strip on Mobile, 4-col on Desktop -->
        <div class="mt-5 grid grid-cols-2 gap-px overflow-hidden rounded-xl border border-stone-200 bg-stone-200 lg:grid-cols-4 dark:border-stone-800 dark:bg-stone-800">
          <div class="bg-white p-3.5 sm:p-4 dark:bg-stone-900">
            <p class="text-xs text-stone-500 dark:text-stone-400">Batch Mean</p>
            <p class="font-mono-num mt-1 text-xl font-semibold text-stone-950 sm:text-2xl dark:text-stone-100">
              {{ batchStats.avgMean }} <span class="text-xs font-normal text-stone-500 dark:text-stone-400">/ 100</span>
            </p>
          </div>
          <div class="bg-white p-3.5 sm:p-4 dark:bg-stone-900">
            <p class="text-xs text-stone-500 dark:text-stone-400">A-Tier Share</p>
            <p class="font-mono-num mt-1 text-xl font-semibold text-emerald-700 sm:text-2xl dark:text-emerald-400">
              {{ batchStats.totalAPct }}%
              <span class="text-xs font-normal text-stone-500 dark:text-stone-400">({{ batchStats.totalA }})</span>
            </p>
          </div>
          <div v-if="batchStats.highest" class="bg-white p-3.5 sm:p-4 dark:bg-stone-900">
            <p class="text-xs text-stone-500 dark:text-stone-400">Highest Mean</p>
            <p class="mt-1 truncate text-sm font-semibold text-stone-950 dark:text-stone-100">{{ batchStats.highest.name }}</p>
            <p class="font-mono-num mt-0.5 text-xs font-medium text-emerald-700 dark:text-emerald-400">
              {{ batchStats.highest.stats.mean }} · Top {{ batchStats.highest.stats.max }}
            </p>
          </div>
          <div v-if="batchStats.lowest" class="bg-white p-3.5 sm:p-4 dark:bg-stone-900">
            <p class="text-xs text-stone-500 dark:text-stone-400">Lowest Mean</p>
            <p class="mt-1 truncate text-sm font-semibold text-stone-950 dark:text-stone-100">{{ batchStats.lowest.name }}</p>
            <p class="font-mono-num mt-0.5 text-xs font-medium text-amber-700 dark:text-amber-400">
              {{ batchStats.lowest.stats.mean }} · Low {{ batchStats.lowest.stats.min }}
            </p>
          </div>
        </div>
      </div>

      <!-- Course Mean & Spread Chart -->
      <div class="rounded-2xl border border-stone-200 bg-white p-5 shadow-xs sm:p-6 dark:border-stone-800 dark:bg-stone-900">
        <div class="flex flex-wrap items-baseline justify-between gap-2">
          <div>
            <h3 class="text-sm font-semibold text-stone-900 dark:text-stone-100">Course Means &amp; Score Spread</h3>
            <p class="text-xs text-stone-500 dark:text-stone-400">
              Ranked by class mean. Grey band shows min–max range; click any course to inspect its roster.
            </p>
          </div>
          <div class="font-mono-num hidden items-center gap-6 text-xs text-stone-500 sm:flex dark:text-stone-400">
            <span>0</span>
            <span>50</span>
            <span>100</span>
          </div>
        </div>

        <div class="mt-4 space-y-2.5">
          <button
            v-for="subj in batchStats.rankedSubjects"
            :key="subj.id"
            type="button"
            class="grid min-h-[44px] w-full grid-cols-1 items-center gap-2 rounded-lg px-2 py-2 text-left transition-colors duration-150 ease-out hover:bg-stone-50 sm:grid-cols-12 sm:gap-4 dark:hover:bg-stone-800/60"
            @click="emit('open-subject', subj.id)"
          >
            <span class="truncate text-xs font-medium text-stone-800 sm:col-span-4 dark:text-stone-200">
              {{ subj.name }}
            </span>

            <div class="relative h-6 rounded-md bg-stone-100 sm:col-span-5 dark:bg-stone-800">
              <div
                class="absolute top-1 bottom-1 rounded bg-stone-300/80 dark:bg-stone-600/80"
                :style="{
                  left: `${subj.stats.min}%`,
                  width: `${Math.max(1, subj.stats.max - subj.stats.min)}%`,
                }"
              ></div>
              <div
                class="absolute top-0 bottom-0 w-1 rounded-full bg-[#162d4c] dark:bg-sky-400"
                :style="{ left: `${subj.stats.mean}%` }"
                :title="`Mean: ${subj.stats.mean}`"
              ></div>
            </div>

            <div class="font-mono-num flex shrink-0 items-center justify-between gap-2 text-xs sm:col-span-3 sm:justify-end">
              <span class="text-xs text-stone-500 dark:text-stone-400">{{ formatScore(subj.stats.min) }}–{{ formatScore(subj.stats.max) }}</span>
              <span class="font-semibold text-stone-900 dark:text-stone-100">{{ subj.stats.mean }}</span>
              <span class="shrink-0 rounded border border-emerald-200 bg-emerald-50 px-1.5 py-0.5 text-xs font-medium text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                {{ aGradeCount(subj) }} A
              </span>
            </div>
          </button>
        </div>
      </div>
    </div>

    <!-- Multi-Member Comparison Mode -->
    <ComparisonPanel
      v-else-if="selectedStudent && peerStudents.length > 0"
      :members="comparisonMembers"
      :subjects="subjects"
      @remove-peer="removePeer"
      @promote-peer="promotePeer"
      @close="closeCompare"
      @open-subject="emit('open-subject', $event)"
    />

    <!-- Single Student Transcript -->
    <template v-else-if="selectedStudent && studentOverview">
      <div class="rounded-2xl border border-stone-200 bg-white p-4 shadow-xs sm:p-6 dark:border-stone-800 dark:bg-stone-900">
        <div class="flex flex-col justify-between gap-3 sm:flex-row sm:items-start sm:gap-4">
          <div>
            <p class="font-mono-num text-xs font-medium tracking-wider text-stone-500 uppercase dark:text-stone-400">
              {{ selectedStudent.regNo }}
            </p>
            <h2 class="font-serif-display mt-0.5 text-2xl text-stone-950 sm:mt-1 sm:text-4xl dark:text-stone-100">
              {{ selectedStudent.name }}
            </h2>
          </div>
          <div class="no-print flex flex-wrap items-center gap-2 self-start">
            <button
              type="button"
              class="inline-flex min-h-[38px] items-center gap-1.5 rounded-lg border border-[#162d4c] bg-[#162d4c] px-2.5 py-1.5 text-xs font-medium text-white transition-[transform,background-color] duration-150 ease-[var(--ease-out)] hover:bg-[#1e3a5f] active:scale-[0.97] sm:min-h-[40px] sm:px-3 sm:py-2 dark:border-blue-500 dark:bg-blue-600 dark:hover:bg-blue-500"
              @click="openCompare"
            >
              <GitCompareArrows class="h-3.5 w-3.5" />
              {{ isComparing ? 'Pick Peer' : 'Compare' }}
            </button>
            <button
              type="button"
              class="inline-flex min-h-[38px] items-center gap-1.5 rounded-lg border border-stone-200 bg-stone-50 px-2.5 py-1.5 text-xs font-medium text-stone-600 transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] hover:bg-stone-100 hover:text-stone-950 active:scale-[0.97] sm:min-h-[40px] sm:px-3 sm:py-2 dark:border-stone-700 dark:bg-stone-800 dark:text-stone-300 dark:hover:bg-stone-700 dark:hover:text-stone-100"
              @click="backToOverview"
            >
              Overview
            </button>
            <button
              type="button"
              class="inline-flex min-h-[38px] items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-2.5 py-1.5 text-xs font-medium text-stone-700 transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] hover:bg-stone-50 hover:text-stone-950 active:scale-[0.97] sm:min-h-[40px] sm:px-3.5 sm:py-2 dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200 dark:hover:bg-stone-700"
              @click="printReport"
            >
              <Printer class="h-3.5 w-3.5" />
              Print
            </button>
          </div>
        </div>

        <div class="mt-4 grid grid-cols-2 gap-3 border-t border-stone-100 pt-4 sm:mt-6 sm:grid-cols-4 sm:gap-4 sm:pt-5 dark:border-stone-800">
          <div>
            <p class="text-xs text-stone-500 dark:text-stone-400">Term I Rank</p>
            <p class="font-mono-num mt-0.5 text-xl font-semibold text-stone-950 sm:mt-1 sm:text-2xl dark:text-stone-100">
              #{{ studentOverview.rank ?? '—' }}
              <span class="text-xs font-normal text-stone-500 sm:text-sm dark:text-stone-400">/ {{ students.length }}</span>
            </p>
          </div>
          <div>
            <p class="text-xs text-stone-500 dark:text-stone-400">Unweighted Avg</p>
            <p class="font-mono-num mt-0.5 text-xl font-semibold text-stone-950 sm:mt-1 sm:text-2xl dark:text-stone-100">
              {{ studentOverview.average }} <span class="text-xs font-normal text-stone-500 sm:text-sm dark:text-stone-400">/ 100</span>
            </p>
          </div>
          <div>
            <p class="text-xs text-stone-500 dark:text-stone-400">Courses</p>
            <p class="font-mono-num mt-0.5 text-xl font-semibold text-stone-950 sm:mt-1 sm:text-2xl dark:text-stone-100">
              {{ studentOverview.completed }} <span class="text-xs font-normal text-stone-500 sm:text-sm dark:text-stone-400">/ {{ studentOverview.totalSubjects }}</span>
            </p>
          </div>
          <div>
            <p class="text-xs text-stone-500 dark:text-stone-400">Strongest Course</p>
            <p class="mt-0.5 truncate text-sm font-semibold text-stone-950 sm:mt-1 sm:text-base dark:text-stone-100">
              {{ studentOverview.bestSubject }}
              <span
                v-if="studentOverview.bestGrade"
                class="ml-1 inline-block rounded border px-1.5 py-0.5 text-xs font-semibold"
                :class="gradeBadgeClass(studentOverview.bestGrade)"
              >
                {{ shortGrade(studentOverview.bestGrade) }}
              </span>
            </p>
          </div>
        </div>
      </div>

      <!-- Visual Comparison Across All 7 Subjects -->
      <div class="print-break-inside-avoid rounded-2xl border border-stone-200 bg-white p-4 shadow-xs sm:p-6 dark:border-stone-800 dark:bg-stone-900">
        <div class="flex flex-wrap items-baseline justify-between gap-2">
          <div>
            <h3 class="text-sm font-semibold text-stone-900 dark:text-stone-100">All-Subjects Score vs. Class Mean</h3>
            <p class="hidden text-xs text-stone-500 sm:block dark:text-stone-400">Solid bar shows student score out of 100; vertical tick marks the class mean.</p>
          </div>
          <div class="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-stone-600 sm:gap-4 dark:text-stone-300">
            <span class="inline-flex items-center gap-1">
              <span class="h-2.5 w-2.5 rounded-xs bg-emerald-600 dark:bg-emerald-500"></span>
              A tier
            </span>
            <span class="inline-flex items-center gap-1">
              <span class="h-2.5 w-2.5 rounded-xs bg-sky-600 dark:bg-sky-500"></span>
              B tier
            </span>
            <span class="inline-flex items-center gap-1">
              <span class="h-2.5 w-2.5 rounded-xs bg-amber-500 dark:bg-amber-400"></span>
              C tier
            </span>
            <span class="inline-flex items-center gap-1.5">
              <span class="h-3.5 w-[3px] rounded-full bg-rose-600 dark:bg-rose-500"></span> Class Mean
            </span>
          </div>
        </div>

        <div class="mt-3 space-y-2 sm:mt-5 sm:space-y-3.5">
          <div
            v-for="subj in subjects"
            :key="subj.id"
            class="flex flex-col gap-1 sm:grid sm:grid-cols-12 sm:items-center sm:gap-4"
          >
            <div class="flex items-center justify-between gap-2 sm:contents">
              <button
                type="button"
                class="min-w-0 truncate text-left text-xs font-medium text-stone-800 hover:text-stone-950 hover:underline sm:col-span-4 dark:text-stone-200 dark:hover:text-stone-100"
                @click="emit('open-subject', subj.id)"
              >
                {{ subj.name }}
              </button>

              <div class="font-mono-num flex shrink-0 items-center gap-1.5 text-xs sm:order-3 sm:col-span-2 sm:justify-end sm:gap-2">
                <template v-if="selectedStudent.results[subj.id]">
                  <span class="font-semibold text-stone-900 dark:text-stone-100">
                    {{ formatScore(selectedStudent.results[subj.id]!.total) }}
                  </span>
                  <span
                    class="rounded border px-1.5 py-0.5 text-xs font-semibold"
                    :class="gradeBadgeClass(selectedStudent.results[subj.id]!.finalGrade)"
                  >
                    {{ shortGrade(selectedStudent.results[subj.id]!.finalGrade) }}
                  </span>
                </template>
                <span v-else class="text-stone-500 dark:text-stone-400">N/A</span>
              </div>
            </div>

            <div class="relative h-2.5 overflow-hidden rounded-md bg-stone-100 sm:order-2 sm:col-span-6 sm:h-5 dark:bg-stone-800">
              <template v-if="selectedStudent.results[subj.id]">
                <div
                  class="h-full w-full origin-left rounded-md transition-transform duration-200 ease-[var(--ease-out)]"
                  :class="gradeBarClass(selectedStudent.results[subj.id]!.finalGrade)"
                  :style="{ transform: `scaleX(${Math.min(1, selectedStudent.results[subj.id]!.total / 100)})` }"
                ></div>
                <div
                  class="absolute top-0 bottom-0 w-[3px] rounded-full bg-rose-600 ring-1 ring-white dark:bg-rose-500 dark:ring-stone-900"
                  :style="{ left: `${Math.min(100, subj.stats.mean)}%` }"
                  :title="`Class mean: ${subj.stats.mean}`"
                ></div>
              </template>
              <span v-else class="flex h-full items-center px-2.5 text-xs text-stone-500 dark:text-stone-400">
                N/A
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Per-Subject Component Breakdown Cards -->
      <div class="space-y-3">
        <div class="no-print flex items-center justify-between sm:hidden">
          <h3 class="text-xs font-semibold text-stone-600 dark:text-stone-300">
            Component Breakdown (tap course to expand)
          </h3>
          <button
            type="button"
            class="text-xs font-medium text-[#162d4c] hover:underline dark:text-sky-400"
            @click="toggleAllCards"
          >
            {{ allCardsExpanded ? 'Collapse all' : 'Expand all' }}
          </button>
        </div>

        <div class="grid grid-cols-1 gap-3 sm:gap-4 md:grid-cols-2">
          <article
            v-for="subj in subjects"
            :key="subj.id"
            class="print-break-inside-avoid flex flex-col justify-between rounded-2xl border border-stone-200 bg-white p-4 shadow-xs sm:p-5 dark:border-stone-800 dark:bg-stone-900"
          >
            <div>
              <button
                type="button"
                class="flex w-full items-start justify-between gap-3 text-left sm:pointer-events-none"
                :aria-expanded="Boolean(expandedCards[subj.id])"
                @click="toggleCard(subj.id)"
              >
                <div class="min-w-0">
                  <h4 class="text-sm font-semibold text-stone-950 sm:text-base dark:text-stone-100">{{ subj.name }}</h4>
                  <p class="mt-0.5 text-xs text-stone-500 dark:text-stone-400">{{ subj.instructor }}</p>
                </div>
                <div class="flex shrink-0 items-center gap-2">
                  <span
                    v-if="selectedStudent.results[subj.id]"
                    class="rounded-md border px-2 py-0.5 text-xs font-semibold"
                    :class="gradeBadgeClass(selectedStudent.results[subj.id]!.finalGrade)"
                  >
                    {{ shortGrade(selectedStudent.results[subj.id]!.finalGrade) }}
                  </span>
                  <span
                    v-else
                    class="rounded-md border border-stone-200 bg-stone-50 px-2 py-0.5 text-xs font-medium text-stone-500 dark:border-stone-700 dark:bg-stone-800 dark:text-stone-400"
                  >
                    N/A
                  </span>
                  <ChevronDown
                    aria-hidden="true"
                    class="h-4 w-4 text-stone-500 transition-transform duration-150 ease-[var(--ease-out)] sm:hidden dark:text-stone-400"
                    :class="expandedCards[subj.id] ? 'rotate-180' : ''"
                  />
                </div>
              </button>

              <div
                v-if="selectedStudent.results[subj.id]"
                class="mt-3 space-y-2 sm:mt-4 sm:block sm:space-y-2.5"
                :class="expandedCards[subj.id] ? 'block' : 'hidden'"
              >
                <div
                  v-for="comp in subj.components"
                  :key="comp.key"
                  class="space-y-1"
                >
                  <div class="flex items-center justify-between text-xs">
                    <span class="text-stone-600 dark:text-stone-300">{{ comp.label }}</span>
                    <span class="font-mono-num font-medium text-stone-900 dark:text-stone-100">
                      {{ formatScore(selectedStudent.results[subj.id]!.scores[comp.key] ?? 0) }}
                      <span class="text-stone-500 dark:text-stone-400">/ {{ comp.maxMarks }}</span>
                    </span>
                  </div>
                  <div class="h-1.5 w-full overflow-hidden rounded-full bg-stone-100 dark:bg-stone-800">
                    <div
                      class="h-full rounded-full bg-stone-700 dark:bg-stone-300"
                      :style="{
                        width: `${
                          comp.maxMarks > 0
                            ? Math.min(100, ((selectedStudent.results[subj.id]!.scores[comp.key] ?? 0) / comp.maxMarks) * 100)
                            : 0
                        }%`,
                      }"
                    ></div>
                  </div>
                </div>
              </div>
              <p
                v-else
                class="mt-3 text-xs text-stone-500 sm:mt-4 sm:block dark:text-stone-400"
                :class="expandedCards[subj.id] ? 'block' : 'hidden'"
              >
                No grade recorded for {{ subj.name }}.
              </p>
            </div>

            <div
              v-if="selectedStudent.results[subj.id]"
              class="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-stone-100 pt-2.5 text-xs sm:mt-4 sm:pt-3 dark:border-stone-800"
            >
              <div class="flex items-center gap-2">
                <span class="font-mono-num text-stone-600 dark:text-stone-300">
                  Total: <strong class="text-stone-950 dark:text-stone-100">{{ formatScore(selectedStudent.results[subj.id]!.total) }}</strong> / 100
                </span>
                <span
                  v-if="nextGradeGap(selectedStudent.results[subj.id]!.total, selectedStudent.results[subj.id]!.finalGrade, subj.distribution)"
                  class="font-mono-num rounded bg-stone-100 px-1.5 py-0.5 text-xs text-stone-600 dark:bg-stone-800 dark:text-stone-300"
                >
                  {{ nextGradeGap(selectedStudent.results[subj.id]!.total, selectedStudent.results[subj.id]!.finalGrade, subj.distribution) }}
                </span>
              </div>
              <span
                class="font-mono-num inline-flex items-center gap-1 font-medium"
                :class="
                  selectedStudent.results[subj.id]!.total >= subj.stats.mean
                    ? 'text-emerald-700 dark:text-emerald-400'
                    : 'text-amber-700 dark:text-amber-400'
                "
              >
                <TrendingUp
                  v-if="selectedStudent.results[subj.id]!.total >= subj.stats.mean"
                  class="h-3.5 w-3.5"
                />
                <TrendingDown v-else class="h-3.5 w-3.5" />
                {{
                  (selectedStudent.results[subj.id]!.total - subj.stats.mean >= 0 ? '+' : '') +
                  (selectedStudent.results[subj.id]!.total - subj.stats.mean).toFixed(1)
                }}
                vs mean ({{ subj.stats.mean }})
              </span>
            </div>
          </article>
        </div>
      </div>
    </template>
  </section>
</template>
