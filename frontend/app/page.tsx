import { getNowPlaying } from "@/lib/api"
import { MovieGrid } from "@/components/movie-grid"
import { PredictionsSidebar } from "@/components/predictions-sidebar"
import { Film, TrendingUp, Zap } from "lucide-react"

export default async function HomePage() {
  const movies = await getNowPlaying()

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 lg:px-8">
      {/* Hero Stats */}
      <div className="mb-8">
        <h1 className="text-balance text-3xl font-bold tracking-tight text-foreground lg:text-4xl">
          Now Playing
        </h1>
        <p className="mt-2 text-muted-foreground">
          ML-powered movie analytics and predictions
        </p>
        <div className="mt-6 grid grid-cols-3 gap-3 md:max-w-lg">
          <div className="flex items-center gap-2 rounded-lg border border-border bg-card px-3 py-2">
            <Film className="h-4 w-4 text-primary" />
            <div>
              <p className="text-xs text-muted-foreground">Movies</p>
              <p className="text-sm font-bold tabular-nums text-foreground">{movies.length}</p>
            </div>
          </div>
          <div className="flex items-center gap-2 rounded-lg border border-border bg-card px-3 py-2">
            <TrendingUp className="h-4 w-4 text-accent" />
            <div>
              <p className="text-xs text-muted-foreground">Divisive</p>
              <p className="text-sm font-bold tabular-nums text-foreground">
                {movies.filter((m) => m.ml.trust_gap > 20).length}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 rounded-lg border border-border bg-card px-3 py-2">
            <Zap className="h-4 w-4 text-amber-400" />
            <div>
              <p className="text-xs text-muted-foreground">Oscar Bait</p>
              <p className="text-sm font-bold tabular-nums text-foreground">
                {movies.filter((m) => m.ml.oscar_bait_score > 0.5).length}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Main Grid + Sidebar */}
      <div className="flex flex-col gap-8 lg:flex-row">
        <div className="flex-1">
          <MovieGrid movies={movies} />
        </div>
        <div className="w-full lg:w-72 xl:w-80">
          <PredictionsSidebar />
        </div>
      </div>
    </div>
  )
}
