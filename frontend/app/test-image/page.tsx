
import Image from 'next/image'

export default function TestImagePage() {
    const testUrl = "https://image.tmdb.org/t/p/w500/gt7radvJj8UI8C8mvmtWX5uiqQB.jpg"

    return (
        <div className="p-10 space-y-10 bg-white">
            <div>
                <h1 className="text-2xl font-bold mb-4 text-black">1. Standard HTML Img Tag</h1>
                <img src={testUrl} alt="Standard" width="200" />
            </div>

            <div>
                <h1 className="text-2xl font-bold mb-4 text-black">2. Next.js Image Component</h1>
                <Image
                    src={testUrl}
                    alt="Next.js"
                    width={200}
                    height={300}
                />
            </div>
        </div>
    )
}
