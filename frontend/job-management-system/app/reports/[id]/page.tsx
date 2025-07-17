"use client"

import { useRouter, useParams } from "next/navigation"
import { ArrowLeft, X } from "lucide-react"

// Mock data for interview reports - should be consistent with the list page
const mockReports = [
  {
    id: 1,
    title: "阿里巴巴-技术一面",
    summary: "面试官人很好，主要考察了计算机网络和操作系统...",
    date: "2024-07-15",
    content: "详细的面试过程记录...\n\n- 计算机网络: TCP三次握手, HTTPS加密过程。\n- 操作系统: 进程与线程的区别, 死锁的产生与避免。\n- 算法: 手写快速排序。",
  },
  {
    id: 2,
    title: "腾讯-产品二面",
    summary: "深入探讨了项目经历，对数据分析能力要求较高...",
    date: "2024-07-14",
    content: "详细的面试过程记录...\n\n- 项目经历: 深入挖掘了我在项目中扮演的角色和贡献。\n- 数据分析: 如何设计A/B测试来验证产品假设。\n- 产品设计: 对某款竞品APP的优缺点分析。",
  },
  {
    id: 3,
    title: "字节跳动-HR面",
    summary: "主要了解个人职业规划和对公司文化的看法...",
    date: "2024-07-12",
    content: "详细的面试过程记录...\n\n- 职业规划: 未来3-5年的发展计划。\n- 公司文化: 对字节跳动“Always Day 1”文化的理解。\n- 薪资期望: 开放性地讨论了薪资范围。",
  },
]

export default function ReportDetailPage() {
  const router = useRouter()
  const params = useParams()
  const reportId = params.id

  const report = mockReports.find((r) => r.id.toString() === reportId)

  if (!report) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-60 z-50 flex items-center justify-center p-4">
        <div className="bg-white rounded-xl shadow-2xl w-full max-w-4xl h-[90vh] flex flex-col items-center justify-center">
          <h1 className="text-xl font-semibold">报告未找到</h1>
          <button onClick={() => router.back()} className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg">
            返回
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-60 z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-4xl h-[90vh] flex flex-col">
        <header className="p-4 border-b flex items-center justify-between">
          <button onClick={() => router.push('/reports')} className="p-2 rounded-full hover:bg-gray-200">
            <ArrowLeft className="w-5 h-5" />
          </button>
          <h1 className="text-xl font-semibold">{report.title}</h1>
          <button onClick={() => router.back()} className="p-2 rounded-full hover:bg-gray-200">
            <X className="w-5 h-5" />
          </button>
        </header>
        <main className="flex-1 overflow-y-auto p-6">
          <p className="text-gray-500 text-sm mb-4">{report.date}</p>
          <div className="prose max-w-none">
            <p>{report.content.replace(/\\n/g, '\n')}</p>
          </div>
        </main>
      </div>
    </div>
  )
}
