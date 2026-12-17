import { useEffect, useMemo, useRef, useState } from 'react'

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

interface Trade {
  timestamp: string
  side: string
}

interface ReplayProps {
  candles: Candle[]
  trades?: Trade[]
  startDate?: string
  endDate?: string
}

function marketDate(timestamp: string) {

  const date = new Date(timestamp.replace(' ', 'T'))

  return new Date(
    date.getTime() + 19800000
  ).toISOString().slice(0, 10)

}

export default function MarketReplay({
  candles,
  trades = [],
  startDate,
  endDate,
}: ReplayProps) {

  const containerRef = useRef<HTMLDivElement>(null)

  const chartRef = useRef<IChartApi | null>(null)

  const seriesRef = useRef<
    ISeriesApi<'Candlestick'> | null
  >(null)

  const markersRef = useRef<
    ISeriesMarkersPluginApi<Time> | null
  >(null)

  const [cursor, setCursor] = useState(0)

  const [playing, setPlaying] = useState(false)

  const [speed, setSpeed] = useState(500)

  const replayCandles = useMemo(() => {

    const rows = candles.map(candle => ({
      time: marketDate(candle.timestamp),
      open: candle.open,
      high: candle.high,
      low: candle.low,
      close: candle.close,
    }))

    const unique = Array.from(
      new Map(
        rows.map(row => [row.time, row])
      ).values()
    )

    return unique
      .filter(row => {

        if (startDate &&
            row.time < marketDate(startDate)) {
          return false
        }

        if (endDate &&
            row.time > marketDate(endDate)) {
          return false
        }

        return true

      })
      .sort((a, b) => a.time.localeCompare(b.time))

  }, [candles, startDate, endDate])

  const lastIndex = replayCandles.length - 1

  const currentIndex = Math.min(cursor, lastIndex)

  const currentCandle = replayCandles[currentIndex]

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

    const markers = createSeriesMarkers(series, [])

    chartRef.current = chart
    seriesRef.current = series
    markersRef.current = markers

    return () => {

      chart.remove()

      chartRef.current = null
      seriesRef.current = null
      markersRef.current = null

    }

  }, [])

  useEffect(() => {

    if (!seriesRef.current || !currentCandle) return

    const visibleCandles = replayCandles.slice(
      0,
      currentIndex + 1
    )

    markersRef.current?.setMarkers([])

    seriesRef.current.setData(visibleCandles)

    const visibleDates = new Set(
      visibleCandles.map(candle => candle.time)
    )

    const markers: SeriesMarker<Time>[] = trades
      .filter(trade =>
        visibleDates.has(marketDate(trade.timestamp))
      )
      .map(trade => {

        const isBuy = trade.side === 'BUY'

        return {
          time: marketDate(trade.timestamp),
          position: isBuy ? 'belowBar' : 'aboveBar',
          color: isBuy ? '#2bb798' : '#ef6673',
          shape: isBuy ? 'arrowUp' : 'arrowDown',
          text: trade.side,
        }

      })

    markers.sort((a, b) =>
      String(a.time).localeCompare(String(b.time))
    )

    markersRef.current?.setMarkers(markers)

    chartRef.current?.timeScale().setVisibleLogicalRange({
      from: currentIndex - 79,
      to: currentIndex + 5,
    })

  }, [currentIndex, currentCandle, replayCandles, trades])

  useEffect(() => {

    if (!playing || currentIndex >= lastIndex) return

    const timer = window.setTimeout(() => {

      const next = currentIndex + 1

      setCursor(next)

      if (next >= lastIndex) {
        setPlaying(false)
      }

    }, speed)

    return () => window.clearTimeout(timer)

  }, [playing, speed, currentIndex, lastIndex])

  function resetReplay() {

    setPlaying(false)
    setCursor(0)

  }

  function nextCandle() {

    setPlaying(false)

    setCursor(previous =>
      Math.min(previous + 1, lastIndex)
    )

  }

  return (

    <section className="replay-panel">

      <div className="replay-header">

        <div>

          <h3>Market replay</h3>

          <span>
            {currentCandle
              ? currentCandle.time
              : 'No candles available'}
          </span>

        </div>

        <div className="replay-price">

          {currentCandle && (
            <strong>
              ₹{currentCandle.close.toFixed(2)}
            </strong>
          )}

        </div>

      </div>

      <div
        ref={containerRef}
        className="replay-chart"
      />

      <div className="replay-controls">

        <button
          type="button"
          onClick={() => setPlaying(!playing)}
          disabled={currentIndex >= lastIndex}
          className="replay-button"
        >

          {playing
            ? <Pause size={17} />
            : <Play size={17} />}

          {playing ? 'Pause' : 'Play'}

        </button>

        <button
          type="button"
          onClick={nextCandle}
          disabled={currentIndex >= lastIndex}
          className="replay-button"
        >

          <SkipForward size={17} />

          Next candle

        </button>

        <button
          type="button"
          onClick={resetReplay}
          className="replay-button"
        >

          <RotateCcw size={17} />

          Reset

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

        <span className="replay-progress">

          {replayCandles.length
            ? currentIndex + 1
            : 0}

          {' / '}

          {replayCandles.length} sessions

        </span>

      </div>

    </section>

  )

}