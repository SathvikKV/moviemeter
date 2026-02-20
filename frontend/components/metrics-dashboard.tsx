"use client"

import type { TrustGapData, OscarBaitData, HypeDecayData } from "@/lib/api"
import { TrustGapChart } from "@/components/charts/trust-gap-chart"
import { OscarBaitGauge } from "@/components/charts/oscar-bait-gauge"
import { HypeDecayChart } from "@/components/charts/hype-decay-chart"

interface MetricsDashboardProps {
  trustGap: TrustGapData
  oscarBait: OscarBaitData
  hypeDecay: HypeDecayData
}

export function MetricsDashboard({
  trustGap,
  oscarBait,
  hypeDecay,
}: MetricsDashboardProps) {
  return (
    <section>
      <h2 className="mb-4 text-lg font-semibold text-foreground">ML Metrics Dashboard</h2>
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        <TrustGapChart data={trustGap} />
        <OscarBaitGauge data={oscarBait} />
        <HypeDecayChart data={hypeDecay} />
      </div>
    </section>
  )
}
