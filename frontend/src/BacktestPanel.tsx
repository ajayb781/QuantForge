import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'

import { Play } from 'lucide-react'

import BacktestAnalytics from './BacktestAnalytics'
import type { AnalyticsResult } from './BacktestAnalytics'

import MarketReplay from './MarketReplay'
import type { Candle } from './MarketChart'


interface BacktestPanelProps {
  symbol: string
  candles: Candle[]
}


interface BacktestResult extends AnalyticsResult {

  backtest_id: number
  symbol: string
  strategy: string

  start_date: string
  end_date: string

  initial_capital: number
  final_equity: number
  net_profit: number
  return_pct: number
  benchmark_return: number
  total_executions: number

  performance_metrics: {
    cagr: number | null
    max_drawdown: number | null
    sharpe_ratio: number | null
    sortino_ratio: number | null
  }

  trade_metrics: {
    win_rate: number | null
    closed_trades: number
    profit_factor: number | null
  }

}


function money(value: number | null | undefined) {

  if (value == null || !Number.isFinite(value)) {
    return 'N/A'
  }

  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(value)

}


function formatMetric(
  value: number | null | undefined,
  suffix = ''
) {

  if (value == null || !Number.isFinite(value)) {
    return 'N/A'
  }

  return `${value.toFixed(2)}${suffix}`

}


export default function BacktestPanel({
  symbol,
  candles,
}: BacktestPanelProps) {

  const [strategy, setStrategy] =
    useState<'ema' | 'ml'>('ema')

  const [capital, setCapital] = useState(100000)

  const [fastPeriod, setFastPeriod] = useState(20)

  const [slowPeriod, setSlowPeriod] = useState(50)

  const [threshold, setThreshold] = useState(50)

  const [allocation, setAllocation] = useState(20)

  const [reserve, setReserve] = useState(5)

  const [slippage, setSlippage] = useState(0.05)

  const [commission, setCommission] = useState(0.1)

  const [startDate, setStartDate] = useState('')

  const [endDate, setEndDate] = useState('')

  const [running, setRunning] = useState(false)

  const [status, setStatus] = useState('')

  const [error, setError] = useState('')

  const [result, setResult] =
    useState<BacktestResult | null>(null)

  const controllerRef =
    useRef<AbortController | null>(null)


  useEffect(() => {

    return () => {
      controllerRef.current?.abort()
    }

  }, [])


  async function runBacktest(event: FormEvent) {

    event.preventDefault()

    setError('')
    setResult(null)
    setStatus('')

    if (strategy === 'ema' && fastPeriod >= slowPeriod) {

      setError('Fast EMA must be smaller than Slow EMA')

      return

    }

    if (startDate && endDate && startDate > endDate) {

      setError('Start date must not be after end date')

      return

    }

    controllerRef.current?.abort()

    const controller = new AbortController()

    controllerRef.current = controller

    setRunning(true)
    setStatus('Submitting backtest...')

    try {

      const response = await fetch('/api/backtest/async', {

        method: 'POST',

        headers: {
          'Content-Type': 'application/json',
        },

        signal: controller.signal,

        body: JSON.stringify({

          symbol,

          interval: '1d',

          strategy,

          initial_capital: capital,

          fast_period: fastPeriod,

          slow_period: slowPeriod,

          probability_threshold: threshold / 100,

          max_allocation: allocation / 100,

          cash_reserve: reserve / 100,

          slippage: slippage / 100,

          commission_rate: commission / 100,

          ...(startDate && { start_date: startDate }),

          ...(endDate && { end_date: endDate }),

        }),

      })

      const submission = await response.json()

      if (!response.ok) {

        const message = Array.isArray(submission.detail)
          ? submission.detail.map(
              (item: { msg: string }) => item.msg
            ).join(', ')
          : submission.detail

        throw new Error(
          message || 'Unable to submit backtest'
        )

      }

      const taskId = submission.task_id

      const deadline = Date.now() + 180000

      setStatus('Backtest submitted. Waiting for results...')

      while (Date.now() < deadline) {

        await new Promise(resolve =>
          setTimeout(resolve, 1000)
        )

        if (controller.signal.aborted) return

        const taskResponse = await fetch(
          `/api/tasks/${taskId}`,
          {
            signal: controller.signal,
          }
        )

        if (!taskResponse.ok) {
          throw new Error('Unable to retrieve task status')
        }

        const task = await taskResponse.json()

        if (controller.signal.aborted) return

        setStatus(`Task status: ${task.status}`)

        if (task.status === 'SUCCESS') {

          setResult(task.result)

          setStatus('Backtest completed successfully')

          return

        }

        if (
          task.status === 'FAILURE' ||
          task.status === 'REVOKED'
        ) {

          throw new Error(
            task.error || 'Backtest execution failed'
          )

        }

      }

      throw new Error(
        'Backtest timed out. The task may still be running.'
      )

    } catch (error) {

      if (controller.signal.aborted) return

      setError(
        error instanceof Error
          ? error.message
          : 'Something went wrong'
      )

      setStatus('')

    } finally {

      if (!controller.signal.aborted) {
        setRunning(false)
      }

    }

  }


  return (

    <section className="backtest-panel">

      <div className="backtest-heading">

        <h2>Strategy backtesting</h2>

        <p>{symbol} · Historical simulation</p>

      </div>


      <form onSubmit={runBacktest}>

        <fieldset
          disabled={running}
          style={{
            border: 0,
            margin: 0,
            padding: 0,
            minWidth: 0,
          }}
        >

          <div className="strategy-tabs">

            <button
              type="button"
              className={
                strategy === 'ema' ? 'active' : ''
              }
              onClick={() => setStrategy('ema')}
            >

              EMA Crossover

            </button>

            <button
              type="button"
              className={
                strategy === 'ml' ? 'active' : ''
              }
              onClick={() => setStrategy('ml')}
            >

              Machine Learning

            </button>

          </div>


          <div className="form-grid">

            <label>

              Initial capital (₹)

              <input
                type="number"
                min="1"
                step="0.01"
                value={capital}
                required
                onChange={event =>
                  setCapital(Number(event.target.value))
                }
              />

            </label>


            <label>

              Maximum allocation (%)

              <input
                type="number"
                min="0.01"
                max="100"
                step="0.01"
                value={allocation}
                required
                onChange={event =>
                  setAllocation(Number(event.target.value))
                }
              />

            </label>


            {strategy === 'ema' && (

              <>

                <label>

                  Fast EMA

                  <input
                    type="number"
                    min="1"
                    step="1"
                    value={fastPeriod}
                    required
                    onChange={event =>
                      setFastPeriod(Number(event.target.value))
                    }
                  />

                </label>


                <label>

                  Slow EMA

                  <input
                    type="number"
                    min="2"
                    step="1"
                    value={slowPeriod}
                    required
                    onChange={event =>
                      setSlowPeriod(Number(event.target.value))
                    }
                  />

                </label>

              </>

            )}


            {strategy === 'ml' && (

              <label>

                Probability threshold (%)

                <input
                  type="number"
                  min="1"
                  max="99"
                  step="0.01"
                  value={threshold}
                  required
                  onChange={event =>
                    setThreshold(Number(event.target.value))
                  }
                />

              </label>

            )}


            <label>

              Start date

              <input
                type="date"
                value={startDate}
                max={endDate || undefined}
                onChange={event =>
                  setStartDate(event.target.value)
                }
              />

            </label>


            <label>

              End date

              <input
                type="date"
                value={endDate}
                min={startDate || undefined}
                onChange={event =>
                  setEndDate(event.target.value)
                }
              />

            </label>

          </div>


          <details className="advanced-settings">

            <summary>

              Advanced risk and execution settings

            </summary>


            <div className="form-grid">

              <label>

                Cash reserve (%)

                <input
                  type="number"
                  min="0"
                  max="99.99"
                  step="0.01"
                  value={reserve}
                  required
                  onChange={event =>
                    setReserve(Number(event.target.value))
                  }
                />

              </label>


              <label>

                Slippage (%)

                <input
                  type="number"
                  min="0"
                  max="99.99"
                  step="0.01"
                  value={slippage}
                  required
                  onChange={event =>
                    setSlippage(Number(event.target.value))
                  }
                />

              </label>


              <label>

                Commission (%)

                <input
                  type="number"
                  min="0"
                  max="99.99"
                  step="0.01"
                  value={commission}
                  required
                  onChange={event =>
                    setCommission(Number(event.target.value))
                  }
                />

              </label>

            </div>

          </details>


          <button
            type="submit"
            disabled={running}
            className="run-button"
          >

            <Play size={18} />

            {running ? 'Running backtest...' : 'Run backtest'}

          </button>

        </fieldset>

      </form>


      {status && (

        <p className="task-status">
          {status}
        </p>

      )}


      {error && (

        <p className="error-message">
          {error}
        </p>

      )}


      {result && (

        <div className="backtest-results">

          <h3>Backtest results</h3>

          <p>

            {result.strategy === 'ml'
              ? 'Machine Learning'
              : 'EMA Crossover'}

            {' · '}

            {result.start_date?.slice(0, 10)}

            {' — '}

            {result.end_date?.slice(0, 10)}

          </p>


          {result.total_executions === 0 && (

            <div className="no-trades-message">

              No trades were executed with the selected
              strategy and parameters.

            </div>

          )}


          <div className="results-grid">


            <div className="result-item">

              <span>Final equity</span>

              <strong>
                {money(result.final_equity)}
              </strong>

            </div>


            <div className="result-item">

              <span>Net profit / loss</span>

              <strong
                style={{
                  color: result.net_profit >= 0
                    ? 'var(--positive)'
                    : 'var(--negative)',
                }}
              >

                {money(result.net_profit)}

              </strong>

            </div>


            <div className="result-item">

              <span>Total return</span>

              <strong
                style={{
                  color: result.return_pct >= 0
                    ? 'var(--positive)'
                    : 'var(--negative)',
                }}
              >

                {formatMetric(result.return_pct, '%')}

              </strong>

            </div>


            <div className="result-item">

              <span>Buy and hold return</span>

              <strong>

                {formatMetric(result.benchmark_return, '%')}

              </strong>

            </div>


            <div className="result-item">

              <span>CAGR</span>

              <strong>

                {formatMetric(
                  result.performance_metrics?.cagr,
                  '%'
                )}

              </strong>

            </div>


            <div className="result-item">

              <span>Maximum drawdown</span>

              <strong>

                {formatMetric(
                  result.performance_metrics?.max_drawdown,
                  '%'
                )}

              </strong>

            </div>


            <div className="result-item">

              <span>Sharpe ratio</span>

              <strong>

                {formatMetric(
                  result.performance_metrics?.sharpe_ratio
                )}

              </strong>

            </div>


            <div className="result-item">

              <span>Sortino ratio</span>

              <strong>

                {formatMetric(
                  result.performance_metrics?.sortino_ratio
                )}

              </strong>

            </div>


            <div className="result-item">

              <span>Win rate</span>

              <strong>

                {formatMetric(
                  result.trade_metrics?.win_rate,
                  '%'
                )}

              </strong>

            </div>


            <div className="result-item">

              <span>Profit factor</span>

              <strong>

                {formatMetric(
                  result.trade_metrics?.profit_factor
                )}

              </strong>

            </div>


            <div className="result-item">

              <span>Closed trades</span>

              <strong>

                {result.trade_metrics?.closed_trades ?? 0}

              </strong>

            </div>


            <div className="result-item">

              <span>Total executions</span>

              <strong>

                {result.total_executions}

              </strong>

            </div>

          </div>


          <BacktestAnalytics result={result} />


          <MarketReplay
            key={result.backtest_id}
            candles={candles}
            trades={result.trade_history ?? []}
            startDate={result.start_date}
            endDate={result.end_date}
          />


        </div>

      )}

    </section>

  )

}