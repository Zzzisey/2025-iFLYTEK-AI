"use client"

"use client"

import { useState, useMemo, useEffect } from "react"
import { X, Search, ArrowLeft } from "lucide-react"
import ReactMarkdown from "react-markdown"
import { getInterviewReports, getInterviewReportContent, ReportInfo } from "@/lib/api"

// 定义报告详情的类型，包括列表信息和报告内容
interface ReportDetail extends ReportInfo {
  content: string
}

interface InterviewReportsModalProps {
  onClose: () => void
}

export function InterviewReportsModal({ onClose }: InterviewReportsModalProps) {
  const [searchTerm, setSearchTerm] = useState("")
  const [reports, setReports] = useState<ReportInfo[]>([])
  const [selectedReport, setSelectedReport] = useState<ReportDetail | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // 获取报告列表
  useEffect(() => {
    const fetchReports = async () => {
      setIsLoading(true)
      setError(null)
      try {
        const data = await getInterviewReports()
        setReports(data)
      } catch (err) {
        setError(err instanceof Error ? err.message : "未知错误")
      } finally {
        setIsLoading(false)
      }
    }
    fetchReports()
  }, [])

  const handleSelectReport = async (reportInfo: ReportInfo) => {
    setIsLoading(true)
    setError(null)
    try {
      const data = await getInterviewReportContent(reportInfo.id)
      setSelectedReport({ ...reportInfo, content: data.content })
    } catch (err) {
      setError(err instanceof Error ? err.message : "未知错误")
    } finally {
      setIsLoading(false)
    }
  }

  const filteredReports = useMemo(() => {
    const lowercasedTerm = searchTerm.toLowerCase()
    return reports.filter(
      (report) =>
        report.company_name.toLowerCase().includes(lowercasedTerm) ||
        report.job_position.toLowerCase().includes(lowercasedTerm)
    )
  }, [searchTerm, reports])

  const renderListView = () => (
    <>
      <header className="p-4 border-b flex items-center justify-between sticky top-0 bg-white z-10">
        <h1 className="text-xl font-semibold">面试报告</h1>
        <button onClick={onClose} className="p-2 rounded-full hover:bg-gray-100 transition-colors">
          <X className="w-5 h-5 text-gray-600" />
        </button>
      </header>
      <div className="p-4 border-b">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            placeholder="搜索报告标题或摘要..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
        </div>
      </div>
      <main className="flex-1 overflow-y-auto">
        {isLoading && !selectedReport ? (
          <div className="p-8 text-center text-gray-500">加载中...</div>
        ) : error ? (
          <div className="p-8 text-center text-red-500">{error}</div>
        ) : (
          <ul className="divide-y divide-gray-200">
            {filteredReports.map((report) => (
              <li
                key={report.id}
                className="p-4 flex items-center justify-between cursor-pointer hover:bg-blue-50 transition-colors"
                onClick={() => handleSelectReport(report)}
              >
                <div className="flex-1 pr-4">
                  <h2 className="font-semibold text-md text-gray-900">
                    {report.company_name} - {report.job_position}
                  </h2>
                </div>
                <div className="text-right">
                  <p className="text-gray-500 text-xs">
                    {new Date(report.created_at).toLocaleDateString()}
                  </p>
                </div>
              </li>
            ))}
          </ul>
        )}
      </main>
    </>
  )

  const renderDetailView = () => {
    if (!selectedReport) return null
    return (
      <>
        <header className="p-4 border-b flex items-center justify-between sticky top-0 bg-white z-10">
          <button onClick={() => setSelectedReport(null)} className="p-2 rounded-full hover:bg-gray-100 transition-colors">
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </button>
          <h1 className="text-xl font-semibold truncate px-4">
            {selectedReport.company_name} - {selectedReport.job_position}
          </h1>
          <button onClick={onClose} className="p-2 rounded-full hover:bg-gray-100 transition-colors">
            <X className="w-5 h-5 text-gray-600" />
          </button>
        </header>
        <main className="flex-1 overflow-y-auto p-8 bg-gray-50">
          {isLoading ? (
            <div className="text-center text-gray-500">加载报告详情...</div>
          ) : error ? (
            <div className="text-center text-red-500">{error}</div>
          ) : (
            <div className="max-w-3xl mx-auto bg-white p-8 rounded-lg shadow">
              <p className="text-gray-500 text-sm mb-6 text-center">
                {new Date(selectedReport.created_at).toLocaleString()}
              </p>
              <div className="prose max-w-none prose-p:text-gray-700 prose-headings:text-gray-800">
                <ReactMarkdown>{selectedReport.content}</ReactMarkdown>
              </div>
            </div>
          )}
        </main>
      </>
    )
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4 animate-fade-in">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-4xl h-[90vh] flex flex-col overflow-hidden">
        {selectedReport ? renderDetailView() : renderListView()}
      </div>
    </div>
  )
}
