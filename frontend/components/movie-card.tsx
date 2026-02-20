"use client"

import Link from "next/link"
import Image from "next/image"
import { motion } from "framer-motion"
import type { Movie } from "@/lib/api"
import { AlertTriangle, Award } from "lucide-react"

interface MovieCardProps {
  movie: Movie
  index: number
}

export function MovieCard({ movie, index }: MovieCardProps) {
  const isDivisive = movie.ml.trust_gap > 20
  const isOscarBait = movie.ml.oscar_bait_score > 0.5

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: index * 0.08 }}
    >
      <Link href={`/movie/${movie.tmdb_id}`} className="group block">
        <div className="relative overflow-hidden rounded-xl border border-border bg-card transition-all duration-300 group-hover:border-primary/40 group-hover:shadow-lg group-hover:shadow-primary/5">
          <div className="relative aspect-[2/3] overflow-hidden">
            <Image
              src={movie.poster_url}
              alt={movie.title}
              fill
              className="object-cover transition-transform duration-500 group-hover:scale-105"
              sizes="(max-width: 640px) 50vw, (max-width: 1024px) 33vw, 25vw"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-background via-transparent to-transparent opacity-0 transition-opacity duration-300 group-hover:opacity-100" />

            {/* Badges */}
            <div className="absolute left-2 top-2 flex flex-col gap-1.5">
              {isDivisive && (
                <span className="flex items-center gap-1 rounded-md bg-amber-500/90 px-2 py-0.5 text-xs font-semibold text-amber-950 backdrop-blur-sm">
                  <AlertTriangle className="h-3 w-3" />
                  Divisive
                </span>
              )}
              {isOscarBait && (
                <span className="flex items-center gap-1 rounded-md bg-accent/90 px-2 py-0.5 text-xs font-semibold text-accent-foreground backdrop-blur-sm">
                  <Award className="h-3 w-3" />
                  Oscar Bait
                </span>
              )}
            </div>

            {/* Trust Gap indicator */}
            <div className="absolute bottom-2 right-2 flex h-10 w-10 items-center justify-center rounded-full border-2 border-primary bg-background/80 backdrop-blur-sm">
              <span className="text-xs font-bold text-primary">
                {movie.ml.trust_gap}
              </span>
            </div>
          </div>

          <div className="p-3">
            <h3 className="truncate text-sm font-semibold text-foreground">
              {movie.title}
            </h3>
            <div className="mt-1 flex items-center gap-2">
              <div className="h-1 flex-1 overflow-hidden rounded-full bg-secondary">
                <div
                  className="h-full rounded-full bg-primary transition-all duration-500"
                  style={{ width: `${movie.ml.creative_risk_score * 100}%` }}
                />
              </div>
              <span className="text-xs text-muted-foreground">
                {Math.round(movie.ml.creative_risk_score * 100)}% risk
              </span>
            </div>
          </div>
        </div>
      </Link>
    </motion.div>
  )
}
