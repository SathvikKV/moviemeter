const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

export interface MovieML {
  trust_gap: number
  oscar_bait_score: number
  creative_risk_score: number
}

export interface Movie {
  tmdb_id: number
  title: string
  poster_url: string
  ml: MovieML
}

export interface MovieDetail extends Movie {
  backdrop_url?: string
  release_date?: string
  overview?: string
  genres?: string[]
  runtime?: number
  cast?: { name: string; character: string; profile_url?: string }[]
}

export interface TrustGapData {
  critic_score: number
  audience_score: number
  gap: number
  label: string
}

export interface OscarBaitData {
  probability: number
  factors: string[]
}

export interface HypeDecayData {
  dates: string[]
  values: number[]
}

export interface Review {
  review_id: string
  reviewer: string
  rating: number | null
  text: string
  sentiment: number
  date: string
}

async function apiFetch<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, { next: { revalidate: 300 } })
  if (!res.ok) throw new Error(`API Error: ${res.status}`)
  return res.json()
}

export async function getNowPlaying(): Promise<Movie[]> {
  try {
    return await apiFetch<Movie[]>("/api/movies/now-playing-simple")
  } catch (error) {
    console.error("API fetch failed, using mock data:", error)
    return getMockMovies()
  }
}

export async function searchMovies(query: string): Promise<Movie[]> {
  try {
    if (!query) return []
    return await apiFetch<Movie[]>(`/api/movies/search?query=${encodeURIComponent(query)}`)
  } catch (error) {
    console.error("Search API fetch failed:", error)
    return []
  }
}

export async function getMovieDetail(id: string): Promise<MovieDetail> {
  try {
    return await apiFetch<MovieDetail>(`/api/movie/${id}/detail`)
  } catch (error) {
    console.error("API fetch failed, using mock data:", error)
    return getMockMovieDetail(id)
  }
}

export async function getTrustGap(id: string): Promise<TrustGapData> {
  try {
    return await apiFetch<TrustGapData>(`/api/movie/${id}/trust-gap`)
  } catch {
    return getMockTrustGap()
  }
}

export async function getOscarBait(id: string): Promise<OscarBaitData> {
  try {
    return await apiFetch<OscarBaitData>(`/api/movie/${id}/oscar-bait`)
  } catch {
    return getMockOscarBait()
  }
}

export async function getHypeDecay(id: string): Promise<HypeDecayData> {
  try {
    return await apiFetch<HypeDecayData>(`/api/movie/${id}/hype-decay`)
  } catch {
    return getMockHypeDecay()
  }
}

export async function getReviews(id: string): Promise<Review[]> {
  try {
    return await apiFetch<Review[]>(`/api/movie/${id}/reviews`)
  } catch {
    return []
  }
}

// --- Mock Data ---

function getMockMovies(): Movie[] {
  return [
    { tmdb_id: 1, title: "The Brutalist", poster_url: "https://image.tmdb.org/t/p/w500/zp5AEhDmbc8Aq3RKNPB1gGjoYU5.jpg", ml: { trust_gap: 35, oscar_bait_score: 0.92, creative_risk_score: 0.85 } },
    { tmdb_id: 2, title: "Conclave", poster_url: "https://image.tmdb.org/t/p/w500/oVwAiZGhJSEbsPpLeIVIbj7cdYd.jpg", ml: { trust_gap: 12, oscar_bait_score: 0.78, creative_risk_score: 0.45 } },
    { tmdb_id: 3, title: "Anora", poster_url: "https://image.tmdb.org/t/p/w500/qh8m1SHFNEkR8zfbHYmGPIJBqXh.jpg", ml: { trust_gap: 8, oscar_bait_score: 0.65, creative_risk_score: 0.72 } },
    { tmdb_id: 4, title: "Dune: Part Two", poster_url: "https://image.tmdb.org/t/p/w500/8b8R8l88Qje9dn9OE8PY05Nez7H.jpg", ml: { trust_gap: 28, oscar_bait_score: 0.35, creative_risk_score: 0.68 } },
    { tmdb_id: 5, title: "A Complete Unknown", poster_url: "https://image.tmdb.org/t/p/w500/eLFKBbTViCjHzEoHco6TOBOjGKV.jpg", ml: { trust_gap: 22, oscar_bait_score: 0.88, creative_risk_score: 0.32 } },
    { tmdb_id: 6, title: "Nosferatu", poster_url: "https://image.tmdb.org/t/p/w500/5qGIxdEO841C0tdY4t4Kv1kFNBo.jpg", ml: { trust_gap: 18, oscar_bait_score: 0.42, creative_risk_score: 0.91 } },
    { tmdb_id: 7, title: "The Substance", poster_url: "https://image.tmdb.org/t/p/w500/lqoMzCcZYEFK729d6qKcBYVMUq3.jpg", ml: { trust_gap: 55, oscar_bait_score: 0.15, creative_risk_score: 0.95 } },
    { tmdb_id: 8, title: "Emilia Perez", poster_url: "https://image.tmdb.org/t/p/w500/bSNVMCc2J1mkMjcTVqr5X0DTO4V.jpg", ml: { trust_gap: 62, oscar_bait_score: 0.72, creative_risk_score: 0.78 } },
  ]
}

function getMockMovieDetail(id: string): MovieDetail {
  const movies = getMockMovies()
  const movie = movies.find((m) => m.tmdb_id.toString() === id) || movies[0]
  return {
    ...movie,
    backdrop_url: "https://image.tmdb.org/t/p/original/zp5AEhDmbc8Aq3RKNPB1gGjoYU5.jpg",
    release_date: "2024-12-20",
    overview: "A visionary architect navigates ambition, love, and the American Dream in post-war New York. This sweeping epic explores the cost of artistic obsession and the immigrant experience through breathtaking cinematography and powerful performances.",
    genres: ["Drama", "Historical"],
    runtime: 215,
    cast: [
      { name: "Adrien Brody", character: "Laszlo Toth", profile_url: "https://image.tmdb.org/t/p/w185/nv7W5CJCzVjZOqMU0v5fH6EiJrD.jpg" },
      { name: "Felicity Jones", character: "Erzsebet", profile_url: "https://image.tmdb.org/t/p/w185/35KaOtMjROOFnZFnNsTOaWSCfXi.jpg" },
      { name: "Guy Pearce", character: "Harrison", profile_url: "https://image.tmdb.org/t/p/w185/fUkSjEWwiREFwaPJvCAguOIMVxg.jpg" },
      { name: "Joe Alwyn", character: "Harry", profile_url: "https://image.tmdb.org/t/p/w185/ehzlHqFkNFMR4GfIGZTrnBwdQLy.jpg" },
    ],
  }
}

function getMockTrustGap(): TrustGapData {
  return { critic_score: 92, audience_score: 67, gap: 25, label: "Critic Favored" }
}

function getMockOscarBait(): OscarBaitData {
  return { probability: 0.87, factors: ["Period Drama", "A-List Lead", "Festival Circuit", "Historical Subject"] }
}

function getMockHypeDecay(): HypeDecayData {
  return {
    dates: ["Week 1", "Week 2", "Week 3", "Week 4", "Week 5", "Week 6", "Week 7", "Week 8"],
    values: [100, 92, 78, 65, 52, 40, 35, 30],
  }
}
