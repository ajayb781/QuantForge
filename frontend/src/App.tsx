import { useEffect, useRef, useState } from 'react'

import {
  createChart,
  CandlestickSeries,
  ColorType,
} from 'lightweight-charts'

import { ChartNoAxesCombined } from 'lucide-react'

import StockSearch from './StockSearch'
import type { Stock } from './StockSearch'

import './App.css'


interface Candle {
  timestamp: string
  symbol: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}


interface MarketData {
  symbol: string
  source: string
  total_candles: number
  candles: Candle[]
}


function formatSessionDate(timestamp: string) {

  const IST_OFFSET = 19800000

  return new Date(
    new Date(timestamp).getTime() + IST_OFFSET
  ).toISOString().slice(0, 10)

}


function MarketChart({ candles }: { candles: Candle[] }) {

  const chartContainer = useRef<HTMLDivElement>(null)

  useEffect(() => {

    if (!chartContainer.current) return

    const chart = createChart(chartContainer.current, {

      autoSize: true,

      layout: {
        background: {
          type: ColorType.Solid,
          color: '#ffffff',
        },
        textColor: '#64748b',
      },

      grid: {
        vertLines: {
          color: '#f0f2f5',
        },
        horzLines: {
          color: '#f0f2f5',
        },
      },

      rightPriceScale: {
        borderColor: '#e5e7eb',
      },

      timeScale: {
        borderColor: '#e5e7eb',
      },
    })

    const series = chart.addSeries(CandlestickSeries, {

      upColor: '#169873',
      downColor: '#de4c52',

      borderVisible: false,

      wickUpColor: '#169873',
      wickDownColor: '#de4c52',
    })

    series.setData(
      candles.map(candle => ({

        time: formatSessionDate(candle.timestamp),

        open: candle.open,
        high: candle.high,
        low: candle.low,
        close: candle.close,

      }))
    )

    chart.timeScale().fitContent()

    return () => chart.remove()

  }, [candles])

  return (
    <div
      className="chart-container"
      ref={chartContainer}
    />
  )
}


function App() {

  const [stock, setStock] = useState<Stock>({
    symbol: 'SBIN.NS',
    company_name: 'State Bank of India',
    exchange: 'NSE',
  })

  const [data, setData] = useState<MarketData | null>(null)

  const [error, setError] = useState('')

  useEffect(() => {

    const controller = new AbortController()

    async function fetchMarketData() {

      try {

        const url =
          `/api/market-data?symbol=${encodeURIComponent(stock.symbol)}`

        let response = await fetch(url, {
          signal: controller.signal,
        })

        // Download missing historical data
        if (response.status === 404) {

          const syncResponse = await fetch(
            '/api/market-data/sync',
            {
              method: 'POST',

              headers: {
                'Content-Type': 'application/json',
              },

              body: JSON.stringify({
                symbol: stock.symbol,
                company_name: stock.company_name,
                force_refresh: false,
              }),

              signal: controller.signal,
            }
          )

          if (!syncResponse.ok) {
            throw new Error('Unable to download stock data')
          }

          response = await fetch(url, {
            signal: controller.signal,
          })
        }

        if (!response.ok) {
          throw new Error('Unable to retrieve market data')
        }

        const result: MarketData = await response.json()

        if (!controller.signal.aborted) {
          setData(result)
        }

      } catch (err) {

        if (controller.signal.aborted) return

        setError(
          err instanceof Error
            ? err.message
            : 'Something went wrong'
        )
      }
    }

    fetchMarketData()

    return () => controller.abort()

  }, [stock])

  const latest = data?.candles.at(-1)
  const previous = data?.candles.at(-2)

  const change = latest && previous
    ? latest.close - previous.close
    : 0

  const changePercent = previous && previous.close !== 0
    ? (change / previous.close) * 100
    : 0

  const formatPrice = (value: number) =>
    value.toLocaleString('en-IN', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })

  return (

    <div className="app">

      <header className="navbar">

        <div className="brand">

          <ChartNoAxesCombined size={25} />

          <span>QuantForge</span>

        </div>

        <span className="nav-active">Markets</span>

        <StockSearch
          onSelect={selectedStock => {

            setData(null)
            setError('')
            setStock(selectedStock)

          }}
        />

      </header>

      <main className="workspace">

        <div className="page-heading">
          <h1>Market overview</h1>
        </div>

        <section className="stock-panel">

          <div className="stock-header">

            <div>

              <h2>{stock.company_name}</h2>

              <span className="stock-symbol">
                {stock.symbol} · {stock.exchange}
              </span>

            </div>

            {latest && (

              <div className="stock-price">

                <h2>₹{formatPrice(latest.close)}</h2>

                {previous && (

                  <span className={
                    change >= 0 ? 'positive' : 'negative'
                  }>

                    {change >= 0 ? '+' : ''}

                    {formatPrice(change)} (
                    {changePercent.toFixed(2)}%)

                  </span>
                )}

                <span className="price-date">
                  Close · {formatSessionDate(latest.timestamp)}
                </span>

              </div>
            )}

          </div>

          {error && (
            <p className="error">{error}</p>
          )}

          {!data && !error && (
            <p className="loading">Loading market data...</p>
          )}

          {data && data.candles.length === 0 && (
            <p className="loading">No historical candles available.</p>
          )}

          {data && data.candles.length > 0 && (

            <>

              <div className="chart-toolbar">

                <span>Daily candles</span>

                <span>
                  {data.total_candles.toLocaleString('en-IN')}
                  {' '}sessions
                </span>

              </div>

              <MarketChart candles={data.candles} />

              <div className="chart-footer">

                <span>
                  {latest &&
                    `Last candle: ${formatSessionDate(latest.timestamp)}`}
                </span>

                <a
                  href="https://www.tradingview.com/"
                  target="_blank"
                  rel="noreferrer"
                >
                  Charts by TradingView
                </a>

              </div>

            </>
          )}

        </section>

      </main>

    </div>
  )
}

export default App