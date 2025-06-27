"use client"

import type React from "react"

import { useState, useCallback } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { X, Upload, FileText, ImageIcon, FileSpreadsheet, File, Check, AlertCircle, Sparkles } from "lucide-react"

interface BatchImportDialogProps {
  folderId: string
  onClose: () => void
}

interface UploadFile {
  id: string
  file: File
  status: "pending" | "processing" | "completed" | "error"
  progress: number
  extractedData?: any
  errorMessage?: string
}

export function BatchImportDialog({ folderId, onClose }: BatchImportDialogProps) {
  const [uploadFiles, setUploadFiles] = useState<UploadFile[]>([])
  const [isDragOver, setIsDragOver] = useState(false)
  const [isProcessing, setIsProcessing] = useState(false)

  const getFileIcon = (file: File) => {
    if (file.type.startsWith("image/")) return Image
    if (file.type.includes("sheet") || file.name.endsWith(".xlsx") || file.name.endsWith(".csv")) return FileSpreadsheet
    if (file.type.includes("document") || file.name.endsWith(".docx") || file.name.endsWith(".pdf")) return FileText
    return File
  }

  const getFileTypeColor = (file: File) => {
    if (file.type.startsWith("image/")) return "text-purple-600 bg-purple-50"
    if (file.type.includes("sheet") || file.name.endsWith(".xlsx") || file.name.endsWith(".csv"))
      return "text-green-600 bg-green-50"
    if (file.type.includes("document") || file.name.endsWith(".docx") || file.name.endsWith(".pdf"))
      return "text-blue-600 bg-blue-50"
    return "text-gray-600 bg-gray-50"
  }

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)

    const files = Array.from(e.dataTransfer.files)
    addFiles(files)
  }, [])

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const files = Array.from(e.target.files)
      addFiles(files)
    }
  }

  const addFiles = (files: File[]) => {
    const newUploadFiles: UploadFile[] = files.map((file) => ({
      id: Date.now().toString() + Math.random().toString(),
      file,
      status: "pending",
      progress: 0,
    }))

    setUploadFiles((prev) => [...prev, ...newUploadFiles])
  }

  const removeFile = (fileId: string) => {
    setUploadFiles((prev) => prev.filter((f) => f.id !== fileId))
  }

  const startProcessing = async () => {
    setIsProcessing(true)

    for (const uploadFile of uploadFiles) {
      if (uploadFile.status !== "pending") continue

      // 更新状态为处理中
      setUploadFiles((prev) =>
        prev.map((f) => (f.id === uploadFile.id ? { ...f, status: "processing", progress: 0 } : f)),
      )

      // 模拟处理进度
      for (let progress = 0; progress <= 100; progress += 10) {
        await new Promise((resolve) => setTimeout(resolve, 200))
        setUploadFiles((prev) => prev.map((f) => (f.id === uploadFile.id ? { ...f, progress } : f)))
      }

      // 模拟处理结果
      const success = Math.random() > 0.2 // 80% 成功率

      setUploadFiles((prev) =>
        prev.map((f) =>
          f.id === uploadFile.id
            ? {
                ...f,
                status: success ? "completed" : "error",
                progress: 100,
                extractedData: success
                  ? {
                      company: "示例公司",
                      position: "示例职位",
                      salary: "10-20K",
                    }
                  : undefined,
                errorMessage: success ? undefined : "文件格式不支持或内容无法识别",
              }
            : f,
        ),
      )
    }

    setIsProcessing(false)
  }

  const completedCount = uploadFiles.filter((f) => f.status === "completed").length
  const errorCount = uploadFiles.filter((f) => f.status === "error").length

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-4xl max-h-[90vh] overflow-y-auto">
        {/* 头部 */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold text-gray-900">批量导入岗位</h2>
              <p className="text-gray-600">支持图片、表格、文档等多种格式，AI将自动提取岗位信息</p>
            </div>
            <Button variant="ghost" onClick={onClose}>
              <X className="w-5 h-5" />
            </Button>
          </div>
        </div>

        <div className="p-6 space-y-6">
          {/* 文件上传区域 */}
          <div
            className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
              isDragOver ? "border-blue-400 bg-blue-50" : "border-gray-300"
            }`}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
          >
            <Upload className={`w-12 h-12 mx-auto mb-4 ${isDragOver ? "text-blue-500" : "text-gray-400"}`} />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              {isDragOver ? "松开以上传文件" : "拖拽文件到这里或点击选择"}
            </h3>
            <p className="text-gray-600 mb-4">支持 JPG、PNG、PDF、Word、Excel、CSV 等格式，单个文件不超过 10MB</p>
            <input
              type="file"
              multiple
              accept=".jpg,.jpeg,.png,.pdf,.doc,.docx,.xls,.xlsx,.csv"
              onChange={handleFileSelect}
              className="hidden"
              id="file-upload"
            />
            <Button asChild>
              <label htmlFor="file-upload" className="cursor-pointer">
                选择文件
              </label>
            </Button>
          </div>

          {/* 支持的文件类型说明 */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Card>
              <CardContent className="p-4 text-center">
                <ImageIcon className="w-8 h-8 text-purple-500 mx-auto mb-2" />
                <h4 className="font-medium text-gray-900">图片文件</h4>
                <p className="text-sm text-gray-600">JPG, PNG 格式的招聘截图</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4 text-center">
                <FileSpreadsheet className="w-8 h-8 text-green-500 mx-auto mb-2" />
                <h4 className="font-medium text-gray-900">表格文件</h4>
                <p className="text-sm text-gray-600">Excel, CSV 格式的岗位列表</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4 text-center">
                <FileText className="w-8 h-8 text-blue-500 mx-auto mb-2" />
                <h4 className="font-medium text-gray-900">文档文件</h4>
                <p className="text-sm text-gray-600">PDF, Word 格式的岗位描述</p>
              </CardContent>
            </Card>
          </div>

          {/* 文件列表 */}
          {uploadFiles.length > 0 && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-gray-900">文件列表 ({uploadFiles.length})</h3>
                {uploadFiles.some((f) => f.status === "pending") && (
                  <Button onClick={startProcessing} disabled={isProcessing}>
                    <Sparkles className="w-4 h-4 mr-2" />
                    {isProcessing ? "处理中..." : "开始处理"}
                  </Button>
                )}
              </div>

              <div className="space-y-3">
                {uploadFiles.map((uploadFile) => {
                  const FileIcon = getFileIcon(uploadFile.file)
                  const colorClass = getFileTypeColor(uploadFile.file)

                  return (
                    <Card key={uploadFile.id}>
                      <CardContent className="p-4">
                        <div className="flex items-center space-x-4">
                          <div className={`p-2 rounded-lg ${colorClass}`}>
                            <FileIcon className="w-6 h-6" />
                          </div>

                          <div className="flex-1 min-w-0">
                            <p className="font-medium text-gray-900 truncate">{uploadFile.file.name}</p>
                            <p className="text-sm text-gray-600">
                              {(uploadFile.file.size / 1024 / 1024).toFixed(2)} MB
                            </p>

                            {uploadFile.status === "processing" && (
                              <div className="mt-2">
                                <Progress value={uploadFile.progress} className="h-2" />
                                <p className="text-xs text-gray-500 mt-1">AI正在提取信息... {uploadFile.progress}%</p>
                              </div>
                            )}

                            {uploadFile.status === "completed" && uploadFile.extractedData && (
                              <div className="mt-2 p-2 bg-green-50 rounded text-sm">
                                <p className="text-green-800">
                                  ✓ 已提取：{uploadFile.extractedData.company} - {uploadFile.extractedData.position}
                                </p>
                              </div>
                            )}

                            {uploadFile.status === "error" && (
                              <div className="mt-2 p-2 bg-red-50 rounded text-sm">
                                <p className="text-red-800">✗ {uploadFile.errorMessage}</p>
                              </div>
                            )}
                          </div>

                          <div className="flex items-center space-x-2">
                            {uploadFile.status === "completed" && (
                              <div className="w-6 h-6 bg-green-100 rounded-full flex items-center justify-center">
                                <Check className="w-4 h-4 text-green-600" />
                              </div>
                            )}
                            {uploadFile.status === "error" && (
                              <div className="w-6 h-6 bg-red-100 rounded-full flex items-center justify-center">
                                <AlertCircle className="w-4 h-4 text-red-600" />
                              </div>
                            )}
                            {uploadFile.status === "pending" && (
                              <Button variant="ghost" size="sm" onClick={() => removeFile(uploadFile.id)}>
                                <X className="w-4 h-4" />
                              </Button>
                            )}
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  )
                })}
              </div>

              {/* 处理结果统计 */}
              {(completedCount > 0 || errorCount > 0) && (
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h4 className="font-medium text-blue-900 mb-2">处理结果</h4>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div className="flex items-center space-x-2">
                      <Check className="w-4 h-4 text-green-600" />
                      <span className="text-green-700">成功处理：{completedCount} 个文件</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <AlertCircle className="w-4 h-4 text-red-600" />
                      <span className="text-red-700">处理失败：{errorCount} 个文件</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* 操作按钮 */}
          <div className="flex justify-end space-x-3 pt-4 border-t border-gray-200">
            <Button variant="outline" onClick={onClose}>
              取消
            </Button>
            {completedCount > 0 && <Button onClick={onClose}>导入 {completedCount} 个岗位</Button>}
          </div>
        </div>
      </div>
    </div>
  )
}
