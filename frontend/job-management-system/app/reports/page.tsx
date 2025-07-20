"use client"

import { useRouter } from "next/navigation"
import { ArrowLeft, X } from "lucide-react"

// Mock data for interview reports
const mockReports = [
  {
    id: 1,
    title: "阿里巴巴-技术一面",
    summary: "面试官人很好，主要考察了计算机网络和操作系统...",
    date: "2024-07-15",
  },
  {
    id: 2,
    title: "腾讯-产品二面",
    summary: "深入探讨了项目经历，对数据分析能力要求较高...",
    date: "2024-07-14",
  },
  {
    id: 3,
    title: "字节跳动-HR面",
    summary: "主要了解个人职业规划和对公司文化的看法...",
    date: "2024-07-12",
  },
]

export default function InterviewReportsPage() {
  const router = useRouter()

  return (
    <div className="fixed inset-0 bg-black bg-opacity-60 z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-4xl h-[90vh] flex flex-col">
        <header className="p-4 border-b flex items-center justify-between">
          <h1 className="text-xl font-semibold">面试报告</h1>
          <button onClick={() => router.back()} className="p-2 rounded-full hover:bg-gray-200">
            <X className="w-5 h-5" />
          </button>
        </header>
        <main className="flex-1 overflow-y-auto p-6">
          <ul className="space-y-4">
            {mockReports.map((report) => (
              <li
                key={report.id}
                className="p-4 border rounded-lg cursor-pointer hover:bg-gray-50 transition-colors"
                onClick={() => router.push(`/reports/${report.id}`)}
              >
                <h2 className="font-bold text-lg">{report.title}</h2>
                <p className="text-gray-500 text-sm mt-1">{report.summary}</p>
                <p className="text-gray-400 text-xs mt-2">{report.date}</p>
              </li>
            ))}
          </ul>
        </main>
      </div>
    </div>
  )
}
