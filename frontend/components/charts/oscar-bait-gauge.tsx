"use client"

import { PieChart, Pie, Cell, ResponsiveContainer } from "recharts"
import type { OscarBaitData } from "@/lib/api"
import { motion } from "framer-motion"
import { Award } from "lucide-react"

interface OscarBaitGaugeProps {
  data: OscarBaitData
}

export function OscarBaitGauge({ data }: OscarBaitGaugeProps) {
  const percentage = Math.round(data.probability * 100)
  const gaugeData = [
    { name: "Filled", value: percentage },
    { name: "Empty", value: 100 - percentage },
  ]

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.1 }}
      className="rounded-xl border border-border bg-card p-5"
    >
      <div className="mb-2 flex items-center gap-2">
        <Award className="h-4 w-4 text-accent" />
        <h3 className="text-sm font-semibold text-foreground">Oscar Bait Probability</h3>
      </div>

      <div className="relative mx-auto h-44 w-44">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={gaugeData}
              cx="50%"
              cy="50%"
              startAngle={210}
              endAngle={-30}
              innerRadius="70%"
              outerRadius="90%"
              dataKey="value"
              stroke="none"
              cornerRadius={4}
            >
              <Cell fill="hsl(43, 96%, 56%)" />
              <Cell fill="hsl(0, 0%, 14%)" />
            </Pie>
          </PieChart>
        </ResponsiveContainer>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-3xl font-bold tabular-nums text-accent">{percentage}%</span>
          <span className="text-xs text-muted-foreground">Probability</span>
        </div>
      </div>

      {data.factors?.length > 0 && (
        <div className="mt-3">
          <p className="mb-2 text-xs font-medium text-muted-foreground">Contributing Factors</p>
          <div className="flex flex-wrap gap-1.5">
            {data.factors.map((factor) => (
              <span
                key={factor}
                className="rounded-md border border-accent/20 bg-accent/10 px-2 py-0.5 text-xs text-accent"
              >
                {factor}
              </span>
            ))}
          </div>
        </div>
      )}
    </motion.div>
  )
}
