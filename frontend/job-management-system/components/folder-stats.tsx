"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Briefcase, DollarSign, TrendingUp, Target } from "lucide-react"
import type { JobFolder, JobFile } from "@/types/job"

interface FolderStatsProps {
  folder: JobFolder
  jobs: JobFile[]
}

export function FolderStats({ folder, jobs }: FolderStatsProps) {
  // 计算统计数据
  const statusCounts = jobs.reduce(
    (acc, job) => {
      acc[job.status] = (acc[job.status] || 0) + 1
      return acc
    },
    {} as Record<string, number>,
  )

  const totalJobs = jobs.length
  const appliedJobs = statusCounts["已投递"] || 0
  const interviewJobs = (statusCounts["一面"] || 0) + (statusCounts["二面"] || 0)
  const offerJobs = statusCounts["Offer"] || 0

  const resumePassRate = totalJobs > 0 ? (appliedJobs / totalJobs) * 100 : 0
  const interviewConversionRate = appliedJobs > 0 ? (interviewJobs / appliedJobs) * 100 : 0

  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">总岗位数</CardTitle>
          <Briefcase className="h-4 w-4 text-muted-foreground" />
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{totalJobs}</div>
          <p className="text-xs text-muted-foreground">已投递 {appliedJobs} 个</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">平均薪资</CardTitle>
          <DollarSign className="h-4 w-4 text-muted-foreground" />
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{folder.averageSalary}</div>
          <p className="text-xs text-muted-foreground">基于已收集数据</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">简历通过率</CardTitle>
          <TrendingUp className="h-4 w-4 text-muted-foreground" />
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{resumePassRate.toFixed(1)}%</div>
          <Progress value={resumePassRate} className="mt-2" />
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">面试转化率</CardTitle>
          <Target className="h-4 w-4 text-muted-foreground" />
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{interviewConversionRate.toFixed(1)}%</div>
          <Progress value={interviewConversionRate} className="mt-2" />
        </CardContent>
      </Card>
    </div>
  )
}
