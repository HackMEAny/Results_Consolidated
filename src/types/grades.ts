export interface ComponentDef {
  key: string
  label: string
  maxMarks: number
}

export interface GradeBand {
  grade: string
  range: string
  count: number
}

export interface SubjectStats {
  count: number
  mean: number
  median: number
  max: number
  min: number
}

export interface SubjectSummary {
  id: string
  name: string
  instructor: string
  components: ComponentDef[]
  distribution: GradeBand[]
  stats: SubjectStats
}

export interface SubjectResult {
  scores: Record<string, number>
  total: number
  grade: string
  finalGrade: string
  attendance: string
  reEvaluation: string
  makeUp: string
  remarks: string
}

export interface StudentRecord {
  regNo: string
  name: string
  results: Record<string, SubjectResult | undefined>
}

export interface PortalData {
  metadata: {
    institution: string
    program: string
    term: string
    generatedAt: string
  }
  subjects: SubjectSummary[]
  students: StudentRecord[]
}
