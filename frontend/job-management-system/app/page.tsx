"use client"

import { useState, useEffect } from "react"
import { Sidebar } from "@/components/sidebar"
import { MainContent } from "@/components/main-content"
import { FixedChatPanel } from "@/components/fixed-chat-panel"
import { ProfileCenter } from "@/components/profile-center"
import { NotificationCenter } from "@/components/notification-center"
import { InterviewReportsModal } from "@/components/interview-reports-modal"
import { LoginPage } from "@/components/auth/login-page"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { User, Bell, X, LogOut,FileText } from "lucide-react"
import type { JobFolder, JobFile } from "@/types/job"
import { useAuth } from "@/hooks/use-auth"
import { getFolders, getJobs, updateJob as updateJobAPI } from "@/lib/api"
import { useSearchParams, useRouter, usePathname } from "next/navigation"

export default function JobManagementSystem({ initialSelectedFolder }: { initialSelectedFolder?: number } = {}) {
  const { isLoggedIn, user, isLoading, logout, updateUser } = useAuth()
  
  // 添加调试信息
  console.log('当前认证状态:', { isLoggedIn, user, isLoading })
  
  const searchParams = useSearchParams()
  const router = useRouter()
  const pathname = usePathname()
  
  const [selectedFolder, setSelectedFolder] = useState<number | null>(initialSelectedFolder ?? null)
  const [selectedJob, setSelectedJob] = useState<number | null>(null)
  const [showProfile, setShowProfile] = useState(false)
  const [showNotifications, setShowNotifications] = useState(false)
  const [showReports, setShowReports] = useState(false)
  const [folders, setFolders] = useState<JobFolder[]>([])
  const [jobs, setJobs] = useState<JobFile[]>([])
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

  const currentJobs = selectedFolder ? jobs.filter((job) => job.folder_id === selectedFolder) : []
  const selectedJobData: JobFile | null = selectedJob ? jobs.find((job) => job.id === selectedJob) || null : null

  const updateJob = async (jobId: number, updates: Partial<JobFile>) => {
    await updateJobAPI(String(jobId), updates)
    const [folders, jobs] = await Promise.all([getFolders(), getJobs()])
    setFolders(folders)
    setJobs(jobs)
  }

  // 新增岗位后刷新 folders 和 jobs
  const handleJobAdded = async () => {
    const [folders, jobs] = await Promise.all([getFolders(), getJobs()])
    setFolders(folders)
    setJobs(jobs)
  }

  const handleLogout = async () => {
    try {
      console.log('开始处理登出...')
      await logout()
      console.log('登出成功，清除本地状态')
      setSelectedFolder(null)
      setSelectedJob(null)
      setAnalysisState(null)
    } catch (error) {
      console.error('登出处理失败:', error)
      // 即使登出失败，也清除本地状态
      setSelectedFolder(null)
      setSelectedJob(null)
      setAnalysisState(null)
    }
  }

  // 仅设置被拖拽的项，不立即更新分析状态
  const handleDragStart = (items: { type: "jobs" | "folder"; jobs: JobFile[]; folder?: JobFolder }) => {
    setDraggedItems(items)
  }

  const clearAnalysisState = () => {
    setAnalysisState(null)
    setDraggedItems(null)
  }

  useEffect(() => {
    if (isLoggedIn) {
      // 只有登录后才拉取文件夹和岗位数据
      getFolders().then(setFolders)
      getJobs().then(setJobs)
    } else {
      setFolders([])
      setJobs([])
    }
  }, [isLoggedIn])

  // 监听URL参数变化，自动同步selectedFolder
  useEffect(() => {
    const folderParam = searchParams.get("folder")
    if (folderParam && Number(folderParam) !== selectedFolder) {
      setSelectedFolder(Number(folderParam))
      setSelectedJob(null) // 切换文件夹时自动关闭岗位详情
    }
  }, [searchParams])

  // 显示加载状态
  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">正在加载...</p>
        </div>
      </div>
    )
  }

  // 如果未登录，显示登录页面
  if (!isLoggedIn) {
    return <LoginPage />
  }

  return (
    <div className="flex h-screen bg-gray-50">
      {/* 顶部导航栏 */}
      <div className="fixed top-0 left-0 right-0 bg-white border-b border-gray-200 z-40 h-16">
        <div className="flex items-center justify-between h-full px-6">
          <div className="flex items-center space-x-4">
            <h1 className="text-xl font-semibold text-gray-900">校招教练</h1>
          </div>

          <div className="flex items-center space-x-3">
            <Button variant="ghost" size="sm" onClick={() => setShowReports(true)}>
              <FileText className="w-4 h-4" />面试报告
            </Button>
            {/* <Button variant="ghost" size="sm" onClick={() => setShowNotifications(true)}>
              <Bell className="w-4 h-4" />
            </Button> */}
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
            onSelectFolder={(id: number | null) => {
              setSelectedFolder(id)
              // URL参数同步（shallow push）
              const params = new URLSearchParams(searchParams.toString())
              if (id) {
                params.set("folder", String(id))
              } else {
                params.delete("folder")
              }
              router.push(`${pathname}?${params.toString()}`, { scroll: false })
            }}
            onFolderDragStart={(folder) => {
              const jobsInFolder = jobs.filter((job) => job.folder_id === folder.id)
              handleDragStart({ type: "folder", jobs: jobsInFolder, folder })
            }}
            onCreateFolder={async () => {
              // 新建后刷新文件夹列表
              const updated = await getFolders()
              setFolders(updated)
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
            setFolders={setFolders}
            setJobs={setJobs}
            onDragStart={handleDragStart}
            onJobAdded={handleJobAdded}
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
        <ProfileCenter onClose={() => setShowProfile(false)} />
      )}

      {/* 通知中心 */}
      {showNotifications && (
        <NotificationCenter onClose={() => setShowNotifications(false)} />
      )}

      {/* 面试报告弹窗 */}
      {showReports && (
        <InterviewReportsModal onClose={() => setShowReports(false)} />
      )}
    </div>
  )
}
