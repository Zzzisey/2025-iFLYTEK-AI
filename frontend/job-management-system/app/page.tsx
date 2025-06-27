"use client"

import { useState } from "react"
import { Sidebar } from "@/components/sidebar"
import { MainContent } from "@/components/main-content"
import { FixedChatPanel } from "@/components/fixed-chat-panel"
import { ProfileCenter } from "@/components/profile-center"
import { LoginPage } from "@/components/auth/login-page"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { User, Bell, X, LogOut } from "lucide-react"
import type { JobFolder, JobFile } from "@/types/job"

// 模拟数据
const mockFolders: JobFolder[] = [
  {
    id: "1",
    name: "前端开发",
    jobCount: 12,
    averageSalary: "15-25K",
    status: "active",
    createdAt: new Date("2024-01-15"),
  },
  {
    id: "2",
    name: "产品经理",
    jobCount: 8,
    averageSalary: "20-30K",
    status: "active",
    createdAt: new Date("2024-01-10"),
  },
  {
    id: "3",
    name: "UI设计师",
    jobCount: 5,
    averageSalary: "12-20K",
    status: "archived",
    createdAt: new Date("2024-01-05"),
  },
]

const mockJobs: JobFile[] = [
  {
    id: "1",
    folderId: "1",
    company: "字节跳动",
    position: "高级前端工程师",
    level: "高级",
    city: "北京",
    salary: "20-35K",
    education: "本科及以上",
    skills: ["React", "TypeScript", "Node.js"],
    benefits: ["五险一金", "年终奖", "股票期权"],
    tags: ["大厂", "技术驱动", "成长空间大"],
    status: "一面",
    description: "负责字节跳动核心产品的前端开发工作...",
    requirements: "3年以上前端开发经验，熟练掌握React生态...",
    notes: "HR很nice，团队氛围不错，值得重点关注",
    createdAt: new Date("2024-01-20"),
    updatedAt: new Date("2024-01-22"),
  },
  {
    id: "2",
    folderId: "1",
    company: "腾讯",
    position: "前端开发工程师",
    level: "中级",
    city: "深圳",
    salary: "18-28K",
    education: "本科及以上",
    skills: ["Vue", "JavaScript", "Webpack"],
    benefits: ["五险一金", "餐补", "交通补助"],
    tags: ["稳定", "福利好"],
    status: "待申请",
    description: "参与腾讯产品的前端架构设计和开发...",
    requirements: "2年以上前端开发经验，熟悉Vue框架...",
    notes: "需要准备Vue相关的技术问题",
    createdAt: new Date("2024-01-18"),
    updatedAt: new Date("2024-01-18"),
  },
  {
    id: "3",
    folderId: "1",
    company: "阿里巴巴",
    position: "资深前端开发",
    level: "资深",
    city: "杭州",
    salary: "25-40K",
    education: "本科及以上",
    skills: ["React", "Node.js", "TypeScript", "NestJS"],
    benefits: ["六险一金", "带薪年假", "年度体检"],
    tags: ["电商", "高并发", "团队协作"],
    status: "已投递",
    description: "负责阿里巴巴核心业务的前端架构与开发。",
    requirements: "5年以上前端开发经验，精通React，有大型项目经验。",
    notes: "面试官很专业，对技术深度要求高。",
    createdAt: new Date("2024-01-25"),
    updatedAt: new Date("2024-01-26"),
  },
  {
    id: "4",
    folderId: "2",
    company: "美团",
    position: "高级产品经理",
    level: "高级",
    city: "北京",
    salary: "22-38K",
    education: "本科及以上",
    skills: ["产品设计", "数据分析", "用户研究"],
    benefits: ["五险一金", "餐补", "期权激励"],
    tags: ["O2O", "本地生活", "用户增长"],
    status: "二面",
    description: "负责美团核心产品线的产品规划与迭代。",
    requirements: "3年以上产品经理经验，有独立负责产品经验。",
    notes: "需要准备用户增长和商业模式相关问题。",
    createdAt: new Date("2024-01-20"),
    updatedAt: new Date("2024-01-23"),
  },
]

export default function JobManagementSystem() {
  const [isLoggedIn, setIsLoggedIn] = useState(false)
  const [user, setUser] = useState<{ username: string; email: string; phone: string } | null>(null)
  const [selectedFolder, setSelectedFolder] = useState<string | null>("1")
  const [selectedJob, setSelectedJob] = useState<string | null>(null)
  const [showProfile, setShowProfile] = useState(false)
  const [folders] = useState<JobFolder[]>(mockFolders)
  const [jobs, setJobs] = useState<JobFile[]>(mockJobs)
  const [draggedItems, setDraggedItems] = useState<{
    type: "jobs" | "folder"
    jobs: JobFile[]
    folder?: JobFolder
  } | null>(null)
  const [analysisState, setAnalysisState] = useState<{
    mode: "global" | "job" | "folder"
    jobs: JobFile[]
    folder?: JobFolder
  } | null>(null)

  const currentJobs = selectedFolder ? jobs.filter((job) => job.folderId === selectedFolder) : []
  const selectedJobData: JobFile | null = selectedJob ? jobs.find((job) => job.id === selectedJob) || null : null

  const updateJob = (jobId: string, updates: Partial<JobFile>) => {
    setJobs(jobs.map((job) => (job.id === jobId ? { ...job, ...updates, updatedAt: new Date() } : job)))
  }

  const handleLogin = (userData: { username: string; email: string; phone: string }) => {
    setUser(userData)
    setIsLoggedIn(true)
  }

  const handleLogout = () => {
    setIsLoggedIn(false)
    setUser(null)
    setSelectedFolder(null)
    setSelectedJob(null)
    setAnalysisState(null)
  }

  // 仅设置被拖拽的项，不立即更新分析状态
  const handleDragStart = (items: { type: "jobs" | "folder"; jobs: JobFile[]; folder?: JobFolder }) => {
    setDraggedItems(items)
  }

  const clearAnalysisState = () => {
    setAnalysisState(null)
    setDraggedItems(null)
  }

  // 如果未登录，显示登录页面
  if (!isLoggedIn) {
    return <LoginPage onLogin={handleLogin} />
  }

  return (
    <div className="flex h-screen bg-gray-50">
      {/* 顶部导航栏 */}
      <div className="fixed top-0 left-0 right-0 bg-white border-b border-gray-200 z-40 h-16">
        <div className="flex items-center justify-between h-full px-6">
          <div className="flex items-center space-x-4">
            <h1 className="text-xl font-semibold text-gray-900">求职工作簿</h1>

            {/* 分析状态显示已移除 */}
          </div>

          <div className="flex items-center space-x-3">
            <Button variant="ghost" size="sm">
              <Bell className="w-4 h-4" />
            </Button>
            <Button variant="ghost" size="sm" onClick={() => setShowProfile(true)}>
              <User className="w-4 h-4 mr-2" />
              {user?.username}
            </Button>
            <Button variant="ghost" size="sm" onClick={handleLogout}>
              <LogOut className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </div>

      {/* 主体内容 */}
      <div className="flex w-full pt-16">
        {/* 左侧边栏 - 固定 */}
        <div className="fixed left-0 top-16 bottom-0 w-80 z-30">
          <Sidebar
            folders={folders}
            selectedFolder={selectedFolder}
            onSelectFolder={setSelectedFolder}
            onFolderDragStart={(folder) => {
              const jobsInFolder = jobs.filter((job) => job.folderId === folder.id)
              handleDragStart({ type: "folder", jobs: jobsInFolder, folder })
            }}
          />
        </div>

        {/* 主内容区 - 留出左侧和右侧空间 */}
        <div className="flex-1 ml-80 mr-96">
          <MainContent
            jobs={currentJobs}
            selectedJob={selectedJob}
            selectedJobData={selectedJobData}
            onSelectJob={setSelectedJob}
            onUpdateJob={updateJob}
            selectedFolder={selectedFolder}
            folders={folders}
            onDragStart={handleDragStart} // 传递给 MainContent
          />
        </div>

        {/* 右侧固定对话栏 */}
        <FixedChatPanel
          draggedItems={draggedItems}
          onDragEnd={() => setDraggedItems(null)}
          allJobs={jobs}
          currentJobs={currentJobs}
          analysisState={analysisState}
          onAnalysisStateChange={setAnalysisState}
        />
      </div>

      {/* 个人中心 */}
      {showProfile && user && (
        <ProfileCenter user={user} onClose={() => setShowProfile(false)} onUpdateUser={setUser} />
      )}
    </div>
  )
}
