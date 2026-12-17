import { useEffect, useRef, useState } from 'react'

import {
  createChart,
  CandlestickSeries,
  HistogramSeries,
  LineSeries,
  ColorType,
} from 'lightweight-charts'

import type {
  IChartApi,
  ISeriesApi,
} from 'lightweight-charts'


export interface Candle {
  timestamp: string
  symbol: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}


type ChartRange =
  '1M' | '3M' | '6M' | '1Y' | '5Y' | 'All'


const ranges: ChartRange[] = [
  '1M', '3M', '6M', '1Y', '5Y', 'All'
]


function sessionDate(timestamp: string) {

  return new Date(
    new Date(timestamp.replace(' ', 'T')).getTime()
    + 19800000
  ).toISOString().slice(0, 10)

}


function calculateEMA(
  candles: Candle[],
  period: number
) {

  const multiplier = 2 / (period + 1)

  let ema = candles[0]?.close ?? 0

  return candles.flatMap((candle, index) => {

    ema = candle.close * multiplier
      + ema * (1 - multiplier)

    if (index < period - 1) return []

    return [{
      time: sessionDate(candle.timestamp),
      value: ema,
    }]

  })

}


function format(value: number) {

  return value.toLocaleString('en-IN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })

}


function signed(value: number) {

  return `${value > 0 ? '+' : ''}${format(value)}`

}


export default function MarketChart({
  candles,
}: {
  candles: Candle[]
}) {

  const container = useRef<HTMLDivElement>(null)

  const chartRef = useRef<IChartApi | null>(null)

  const ema20Ref =
    useRef<ISeriesApi<'Line'> | null>(null)

  const ema50Ref =
    useRef<ISeriesApi<'Line'> | null>(null)

  const [range, setRange] =
    useState<ChartRange>('6M')

  const [showEMA, setShowEMA] = useState(true)

  const [hovered, setHovered] =
    useState<Candle | null>(null)


  useEffect(() => {

    if (!container.current || candles.length === 0) {
      return
    }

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
        scaleMargins: {
          top: 0.1,
          bottom: 0.24,
        },
      },

      timeScale: {
        borderColor: '#26313d',
      },

    })

    chartRef.current = chart


    // CANDLESTICK SERIES

    const priceSeries = chart.addSeries(
      CandlestickSeries,
      {
        upColor: '#2bb798',
        downColor: '#ef6673',
        borderVisible: false,
        wickUpColor: '#2bb798',
        wickDownColor: '#ef6673',
      }
    )

    priceSeries.setData(
      candles.map(candle => ({

        time: sessionDate(candle.timestamp),

        open: candle.open,
        high: candle.high,
        low: candle.low,
        close: candle.close,

      }))
    )


    // VOLUME SERIES

    const volumeSeries = chart.addSeries(
      HistogramSeries,
      {
        priceFormat: {
          type: 'volume',
        },
        priceScaleId: '',
        priceLineVisible: false,
        lastValueVisible: false,
      }
    )

    volumeSeries.priceScale().applyOptions({
      scaleMargins: {
        top: 0.8,
        bottom: 0,
      },
    })

    volumeSeries.setData(
      candles.map(candle => ({

        time: sessionDate(candle.timestamp),

        value: candle.volume,

        color: candle.close >= candle.open
          ? '#2bb79855'
          : '#ef667355',

      }))
    )


    // EMA 20

    const ema20 = chart.addSeries(LineSeries, {

      color: '#f3b65b',

      lineWidth: 2,

      priceLineVisible: false,

      lastValueVisible: false,

      crosshairMarkerVisible: false,

    })

    ema20.setData(calculateEMA(candles, 20))

    ema20Ref.current = ema20


    // EMA 50

    const ema50 = chart.addSeries(LineSeries, {

      color: '#6d9bff',

      lineWidth: 2,

      priceLineVisible: false,

      lastValueVisible: false,

      crosshairMarkerVisible: false,

    })

    ema50.setData(calculateEMA(candles, 50))

    ema50Ref.current = ema50


    // CROSSHAIR AND CANDLE LOOKUP

    const candleMap = new Map(
      candles.map(candle => [

        sessionDate(candle.timestamp),

        candle,

      ])
    )

    chart.subscribeCrosshairMove(param => {

      const bar = param.seriesData.get(priceSeries)

      if (!bar || !param.time) {

        setHovered(null)

        return

      }

      const time = typeof param.time === 'string'
        ? param.time
        : typeof param.time === 'object'
          ? `${param.time.year}-${String(
              param.time.month
            ).padStart(2, '0')}-${String(
              param.time.day
            ).padStart(2, '0')}`
          : new Date(param.time * 1000)
              .toISOString().slice(0, 10)

      setHovered(candleMap.get(time) ?? null)

    })


    return () => {

      chart.remove()

      chartRef.current = null

      ema20Ref.current = null

      ema50Ref.current = null

    }

  }, [candles])


  // VISIBLE DATE RANGE

  useEffect(() => {

    const chart = chartRef.current

    if (!chart || candles.length === 0) return

    if (range === 'All') {

      chart.timeScale().fitContent()

      return

    }

    const end = sessionDate(
      candles[candles.length - 1].timestamp
    )

    const start = new Date(`${end}T00:00:00Z`)

    const months = {

      '1M': 1,
      '3M': 3,
      '6M': 6,
      '1Y': 12,
      '5Y': 60,

    }[range]

    const day = start.getUTCDate()

    start.setUTCDate(1)

    start.setUTCMonth(
      start.getUTCMonth() - months
    )

    const lastDay = new Date(Date.UTC(
      start.getUTCFullYear(),
      start.getUTCMonth() + 1,
      0,
    )).getUTCDate()

    start.setUTCDate(Math.min(day, lastDay))

    chart.timeScale().setVisibleRange({

      from: start.toISOString().slice(0, 10),

      to: end,

    })

  }, [range, candles])


  // TOGGLE INDICATORS

  useEffect(() => {

    ema20Ref.current?.applyOptions({
      visible: showEMA,
    })

    ema50Ref.current?.applyOptions({
      visible: showEMA,
    })

  }, [showEMA, candles])


  // ACTIVE AND PREVIOUS CANDLE

  const hoveredIndex = hovered
    ? candles.findIndex(
        candle => candle.timestamp === hovered.timestamp
      )
    : -1

  const activeIndex = hoveredIndex >= 0
    ? hoveredIndex
    : candles.length - 1

  const activeCandle = candles[activeIndex]

  const previousCandle = activeIndex > 0
    ? candles[activeIndex - 1]
    : null


  // DAILY PRICE CHANGE

  const dailyChange =
    activeCandle && previousCandle
      ? activeCandle.close - previousCandle.close
      : null

  const dailyChangePercent =
    dailyChange !== null &&
    previousCandle &&
    previousCandle.close !== 0

      ? dailyChange / previousCandle.close * 100

      : null


  // INTRADAY PRICE CHANGE

  const intradayChangePercent =
    activeCandle && activeCandle.open !== 0

      ? (
          (activeCandle.close - activeCandle.open)
          / activeCandle.open
        ) * 100

      : null


  // CANDLE RANGE

  const candleRange = activeCandle

    ? activeCandle.high - activeCandle.low

    : 0


  return (

    <div>

      <div className="chart-controls">

        <span className="candle-interval">

          1D · Daily

        </span>


        <div className="range-buttons">

          {ranges.map(item => (

            <button
              key={item}
              type="button"
              className={
                range === item ? 'active' : ''
              }
              onClick={() => setRange(item)}
              aria-pressed={range === item}
            >

              {item}

            </button>

          ))}

        </div>


        <button
          type="button"
          className={`indicator-button ${
            showEMA ? 'active' : ''
          }`}
          onClick={() => setShowEMA(!showEMA)}
          aria-pressed={showEMA}
        >

          Indicators: {showEMA ? 'On' : 'Off'}

        </button>

      </div>


      {activeCandle && (

        <>

          <div className="ohlc-bar">

            <span className="ohlc-date">

              {sessionDate(activeCandle.timestamp)}

            </span>


            <span>

              O <b>{format(activeCandle.open)}</b>

            </span>


            <span>

              H <b>{format(activeCandle.high)}</b>

            </span>


            <span>

              L <b>{format(activeCandle.low)}</b>

            </span>


            <span>

              C <b>{format(activeCandle.close)}</b>

            </span>


            <span>

              Vol <b>

                {activeCandle.volume.toLocaleString('en-IN')}

              </b>

            </span>

          </div>


          <div className="candle-statistics">

            <div className="candle-stat">

              <span>Daily change</span>

              <strong className={
                dailyChange === null
                  ? ''
                  : dailyChange >= 0
                    ? 'positive'
                    : 'negative'
              }>

                {dailyChange !== null &&
                 dailyChangePercent !== null

                  ? `${signed(dailyChange)} (${signed(
                      dailyChangePercent
                    )}%)`

                  : 'N/A'}

              </strong>

            </div>


            <div className="candle-stat">

              <span>Open to close</span>

              <strong className={
                intradayChangePercent === null
                  ? ''
                  : intradayChangePercent >= 0
                    ? 'positive'
                    : 'negative'
              }>

                {intradayChangePercent !== null

                  ? `${signed(intradayChangePercent)}%`

                  : 'N/A'}

              </strong>

            </div>


            <div className="candle-stat">

              <span>Day's range</span>

              <strong>

                ₹{format(candleRange)}

              </strong>

            </div>

          </div>

        </>

      )}


      {showEMA && (

        <div className="indicator-legend">

          <span className="ema20-label">

            ● EMA 20

          </span>

          <span className="ema50-label">

            ● EMA 50

          </span>

        </div>

      )}


      <div
        className="chart-container"
        ref={container}
      />

    </div>

  )

}