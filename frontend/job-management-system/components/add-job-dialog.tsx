"use client"

import { useState, useRef } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Label } from "@/components/ui/label"
import { X, Upload, FileText, ImageIcon, Sparkles } from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"

interface AddJobDialogProps {
  folderId: string
  onClose: () => void
}

export function AddJobDialog({ folderId, onClose }: AddJobDialogProps) {
  const [tab, setTab] = useState<"manual" | "ai">("manual")
  // 手动模式字段
  const [form, setForm] = useState({
    company: "",
    position: "",
    level: "",
    city: "",
    salary: "",
    education: "",
    skills: "",
    benefits: "",
    tags: "",
    status: "待申请",
    description: "",
    requirements: "",
    notes: "",
  })
  // AI模式字段
  const [aiText, setAiText] = useState("")
  const [aiFile, setAiFile] = useState<File | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleManualChange = (key: string, value: string) => {
    setForm((prev) => ({ ...prev, [key]: value }))
  }

  const handleManualSubmit = () => {
    // TODO: 这里应调用父组件添加岗位逻辑
    onClose()
  }

  const handleAiSubmit = async () => {
    setIsProcessing(true)
    // TODO: 这里应调用AI解析逻辑
    setTimeout(() => {
      setIsProcessing(false)
      onClose()
    }, 2000)
  }

  const handleFileDrop = (e: React.DragEvent) => {
    e.preventDefault()
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setAiFile(e.dataTransfer.files[0])
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        {/* 头部 */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-bold text-gray-900">创建新的岗位卡片</h2>
            <Button variant="ghost" onClick={onClose}>
              <X className="w-6 h-6" />
            </Button>
          </div>
          <p className="text-gray-600 mt-1">支持单个岗位信息输入，AI将自动提取关键信息</p>
        </div>

        <div className="p-6">
          <div className="mb-6 flex w-full rounded-xl overflow-hidden border border-gray-200 bg-gray-50">
            <button
              className={`flex-1 py-3 text-lg font-medium transition-all ${tab === "manual" ? "bg-white text-black shadow-sm" : "text-gray-500"}`}
              style={{ borderRadius: "16px 0 0 16px" }}
              onClick={() => setTab("manual")}
            >
              手动创建
            </button>
            <button
              className={`flex-1 py-3 text-lg font-medium transition-all ${tab === "ai" ? "bg-white text-black shadow-sm" : "text-gray-500"}`}
              style={{ borderRadius: "0 16px 16px 0" }}
              onClick={() => setTab("ai")}
            >
              智能解析
            </button>
          </div>

          {tab === "manual" && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <Input placeholder="公司" value={form.company} onChange={e => handleManualChange("company", e.target.value)} />
                <Input placeholder="职位" value={form.position} onChange={e => handleManualChange("position", e.target.value)} />
                <Input placeholder="级别" value={form.level} onChange={e => handleManualChange("level", e.target.value)} />
                <Input placeholder="城市" value={form.city} onChange={e => handleManualChange("city", e.target.value)} />
                <Input placeholder="薪资" value={form.salary} onChange={e => handleManualChange("salary", e.target.value)} />
                <Input placeholder="学历要求" value={form.education} onChange={e => handleManualChange("education", e.target.value)} />
                <Input placeholder="技能（逗号分隔）" value={form.skills} onChange={e => handleManualChange("skills", e.target.value)} />
                <Input placeholder="福利（逗号分隔）" value={form.benefits} onChange={e => handleManualChange("benefits", e.target.value)} />
                <Input placeholder="标签（逗号分隔）" value={form.tags} onChange={e => handleManualChange("tags", e.target.value)} />
                <Input placeholder="备注" value={form.notes} onChange={e => handleManualChange("notes", e.target.value)} />
                <Input placeholder="状态" value={form.status} onChange={e => handleManualChange("status", e.target.value)} />
              </div>
              <Textarea placeholder="岗位描述" value={form.description} onChange={e => handleManualChange("description", e.target.value)} className="h-24" />
              <Textarea placeholder="任职要求" value={form.requirements} onChange={e => handleManualChange("requirements", e.target.value)} className="h-24" />
              <Button onClick={handleManualSubmit} className="w-full">添加岗位</Button>
            </div>
          )}

          {tab === "ai" && (
            <div className="space-y-6">
              <div className="text-base font-semibold mb-2">粘贴职位信息</div>
              <div
                className="border-2 border-dashed rounded-xl p-6 text-center bg-white"
                onDrop={handleFileDrop}
                onDragOver={e => e.preventDefault()}
              >
                <Textarea
                  placeholder="粘贴邮件内容、职位JD或任何包含职位信息的文本..."
                  value={aiText}
                  onChange={e => setAiText(e.target.value)}
                  className="h-32 bg-gray-50 text-base placeholder-gray-400"
                />
                <input
                  type="file"
                  ref={fileInputRef}
                  className="hidden"
                  onChange={e => {
                    if (e.target.files && e.target.files.length > 0) setAiFile(e.target.files[0])
                  }}
                  accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"
                />
                <div className="flex justify-between items-center mt-4">
                  <Button asChild variant="outline" className="rounded-lg px-4 py-2 text-base">
                    <label htmlFor="file-upload" className="cursor-pointer" onClick={() => fileInputRef.current?.click()}>
                      上传文件
                    </label>
                  </Button>
                  {aiFile && <div className="text-sm text-blue-600">已选择文件：{aiFile.name}</div>}
                </div>
              </div>
              <Button onClick={handleAiSubmit} disabled={isProcessing} className="w-full rounded-xl py-3 text-lg font-semibold mt-4">
                {isProcessing ? "智能解析中..." : "智能解析职位信息"}
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
