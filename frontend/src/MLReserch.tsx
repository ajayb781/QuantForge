import { useEffect, useRef, useState } from 'react'

import {
  createChart,
  LineSeries,
  ColorType,
} from 'lightweight-charts'


interface Prediction {
  timestamp: string
  symbol: string
  probability_outperformance: number
  prediction_horizon: number
  model: string
  version: string
  status: string
}


interface ModelInfo {
  model_name: string
  version: string
  features: string[]
  target_type: string
  benchmark: string
  prediction_horizon: number
  training_symbols: string[]
  training_start: string
  training_end: string
  test_start: string
  test_end: string
  baseline_accuracy: number
  status: string

  test_metrics: {
    accuracy: number
    precision: number
    recall: number
    f1_score: number
    roc_auc: number
    confusion_matrix: number[][]
  }
}


interface PredictionHistory {
  total_predictions: number

  predictions: {
    timestamp: string
    probability_outperformance: number
  }[]
}


function marketDate(timestamp: string) {

  return new Date(
    new Date(timestamp.replace(' ', 'T')).getTime()
    + 19800000
  ).toISOString().slice(0, 10)

}


async function fetchJson<T>(
  url: string,
  signal: AbortSignal
): Promise<T> {

  const response = await fetch(url, { signal })

  if (!response.ok) {

    throw new Error(
      `Request failed: ${response.status}`
    )

  }

  return response.json()

}


export default function MLResearch({
  symbol,
}: {
  symbol: string
}) {

  const [prediction, setPrediction] =
    useState<Prediction | null>(null)

  const [model, setModel] =
    useState<ModelInfo | null>(null)

  const [history, setHistory] =
    useState<PredictionHistory | null>(null)

  const [errors, setErrors] =
    useState<string[]>([])

  const [loading, setLoading] = useState(true)

  const chartRef = useRef<HTMLDivElement>(null)


  useEffect(() => {

    const controller = new AbortController()

    const encodedSymbol = encodeURIComponent(symbol)

    async function loadResearch() {

      const results = await Promise.allSettled([

        fetchJson<Prediction>(
          `/api/ml/predict/${encodedSymbol}`,
          controller.signal
        ),

        fetchJson<ModelInfo>(
          '/api/ml/model',
          controller.signal
        ),

        fetchJson<PredictionHistory>(
          `/api/ml/history/${encodedSymbol}`,
          controller.signal
        ),

      ])

      if (controller.signal.aborted) return

      const failures: string[] = []

      const [predictionResult, modelResult, historyResult]
        = results

      if (predictionResult.status === 'fulfilled') {

        setPrediction(predictionResult.value)

      } else {

        failures.push(
          'Latest prediction is unavailable for this stock.'
        )

      }

      if (modelResult.status === 'fulfilled') {

        setModel(modelResult.value)

      } else {

        failures.push('Model metadata is unavailable.')

      }

      if (historyResult.status === 'fulfilled') {

        setHistory(historyResult.value)

      } else {

        failures.push('Prediction history is unavailable.')

      }

      setErrors(failures)

      setLoading(false)

    }

    loadResearch()

    return () => controller.abort()

  }, [symbol])


  useEffect(() => {

    if (
      !chartRef.current ||
      !history ||
      history.predictions.length === 0
    ) return

    const chart = createChart(chartRef.current, {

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
      },

    })


    const series = chart.addSeries(LineSeries, {

      color: '#6d9bff',

      lineWidth: 2,

      priceFormat: {
        type: 'price',
        precision: 2,
        minMove: 0.01,
      },

    })


    const values = history.predictions.map(row => ({

      time: marketDate(row.timestamp),

      value: row.probability_outperformance * 100,

    }))


    const unique = Array.from(
      new Map(
        values.map(row => [row.time, row])
      ).values()
    ).sort((a, b) =>
      a.time.localeCompare(b.time)
    )


    series.setData(unique)

    series.createPriceLine({
      price: 50,
      color: '#94a3b8',
      lineWidth: 1,
      axisLabelVisible: true,
      title: '50%',
    })

    chart.timeScale().fitContent()

    return () => chart.remove()

  }, [history])


  if (loading) {

    return (

      <section className="research-card">

        <p className="loading">

          Loading model research...

        </p>

      </section>

    )

  }


  const probability = prediction
    ? prediction.probability_outperformance * 100
    : null


  return (

    <section className="research-page">

      <div className="research-notice">

        Experimental research model. Predictions estimate
        five-session outperformance relative to Nifty,
        not the probability of a positive absolute return.
        Our testing has not established a reliable trading edge.

      </div>


      {errors.map(error => (

        <p key={error} className="error-message">

          {error}

        </p>

      ))}


      <div className="research-grid">

        <div className="research-card">

          <h3>Latest prediction</h3>

          <p className="research-muted">{symbol}</p>


          {probability !== null && prediction ? (

            <>

              <div className="prediction-value">

                {probability.toFixed(2)}%

              </div>

              <p className="research-muted">

                Estimated probability of outperforming Nifty

              </p>


              <div className="prediction-track">

                <div
                  className="prediction-fill"
                  style={{
                    width: `${Math.max(
                      0,
                      Math.min(100, probability)
                    )}%`,
                  }}
                />

                <div className="prediction-midpoint" />

              </div>


              <div className="prediction-labels">

                <span>0%</span>
                <span>50%</span>
                <span>100%</span>

              </div>


              <div className="research-details">

                <span>Prediction horizon</span>

                <strong>

                  {prediction.prediction_horizon} sessions

                </strong>

                <span>Prediction date</span>

                <strong>

                  {marketDate(prediction.timestamp)}

                </strong>

                <span>Model</span>

                <strong>{prediction.model}</strong>

                <span>Version</span>

                <strong>{prediction.version}</strong>

              </div>

            </>

          ) : (

            <p className="empty-message">

              No prediction is available.

            </p>

          )}

        </div>


        {model && (

          <div className="research-card">

            <h3>Model information</h3>

            <div className="research-details">

              <span>Architecture</span>
              <strong>{model.model_name}</strong>

              <span>Version</span>
              <strong>{model.version}</strong>

              <span>Status</span>
              <strong>{model.status}</strong>

              <span>Training stocks</span>
              <strong>{model.training_symbols.length}</strong>

              <span>Input features</span>
              <strong>{model.features.length}</strong>

              <span>Benchmark</span>
              <strong>Nifty 50</strong>

              <span>Training start</span>
              <strong>{model.training_start.slice(0, 10)}</strong>

              <span>Training end</span>
              <strong>{model.training_end.slice(0, 10)}</strong>

            </div>

          </div>

        )}

      </div>


      {model && (

        <div className="research-card">

          <h3>Out-of-sample model evaluation</h3>

          <p className="research-muted">

            {model.test_start.slice(0, 10)}
            {' — '}
            {model.test_end.slice(0, 10)}

          </p>


          <div className="results-grid">

            {[
              [
                'Accuracy',
                `${(model.test_metrics.accuracy * 100).toFixed(2)}%`,
              ],
              [
                'Baseline accuracy',
                `${(model.baseline_accuracy * 100).toFixed(2)}%`,
              ],
              [
                'ROC-AUC',
                model.test_metrics.roc_auc.toFixed(4),
              ],
              [
                'Precision',
                `${(model.test_metrics.precision * 100).toFixed(2)}%`,
              ],
              [
                'Recall',
                `${(model.test_metrics.recall * 100).toFixed(2)}%`,
              ],
              [
                'F1 score',
                model.test_metrics.f1_score.toFixed(4),
              ],
            ].map(([label, value]) => (

              <div
                className="result-item"
                key={label}
              >

                <span>{label}</span>

                <strong>{value}</strong>

              </div>

            ))}

          </div>


          <h3 className="confusion-heading">

            Confusion matrix

          </h3>


          <div className="trade-table-wrapper">

            <table className="trade-table">

              <thead>

                <tr>

                  <th>Actual / Predicted</th>
                  <th>Underperform</th>
                  <th>Outperform</th>

                </tr>

              </thead>

              <tbody>

                <tr>

                  <th>Underperform</th>

                  <td>

                    {model.test_metrics.confusion_matrix[0][0]}

                  </td>

                  <td>

                    {model.test_metrics.confusion_matrix[0][1]}

                  </td>

                </tr>

                <tr>

                  <th>Outperform</th>

                  <td>

                    {model.test_metrics.confusion_matrix[1][0]}

                  </td>

                  <td>

                    {model.test_metrics.confusion_matrix[1][1]}

                  </td>

                </tr>

              </tbody>

            </table>

          </div>

        </div>

      )}


      <div className="research-card">

        <h3>Historical ML predictions</h3>

        <p className="research-muted">

          {history?.total_predictions ?? 0} model predictions

        </p>

        {history && history.predictions.length > 0 ? (

          <div
            className="research-chart"
            ref={chartRef}
          />

        ) : (

          <p className="empty-message">

            No prediction history available.

          </p>

        )}

      </div>


      {model && (

        <div className="research-card">

          <h3>Model features</h3>

          <div className="feature-grid">

            {model.features.map(feature => (

              <span
                className="feature-tag"
                key={feature}
              >

                {feature.replaceAll('_', ' ')}

              </span>

            ))}

          </div>


          <h3 className="confusion-heading">

            Training universe

          </h3>

          <div className="feature-grid">

            {model.training_symbols.map(stock => (

              <span
                className="feature-tag"
                key={stock}
              >

                {stock}

              </span>

            ))}

          </div>

        </div>

      )}

    </section>

  )

}