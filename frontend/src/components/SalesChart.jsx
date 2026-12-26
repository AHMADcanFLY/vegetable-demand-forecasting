import { weekday } from '../logic/dates.js'

// The last 14 days in purple, then the forecast in yellow. A day with no sales stays empty.
export default function SalesChart({ item, buyDays }) {
  const forecast = item.next_days.slice(0, buyDays)
  const bars = [
    ...item.history.map((d) => ({ date: d.date, kg: d.sold_kg })),
    ...forecast.map((d) => ({ date: d.date, kg: d.forecast_kg, isForecast: true })),
  ]
  const highest = Math.max(...bars.map((bar) => bar.kg ?? 0))
  const hasEmptyDays = bars.some((bar) => bar.kg === null)
  // Small sales need one decimal, or 0.6 and 1.2 kg would both show as 1
  const showKg = (bar) =>
    highest < 5 || (bar.isForecast && buyDays > 1) ? bar.kg.toFixed(1) : Math.round(bar.kg)

  const summary = bars
    .map((bar) => {
      const when = `${bar.isForecast ? 'forecast ' : ''}${weekday(bar.date)}`
      return bar.kg === null ? `${when} no sales` : `${when} ${showKg(bar)} kg`
    })
    .join(', ')

  return (
    <section className="chart-box">
      <h3>Sold in the last 14 days, and the forecast in yellow (kg)</h3>
      <div className="chart" role="img" aria-label={summary}>
        {bars.map((bar) => (
          <div
            key={bar.date}
            className={`chart-day${bar.isForecast ? ' forecast' : ''}${bar.kg === highest ? ' highest' : ''}`}
          >
            <div className="chart-space" style={{ flexGrow: 1 - (bar.kg ?? 0) / highest }} />
            <div className="chart-kg">{bar.kg === null ? '' : showKg(bar)}</div>
            <div className="chart-bar" style={{ flexGrow: (bar.kg ?? 0) / highest }} />
            <div>{weekday(bar.date).slice(0, 2)}</div>
          </div>
        ))}
      </div>
      {hasEmptyDays && <p className="small">Empty days: it was not on sale.</p>}
    </section>
  )
}
