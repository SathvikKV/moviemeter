"use client"

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  ResponsiveContainer,
  Cell,
  ReferenceLine,
  Tooltip,
} from "recharts"
import type { TrustGapData } from "@/lib/api"
import { motion } from "framer-motion"

interface TrustGapChartProps {
  data: TrustGapData
}

export function TrustGapChart({ data }: TrustGapChartProps) {
  const chartData = [
    { name: "Critics", score: data.critic_score },
    { name: "Audience", score: data.audience_score },
  ]

  const barColors = ["hsl(0, 72%, 51%)", "hsl(43, 96%, 56%)"]

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="rounded-xl border border-border bg-card p-5"
    >
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h3 className="text-sm font-semibold text-foreground">Trust Gap Analysis</h3>
          <p className="mt-0.5 text-xs text-muted-foreground">{data.label}</p>
        </div>
        <div className="flex h-10 w-10 items-center justify-center rounded-full border-2 border-primary bg-primary/10">
          <span className="text-sm font-bold tabular-nums text-primary">{data.gap}</span>
        </div>
      </div>

      <div className="h-52">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} barCategoryGap="30%">
            <CartesianGrid
              strokeDasharray="3 3"
              stroke="hsl(0, 0%, 14%)"
              vertical={false}
            />
            <XAxis
              dataKey="name"
              tick={{ fill: "hsl(0, 0%, 55%)", fontSize: 12 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              domain={[0, 100]}
              tick={{ fill: "hsl(0, 0%, 55%)", fontSize: 12 }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "hsl(0, 0%, 7%)",
                border: "1px solid hsl(0, 0%, 14%)",
                borderRadius: "8px",
                color: "hsl(0, 0%, 95%)",
                fontSize: "12px",
              }}
            />
            <ReferenceLine
              y={50}
              stroke="hsl(0, 0%, 25%)"
              strokeDasharray="3 3"
            />
            <Bar dataKey="score" radius={[6, 6, 0, 0]}>
              {chartData.map((_, index) => (
                <Cell key={`cell-${index}`} fill={barColors[index]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-3 flex items-center justify-center gap-4 text-xs">
        <div className="flex items-center gap-1.5">
          <div className="h-2.5 w-2.5 rounded-sm bg-primary" />
          <span className="text-muted-foreground">Critics: {data.critic_score}%</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="h-2.5 w-2.5 rounded-sm bg-accent" />
          <span className="text-muted-foreground">Audience: {data.audience_score}%</span>
        </div>
      </div>
    </motion.div>
  )
}
