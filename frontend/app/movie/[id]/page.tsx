import { getMovieDetail, getTrustGap, getOscarBait, getHypeDecay } from "@/lib/api"
import { MovieHero } from "@/components/movie-hero"
import { MetricsDashboard } from "@/components/metrics-dashboard"
import { CastList } from "@/components/cast-list"
import { ReviewList } from "@/components/review-list"
import { ArrowLeft } from "lucide-react"
import Link from "next/link"

interface MoviePageProps {
  params: Promise<{ id: string }>
}

export default async function MoviePage({ params }: MoviePageProps) {
  const { id } = await params

  const [movie, trustGap, oscarBait, hypeDecay] = await Promise.all([
    getMovieDetail(id),
    getTrustGap(id),
    getOscarBait(id),
    getHypeDecay(id),
  ])

  return (
    <div className="min-h-screen">
      {/* Back button */}
      <div className="mx-auto max-w-7xl px-4 pt-4 lg:px-8">
        <Link
          href="/"
          className="inline-flex items-center gap-1.5 text-sm text-muted-foreground transition-colors hover:text-foreground"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Movies
        </Link>
      </div>

      {/* Hero Section */}
      <MovieHero movie={movie} />

      {/* Content */}
      <div className="mx-auto max-w-7xl px-4 pb-16 lg:px-8">
        {/* Metrics Dashboard */}
        <MetricsDashboard
          trustGap={trustGap}
          oscarBait={oscarBait}
          hypeDecay={hypeDecay}
        />

        <div className="mt-8">
          <ReviewList movieId={id} />
        </div>

        {/* Cast */}
        {movie.cast && movie.cast.length > 0 && (
          <div className="mt-8">
            <CastList cast={movie.cast} />
          </div>
        )}
      </div>
    </div>
  )
}
