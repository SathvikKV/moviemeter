"use client"

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  Area,
  AreaChart,
} from "recharts"
import type { HypeDecayData } from "@/lib/api"
import { motion } from "framer-motion"
import { TrendingDown } from "lucide-react"

interface HypeDecayChartProps {
  data: HypeDecayData
}

export function HypeDecayChart({ data }: HypeDecayChartProps) {
  const chartData = data.dates.map((date, i) => ({
    name: date,
    interest: data.values[i],
  }))

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.2 }}
      className="rounded-xl border border-border bg-card p-5"
    >
      <div className="mb-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <TrendingDown className="h-4 w-4 text-primary" />
          <h3 className="text-sm font-semibold text-foreground">Hype Curve</h3>
        </div>
        <span className="rounded-md bg-secondary px-2 py-0.5 text-xs text-muted-foreground">
          Projected
        </span>
      </div>

      <div className="h-52">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={chartData}>
            <defs>
              <linearGradient id="hypeGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="hsl(0, 72%, 51%)" stopOpacity={0.3} />
                <stop offset="95%" stopColor="hsl(0, 72%, 51%)" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid
              strokeDasharray="3 3"
              stroke="hsl(0, 0%, 14%)"
              vertical={false}
            />
            <XAxis
              dataKey="name"
              tick={{ fill: "hsl(0, 0%, 55%)", fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              domain={[0, 100]}
              tick={{ fill: "hsl(0, 0%, 55%)", fontSize: 11 }}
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
            <Area
              type="monotone"
              dataKey="interest"
              stroke="hsl(0, 72%, 51%)"
              strokeWidth={2}
              fill="url(#hypeGradient)"
              dot={{ fill: "hsl(0, 72%, 51%)", r: 3, strokeWidth: 0 }}
              activeDot={{ r: 5, fill: "hsl(0, 72%, 51%)", stroke: "hsl(0, 0%, 95%)", strokeWidth: 2 }}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <p className="mt-2 text-center text-xs text-muted-foreground">
        Interest decay projection over 8 weeks
      </p>
    </motion.div>
  )
}
