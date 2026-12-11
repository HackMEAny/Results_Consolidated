<script setup lang="ts">
import { computed, ref } from 'vue'
import { ArrowUpRight, ChevronDown, Printer, X } from '@lucide/vue'
import type { StudentRecord, SubjectSummary } from '../types/grades'
import {
  computeStudentSummary,
  formatDelta,
  formatScore,
  gradeBadgeClass,
  shortGrade,
} from '../lib/gradeFormat'

const props = defineProps<{
  members: StudentRecord[]
  subjects: SubjectSummary[]
}>()

const emit = defineEmits<{
  (e: 'remove-peer', regNo: string): void
  (e: 'promote-peer', regNo: string): void
  (e: 'close'): void
  (e: 'open-subject', subjectId: string): void
}>()

const SLOT_COLORS = [
  {
    bar: 'bg-stone-900 dark:bg-stone-200',
    dot: 'bg-stone-900 dark:bg-stone-200',
    card: 'border-stone-300 bg-stone-50/80 dark:border-stone-700 dark:bg-stone-800/70',
    label: 'Primary',
  },
  {
    bar: 'bg-amber-500 dark:bg-amber-400',
    dot: 'bg-amber-500 dark:bg-amber-400',
    card: 'border-amber-200/80 bg-amber-50/40 dark:border-amber-800/70 dark:bg-amber-950/30',
    label: 'Peer 1',
  },
  {
    bar: 'bg-sky-600 dark:bg-sky-400',
    dot: 'bg-sky-600 dark:bg-sky-400',
    card: 'border-sky-200/80 bg-sky-50/40 dark:border-sky-800/70 dark:bg-sky-950/30',
    label: 'Peer 2',
  },
  {
    bar: 'bg-emerald-600 dark:bg-emerald-400',
    dot: 'bg-emerald-600 dark:bg-emerald-400',
    card: 'border-emerald-200/80 bg-emerald-50/40 dark:border-emerald-800/70 dark:bg-emerald-950/30',
    label: 'Peer 3',
  },
]

function slotStyle(idx: number) {
  return SLOT_COLORS[idx % SLOT_COLORS.length]
}

const expandedCourses = ref<Record<string, boolean>>({})

function toggleCourse(id: string) {
  expandedCourses.value[id] = !expandedCourses.value[id]
}

const memberSummaries = computed(() => {
  const baseAvg =
    props.members.length > 0
      ? computeStudentSummary(props.members[0], props.subjects).average
      : 0

  return props.members.map((student, idx) => {
    const summary = computeStudentSummary(student, props.subjects)
    return {
      student,
      idx,
      summary,
      deltaVsPrimary: summary.average - baseAvg,
    }
  })
})

function courseLeader(subjectId: string): { label: string; dotClass: string } | null {
  const scored = props.members
    .map((m, idx) => ({
      idx,
      name: m.name.split(' ')[0],
      total: m.results[subjectId]?.total,
    }))
    .filter((item): item is { idx: number; name: string; total: number } => typeof item.total === 'number')

  if (scored.length === 0) return null
  const maxVal = Math.max(...scored.map((s) => s.total))
  const leaders = scored.filter((s) => Math.abs(s.total - maxVal) < 0.01)
  if (leaders.length > 1) {
    return { label: `Tied (${formatScore(maxVal)})`, dotClass: 'bg-stone-400' }
  }
  const top = leaders[0]
  return {
    label: `${top.name} (${formatScore(top.total)})`,
    dotClass: slotStyle(top.idx).dot,
  }
}

const summaryGridClass = computed(() => {
  if (props.members.length === 2) return 'sm:grid-cols-2'
  if (props.members.length === 3) return 'sm:grid-cols-3'
  return 'sm:grid-cols-2 lg:grid-cols-4'
})

function printReport() {
  window.print()
}
</script>

<template>
  <div class="space-y-6">
    <!-- Group Summary Strip -->
    <div class="rounded-2xl border border-stone-200 bg-white p-5 shadow-xs sm:p-6 dark:border-stone-800 dark:bg-stone-900">
      <div class="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <p class="text-xs font-medium text-[#162d4c] dark:text-sky-400">
            Group Comparison · {{ members.length }} Members
          </p>
          <h2 class="font-serif-display mt-0.5 text-2xl text-stone-950 sm:text-3xl dark:text-stone-100">
            Group Comparison
          </h2>
        </div>

        <div class="no-print flex flex-wrap items-center gap-2">
          <button
            type="button"
            class="inline-flex min-h-[40px] items-center gap-1.5 rounded-lg border border-stone-200 bg-white px-3 py-2 text-xs font-medium text-stone-700 transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] hover:bg-stone-50 hover:text-stone-950 active:scale-[0.97] dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200 dark:hover:bg-stone-700"
            @click="printReport"
          >
            <Printer class="h-3.5 w-3.5" />
            Print
          </button>
          <button
            type="button"
            class="inline-flex min-h-[40px] items-center gap-1.5 rounded-lg border border-[#162d4c] bg-[#162d4c] px-3 py-2 text-xs font-medium text-white transition-[transform,background-color] duration-150 ease-[var(--ease-out)] hover:bg-[#1e3a5f] active:scale-[0.97] dark:border-blue-500 dark:bg-blue-600 dark:hover:bg-blue-500"
            @click="emit('close')"
          >
            <X class="h-3.5 w-3.5" />
            Exit Compare
          </button>
        </div>
      </div>

      <div class="mt-5 grid grid-cols-1 gap-3" :class="summaryGridClass">
        <div
          v-for="item in memberSummaries"
          :key="item.student.regNo"
          class="flex flex-col justify-between rounded-xl border p-3.5"
          :class="slotStyle(item.idx).card"
        >
          <div>
            <div class="flex items-center justify-between gap-2">
              <div class="flex items-center gap-2">
                <span class="h-2.5 w-2.5 shrink-0 rounded-full" :class="slotStyle(item.idx).dot"></span>
                <span class="font-mono-num text-xs font-medium text-stone-500 dark:text-stone-400">
                  {{ item.student.regNo }}
                </span>
              </div>
              <button
                v-if="item.idx > 0"
                type="button"
                aria-label="Remove peer"
                class="no-print inline-flex h-6 w-6 items-center justify-center rounded text-stone-500 hover:bg-white hover:text-stone-900 dark:text-stone-400 dark:hover:bg-stone-700 dark:hover:text-stone-100"
                @click="emit('remove-peer', item.student.regNo)"
              >
                <X class="h-3.5 w-3.5" />
              </button>
            </div>
            <p class="mt-1 truncate text-sm font-semibold text-stone-950 dark:text-stone-100">
              {{ item.student.name }}
            </p>
          </div>

          <div class="mt-3 flex items-baseline justify-between gap-2 border-t border-stone-200/70 pt-2.5 dark:border-stone-700/70">
            <span class="font-mono-num text-sm font-semibold text-stone-950 dark:text-stone-100">
              {{ item.summary.average.toFixed(2) }}
              <span class="text-xs font-normal text-stone-500 dark:text-stone-400">/ 100</span>
            </span>
            <span
              v-if="item.idx === 0"
              class="text-xs font-medium text-stone-500 dark:text-stone-400"
            >
              Primary
            </span>
            <span
              v-else
              class="font-mono-num text-xs font-semibold"
              :class="item.deltaVsPrimary >= 0 ? 'text-emerald-700 dark:text-emerald-400' : 'text-amber-700 dark:text-amber-400'"
            >
              {{ formatDelta(item.deltaVsPrimary) }} vs P
            </span>
          </div>

          <button
            v-if="item.idx > 0"
            type="button"
            class="no-print mt-2 inline-flex items-center gap-1 self-start text-xs font-medium text-stone-600 hover:text-stone-950 hover:underline dark:text-stone-300 dark:hover:text-stone-100"
            @click="emit('promote-peer', item.student.regNo)"
          >
            Make Primary <ArrowUpRight class="h-3 w-3" />
          </button>
        </div>
      </div>
    </div>

    <!-- 7-Course Stacked Comparison Cards -->
    <div class="rounded-2xl border border-stone-200 bg-white p-5 shadow-xs sm:p-6 dark:border-stone-800 dark:bg-stone-900">
      <div class="flex flex-wrap items-baseline justify-between gap-2">
        <div>
          <h3 class="text-sm font-semibold text-stone-900 dark:text-stone-100">
            Course Comparison
          </h3>
          <p class="text-xs text-stone-500 dark:text-stone-400">
            Tap any course to expand assessment component scores. Vertical tick marks the class mean.
          </p>
        </div>
        <div class="flex flex-wrap items-center gap-3 text-xs text-stone-600 dark:text-stone-300">
          <span
            v-for="(m, idx) in members"
            :key="m.regNo"
            class="inline-flex items-center gap-1.5"
          >
            <span class="h-2.5 w-2.5 rounded-xs" :class="slotStyle(idx).bar"></span>
            <span class="max-w-[90px] truncate">{{ m.name.split(' ')[0] }}</span>
          </span>
        </div>
      </div>

      <div class="mt-5 space-y-3">
        <div
          v-for="subj in subjects"
          :key="subj.id"
          class="print-break-inside-avoid rounded-xl border border-stone-100 bg-stone-50/50 p-3.5 sm:p-4 dark:border-stone-800 dark:bg-stone-800/40"
        >
          <button
            type="button"
            :aria-expanded="Boolean(expandedCourses[subj.id])"
            class="flex min-h-[44px] w-full flex-col gap-2.5 text-left"
            @click="toggleCourse(subj.id)"
          >
            <!-- Course Header -->
            <div class="flex items-center justify-between gap-3">
              <span class="min-w-0 truncate text-sm font-semibold text-stone-950 dark:text-stone-100">
                {{ subj.name }}
              </span>
              <div class="flex shrink-0 items-center gap-2">
                <span
                  v-if="courseLeader(subj.id)"
                  class="inline-flex items-center gap-1.5 rounded-md border border-stone-200 bg-white px-2 py-0.5 text-xs font-medium text-stone-700 dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200"
                >
                  <span class="h-2 w-2 rounded-full" :class="courseLeader(subj.id)!.dotClass"></span>
                  <span class="font-mono-num">{{ courseLeader(subj.id)!.label }}</span>
                </span>
                <ChevronDown
                  aria-hidden="true"
                  class="h-4 w-4 text-stone-500 transition-transform duration-150 ease-[var(--ease-out)] dark:text-stone-400"
                  :class="expandedCourses[subj.id] ? 'rotate-180' : ''"
                />
              </div>
            </div>

            <!-- One Bar Row Per Member -->
            <div
              v-for="(member, mIdx) in members"
              :key="member.regNo"
              class="grid grid-cols-12 items-center gap-2 sm:gap-3"
            >
              <span class="col-span-3 flex items-center gap-1.5 truncate text-xs font-medium text-stone-700 sm:col-span-2 dark:text-stone-300">
                <span class="h-2 w-2 shrink-0 rounded-full" :class="slotStyle(mIdx).dot"></span>
                <span class="truncate">{{ member.name.split(' ')[0] }}</span>
              </span>

              <div class="relative col-span-6 h-4 rounded bg-stone-200/70 sm:col-span-8 dark:bg-stone-800">
                <div
                  v-if="member.results[subj.id]"
                  class="h-full w-full origin-left rounded transition-transform duration-200 ease-[var(--ease-out)]"
                  :class="slotStyle(mIdx).bar"
                  :style="{ transform: `scaleX(${Math.min(1, member.results[subj.id]!.total / 100)})` }"
                ></div>
                <div
                  class="absolute top-0 bottom-0 w-0.5 bg-rose-600 dark:bg-rose-500"
                  :style="{ left: `${subj.stats.mean}%` }"
                ></div>
              </div>

              <div class="font-mono-num col-span-3 flex shrink-0 items-center justify-end gap-1.5 text-xs sm:col-span-2">
                <template v-if="member.results[subj.id]">
                  <span class="font-semibold text-stone-950 dark:text-stone-100">
                    {{ formatScore(member.results[subj.id]!.total) }}
                  </span>
                  <span
                    class="rounded border px-1.5 py-0.5 text-xs font-semibold"
                    :class="gradeBadgeClass(member.results[subj.id]!.finalGrade)"
                  >
                    {{ shortGrade(member.results[subj.id]!.finalGrade) }}
                  </span>
                </template>
                <span v-else class="text-stone-500 dark:text-stone-400">N/A</span>
              </div>
            </div>
          </button>

          <!-- Expandable Component-Level Breakdown -->
          <div
            v-if="expandedCourses[subj.id]"
            class="mt-3 border-t border-stone-200/80 pt-3 dark:border-stone-700/80"
          >
            <div class="overflow-x-auto">
              <table class="w-full text-left text-xs">
                <thead>
                  <tr class="border-b border-stone-200/70 text-stone-500 dark:border-stone-700/70 dark:text-stone-400">
                    <th class="py-1.5 pr-3 font-medium">Component</th>
                    <th class="font-mono-num py-1.5 pr-3 text-right font-medium">Max</th>
                    <th
                      v-for="(member, mIdx) in members"
                      :key="member.regNo"
                      class="py-1.5 pl-3 text-right font-medium text-stone-700 dark:text-stone-300"
                    >
                      <span class="inline-flex items-center justify-end gap-1.5">
                        <span class="h-2 w-2 shrink-0 rounded-full" :class="slotStyle(mIdx).dot"></span>
                        <span class="max-w-[72px] truncate">{{ member.name.split(' ')[0] }}</span>
                      </span>
                    </th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-stone-100 dark:divide-stone-800">
                  <tr v-for="comp in subj.components" :key="comp.key">
                    <td class="py-2 pr-3 font-medium text-stone-700 dark:text-stone-300">{{ comp.label }}</td>
                    <td class="font-mono-num py-2 pr-3 text-right text-stone-500 dark:text-stone-400">{{ comp.maxMarks }}</td>
                    <td
                      v-for="member in members"
                      :key="member.regNo"
                      class="font-mono-num py-2 pl-3 text-right font-semibold text-stone-950 dark:text-stone-100"
                    >
                      {{
                        member.results[subj.id]
                          ? formatScore(member.results[subj.id]!.scores[comp.key] ?? 0)
                          : 'N/A'
                      }}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <div class="pt-2.5">
              <button
                type="button"
                class="text-xs font-medium text-stone-600 underline hover:text-stone-950 dark:text-stone-300 dark:hover:text-stone-100"
                @click="emit('open-subject', subj.id)"
              >
                Open {{ subj.name }} distribution →
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
