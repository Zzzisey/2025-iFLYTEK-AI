export interface JobFolder {
  id: number
  folder_name: string
  job_num: number
  create_time: string
  update_time: string
  // averageSalary?: number
  averageSalaryMin?: number
  averageSalaryMax?: number
}

export interface JobFile {
  id: number
  enterprise_id: number
  folder_id: number | null
  user_id: number
  position_name: string
  company_name?: string // <-- Add this
  workplace: string
  min_salary: number
  max_salary: number
  education_level: string
  education_special?: string
  responsibilities: string
  requirement: string
  user_comment?: string
  status: string
  created_at: string
  updated_at: string
  tags?: { id: number | string; name: string }[]
  tag_ids?: number[]
  tag_names?: string[]
}

export interface ChatMessage {
  id: string
  type: "user" | "assistant"
  content: string
  timestamp: Date
  attachments?: string[]
}

export interface Resume {
  id: number
  resume_name: string
  resume_url: string
  created_at: Date
  updated_at: Date
}
