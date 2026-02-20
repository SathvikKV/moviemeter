"use client"

import Image from "next/image"
import { motion } from "framer-motion"
import { useState } from "react"

interface CastMember {
  name: string
  character: string
  profile_url?: string
}

interface CastListProps {
  cast: CastMember[]
}

export function CastList({ cast }: CastListProps) {
  const [hoveredIndex, setHoveredIndex] = useState<number | null>(null)

  return (
    <section>
      <h2 className="mb-4 text-lg font-semibold text-foreground">Cast</h2>
      <div className="flex gap-4 overflow-x-auto pb-2">
        {cast.map((member, index) => (
          <motion.div
            key={member.name}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="relative flex-shrink-0"
            onMouseEnter={() => setHoveredIndex(index)}
            onMouseLeave={() => setHoveredIndex(null)}
          >
            <div className="flex w-28 flex-col items-center gap-2">
              <div className="relative h-20 w-20 overflow-hidden rounded-full border-2 border-border bg-secondary">
                {member.profile_url ? (
                  <Image
                    src={member.profile_url}
                    alt={member.name}
                    fill
                    className="object-cover"
                    sizes="80px"
                  />
                ) : (
                  <div className="flex h-full w-full items-center justify-center text-lg font-semibold text-muted-foreground">
                    {member.name[0]}
                  </div>
                )}
              </div>
              <div className="text-center">
                <p className="text-xs font-medium text-foreground">{member.name}</p>
                <p className="text-xs text-muted-foreground">{member.character}</p>
              </div>
            </div>

            {/* Star Power Tooltip */}
            {hoveredIndex === index && (
              <motion.div
                initial={{ opacity: 0, y: 4 }}
                animate={{ opacity: 1, y: 0 }}
                className="absolute -top-10 left-1/2 z-10 -translate-x-1/2 whitespace-nowrap rounded-lg border border-border bg-popover px-3 py-1.5 text-xs text-popover-foreground shadow-lg"
              >
                <span className="font-semibold text-accent">Lift: +5%</span>
                <div className="absolute -bottom-1 left-1/2 h-2 w-2 -translate-x-1/2 rotate-45 border-b border-r border-border bg-popover" />
              </motion.div>
            )}
          </motion.div>
        ))}
      </div>
    </section>
  )
}
