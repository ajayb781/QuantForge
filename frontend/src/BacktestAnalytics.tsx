import { useEffect, useRef } from 'react'

import {
  createChart,
  LineSeries,
  ColorType,
} from 'lightweight-charts'


export interface EquityPoint {
  timestamp: string
  equity: number
  cash?: number
}


export interface TradeExecution {
  symbol: string
  timestamp: string
  side: string
  quantity: number
  fill_price: number
  commission: number
}


export interface AnalyticsResult {
  equity_history?: EquityPoint[]
  benchmark_equity_history?: EquityPoint[]
  trade_history?: TradeExecution[]
}


function sessionDate(timestamp: string) {

  return new Date(
    new Date(timestamp).getTime() + 19800000
  ).toISOString().slice(0, 10)

}


function currency(value: number) {

  if (!Number.isFinite(value)) return 'N/A'

  return value.toLocaleString('en-IN', {
    style: 'currency',
    currency: 'INR',
  })
}


function chartData(points: EquityPoint[]) {

  const values = new Map<string, number>()

  for (const point of points) {

    if (Number.isFinite(point.equity)) {

      values.set(
        sessionDate(point.timestamp),
        point.equity
      )

    }
  }

  return Array.from(values.entries())
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([time, value]) => ({
      time,
      value,
    }))
}


export default function BacktestAnalytics({
  result,
}: {
  result: AnalyticsResult
}) {

  const container = useRef<HTMLDivElement>(null)

  const trades = result.trade_history ?? []


  useEffect(() => {

    if (!container.current) return

    const chart = createChart(container.current, {

      autoSize: true,

      layout: {
        background: {
          type: ColorType.Solid,
          color: '#111820',
        },
        textColor: '#94a3b8',
      },

      grid: {
        vertLines: { color: '#222d39' },
        horzLines: { color: '#222d39' },
      },

      rightPriceScale: {
        borderColor: '#26313d',
      },

      timeScale: {
        borderColor: '#26313d',
      },
    })


    // Strategy equity curve

    const strategySeries = chart.addSeries(LineSeries, {

      color: '#6d9bff',
      lineWidth: 2,
      priceLineVisible: false,

    })

    strategySeries.setData(
      chartData(result.equity_history ?? [])
    )


    // Buy and hold benchmark

    const benchmarkSeries = chart.addSeries(LineSeries, {

      color: '#f3b65b',
      lineWidth: 2,
      priceLineVisible: false,

    })

    benchmarkSeries.setData(
      chartData(result.benchmark_equity_history ?? [])
    )


    chart.timeScale().fitContent()


    return () => chart.remove()

  }, [result])


  return (

    <div className="backtest-analytics">


      {/* EQUITY CURVE */}

      <div className="analytics-heading">

        <h3>Portfolio performance</h3>

        <div className="equity-legend">

          <span className="strategy-line">
            ● Strategy
          </span>

          <span className="benchmark-line">
            ● Buy & Hold
          </span>

        </div>

      </div>


      {result.equity_history?.length ? (

        <div
          className="equity-chart"
          ref={container}
        />

      ) : (

        <p className="empty-message">
          No equity history available.
        </p>

      )}


      <p className="benchmark-note">

        Buy-and-hold uses greater market exposure than
        a strategy with a restricted position allocation.

      </p>


      {/* TRADE HISTORY */}

      <div className="analytics-heading trade-heading">

        <h3>Trade executions</h3>

        <span className="execution-count">
          {trades.length} executions
        </span>

      </div>


      {trades.length > 0 ? (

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
                <th>Trade value</th>
              </tr>
            </thead>


            <tbody>

              {trades.map((trade, index) => (

                <tr key={`${trade.timestamp}-${index}`}>

                  <td>
                    {sessionDate(trade.timestamp)}
                  </td>

                  <td>{trade.symbol}</td>

                  <td>

                    <span className={
                      trade.side === 'BUY'
                        ? 'trade-buy'
                        : 'trade-sell'
                    }>

                      {trade.side}

                    </span>

                  </td>

                  <td>{trade.quantity}</td>

                  <td>
                    {currency(trade.fill_price)}
                  </td>

                  <td>
                    {currency(trade.commission)}
                  </td>

                  <td>
                    {currency(
                      trade.quantity * trade.fill_price
                    )}
                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

      ) : (

        <p className="empty-message">
          No trades were executed.
        </p>

      )}

    </div>
  )
}