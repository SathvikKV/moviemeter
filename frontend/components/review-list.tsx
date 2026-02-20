"use client"

import { useEffect, useState } from "react"
import { Review, getReviews } from "@/lib/api"
import { cn } from "@/lib/utils"

export function ReviewList({ movieId }: { movieId: string }) {
    const [reviews, setReviews] = useState<Review[]>([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        getReviews(movieId).then(data => {
            setReviews(data)
            setLoading(false)
        })
    }, [movieId])

    if (loading) return <div className="py-8 text-center text-muted-foreground">Loading reviews...</div>
    if (!reviews.length) return null // Hide section if no reviews

    return (
        <div className="space-y-6">
            <h3 className="text-2xl font-bold tracking-tight">Recent Reviews & Sentiment</h3>
            <div className="grid gap-4">
                {reviews.map((r) => (
                    <div key={r.review_id} className="p-4 rounded-xl border bg-card/50 text-card-foreground shadow-sm backdrop-blur-sm">
                        <div className="flex justify-between items-start mb-2">
                            <div className="flex items-center gap-2">
                                <span className="font-semibold">{r.reviewer}</span>
                                {r.rating !== null && (
                                    <span className="text-yellow-500 text-sm flex items-center">
                                        ★ {r.rating}
                                    </span>
                                )}
                            </div>
                            <span className="text-xs text-muted-foreground">{new Date(r.date).toLocaleDateString()}</span>
                        </div>

                        <p className="text-sm text-gray-300 mb-3 whitespace-pre-wrap">{r.text}</p>

                        {/* Sentiment Indicator */}
                        <div className="flex items-center gap-2 text-xs border-t border-border/50 pt-2 mt-2">
                            <span className="text-muted-foreground uppercase tracking-wider text-[10px]">AI Sentiment</span>
                            <span className={cn(
                                "font-bold px-2 py-0.5 rounded-full text-[10px]",
                                r.sentiment > 0.3 ? "bg-green-500/20 text-green-400" :
                                    r.sentiment < -0.3 ? "bg-red-500/20 text-red-400" : "bg-yellow-500/20 text-yellow-400"
                            )}>
                                {r.sentiment > 0.3 ? "Positive" : r.sentiment < -0.3 ? "Negative" : "Neutral"}
                                <span className="opacity-70 ml-1">({r.sentiment.toFixed(2)})</span>
                            </span>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    )
}
