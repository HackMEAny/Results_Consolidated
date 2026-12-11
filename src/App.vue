<script setup lang="ts">
import { ref, watch } from 'vue'
import { BarChart3, GraduationCap, Moon, Search, Sun, Trophy } from '@lucide/vue'
import { portalData } from './data'
import { useTheme } from './composables/useTheme'
import StudentLookup from './components/StudentLookup.vue'
import SubjectsExplorer from './components/SubjectsExplorer.vue'
import RankingsView from './components/RankingsView.vue'

const { isDark, toggleTheme } = useTheme()

type Tab = 'lookup' | 'subjects' | 'rankings'

const validRegNos = new Set(portalData.students.map((s) => s.regNo))
const validSubjectIds = new Set(portalData.subjects.map((s) => s.id))

function readInitialUrl() {
  const params = new URLSearchParams(window.location.search)
  const rawTab = params.get('tab')
  const tab: Tab =
    rawTab === 'subjects' || rawTab === 'rankings' || rawTab === 'lookup' ? rawTab : 'lookup'

  const rawStudent = params.get('student')
  const student = rawStudent && validRegNos.has(rawStudent) ? rawStudent : null

  const rawCompare = params.get('compare')
  const compare =
    student && rawCompare
      ? rawCompare
          .split(',')
          .map((r) => r.trim())
          .filter((r) => r !== student && validRegNos.has(r))
          .slice(0, 3)
      : []

  const rawSubject = params.get('subject')
  const subject =
    rawSubject && validSubjectIds.has(rawSubject)
      ? rawSubject
      : (portalData.subjects[0]?.id ?? 'ait')

  return { tab, student, compare, subject }
}

const initial = readInitialUrl()
const activeTab = ref<Tab>(initial.tab)
const selectedRegNo = ref<string | null>(initial.student)
const compareRegNos = ref<string[]>(initial.compare)
const activeSubjectId = ref<string>(initial.subject)

watch(
  [activeTab, selectedRegNo, compareRegNos, activeSubjectId],
  ([tab, student, compare, subject]) => {
    const params = new URLSearchParams()
    if (tab !== 'lookup') params.set('tab', tab)
    if (tab === 'lookup' && student) {
      params.set('student', student)
      if (compare.length > 0) params.set('compare', compare.join(','))
    }
    if (tab === 'subjects' && subject) {
      params.set('subject', subject)
    }
    const qs = params.toString()
    const nextUrl = qs ? `${window.location.pathname}?${qs}` : window.location.pathname
    window.history.replaceState(null, '', nextUrl)
  },
  { deep: true },
)

function openStudent(regNo: string) {
  selectedRegNo.value = regNo
  activeTab.value = 'lookup'
}

function openSubject(subjectId: string) {
  activeSubjectId.value = subjectId
  activeTab.value = 'subjects'
}
function goHome() {
  activeTab.value = 'lookup'
  selectedRegNo.value = null
  compareRegNos.value = []
}
</script>

<template>
  <div class="min-h-dvh bg-[#faf9f6] text-stone-900 dark:bg-stone-950 dark:text-stone-100">
    <a
      href="#main-content"
      class="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-lg focus:bg-stone-900 focus:px-3 focus:py-2 focus:text-xs focus:font-semibold focus:text-white dark:focus:bg-blue-600"
    >
      Skip to content
    </a>
    <!-- Top Bar -->
    <header class="no-print border-b border-stone-200 bg-white/85 pt-[env(safe-area-inset-top)] backdrop-blur-sm dark:border-stone-800 dark:bg-stone-900/90">
      <div class="mx-auto flex max-w-6xl flex-col gap-3 px-4 py-3.5 sm:flex-row sm:items-center sm:justify-between sm:gap-4 sm:px-6 sm:py-5">
        <div class="flex items-center justify-between gap-3">
          <button
            type="button"
            class="flex items-center gap-3 rounded-xl text-left transition-[opacity,transform] duration-150 ease-[var(--ease-out)] hover:opacity-80 focus:outline-none focus-visible:ring-2 focus-visible:ring-stone-900 active:scale-[0.98] dark:focus-visible:ring-sky-400"
            @click="goHome"
          >
            <div class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#162d4c] text-amber-300 sm:h-10 sm:w-10 dark:bg-blue-600 dark:text-amber-200">
              <GraduationCap class="h-4 w-4 sm:h-5 sm:w-5" />
            </div>
            <div class="min-w-0">
              <p class="text-xs font-medium text-stone-500 dark:text-stone-400">
                {{ portalData.metadata.institution }}
              </p>
              <h1 class="font-serif-display text-xl leading-tight text-stone-950 sm:text-2xl dark:text-stone-100">
                {{ portalData.metadata.program }} · {{ portalData.metadata.term }}
              </h1>
            </div>
          </button>

          <button
            type="button"
            :aria-label="isDark ? 'Switch to light mode' : 'Switch to dark mode'"
            :aria-pressed="isDark"
            class="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-stone-200 bg-white text-stone-700 transition-[transform,background-color,border-color,color] duration-150 ease-[var(--ease-out)] hover:bg-stone-50 hover:text-stone-950 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-stone-900 active:scale-[0.97] sm:hidden dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200 dark:hover:bg-stone-700 dark:focus-visible:ring-sky-400"
            @click="toggleTheme"
          >
            <Sun v-if="isDark" aria-hidden="true" class="h-4 w-4 text-amber-300" />
            <Moon v-else aria-hidden="true" class="h-4 w-4" />
          </button>
        </div>

        <div class="flex items-center gap-2.5">
          <nav aria-label="Primary" class="grid w-full grid-cols-3 rounded-xl border border-stone-200 bg-stone-100/80 p-1 sm:inline-flex sm:w-auto dark:border-stone-800 dark:bg-stone-800/80">
          <button
            type="button"
            :aria-current="activeTab === 'lookup' ? 'page' : undefined"
            class="inline-flex min-h-[40px] items-center justify-center gap-1.5 rounded-lg px-2.5 py-2 text-xs font-semibold transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] active:scale-[0.97] sm:px-3.5"
            :class="
              activeTab === 'lookup'
                ? 'bg-white text-stone-950 shadow-xs dark:bg-stone-900 dark:text-stone-100'
                : 'text-stone-600 hover:text-stone-900 dark:text-stone-400 dark:hover:text-stone-100'
            "
            @click="activeTab = 'lookup'"
          >
            <Search aria-hidden="true" class="h-3.5 w-3.5 shrink-0" />
            <span>Lookup</span>
          </button>
          <button
            type="button"
            :aria-current="activeTab === 'subjects' ? 'page' : undefined"
            class="inline-flex min-h-[40px] items-center justify-center gap-1.5 rounded-lg px-2.5 py-2 text-xs font-semibold transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] active:scale-[0.97] sm:px-3.5"
            :class="
              activeTab === 'subjects'
                ? 'bg-white text-stone-950 shadow-xs dark:bg-stone-900 dark:text-stone-100'
                : 'text-stone-600 hover:text-stone-900 dark:text-stone-400 dark:hover:text-stone-100'
            "
            @click="activeTab = 'subjects'"
          >
            <BarChart3 aria-hidden="true" class="h-3.5 w-3.5 shrink-0" />
            <span>Subjects ({{ portalData.subjects.length }})</span>
          </button>
          <button
            type="button"
            :aria-current="activeTab === 'rankings' ? 'page' : undefined"
            class="inline-flex min-h-[40px] items-center justify-center gap-1.5 rounded-lg px-2.5 py-2 text-xs font-semibold transition-[transform,background-color,color] duration-150 ease-[var(--ease-out)] active:scale-[0.97] sm:px-3.5"
            :class="
              activeTab === 'rankings'
                ? 'bg-white text-stone-950 shadow-xs dark:bg-stone-900 dark:text-stone-100'
                : 'text-stone-600 hover:text-stone-900 dark:text-stone-400 dark:hover:text-stone-100'
            "
            @click="activeTab = 'rankings'"
          >
            <Trophy aria-hidden="true" class="h-3.5 w-3.5 shrink-0" />
            <span>Rankings</span>
          </button>
        </nav>

          <button
            type="button"
            :aria-label="isDark ? 'Switch to light mode' : 'Switch to dark mode'"
            :aria-pressed="isDark"
            class="hidden h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-stone-200 bg-white text-stone-700 transition-[transform,background-color,border-color,color] duration-150 ease-[var(--ease-out)] hover:bg-stone-50 hover:text-stone-950 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-stone-900 active:scale-[0.97] sm:inline-flex dark:border-stone-700 dark:bg-stone-800 dark:text-stone-200 dark:hover:bg-stone-700 dark:focus-visible:ring-sky-400"
            @click="toggleTheme"
          >
            <Sun v-if="isDark" aria-hidden="true" class="h-4 w-4 text-amber-300" />
            <Moon v-else aria-hidden="true" class="h-4 w-4" />
          </button>
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main id="main-content" class="mx-auto max-w-6xl px-4 py-5 sm:px-6 sm:py-8">
      <StudentLookup
        v-if="activeTab === 'lookup'"
        :students="portalData.students"
        :subjects="portalData.subjects"
        :selected-reg-no="selectedRegNo"
        :initial-compare-reg-nos="compareRegNos"
        @select-student="selectedRegNo = $event"
        @update:compare-reg-nos="compareRegNos = $event"
        @open-subject="openSubject"
      />
      <SubjectsExplorer
        v-else-if="activeTab === 'subjects'"
        :subjects="portalData.subjects"
        :students="portalData.students"
        :active-subject-id="activeSubjectId"
        @update:active-subject-id="activeSubjectId = $event"
        @open-student="openStudent"
      />
      <RankingsView
        v-else
        :subjects="portalData.subjects"
        :students="portalData.students"
        @open-student="openStudent"
      />
    </main>

    <footer class="no-print mx-auto max-w-6xl space-y-1.5 border-t border-stone-200/80 px-4 pt-6 pb-[calc(1.5rem+env(safe-area-inset-bottom,0px))] text-center text-xs text-stone-500 sm:px-6 dark:border-stone-800 dark:text-stone-400">
      <p>
        {{ portalData.metadata.institution }} · {{ portalData.metadata.program }} · {{ portalData.metadata.term }} · {{ portalData.students.length }} Students · {{ portalData.subjects.length }} Courses
      </p>
      <p>
        Made with <span aria-label="love">❤️‍🔥</span> by
        <a
          href="https://www.linkedin.com/in/aniketdas188/"
          target="_blank"
          rel="noopener noreferrer"
          class="font-medium text-stone-700 underline underline-offset-2 hover:text-stone-950 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-stone-900 dark:text-stone-200 dark:hover:text-white dark:focus-visible:outline-sky-400"
        >
          Aniket
        </a>
      </p>
    </footer>
  </div>
</template>
