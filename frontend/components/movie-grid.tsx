"use client"

import type { Movie } from "@/lib/api"
import { MovieCard } from "@/components/movie-card"

interface MovieGridProps {
  movies: Movie[]
}

export function MovieGrid({ movies }: MovieGridProps) {
  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
      {movies.map((movie, index) => (
        <MovieCard key={movie.tmdb_id} movie={movie} index={index} />
      ))}
    </div>
  )
}
