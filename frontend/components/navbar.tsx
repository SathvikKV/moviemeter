"use client"

import Link from "next/link"
import { Film, BarChart3, Search } from "lucide-react"
import { useState } from "react"

import { useRouter } from "next/navigation"

export function Navbar() {
  const [searchOpen, setSearchOpen] = useState(false)
  const [query, setQuery] = useState("")
  const router = useRouter()

  const handleSearch = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && query.trim()) {
      setSearchOpen(false)
      router.push(`/search?q=${encodeURIComponent(query)}`)
      setQuery("")
    }
  }

  return (
    <header className="sticky top-0 z-50 border-b border-border bg-background/80 backdrop-blur-md">
      <nav className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 lg:px-8">
        <Link href="/" className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary">
            <Film className="h-4 w-4 text-primary-foreground" />
          </div>
          <span className="text-lg font-bold tracking-tight text-foreground">
            MovieMeter
          </span>
        </Link>

        <div className="flex items-center gap-6">
          <Link
            href="/"
            className="hidden items-center gap-1.5 text-sm font-medium text-muted-foreground transition-colors hover:text-foreground md:flex"
          >
            <BarChart3 className="h-4 w-4" />
            Dashboard
          </Link>

          <button
            onClick={() => setSearchOpen(!searchOpen)}
            className="flex h-9 w-9 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-secondary hover:text-foreground"
            aria-label="Search movies"
          >
            <Search className="h-4 w-4" />
          </button>
        </div>
      </nav>

      {searchOpen && (
        <div className="border-t border-border bg-background px-4 py-3">
          <div className="mx-auto max-w-7xl">
            <input
              type="text"
              placeholder="Search movies... (Press Enter)"
              autoFocus
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={handleSearch}
              className="w-full rounded-lg border border-border bg-secondary px-4 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary"
            />
          </div>
        </div>
      )}
    </header>
  )
}
