<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { Search, X } from '@lucide/vue'
import type { StudentRecord } from '../types/grades'

const props = withDefaults(
  defineProps<{
    students: StudentRecord[]
    modelValue: string | null
    excludeRegNos?: string[]
    label: string
    placeholder?: string
    inputId?: string
    clearOnSelect?: boolean
    disabled?: boolean
  }>(),
  {
    excludeRegNos: () => [],
    placeholder: 'Type student name or registration number…',
    inputId: 'student-search',
    clearOnSelect: false,
    disabled: false,
  },
)

const emit = defineEmits<{
  (e: 'update:modelValue', regNo: string | null): void
}>()

const query = ref('')
const isOpen = ref(false)
const activeIndex = ref(0)
const containerRef = ref<HTMLElement | null>(null)
const inputRef = ref<HTMLInputElement | null>(null)

const listboxId = computed(() => `${props.inputId}-listbox`)
function optionId(idx: number): string {
  return `${props.inputId}-opt-${idx}`
}
const activeOptionId = computed(() =>
  isOpen.value && matches.value.length > 0 ? optionId(activeIndex.value) : undefined,
)

const pool = computed(() => {
  if (!props.excludeRegNos || props.excludeRegNos.length === 0) return props.students
  const excluded = new Set(props.excludeRegNos)
  return props.students.filter((s) => !excluded.has(s.regNo))
})

const matches = computed(() => {
  const q = query.value.trim().toLowerCase()
  if (!q) return pool.value.slice(0, 8)
  return pool.value.filter(
    (s) => s.name.toLowerCase().includes(q) || s.regNo.toLowerCase().includes(q),
  )
})

watch(matches, () => {
  activeIndex.value = 0
})

watch(
  () => props.modelValue,
  (regNo) => {
    if (props.clearOnSelect) {
      query.value = ''
      isOpen.value = false
      return
    }
    if (regNo) {
      const s = props.students.find((item) => item.regNo === regNo)
      if (s) query.value = `${s.name} (${s.regNo})`
      isOpen.value = false
    } else {
      query.value = ''
    }
  },
  { immediate: true },
)

function chooseStudent(student: StudentRecord) {
  emit('update:modelValue', student.regNo)
  query.value = props.clearOnSelect ? '' : `${student.name} (${student.regNo})`
  isOpen.value = false
}

function handleFocus() {
  if (props.disabled) return
  isOpen.value = true
  inputRef.value?.select()
}

function clearQueryOnly() {
  query.value = ''
  isOpen.value = true
  inputRef.value?.focus()
}

function handleKeydown(e: KeyboardEvent) {
  if (!isOpen.value && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) {
    isOpen.value = true
    return
  }
  if (!isOpen.value || matches.value.length === 0) return

  if (e.key === 'ArrowDown') {
    e.preventDefault()
    activeIndex.value = (activeIndex.value + 1) % matches.value.length
  } else if (e.key === 'ArrowUp') {
    e.preventDefault()
    activeIndex.value = (activeIndex.value - 1 + matches.value.length) % matches.value.length
  } else if (e.key === 'Enter') {
    e.preventDefault()
    const target = matches.value[activeIndex.value]
    if (target) chooseStudent(target)
  } else if (e.key === 'Escape') {
    isOpen.value = false
  }
}

function handleClickOutside(e: MouseEvent) {
  if (containerRef.value && !containerRef.value.contains(e.target as Node)) {
    isOpen.value = false
  }
}

onMounted(() => document.addEventListener('mousedown', handleClickOutside))
onBeforeUnmount(() => document.removeEventListener('mousedown', handleClickOutside))

function highlightParts(text: string): Array<{ text: string; hit: boolean }> {
  const q = query.value.trim()
  if (!q) return [{ text, hit: false }]
  const idx = text.toLowerCase().indexOf(q.toLowerCase())
  if (idx === -1) return [{ text, hit: false }]
  return [
    { text: text.slice(0, idx), hit: false },
    { text: text.slice(idx, idx + q.length), hit: true },
    { text: text.slice(idx + q.length), hit: false },
  ].filter((p) => p.text.length > 0)
}
</script>

<template>
  <div ref="containerRef" class="relative w-full">
    <label :for="inputId" class="mb-2 block text-xs font-medium tracking-wider text-stone-500 uppercase dark:text-stone-400">
      {{ label }}
    </label>
    <div class="relative flex items-center">
      <Search aria-hidden="true" class="pointer-events-none absolute left-3.5 h-4 w-4 text-stone-400 dark:text-stone-500" />
      <input
        :id="inputId"
        ref="inputRef"
        v-model="query"
        type="text"
        role="combobox"
        autocomplete="off"
        autocapitalize="none"
        autocorrect="off"
        enterkeyhint="search"
        aria-autocomplete="list"
        :aria-expanded="isOpen && !disabled"
        :aria-controls="listboxId"
        :aria-activedescendant="activeOptionId"
        :disabled="disabled"
        :placeholder="placeholder"
        class="min-h-[44px] w-full rounded-xl border border-stone-300 bg-white py-3 pr-11 pl-10 text-base text-stone-900 shadow-xs transition-colors duration-150 ease-out outline-none placeholder:text-stone-400 focus-visible:border-stone-900 focus-visible:ring-2 focus-visible:ring-stone-900/20 disabled:cursor-not-allowed disabled:bg-stone-100 disabled:text-stone-400 sm:text-sm dark:border-stone-700 dark:bg-stone-900 dark:text-stone-100 dark:placeholder:text-stone-500 dark:focus-visible:border-sky-400 dark:focus-visible:ring-sky-400/25 dark:disabled:bg-stone-800/60 dark:disabled:text-stone-500"
        @focus="handleFocus"
        @input="isOpen = !disabled"
        @keydown="handleKeydown"
      />
      <button
        v-if="query && !disabled"
        type="button"
        aria-label="Clear search query"
        class="absolute right-2 flex h-9 w-9 items-center justify-center rounded-lg text-stone-400 hover:bg-stone-100 hover:text-stone-700 dark:text-stone-400 dark:hover:bg-stone-800 dark:hover:text-stone-200"
        @click="clearQueryOnly"
      >
        <X aria-hidden="true" class="h-4 w-4" />
      </button>
    </div>

    <!-- Dropdown -->
    <div
      v-if="isOpen"
      :id="listboxId"
      role="listbox"
      :aria-label="label"
      class="absolute z-30 mt-2 max-h-80 w-full overflow-y-auto overscroll-contain rounded-xl border border-stone-200 bg-white p-1.5 shadow-lg dark:border-stone-700 dark:bg-stone-900"
    >
      <div v-if="matches.length === 0" class="px-3 py-6 text-center text-sm text-stone-500 dark:text-stone-400">
        No students match "{{ query }}"
      </div>
      <button
        v-for="(student, idx) in matches"
        :key="student.regNo"
        :id="optionId(idx)"
        type="button"
        role="option"
        :aria-selected="idx === activeIndex"
        class="flex min-h-[44px] w-full items-center justify-between gap-3 rounded-lg px-3 py-2.5 text-left text-sm"
        :class="
          idx === activeIndex
            ? 'bg-stone-100 text-stone-950 dark:bg-stone-800 dark:text-stone-100'
            : 'text-stone-700 hover:bg-stone-50 dark:text-stone-300 dark:hover:bg-stone-800/60'
        "
        @mouseenter="activeIndex = idx"
        @click="chooseStudent(student)"
      >
        <span class="min-w-0 truncate font-medium">
          <template v-for="(part, pIdx) in highlightParts(student.name)" :key="pIdx">
            <mark v-if="part.hit" class="rounded bg-amber-200/80 px-0.5 text-stone-950 dark:bg-amber-500/30 dark:text-amber-200">{{ part.text }}</mark>
            <span v-else>{{ part.text }}</span>
          </template>
        </span>
        <span class="font-mono-num shrink-0 text-xs text-stone-500 dark:text-stone-400">
          <template v-for="(part, pIdx) in highlightParts(student.regNo)" :key="pIdx">
            <mark v-if="part.hit" class="rounded bg-amber-200/80 px-0.5 text-stone-950 dark:bg-amber-500/30 dark:text-amber-200">{{ part.text }}</mark>
            <span v-else>{{ part.text }}</span>
          </template>
        </span>
      </button>
    </div>
  </div>
</template>
