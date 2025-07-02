"use client"

import type React from "react"

import { useState, useEffect, useRef, useCallback } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Checkbox } from "@/components/ui/checkbox"
import {
  Plus,
  Building2,
  MapPin,
  DollarSign,
  Clock,
  FileText,
  Upload,
  Search,
  Filter,
  Mic,
  FolderDown,
  X,
  Trash2,
} from "lucide-react" // Removed X as it's not used here
import type { JobFile, JobFolder } from "@/types/job"
import { FolderStats } from "@/components/folder-stats"
import { JobDetail } from "@/components/job-detail"
import { AddJobDialog } from "@/components/add-job-dialog"
import { BatchImportDialog } from "@/components/batch-import-dialog"
import { SelectionBox } from "@/components/selection-box"
import { MockInterviewDialog } from "@/components/mock-interview-dialog"
import { getEnterpriseById, deleteJob as deleteJobAPI, updateJob as updateJobAPI, getFolders, getJobs, apiRequest } from "@/lib/api"

interface MainContentProps {
  jobs: JobFile[]
  selectedJob: number|null
  selectedJobData: JobFile|null
  onSelectJob: (jobId: number|null) => void
  onUpdateJob: (jobId: number, updates: Partial<JobFile>) => void
  selectedFolder: number | null
  folders: JobFolder[]
  setFolders: (folders: JobFolder[]) => void
  setJobs: (jobs: JobFile[]) => void
  onDragStart: (items: { type: "jobs" | "folder"; jobs: JobFile[]; folder?: JobFolder }) => void
  onJobAdded?: () => void
}

const statusColors = {
  待申请: "bg-gray-100 text-gray-800",
  已投递: "bg-blue-100 text-blue-800",
  一面: "bg-yellow-100 text-yellow-800",
  二面: "bg-orange-100 text-orange-800",
  Offer: "bg-green-100 text-green-800",
  已结束: "bg-red-100 text-red-800",
}

export function MainContent({
  jobs,
  selectedJob,
  selectedJobData,
  onSelectJob,
  onUpdateJob,
  selectedFolder,
  folders,
  setFolders,
  setJobs,
  onDragStart,
  onJobAdded,
}: MainContentProps) {
  const [showAddJob, setShowAddJob] = useState(false)
  const [showBatchImport, setShowBatchImport] = useState(false)
  const [searchTerm, setSearchTerm] = useState("")
  const [statusFilter, setStatusFilter] = useState<string>("all")
  const [selectedJobs, setSelectedJobs] = useState<number[]>([])
  const [isMultiSelectMode, setIsMultiSelectMode] = useState(false)
  const [isSelecting, setIsSelecting] = useState(false)
  const [selectionStart, setSelectionStart] = useState<{ x: number; y: number } | null>(null)
  const [selectionEnd, setSelectionEnd] = useState<{ x: number; y: number } | null>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const [mockInterviewJob, setMockInterviewJob] = useState<JobFile | null>(null)
  const [companyMap, setCompanyMap] = useState<{ [id: number]: string }>({})
  const [deletingJobId, setDeletingJobId] = useState<number | null>(null)

  const currentFolder = selectedFolder ? folders.find((f) => f.id === selectedFolder) : null

  // 计算当前文件夹的平均薪资（分别计算下限和上限）
  let averageSalaryMin = 0;
  let averageSalaryMax = 0;
  if (currentFolder) {
    const jobsInFolder = jobs.filter((job) => job.folder_id === currentFolder.id);
    if (jobsInFolder.length > 0) {
      averageSalaryMin = Math.round(
        jobsInFolder.reduce((sum, job) => sum + job.min_salary, 0) / jobsInFolder.length
      );
      averageSalaryMax = Math.round(
        jobsInFolder.reduce((sum, job) => sum + job.max_salary, 0) / jobsInFolder.length
      );
    }
  }

  // 只用本地 jobs 进行过滤
  const filteredJobs = jobs.filter((job) => {
    const company = companyMap[job.enterprise_id]?.toLowerCase() || ""
    const matchesSearch =
      job.position_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      company.includes(searchTerm.toLowerCase())
    const matchesStatus = statusFilter === "all" || job.status === statusFilter
    return matchesSearch && matchesStatus
  })

  const handleSelectAll = useCallback(
    (checked: boolean) => {
      if (checked) {
        setSelectedJobs(filteredJobs.map((job) => job.id))
      } else {
        setSelectedJobs([])
      }
    },
    [filteredJobs],
  )

  const handleKeyDown = (e: KeyboardEvent) => {
    if (e.ctrlKey || e.metaKey) {
      setIsMultiSelectMode(true)
      if (e.key === "a" || e.key === "A") {
        e.preventDefault() // Prevent default browser select all
        handleSelectAll(true)
      }
    }
  }

  const handleKeyUp = (e: KeyboardEvent) => {
    if (!e.ctrlKey && !e.metaKey) {
      setIsMultiSelectMode(false)
    }
  }

  useEffect(() => {
    window.addEventListener("keydown", handleKeyDown)
    window.addEventListener("keyup", handleKeyUp)

    return () => {
      window.removeEventListener("keydown", handleKeyDown)
      window.removeEventListener("keyup", handleKeyUp)
    }
  }, [handleSelectAll])

  const handleJobSelect = (jobId: number, checked: boolean) => {
    if (checked) {
      setSelectedJobs((prev) => [...prev, jobId])
    } else {
      setSelectedJobs((prev) => prev.filter((id) => id !== jobId))
    }
  }

  const handleDragStart = (e: React.DragEvent, job: JobFile) => {
    e.dataTransfer.effectAllowed = "move"
    e.dataTransfer.setData("text/plain", job.id.toString())

    if (selectedJobs.length > 1 && selectedJobs.includes(job.id)) {
      // 拖拽多个选中的岗位
      const draggedJobs = jobs.filter((j) => selectedJobs.includes(j.id))
      onDragStart({ type: "jobs", jobs: draggedJobs })
    } else {
      // 拖拽单个岗位
      onDragStart({ type: "jobs", jobs: [job] })
    }
  }

  const handleFolderDragStart = (e: React.DragEvent) => {
    e.dataTransfer.effectAllowed = "move"
    e.dataTransfer.setData("text/plain", `folder-${selectedFolder}`)
    if (currentFolder) {
      onDragStart({ type: "folder", jobs: jobs, folder: currentFolder })
    }
  }

  const handleCardClick = (jobId: number, e: React.MouseEvent) => {
    if (e.ctrlKey || e.metaKey || isMultiSelectMode) {
      e.preventDefault()
      const isSelected = selectedJobs.includes(jobId)
      handleJobSelect(jobId, !isSelected)
    } else {
      if (selectedJobs.length > 0) {
        setSelectedJobs([])
      } else {
        onSelectJob(jobId)
      }
    }
  }

  useEffect(() => {
    // 批量加载当前文件夹下所有岗位的公司名
    async function fetchCompanies() {
      const ids = Array.from(new Set(jobs.map(j => j.enterprise_id).filter(Boolean)))
      const map: { [id: number]: string } = {}
      await Promise.all(ids.map(async (id) => {
        try {
          const res = await getEnterpriseById(id)
          map[id] = res.name
        } catch {
          map[id] = String(id)
        }
      }))
      setCompanyMap(map)
    }
    if (jobs.length > 0) fetchCompanies()
  }, [jobs])

  const handleDeleteJob = async (jobId: number) => {
    if (!window.confirm("确定要删除该岗位吗？")) return
    setDeletingJobId(jobId)
    try {
      await deleteJobAPI(String(jobId))
      if (onJobAdded) await onJobAdded()
    } catch (e) {
      alert("删除失败，请稍后重试")
    } finally {
      setDeletingJobId(null)
    }
  }

  const updateJob = async (jobId: number, updates: any) => {
    await updateJobAPI(String(jobId), updates)
    const [folders, jobs] = await Promise.all([getFolders(), getJobs()])
    setFolders(folders)
    setJobs(jobs)
  }

  // 新增岗位后自动刷新岗位列表
  const handleJobAdded = useCallback(async () => {
    if (typeof onJobAdded === 'function') onJobAdded();
    // 自动刷新岗位列表
    const { getJobs } = await import("@/lib/api");
    const newJobs = await getJobs();
    setJobs(newJobs);
  }, [onJobAdded, setJobs]);

  // 如果选中了具体岗位，显示岗位详情
  if (selectedJobData) {
    return <JobDetail job={selectedJobData} onBack={() => onSelectJob(null)} onUpdateJob={onUpdateJob} />
  }

  // 如果没有选中文件夹，显示欢迎页面
  if (!selectedFolder || !currentFolder) {
    return (
      <div className="h-screen flex items-center justify-center bg-gray-50 py-12">
        <div className="text-center">
          <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-gray-900 mb-2">欢迎使用</h2>
          <p className="text-gray-600">在左侧选择或创建一个分类文件夹</p>
        </div>
      </div>
    )
  }

  const handleMouseDown = (e: React.MouseEvent) => {
    // Only start selection if not clicking on a job card or checkbox
    const target = e.target as HTMLElement
    if (target.closest("[data-job-id]") || target.closest("input[type='checkbox']")) {
      return
    }

    setIsSelecting(true)
    setSelectionStart({ x: e.clientX, y: e.clientY })
    setSelectionEnd({ x: e.clientX, y: e.clientY })
  }

  const handleMouseMove = (e: React.MouseEvent) => {
    if (isSelecting && selectionStart) {
      setSelectionEnd({ x: e.clientX, y: e.clientY })
    }
  }

  const handleMouseUp = () => {
    if (isSelecting && selectionStart && selectionEnd && containerRef.current) {
      // Calculate the bounding rectangle of the selection box in document coordinates
      const selectionLeft = Math.min(selectionStart.x, selectionEnd.x)
      const selectionTop = Math.min(selectionStart.y, selectionEnd.y)
      const selectionRight = Math.max(selectionStart.x, selectionEnd.x)
      const selectionBottom = Math.max(selectionStart.y, selectionEnd.y)

      const jobCards = containerRef.current.querySelectorAll("[data-job-id]")
      const newSelectedJobIds: number[] = [...selectedJobs] // Start with existing selections

      jobCards.forEach((card) => {
        const cardRect = card.getBoundingClientRect()

        // Check if card intersects with the selection box
        const intersects = !(
          cardRect.right < selectionLeft ||
          cardRect.left > selectionRight ||
          cardRect.bottom < selectionTop ||
          cardRect.top > selectionBottom
        )

        const jobId = Number(card.getAttribute("data-job-id"))
        if (jobId) {
          if (intersects && !newSelectedJobIds.includes(jobId)) {
            newSelectedJobIds.push(jobId)
          } else if (!intersects && newSelectedJobIds.includes(jobId) && !isMultiSelectMode) {
            // If not in multi-select mode (Ctrl/Cmd not held), deselect if not intersected
            // This handles cases where user drags to deselect
            // For simplicity, in this implementation, we'll just add to selection
            // A more complex logic would involve checking if Ctrl/Cmd was held during drag
          }
        }
      })

      setSelectedJobs(newSelectedJobIds)
    }

    setIsSelecting(false)
    setSelectionStart(null)
    setSelectionEnd(null)
  }

  return (
    <div className="flex-1 flex flex-col bg-gray-50">
      {/* 头部 */}
      <div className="bg-white border-b border-gray-200 p-6">
        <div
          className="flex items-center justify-between mb-4"
        >
          <div>
            <h2 className="text-2xl font-bold text-gray-900">{currentFolder.folder_name}</h2>
          </div>
          <div className="flex space-x-3">
            <Button variant="outline" onClick={() => setShowBatchImport(true)}>
              <FolderDown className="w-4 h-4 mr-2" />
              批量导入
            </Button>
            <Button onClick={() => setShowAddJob(true)}>
              <Plus className="w-4 h-4 mr-2" />
              添加岗位
            </Button>
          </div>
        </div>

        {/* 搜索和筛选 */}
        <div className="flex items-center space-x-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
            <Input
              placeholder="搜索公司名称或职位..."
              value={searchTerm}
              onChange={(e) => {
                const value = e.target.value
                setSearchTerm(value)
              }}
              className="pl-10"
            />
          </div>
          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger className="w-40">
              <Filter className="w-4 h-4 mr-2" />
              <SelectValue placeholder="筛选状态" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">全部状态</SelectItem>
              <SelectItem value="待申请">待申请</SelectItem>
              <SelectItem value="已投递">已投递</SelectItem>
              <SelectItem value="一面">一面</SelectItem>
              <SelectItem value="二面">二面</SelectItem>
              <SelectItem value="Offer">Offer</SelectItem>
              <SelectItem value="已结束">已结束</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      <div className="flex-1 p-6 space-y-6 overflow-y-auto">
        {/* 统计面板 */}
        <FolderStats folder={{ ...currentFolder, averageSalaryMin, averageSalaryMax }} jobs={jobs.filter((job) => job.folder_id === (currentFolder?.id ?? -1))} />

        {/* 岗位列表 */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">
              岗位列表 ({filteredJobs.length}/{jobs.length})
            </h3>
            {searchTerm && <p className="text-sm text-gray-600">搜索 "{searchTerm}" 的结果</p>}
          </div>

          {filteredJobs.length === 0 ? (
            <Card className="p-8 text-center">
              {jobs.length === 0 ? (
                <>
                  <Upload className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <h4 className="text-lg font-medium text-gray-900 mb-2">还没有添加任何岗位</h4>
                  <p className="text-gray-600 mb-4">开始添加第一个岗位信息，支持文字、图片、表格或文件上传</p>
                </>
              ) : (
                <>
                  <Search className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <h4 className="text-lg font-medium text-gray-900 mb-2">没有找到匹配的岗位</h4>
                  <p className="text-gray-600">尝试调整搜索条件或筛选器</p>
                </>
              )}
            </Card>
          ) : (
            <div
              ref={containerRef}
              className="grid gap-4 selection-area"
              onMouseDown={handleMouseDown}
              onMouseMove={handleMouseMove}
              onMouseUp={handleMouseUp}
            >
              {filteredJobs.map((job) => (
                <Card
                  key={job.id}
                  data-job-id={job.id}
                  className={`cursor-pointer hover:shadow-md transition-all duration-200 hover:scale-[1.02] ${
                    selectedJobs.includes(job.id) ? "ring-2 ring-blue-500 bg-blue-50" : ""
                  }`}
                  draggable
                  onDragStart={(e) => handleDragStart(e, job)}
                  onClick={(e) => handleCardClick(job.id, e)}
                >
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between">
                      <div className="flex items-start space-x-3 flex-1">
                        {(isMultiSelectMode || selectedJobs.includes(job.id)) && (
                          <Checkbox
                            checked={selectedJobs.includes(job.id)}
                            onCheckedChange={(checked) => handleJobSelect(job.id, checked as boolean)}
                            onClick={(e) => e.stopPropagation()}
                          />
                        )}
                        <div className="flex-1">
                          <div className="flex items-center space-x-3 mb-3">
                            <h4 className="text-lg font-semibold text-gray-900">{job.position_name}</h4>
                            <Badge className={statusColors[job.status as keyof typeof statusColors]}>
                              {job.status}
                            </Badge>
                          </div>

                          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm text-gray-600 mb-3">
                            <div className="flex items-center space-x-2">
                              <Building2 className="w-4 h-4" />
                              <span>{companyMap[job.enterprise_id]}</span>
                            </div>
                            <div className="flex items-center space-x-2">
                              <MapPin className="w-4 h-4" />
                              <span>{job.workplace}</span>
                            </div>
                            <div className="flex items-center space-x-2">
                              <DollarSign className="w-4 h-4" />
                              <span>{job.min_salary}k - {job.max_salary}k</span>
                            </div>
                            <div className="flex items-center space-x-2">
                              <Clock className="w-4 h-4" />
                              <span>{new Date(job.created_at).toLocaleDateString()}</span>
                            </div>
                          </div>

                          <div className="flex flex-wrap gap-2">
                            {/* skills 字段类型定义中没有，暂时注释掉 */}
                            {/* {job.skills?.slice(0, 3).map((skill) => (
                              <Badge key={skill} variant="outline" className="text-xs">
                                {skill}
                              </Badge>
                            ))} */}
                            {/* {job.skills?.length > 3 && (
                              <Badge variant="outline" className="text-xs">
                                +{job.skills.length - 3}
                              </Badge>
                            )} */}
                            {job.tags?.slice(0, 2).map((tag) => (
                              <Badge key={tag.id} variant="secondary" className="text-xs">
                                {tag.name}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      </div>

                      {!(isMultiSelectMode || selectedJobs.includes(job.id)) && (
                        <div className="flex flex-row space-x-2 items-center">
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={(e) => {
                              e.stopPropagation()
                              setMockInterviewJob(job)
                            }}
                            title="模拟面试"
                          >
                            <Mic className="w-4 h-4" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={(e) => {
                              e.stopPropagation()
                              handleDeleteJob(job.id)
                            }}
                            title="删除岗位"
                            disabled={deletingJobId === job.id}
                          >
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      </div>

      <SelectionBox isSelecting={isSelecting} startPos={selectionStart} endPos={selectionEnd} />

      {selectedJobs.length > 0 && (
        <div className="fixed bottom-6 left-1/2 transform -translate-x-1/2 bg-blue-600 text-white px-6 py-3 rounded-full shadow-lg z-50 flex items-center space-x-4 animate-in slide-in-from-bottom-2">
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-white rounded-full animate-pulse"></div>
            <span className="font-medium">{selectedJobs.length} 个岗位已选中</span>
          </div>
          <div className="text-sm opacity-90">拖拽到右侧进行分析</div>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setSelectedJobs([])}
            className="text-white hover:bg-white hover:bg-opacity-20 h-7 w-7 p-0 rounded-full"
          >
            <X className="w-4 h-4" />
          </Button>
        </div>
      )}

      {/* 添加岗位对话框 */}
      {showAddJob && <AddJobDialog folderId={selectedFolder ? String(selectedFolder) : ""} onClose={() => setShowAddJob(false)} onJobAdded={handleJobAdded} />}

      {/* 批量导入对话框 */}
      {showBatchImport && <BatchImportDialog folderId={selectedFolder ? String(selectedFolder) : ""} onClose={() => setShowBatchImport(false)} />}

      {mockInterviewJob && (
        <MockInterviewDialog job={mockInterviewJob} onClose={() => setMockInterviewJob(null)} />
      )}
    </div>
  )
}
