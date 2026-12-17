import { useEffect, useState } from 'react'

import {
  ChartNoAxesCombined,
  RefreshCw,
} from 'lucide-react'

import StockSearch from './StockSearch'
import type { Stock } from './StockSearch'

import MarketChart from './MarketChart'
import type { Candle } from './MarketChart'

import BacktestPanel from './BacktestPanel'
import PaperTrading from './PaperTrading'
import MLResearch from './MLReserch'
import BacktestHistory from './BacktestHistory'

import './App.css'


type Tab =
  | 'markets'
  | 'backtesting'
  | 'paper-trading'
  | 'ml-research'
  | 'history'


const TABS: {
  id: Tab
  label: string
}[] = [

  { id: 'markets', label: 'Markets' },

  { id: 'backtesting', label: 'Backtesting' },

  { id: 'paper-trading', label: 'Paper Trading' },

  { id: 'ml-research', label: 'ML Research' },

  { id: 'history', label: 'History' },

]


const PAGE_TITLES: Record<Tab, string> = {

  markets: 'Market overview',

  backtesting: 'Strategy backtesting',

  'paper-trading': 'Paper Trading',

  'ml-research': 'Machine learning research',

  history: 'Backtest history',

}


interface MarketData {
  symbol: string
  source: string
  total_candles: number
  candles: Candle[]
}


function formatSessionDate(timestamp: string) {

  return new Date(
    new Date(timestamp.replace(' ', 'T')).getTime()
    + 19800000
  ).toISOString().slice(0, 10)

}


function formatPrice(value: number) {

  return value.toLocaleString('en-IN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })

}


function App() {

  const [activeTab, setActiveTab] =
    useState<Tab>('markets')

  const [stock, setStock] = useState<Stock>({

    symbol: 'SBIN.NS',

    company_name: 'State Bank of India',

    exchange: 'NSE',

  })

  const [data, setData] =
    useState<MarketData | null>(null)

  const [error, setError] = useState('')

  const [refreshRequest, setRefreshRequest] =
    useState<{ symbol: string } | null>(null)


  // FETCH MARKET DATA

  useEffect(() => {

    const controller = new AbortController()

    async function fetchMarketData() {

      try {

        const forceRefresh =
          refreshRequest?.symbol === stock.symbol

        const url =
          `/api/market-data?symbol=${encodeURIComponent(stock.symbol)}`

        let response = await fetch(url, {

          signal: controller.signal,

        })


        // Download missing data or refresh existing data

        if (response.status === 404 || forceRefresh) {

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

                force_refresh: forceRefresh,

              }),

              signal: controller.signal,

            }
          )


          if (!syncResponse.ok) {

            throw new Error(
              'Unable to download or refresh stock data'
            )

          }


          // Retrieve refreshed candles

          response = await fetch(url, {

            signal: controller.signal,

          })

        }


        if (!response.ok) {

          throw new Error(
            'Unable to retrieve market data'
          )

        }


        const result: MarketData =
          await response.json()


        if (!controller.signal.aborted) {

          setData(result)

        }

      } catch (error) {

        if (controller.signal.aborted) return

        setError(
          error instanceof Error
            ? error.message
            : 'Something went wrong'
        )

      }

    }

    fetchMarketData()

    return () => controller.abort()

  }, [stock, refreshRequest])


  // LATEST STOCK PRICE

  const latest = data?.candles.at(-1)

  const previous = data?.candles.at(-2)

  const change = latest && previous
    ? latest.close - previous.close
    : 0

  const changePercent =
    previous && previous.close !== 0

      ? (change / previous.close) * 100

      : 0

  const hasData =
    !!data && data.candles.length > 0


  // SELECT A DIFFERENT STOCK

  function selectStock(selectedStock: Stock) {

    if (selectedStock.symbol === stock.symbol) return

    setData(null)

    setError('')

    setRefreshRequest(null)

    setStock(selectedStock)

  }


  // REFRESH CURRENT STOCK

  function refreshMarketData() {

    if (
      !window.confirm(
        'Refresh market data? Active paper trading sessions and displayed backtest results will reset.'
      )
    ) return

    setData(null)

    setError('')

    setRefreshRequest({

      symbol: stock.symbol,

    })

  }


  return (

    <div className="app">

      {/* NAVIGATION */}

      <header className="navbar">

        <div className="brand">

          <ChartNoAxesCombined size={25} />

          <span>QuantForge</span>

        </div>


        <nav className="workspace-tabs">

          {TABS.map(tab => (

            <button
              key={tab.id}
              type="button"
              aria-pressed={activeTab === tab.id}
              className={
                activeTab === tab.id ? 'active' : ''
              }
              onClick={() => setActiveTab(tab.id)}
            >

              {tab.label}

            </button>

          ))}

        </nav>


        <StockSearch onSelect={selectStock} />

      </header>


      <main className="workspace">

        <div className="page-heading">

          <h1>{PAGE_TITLES[activeTab]}</h1>

        </div>


        {/* LOADING AND ERROR STATES */}

        {activeTab !== 'history' && (

          <>

            {error && (

              <p className="error">{error}</p>

            )}


            {!data && !error && (

              <p className="loading">

                {refreshRequest
                  ? 'Refreshing market data...'
                  : 'Loading market data...'}

              </p>

            )}


            {data && !hasData && (

              <p className="loading">

                No historical candles available.

              </p>

            )}

          </>

        )}


        {/* MARKETS TAB */}

        {activeTab === 'markets' && (

          <section className="stock-panel">

            <div className="stock-header">

              <div>

                <h2>{stock.company_name}</h2>

                <span className="stock-symbol">

                  {stock.symbol} · {stock.exchange}

                </span>


                <div>

                  <button
                    type="button"
                    className="refresh-data-button"
                    onClick={refreshMarketData}
                    disabled={!data && !error}
                  >

                    <RefreshCw size={14} />

                    {!data && !error
                      ? 'Loading data...'
                      : 'Refresh data'}

                  </button>

                </div>

              </div>


              {latest && (

                <div className="stock-price">

                  <h2>₹{formatPrice(latest.close)}</h2>

                  {previous && (

                    <span className={
                      change >= 0
                        ? 'positive'
                        : 'negative'
                    }>

                      {change >= 0 ? '+' : ''}

                      {formatPrice(change)} (
                      {changePercent.toFixed(2)}%)

                    </span>

                  )}


                  <span className="price-date">

                    Close · {formatSessionDate(
                      latest.timestamp
                    )}

                  </span>

                </div>

              )}

            </div>


            {data && hasData && (

              <>

                <MarketChart
                  key={stock.symbol}
                  candles={data.candles}
                />


                <div className="chart-footer">

                  <span>

                    Daily candles ·{' '}

                    {data.total_candles.toLocaleString('en-IN')}

                    {' '}sessions

                    {latest &&
                      ` · Last candle: ${formatSessionDate(
                        latest.timestamp
                      )}`
                    }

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

        )}


        {/* BACKTESTING TAB */}

        {data && hasData && (

          <div hidden={activeTab !== 'backtesting'}>

            <BacktestPanel
              key={stock.symbol}
              symbol={stock.symbol}
              candles={data.candles}
            />

          </div>

        )}


        {/* PAPER TRADING TAB */}

        {data && hasData && (

          <div hidden={activeTab !== 'paper-trading'}>

            <section className="stock-panel">

              <div className="stock-header">

                <div>

                  <h2>{stock.company_name}</h2>

                  <span className="stock-symbol">

                    {stock.symbol} · {stock.exchange}

                  </span>

                </div>

              </div>


              <PaperTrading
                key={stock.symbol}
                candles={data.candles}
                active={activeTab === 'paper-trading'}
              />

            </section>

          </div>

        )}


        {/* ML RESEARCH TAB */}

        {activeTab === 'ml-research' && hasData && (

          <MLResearch
            key={stock.symbol}
            symbol={stock.symbol}
          />

        )}


        {/* BACKTEST HISTORY TAB */}

        {activeTab === 'history' && (

          <BacktestHistory />

        )}


        {/* FOOTER */}

        <footer className="app-footer">

          <span>QuantForge</span>

          <span>

            Historical market research and simulation

          </span>

        </footer>

      </main>

    </div>

  )

}


export default App