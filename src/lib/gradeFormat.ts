import type { GradeBand, StudentRecord, SubjectSummary } from '../types/grades'

const SHORT_GRADE_MAP: Record<string, string> = {
  'A PLUS': 'A+',
  'A ONLY': 'A',
  'A MINUS': 'A-',
  'B PLUS': 'B+',
  'B ONLY': 'B',
  'B MINUS': 'B-',
  'C PLUS': 'C+',
  'C ONLY': 'C',
  'C MINUS': 'C-',
  'D PLUS': 'D+',
  'D ONLY': 'D',
  FAIL: 'F',
  WITHDRAWN: 'W',
}

export function shortGrade(grade: string): string {
  return SHORT_GRADE_MAP[grade] ?? grade
}

export function gradeBadgeClass(grade: string): string {
  if (grade.startsWith('A')) {
    return 'bg-emerald-50 text-emerald-800 border-emerald-200 dark:bg-emerald-950 dark:text-emerald-300 dark:border-emerald-800'
  }
  if (grade.startsWith('B')) {
    return 'bg-sky-50 text-sky-800 border-sky-200 dark:bg-sky-950 dark:text-sky-300 dark:border-sky-800'
  }
  if (grade.startsWith('C')) {
    return 'bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950 dark:text-amber-300 dark:border-amber-800'
  }
  return 'bg-rose-50 text-rose-800 border-rose-200 dark:bg-rose-950 dark:text-rose-300 dark:border-rose-800'
}

export function gradeBarClass(grade: string): string {
  if (grade.startsWith('A')) return 'bg-emerald-600 dark:bg-emerald-500'
  if (grade.startsWith('B')) return 'bg-sky-600 dark:bg-sky-500'
  if (grade.startsWith('C')) return 'bg-amber-500 dark:bg-amber-400'
  return 'bg-rose-500 dark:bg-rose-400'
}

export function formatScore(value: number): string {
  return Number.isInteger(value) ? String(value) : value.toFixed(1)
}

export function formatDelta(diff: number): string {
  const rounded = Math.round(diff * 10) / 10
  if (rounded === 0) return '0.0'
  return `${rounded > 0 ? '+' : ''}${rounded.toFixed(1)}`
}

export function computeStudentSummary(
  student: StudentRecord,
  subjects: SubjectSummary[],
): {
  average: number
  completed: number
  bestSubjectName: string
  bestGrade: string
} {
  const entries = subjects
    .map((subj) => ({
      name: subj.name,
      res: student.results[subj.id],
    }))
    .filter((item): item is { name: string; res: NonNullable<typeof item.res> } => item.res !== undefined)

  const average =
    entries.length > 0 ? entries.reduce((sum, item) => sum + item.res.total, 0) / entries.length : 0

  const best = [...entries].sort((a, b) => b.res.total - a.res.total)[0]

  return {
    average,
    completed: entries.length,
    bestSubjectName: best?.name ?? '—',
    bestGrade: best?.res.finalGrade ?? '',
  }
}

export interface RankedStudent {
  rank: number
  student: StudentRecord
  average: number
  totalScore: number
  maxPossible: number
  completed: number
  aTierCount: number
}

export function computeCohortRankings(
  students: StudentRecord[],
  subjects: SubjectSummary[],
): RankedStudent[] {
  const rows = students.map((student) => {
    const summary = computeStudentSummary(student, subjects)
    let totalScore = 0
    let aTierCount = 0
    for (const subj of subjects) {
      const res = student.results[subj.id]
      if (!res) continue
      totalScore += res.total
      if (res.finalGrade.startsWith('A')) aTierCount += 1
    }
    return {
      student,
      average: summary.average,
      totalScore,
      maxPossible: summary.completed * 100,
      completed: summary.completed,
      aTierCount,
    }
  })

  rows.sort((a, b) => {
    const diff = Math.round(b.average * 10000) - Math.round(a.average * 10000)
    if (diff !== 0) return diff
    return a.student.regNo.localeCompare(b.student.regNo)
  })

  let currentRank = 1
  return rows.map((row, idx) => {
    if (
      idx > 0 &&
      Math.round(row.average * 10000) !== Math.round(rows[idx - 1].average * 10000)
    ) {
      currentRank = idx + 1
    }
    return {
      rank: currentRank,
      ...row,
    }
  })
}

export function nextGradeGap(
  total: number,
  finalGrade: string,
  distribution: GradeBand[],
): string | null {
  const idx = distribution.findIndex((b) => b.grade === finalGrade)
  if (idx <= 0) return null

  for (let i = idx - 1; i >= 0; i -= 1) {
    const band = distribution[i]
    const m = band.range.match(/^(\d+(?:\.\d+)?)\s*-/)
    if (!m) continue
    const cutoff = parseFloat(m[1])
    const gap = Math.round((cutoff - total) * 100) / 100
    if (gap > 0) {
      const label = Number.isInteger(gap) ? String(gap) : gap.toFixed(2).replace(/0$/, '')
      return `${label} pts to ${shortGrade(band.grade)}`
    }
  }
  return null
}
