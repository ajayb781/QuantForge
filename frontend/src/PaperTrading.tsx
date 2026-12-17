import {
  useEffect,
  useMemo,
  useReducer,
  useRef,
  useState,
} from 'react'

import {
  createChart,
  CandlestickSeries,
  createSeriesMarkers,
  ColorType,
} from 'lightweight-charts'

import type {
  IChartApi,
  ISeriesApi,
  ISeriesMarkersPluginApi,
  SeriesMarker,
  Time,
} from 'lightweight-charts'

import {
  Play,
  Pause,
  SkipForward,
  RotateCcw,
} from 'lucide-react'

import type { Candle } from './MarketChart'


const INITIAL_CAPITAL = 100000

const COMMISSION = 0.001

const SLIPPAGE = 0.0005


type Side = 'BUY' | 'SELL'


interface ReplayCandle {
  time: string
  open: number
  high: number
  low: number
  close: number
}


interface Order {
  side: Side
  quantity: number
}


interface Trade extends Order {
  date: string
  price: number
  commission: number
}


interface TradingState {
  cursor: number
  cash: number
  shares: number
  costBasis: number
  realizedPnl: number
  pending: Order | null
  history: Trade[]
  message: string
  playing: boolean
}


type Action =
  | { type: 'QUEUE'; order: Order }
  | { type: 'CANCEL' }
  | { type: 'TOGGLE_PLAY' }
  | {
      type: 'ADVANCE'
      candle: ReplayCandle
      last: boolean
      manual?: boolean
    }


function money(value: number) {

  return value.toLocaleString('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  })

}


function marketDate(timestamp: string) {

  return new Date(
    new Date(timestamp.replace(' ', 'T')).getTime()
    + 19800000
  ).toISOString().slice(0, 10)

}


// PAPER TRADING ENGINE

function tradingReducer(
  state: TradingState,
  action: Action
): TradingState {

  switch (action.type) {

    case 'TOGGLE_PLAY':

      return {
        ...state,
        playing: !state.playing,
      }


    case 'CANCEL':

      return {
        ...state,
        pending: null,
        message: 'Pending order cancelled',
      }


    case 'QUEUE': {

      const order = action.order

      if (state.pending) {

        return {
          ...state,
          message: 'An order is already pending',
        }

      }

      if (
        !Number.isSafeInteger(order.quantity) ||
        order.quantity <= 0
      ) {

        return {
          ...state,
          message: 'Enter a valid quantity',
        }

      }

      if (
        order.side === 'SELL' &&
        order.quantity > state.shares
      ) {

        return {
          ...state,
          message: 'Insufficient shares',
        }

      }

      return {
        ...state,
        playing: false,
        pending: order,
        message:
          `${order.side} order queued for next market open`,
      }

    }


    case 'ADVANCE': {

      const next: TradingState = {
        ...state,
        cursor: state.cursor + 1,
        playing:
          state.playing &&
          !action.last &&
          !action.manual,
      }

      const order = state.pending

      if (!order) return next

      next.pending = null

      const price = action.candle.open * (
        order.side === 'BUY'
          ? 1 + SLIPPAGE
          : 1 - SLIPPAGE
      )

      const value = price * order.quantity

      const fee = value * COMMISSION


      if (order.side === 'BUY') {

        const totalCost = value + fee

        if (totalCost > state.cash) {

          return {
            ...next,
            message: 'BUY rejected: insufficient funds',
          }

        }

        next.cash -= totalCost

        next.shares += order.quantity

        next.costBasis += totalCost

      } else {

        if (order.quantity > state.shares) {

          return {
            ...next,
            message: 'SELL rejected: insufficient shares',
          }

        }

        const averageCost =
          state.costBasis / state.shares

        const soldCost =
          averageCost * order.quantity

        const proceeds = value - fee

        next.cash += proceeds

        next.shares -= order.quantity

        next.costBasis -= soldCost

        next.realizedPnl += proceeds - soldCost

        if (next.shares === 0) {
          next.costBasis = 0
        }

      }


      next.history = [
        ...state.history,
        {
          ...order,
          date: action.candle.time,
          price,
          commission: fee,
        },
      ]

      next.message =
        `${order.side} executed: ` +
        `${order.quantity} shares at ${money(price)}`

      return next

    }

  }

}


// REPLAY AND TRADING SESSION

interface SessionProps {
  rows: ReplayCandle[]
  startIndex: number
  active: boolean
  onReset: () => void
}


function PaperSession({
  rows,
  startIndex,
  active,
  onReset,
}: SessionProps) {

  const [state, dispatch] = useReducer(
    tradingReducer,
    {
      cursor: startIndex,
      cash: INITIAL_CAPITAL,
      shares: 0,
      costBasis: 0,
      realizedPnl: 0,
      pending: null,
      history: [],
      message: '',
      playing: false,
    }
  )

  const [quantity, setQuantity] = useState(10)

  const [speed, setSpeed] = useState(500)

  const containerRef = useRef<HTMLDivElement>(null)

  const chartRef = useRef<IChartApi | null>(null)

  const seriesRef = useRef<
    ISeriesApi<'Candlestick'> | null
  >(null)

  const markersRef = useRef<
    ISeriesMarkersPluginApi<Time> | null
  >(null)


  const current = rows[state.cursor]

  const finished = state.cursor >= rows.length - 1

  const marketValue =
    state.shares * current.close

  const equity =
    state.cash + marketValue

  const totalPnl =
    equity - INITIAL_CAPITAL

  const unrealizedPnl =
    marketValue - state.costBasis

  const averagePrice = state.shares > 0
    ? state.costBasis / state.shares
    : 0


  // CREATE THE CHART

  useEffect(() => {

    if (!containerRef.current) return

    const chart = createChart(containerRef.current, {

      autoSize: true,

      layout: {
        background: {
          type: ColorType.Solid,
          color: '#111820',
        },
        textColor: '#94a3b8',
      },

      grid: {
        vertLines: { color: '#26313d' },
        horzLines: { color: '#26313d' },
      },

      rightPriceScale: {
        borderColor: '#26313d',
      },

      timeScale: {
        borderColor: '#26313d',
        timeVisible: false,
        rightOffset: 5,
      },

    })

    const series = chart.addSeries(
      CandlestickSeries,
      {
        upColor: '#2bb798',
        downColor: '#ef6673',
        wickUpColor: '#2bb798',
        wickDownColor: '#ef6673',
        borderVisible: false,
      }
    )

    chartRef.current = chart

    seriesRef.current = series

    markersRef.current = createSeriesMarkers(
      series,
      []
    )

    return () => {

      chart.remove()

      chartRef.current = null
      seriesRef.current = null
      markersRef.current = null

    }

  }, [])


  // UPDATE VISIBLE CANDLES AND TRADE MARKERS

  useEffect(() => {

    const historyStart = Math.max(0, startIndex - 79)

    const visible = rows.slice(
      historyStart,
      state.cursor + 1
    )

    markersRef.current?.setMarkers([])

    seriesRef.current?.setData(visible)

    const markers: SeriesMarker<Time>[] =
      state.history.map(trade => ({

        time: trade.date,

        position: trade.side === 'BUY'
          ? 'belowBar'
          : 'aboveBar',

        color: trade.side === 'BUY'
          ? '#2bb798'
          : '#ef6673',

        shape: trade.side === 'BUY'
          ? 'arrowUp'
          : 'arrowDown',

        text: `${trade.side} ${trade.quantity}`,

      }))

    markersRef.current?.setMarkers(markers)

    const index = visible.length - 1

    chartRef.current?.timeScale().setVisibleLogicalRange({
      from: index - 79,
      to: index + 5,
    })

  }, [rows, startIndex, state.cursor, state.history])


  // AUTOMATIC PLAYBACK

  useEffect(() => {

    if (!active || !state.playing || finished) return

    const timer = window.setTimeout(() => {

      dispatch({
        type: 'ADVANCE',
        candle: rows[state.cursor + 1],
        last: state.cursor + 1 === rows.length - 1,
      })

    }, speed)

    return () => window.clearTimeout(timer)

  }, [
    active,
    state.playing,
    state.cursor,
    speed,
    rows,
    finished,
  ])


  function queueOrder(side: Side) {

    if (finished) return

    dispatch({
      type: 'QUEUE',
      order: {
        side,
        quantity,
      },
    })

  }


  function nextCandle() {

    if (finished) return

    dispatch({
      type: 'ADVANCE',
      candle: rows[state.cursor + 1],
      last: state.cursor + 1 === rows.length - 1,
      manual: true,
    })

  }


  function resetSession() {

    if (
      window.confirm(
        'Reset this trading session? All virtual trades will be lost.'
      )
    ) {
      onReset()
    }

  }


  return (

    <>

      <div className="paper-portfolio">

        {[
          ['Portfolio equity', equity],
          ['Available cash', state.cash],
          ['Total P&L', totalPnl],
          ['Realized P&L', state.realizedPnl],
          ['Unrealized P&L', unrealizedPnl],
          ['Position value', marketValue],
        ].map(([label, value]) => (

          <div
            className="paper-stat"
            key={String(label)}
          >

            <span>{label}</span>

            <strong
              className={
                String(label).includes('P&L')
                  ? Number(value) >= 0
                    ? 'positive'
                    : 'negative'
                  : ''
              }
            >

              {money(Number(value))}

            </strong>

          </div>

        ))}

      </div>


      <div className="paper-layout">

        <div className="paper-chart-panel">

          <div className="replay-header">

            <div>

              <h3>{money(current.close)}</h3>

              <span>{current.time} · Daily candle</span>

            </div>

            <span>

              Session {state.cursor - startIndex + 1}
              {' / '}
              {rows.length - startIndex}

            </span>

          </div>


          <div
            ref={containerRef}
            className="paper-chart"
          />


          <div className="replay-controls">

            <button
              type="button"
              className="replay-button"
              disabled={finished}
              onClick={() =>
                dispatch({ type: 'TOGGLE_PLAY' })
              }
            >

              {state.playing
                ? <Pause size={17} />
                : <Play size={17} />}

              {state.playing ? 'Pause' : 'Play'}

            </button>


            <button
              type="button"
              className="replay-button"
              onClick={nextCandle}
              disabled={finished}
            >

              <SkipForward size={17} />

              Next candle

            </button>


            <select
              value={speed}
              onChange={event =>
                setSpeed(Number(event.target.value))
              }
            >

              <option value={1000}>1x</option>
              <option value={500}>2x</option>
              <option value={250}>4x</option>
              <option value={100}>10x</option>

            </select>


            <button
              type="button"
              className="replay-button"
              onClick={resetSession}
            >

              <RotateCcw size={17} />

              Reset

            </button>

          </div>

        </div>


        <aside className="paper-order-panel">

          <h3>Place order</h3>

          <p>Market order · Next session open</p>


          <div className="paper-position">

            <span>Shares held</span>

            <strong>{state.shares}</strong>

            <span>Average cost</span>

            <strong>

              {state.shares
                ? money(averagePrice)
                : '—'}

            </strong>

          </div>


          <label>

            Quantity

            <input
              type="number"
              min="1"
              step="1"
              value={quantity}
              onChange={event =>
                setQuantity(Number(event.target.value))
              }
            />

          </label>


          <div className="paper-order-buttons">

            <button
              type="button"
              className="paper-buy"
              disabled={finished || !!state.pending}
              onClick={() => queueOrder('BUY')}
            >

              BUY

            </button>


            <button
              type="button"
              className="paper-sell"
              disabled={
                finished ||
                !!state.pending ||
                state.shares === 0
              }
              onClick={() => queueOrder('SELL')}
            >

              SELL

            </button>

          </div>


          {state.pending && (

            <div className="paper-pending">

              <strong>Pending order</strong>

              <p>

                {state.pending.side}
                {' '}
                {state.pending.quantity} shares

              </p>

              <button
                type="button"
                className="replay-button"
                onClick={() =>
                  dispatch({ type: 'CANCEL' })
                }
              >

                Cancel order

              </button>

            </div>

          )}


          {state.message && (

            <p className="paper-message">

              {state.message}

            </p>

          )}


          {finished && (

            <p className="paper-message">

              Replay completed.
              Final equity: {money(equity)}

            </p>

          )}


          <div className="paper-costs">

            Commission: 0.10%

            <br />

            Slippage: 0.05%

            <br />

            Simulated trading only

          </div>

        </aside>

      </div>


      <div className="paper-history">

        <h3>Trade history</h3>

        {state.history.length === 0 ? (

          <p className="empty-message">

            No executions yet.

          </p>

        ) : (

          <div className="trade-table-wrapper">

            <table className="trade-table">

              <thead>

                <tr>

                  <th>Date</th>
                  <th>Side</th>
                  <th>Quantity</th>
                  <th>Fill price</th>
                  <th>Commission</th>
                  <th>Trade value</th>

                </tr>

              </thead>

              <tbody>

                {state.history.map((trade, index) => (

                  <tr key={index}>

                    <td>{trade.date}</td>

                    <td className={
                      trade.side === 'BUY'
                        ? 'positive'
                        : 'negative'
                    }>

                      {trade.side}

                    </td>

                    <td>{trade.quantity}</td>

                    <td>{money(trade.price)}</td>

                    <td>{money(trade.commission)}</td>

                    <td>

                      {money(
                        trade.price * trade.quantity
                      )}

                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

        )}

      </div>

    </>

  )

}


// SESSION SETUP

interface PaperTradingProps {
  candles: Candle[]
  active: boolean
}


export default function PaperTrading({
  candles,
  active,
}: PaperTradingProps) {

  const rows = useMemo(() => {

    const converted = candles.map(candle => ({
      time: marketDate(candle.timestamp),
      open: candle.open,
      high: candle.high,
      low: candle.low,
      close: candle.close,
    }))

    return Array.from(
      new Map(
        converted.map(row => [row.time, row])
      ).values()
    ).sort((a, b) =>
      a.time.localeCompare(b.time)
    )

  }, [candles])


  const [date, setDate] = useState(
    () => rows[Math.max(0, rows.length - 250)]?.time
      ?? ''
  )

  const [startIndex, setStartIndex] =
    useState<number | null>(null)


  const selectedIndex = rows.findIndex(
    row => row.time >= date
  )


  if (rows.length < 2) {

    return (

      <p className="empty-message">

        Insufficient candles for paper trading.

      </p>

    )

  }


  return (

    <section className="paper-trading">

      {startIndex === null ? (

        <div className="paper-setup">

          <h3>Start a trading session</h3>

          <p>

            Practice trading on historical market data
            without risking real money.

          </p>

          <div className="paper-setup-capital">

            <span>Starting virtual capital</span>

            <strong>{money(INITIAL_CAPITAL)}</strong>

          </div>


          <label>

            Replay starting date

            <input
              type="date"
              min={rows[0].time}
              max={rows[rows.length - 2].time}
              value={date}
              onChange={event =>
                setDate(event.target.value)
              }
            />

          </label>


          <button
            type="button"
            className="run-button"
            disabled={
              !date ||
              selectedIndex < 0 ||
              selectedIndex >= rows.length - 1
            }
            onClick={() =>
              setStartIndex(selectedIndex)
            }
          >

            <Play size={18} />

            Start trading

          </button>

        </div>

      ) : (

        <PaperSession
          rows={rows}
          startIndex={startIndex}
          active={active}
          onReset={() => setStartIndex(null)}
        />

      )}

    </section>

  )

}