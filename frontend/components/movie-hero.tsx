"use client"

import Image from "next/image"
import { motion } from "framer-motion"
import type { MovieDetail } from "@/lib/api"
import { Calendar, Clock, AlertTriangle, Award } from "lucide-react"

interface MovieHeroProps {
  movie: MovieDetail
}

export function MovieHero({ movie }: MovieHeroProps) {
  const isDivisive = movie.ml.trust_gap > 20
  const isOscarBait = movie.ml.oscar_bait_score > 0.5

  return (
    <div className="relative overflow-hidden">
      {/* Backdrop */}
      {movie.backdrop_url && (
        <div className="absolute inset-0 h-[420px]">
          <Image
            src={movie.backdrop_url}
            alt=""
            fill
            className="object-cover opacity-20"
            sizes="100vw"
            priority
          />
          <div className="absolute inset-0 bg-gradient-to-b from-background/30 via-background/80 to-background" />
        </div>
      )}

      <div className="relative mx-auto max-w-7xl px-4 pb-8 pt-8 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="flex flex-col gap-6 md:flex-row md:gap-8"
        >
          {/* Poster */}
          <div className="flex-shrink-0">
            <div className="relative h-80 w-52 overflow-hidden rounded-xl border border-border shadow-2xl md:h-96 md:w-64">
              <Image
                src={movie.poster_url}
                alt={movie.title}
                fill
                className="object-cover"
                sizes="256px"
                priority
              />
            </div>
          </div>

          {/* Info */}
          <div className="flex flex-1 flex-col justify-end">
            <div className="flex flex-wrap items-center gap-2 mb-3">
              {isDivisive && (
                <span className="flex items-center gap-1 rounded-md bg-amber-500/90 px-2.5 py-1 text-xs font-semibold text-amber-950">
                  <AlertTriangle className="h-3 w-3" />
                  Divisive
                </span>
              )}
              {isOscarBait && (
                <span className="flex items-center gap-1 rounded-md bg-accent/90 px-2.5 py-1 text-xs font-semibold text-accent-foreground">
                  <Award className="h-3 w-3" />
                  Oscar Bait
                </span>
              )}
            </div>

            <h1 className="text-balance text-3xl font-bold tracking-tight text-foreground md:text-4xl lg:text-5xl">
              {movie.title}
            </h1>

            <div className="mt-3 flex flex-wrap items-center gap-4 text-sm text-muted-foreground">
              {movie.release_date && (
                <span className="flex items-center gap-1.5">
                  <Calendar className="h-4 w-4" />
                  {movie.release_date}
                </span>
              )}
              {movie.runtime && (
                <span className="flex items-center gap-1.5">
                  <Clock className="h-4 w-4" />
                  {Math.floor(movie.runtime / 60)}h {movie.runtime % 60}m
                </span>
              )}
            </div>

            {movie.genres && movie.genres.length > 0 && (
              <div className="mt-3 flex flex-wrap gap-1.5">
                {movie.genres.map((genre) => (
                  <span
                    key={genre}
                    className="rounded-md border border-border bg-secondary px-2.5 py-1 text-xs text-secondary-foreground"
                  >
                    {genre}
                  </span>
                ))}
              </div>
            )}

            {movie.overview && (
              <p className="mt-4 max-w-2xl text-sm leading-relaxed text-muted-foreground">
                {movie.overview}
              </p>
            )}

            {/* Quick metrics */}
            <div className="mt-5 flex gap-4">
              <div className="rounded-lg border border-border bg-card px-4 py-3">
                <p className="text-xs text-muted-foreground">Trust Gap</p>
                <p className="text-xl font-bold tabular-nums text-primary">{movie.ml.trust_gap}</p>
              </div>
              <div className="rounded-lg border border-border bg-card px-4 py-3">
                <p className="text-xs text-muted-foreground">Oscar Bait</p>
                <p className="text-xl font-bold tabular-nums text-accent">
                  {Math.round(movie.ml.oscar_bait_score * 100)}%
                </p>
              </div>
              <div className="rounded-lg border border-border bg-card px-4 py-3">
                <p className="text-xs text-muted-foreground">Creative Risk</p>
                <p className="text-xl font-bold tabular-nums text-foreground">
                  {Math.round(movie.ml.creative_risk_score * 100)}%
                </p>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  )
}
