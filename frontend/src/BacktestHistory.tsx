import { useEffect, useState } from 'react'

import { RefreshCw, ArrowLeft } from 'lucide-react'


interface BacktestRun {
  backtest_id: number
  symbol: string
  strategy: string
  configuration: Record<string, unknown>
  initial_capital: number
  final_equity: number
  return_pct: number
  benchmark_return: number
  total_executions: number
  created_at: string
}


interface SavedTrade {
  trade_id: number
  symbol: string
  timestamp: string
  side: string
  quantity: number
  fill_price: number
  commission: number
}


interface BacktestDetails {
  backtest: BacktestRun
  trades: SavedTrade[]
}


function money(value: number) {

  return Number(value).toLocaleString('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  })

}


function percentage(value: number) {

  return `${Number(value).toFixed(2)}%`

}


function strategyName(strategy: string) {

  if (strategy.toLowerCase().includes('ema')) {
    return 'EMA Crossover'
  }

  if (strategy.toLowerCase().includes('ml')) {
    return 'Machine Learning'
  }

  return strategy

}


function sessionDate(timestamp: string) {

  return new Date(
    new Date(timestamp.replace(' ', 'T')).getTime()
    + 19800000
  ).toISOString().slice(0, 10)

}


export default function BacktestHistory() {

  const [runs, setRuns] =
    useState<BacktestRun[]>([])

  const [selected, setSelected] =
    useState<number | null>(null)

  const [details, setDetails] =
    useState<BacktestDetails | null>(null)

  const [loading, setLoading] = useState(true)

  const [detailLoading, setDetailLoading] =
    useState(false)

  const [error, setError] = useState('')

  const [detailError, setDetailError] = useState('')

  const [refresh, setRefresh] = useState(0)


  useEffect(() => {

    const controller = new AbortController()

    async function loadHistory() {

      try {

        const response = await fetch('/api/backtests', {
          signal: controller.signal,
        })

        if (!response.ok) {

          throw new Error(
            'Unable to retrieve saved backtests'
          )

        }

        const data = await response.json()

        if (controller.signal.aborted) return

        setRuns(data.backtests)

      } catch (error) {

        if (controller.signal.aborted) return

        setError(
          error instanceof Error
            ? error.message
            : 'Unable to load history'
        )

      } finally {

        if (!controller.signal.aborted) {

          setLoading(false)

        }

      }

    }

    loadHistory()

    return () => controller.abort()

  }, [refresh])


  useEffect(() => {

    if (selected === null) return

    const controller = new AbortController()

    async function loadDetails() {

      try {

        const response = await fetch(
          `/api/backtests/${selected}`,
          { signal: controller.signal }
        )

        if (!response.ok) {

          throw new Error(
            'Unable to retrieve backtest details'
          )

        }

        const result = await response.json()

        if (!controller.signal.aborted) {

          setDetails(result)

        }

      } catch (error) {

        if (controller.signal.aborted) return

        setDetailError(
          error instanceof Error
            ? error.message
            : 'Unable to load details'
        )

      } finally {

        if (!controller.signal.aborted) {

          setDetailLoading(false)

        }

      }

    }

    loadDetails()

    return () => controller.abort()

  }, [selected])


  function openBacktest(id: number) {

    setDetails(null)
    setDetailError('')
    setDetailLoading(true)
    setSelected(id)

  }


  function refreshHistory() {

    setLoading(true)
    setError('')
    setRefresh(previous => previous + 1)

  }


  if (selected !== null) {

    return (

      <section className="research-card">

        <button
          type="button"
          className="replay-button"
          onClick={() => setSelected(null)}
        >

          <ArrowLeft size={17} />

          Back to history

        </button>


        {detailLoading && (

          <p className="loading">

            Loading backtest details...

          </p>

        )}


        {detailError && (

          <p className="error-message">

            {detailError}

          </p>

        )}


        {details && (

          <>

            <div className="history-detail-heading">

              <h2>

                {details.backtest.symbol}

              </h2>

              <p className="research-muted">

                {strategyName(details.backtest.strategy)}
                {' · '}
                Backtest #{details.backtest.backtest_id}

              </p>

            </div>


            <div className="results-grid">

              <div className="result-item">

                <span>Initial capital</span>

                <strong>

                  {money(details.backtest.initial_capital)}

                </strong>

              </div>


              <div className="result-item">

                <span>Final equity</span>

                <strong>

                  {money(details.backtest.final_equity)}

                </strong>

              </div>


              <div className="result-item">

                <span>Total return</span>

                <strong className={
                  Number(details.backtest.return_pct) >= 0
                    ? 'positive'
                    : 'negative'
                }>

                  {percentage(details.backtest.return_pct)}

                </strong>

              </div>


              <div className="result-item">

                <span>Benchmark return</span>

                <strong>

                  {percentage(details.backtest.benchmark_return)}

                </strong>

              </div>


              <div className="result-item">

                <span>Total executions</span>

                <strong>

                  {details.backtest.total_executions}

                </strong>

              </div>

            </div>


            <h3 className="confusion-heading">

              Strategy configuration

            </h3>


            <div className="research-details">

              {Object.entries(
                details.backtest.configuration ?? {}
              ).map(([key, value]) => (

                <div
                  className="configuration-row"
                  key={key}
                >

                  <span>{key.replaceAll('_', ' ')}</span>

                  <strong>

                    {value == null
                      ? '—'
                      : typeof value === 'object'
                        ? JSON.stringify(value)
                        : String(value)}

                  </strong>

                </div>

              ))}

            </div>


            <h3 className="confusion-heading">

              Trade executions

            </h3>


            {details.trades.length === 0 ? (

              <p className="empty-message">

                No trades were executed.

              </p>

            ) : (

              <div className="trade-table-wrapper">

                <table className="trade-table">

                  <thead>

                    <tr>

                      <th>Date</th>
                      <th>Symbol</th>
                      <th>Side</th>
                      <th>Quantity</th>
                      <th>Fill price</th>
                      <th>Commission</th>

                    </tr>

                  </thead>


                  <tbody>

                    {details.trades.map(trade => (

                      <tr key={trade.trade_id}>

                        <td>

                          {sessionDate(trade.timestamp)}

                        </td>

                        <td>{trade.symbol}</td>

                        <td className={
                          trade.side === 'BUY'
                            ? 'positive'
                            : 'negative'
                        }>

                          {trade.side}

                        </td>

                        <td>{trade.quantity}</td>

                        <td>{money(trade.fill_price)}</td>

                        <td>{money(trade.commission)}</td>

                      </tr>

                    ))}

                  </tbody>

                </table>

              </div>

            )}

          </>

        )}

      </section>

    )

  }


  return (

    <section className="research-card">

      <div className="history-header">

        <div>

          <h3>Saved backtests</h3>

          <p className="research-muted">

            {runs.length} simulations

          </p>

        </div>


        <button
          type="button"
          className="replay-button"
          onClick={refreshHistory}
          disabled={loading}
        >

          <RefreshCw size={16} />

          Refresh

        </button>

      </div>


      {loading && (

        <p className="loading">

          Loading saved backtests...

        </p>

      )}


      {error && (

        <p className="error-message">

          {error}

        </p>

      )}


      {!loading && !error && runs.length === 0 && (

        <p className="empty-message">

          No backtests have been saved yet.

        </p>

      )}


      {runs.length > 0 && (

        <div className="trade-table-wrapper">

          <table className="trade-table">

            <thead>

              <tr>

                <th>ID</th>
                <th>Stock</th>
                <th>Strategy</th>
                <th>Final equity</th>
                <th>Return</th>
                <th>Executions</th>
                <th>Date</th>
                <th></th>

              </tr>

            </thead>

            <tbody>

              {runs.map(run => (

                <tr key={run.backtest_id}>

                  <td>#{run.backtest_id}</td>

                  <td>{run.symbol}</td>

                  <td>{strategyName(run.strategy)}</td>

                  <td>{money(run.final_equity)}</td>

                  <td className={
                    Number(run.return_pct) >= 0
                      ? 'positive'
                      : 'negative'
                  }>

                    {percentage(run.return_pct)}

                  </td>

                  <td>{run.total_executions}</td>

                  <td>

                    {sessionDate(run.created_at)}

                  </td>

                  <td>

                    <button
                      type="button"
                      className="history-view-button"
                      onClick={() =>
                        openBacktest(run.backtest_id)
                      }
                    >

                      View details

                    </button>

                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

      )}

    </section>

  )

}