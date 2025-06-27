export interface JobFolder {
  id: string
  name: string
  jobCount: number
  averageSalary: string
  status: "active" | "archived"
  createdAt: Date
}

export interface JobFile {
  id: string
  folderId: string
  company: string
  position: string
  level: string
  city: string
  salary: string
  education: string // 新增：学历要求
  skills: string[]
  benefits: string[]
  tags: string[] // 新增：标签
  status: "待申请" | "已投递" | "一面" | "二面" | "Offer" | "已拒绝"
  description: string
  requirements: string
  notes?: string // 新增：备注
  createdAt: Date
  updatedAt: Date
  customFields?: Record<string, any>
}

export interface ChatMessage {
  id: string
  type: "user" | "assistant"
  content: string
  timestamp: Date
  attachments?: string[]
}
