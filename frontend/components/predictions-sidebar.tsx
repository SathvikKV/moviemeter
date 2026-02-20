"use client"

import { motion } from "framer-motion"
import { Sparkles, TrendingUp, Eye } from "lucide-react"

export function PredictionsSidebar() {
  return (
    <motion.aside
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.5, delay: 0.3 }}
      className="flex flex-col gap-4"
    >
      {/* Crystal Ball Card */}
      <div className="overflow-hidden rounded-xl border border-border bg-card p-5">
        <div className="mb-3 flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10">
            <Sparkles className="h-4 w-4 text-primary" />
          </div>
          <h3 className="text-sm font-semibold text-foreground">Crystal Ball</h3>
        </div>
        <p className="text-xs text-muted-foreground">Predicted fresh probability</p>
        <div className="mt-3 flex items-baseline gap-1">
          <span className="text-3xl font-bold tabular-nums text-accent">85%</span>
          <span className="text-sm text-muted-foreground">Fresh</span>
        </div>
        <p className="mt-2 text-xs leading-relaxed text-muted-foreground">
          Our model predicts an upcoming blockbuster will land with high critical acclaim.
        </p>
      </div>

      {/* Trending Insights */}
      <div className="overflow-hidden rounded-xl border border-border bg-card p-5">
        <div className="mb-3 flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent/10">
            <TrendingUp className="h-4 w-4 text-accent" />
          </div>
          <h3 className="text-sm font-semibold text-foreground">Trending</h3>
        </div>
        <ul className="flex flex-col gap-2.5">
          {[
            { label: "Divisive films up", value: "+12%", color: "text-amber-400" },
            { label: "Oscar Bait index", value: "High", color: "text-accent" },
            { label: "Avg Trust Gap", value: "28.3", color: "text-primary" },
          ].map((item) => (
            <li
              key={item.label}
              className="flex items-center justify-between text-sm"
            >
              <span className="text-muted-foreground">{item.label}</span>
              <span className={`font-semibold tabular-nums ${item.color}`}>
                {item.value}
              </span>
            </li>
          ))}
        </ul>
      </div>

      {/* Watchlist */}
      <div className="overflow-hidden rounded-xl border border-border bg-card p-5">
        <div className="mb-3 flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10">
            <Eye className="h-4 w-4 text-primary" />
          </div>
          <h3 className="text-sm font-semibold text-foreground">On Your Radar</h3>
        </div>
        <p className="text-xs leading-relaxed text-muted-foreground">
          Sign in to track movies and get personalized ML insights on your watchlist.
        </p>
      </div>
    </motion.aside>
  )
}
