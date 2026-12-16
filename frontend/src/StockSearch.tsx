import { useEffect, useState } from 'react'
import { Search } from 'lucide-react'


export interface Stock {
  symbol: string
  company_name: string
  exchange: string
}


interface StockSearchProps {
  onSelect: (stock: Stock) => void
}


export default function StockSearch({
  onSelect,
}: StockSearchProps) {

  const [query, setQuery] = useState('')

  const [results, setResults] = useState<Stock[]>([])

  const [loading, setLoading] = useState(false)

  const [error, setError] = useState('')

  useEffect(() => {

    if (query.trim().length < 2) return

    const controller = new AbortController()

    const timer = setTimeout(async () => {

      try {

        const response = await fetch(
          `/api/stocks/search?q=${encodeURIComponent(query.trim())}`,
          {
            signal: controller.signal,
          }
        )

        if (!response.ok) {
          throw new Error('Stock search unavailable')
        }

        const data = await response.json()

        if (!controller.signal.aborted) {
          setResults(data.stocks)
        }

      } catch {

        if (!controller.signal.aborted) {
          setError('Unable to search stocks')
        }

      } finally {

        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }

    }, 350)

    return () => {

      clearTimeout(timer)

      controller.abort()

    }

  }, [query])

  return (

    <div className="stock-search">

      <div className="search-input">

        <Search size={18} />

        <input
          type="text"
          placeholder="Search stocks..."
          aria-label="Search stocks"
          value={query}

          onChange={event => {

            const value = event.target.value

            setQuery(value)
            setResults([])
            setError('')

            setLoading(value.trim().length >= 2)

          }}

          onKeyDown={event => {

            if (event.key === 'Escape') {

              setQuery('')
              setLoading(false)

            }
          }}
        />

      </div>

      {query.trim().length >= 2 && (

        <div className="search-dropdown">

          {loading && (

            <p className="search-message">
              Searching...
            </p>

          )}

          {error && (

            <p className="search-message">
              {error}
            </p>

          )}

          {!loading && !error && results.length === 0 && (

            <p className="search-message">
              No stocks found
            </p>

          )}

          {results.map(stock => (

            <button
              className="search-result"
              key={`${stock.symbol}-${stock.exchange}`}

              onClick={() => {

                onSelect(stock)

                setQuery('')
                setResults([])
                setLoading(false)

              }}
            >

              <div>

                <strong>{stock.company_name}</strong>

                <small>{stock.symbol}</small>

              </div>

              <span>{stock.exchange}</span>

            </button>

          ))}

        </div>
      )}

    </div>
  )
}