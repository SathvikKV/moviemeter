import { searchMovies } from "@/lib/api"
import { MovieGrid } from "@/components/movie-grid"
import { PredictionsSidebar } from "@/components/predictions-sidebar"
import { Metadata } from "next"

// Next.js searchParams handling

interface SearchPageProps {
    searchParams: { q?: string }
}

export const metadata: Metadata = {
    title: "Search Results - MovieMeter",
}

export default async function SearchPage({ searchParams }: SearchPageProps) {
    const query = searchParams.q || ""
    const movies = await searchMovies(query)

    return (
        <div className="mx-auto max-w-7xl px-4 py-8 lg:px-8">
            <div className="mb-8">
                <h1 className="text-balance text-3xl font-bold tracking-tight text-foreground lg:text-4xl">
                    Search Results
                </h1>
                <p className="mt-2 text-muted-foreground">
                    Showing results for <span className="font-semibold text-primary">"{query}"</span>
                </p>
            </div>

            <div className="flex flex-col gap-8 lg:flex-row">
                <div className="flex-1">
                    {movies.length > 0 ? (
                        <MovieGrid movies={movies} />
                    ) : (
                        <div className="flex min-h-[40vh] flex-col items-center justify-center rounded-lg border border-dashed text-center">
                            <h3 className="text-lg font-semibold">No movies found</h3>
                            <p className="text-sm text-muted-foreground">
                                Try searching for a different title.
                            </p>
                        </div>
                    )}
                </div>
                <div className="w-full lg:w-72 xl:w-80">
                    <PredictionsSidebar />
                </div>
            </div>
        </div>
    )
}
