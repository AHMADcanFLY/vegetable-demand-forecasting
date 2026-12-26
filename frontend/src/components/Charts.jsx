import './Charts.css'

// Our own simple charts, made with plain boxes. The numbers are real text, so a screen reader reads them.

// Standing bars. A row is { name, value, label, isMain }. value null leaves a gap.
export function ColumnChart({ rows, className = '' }) {
  const highest = Math.max(...rows.map((row) => row.value ?? 0))
  return (
    <ul className={`column-chart ${className}`}>
      {rows.map((row, i) => (
        <li key={i} className={row.isMain ? 'main-bar' : undefined}>
          {/* The number and the bar share one box, and only the bar's height changes */}
          <span className="bar-room">
            <span>{row.label}</span>
            <span className="bar-tall" style={{ '--share': (row.value ?? 0) / highest }} />
          </span>
          <span className="bar-name">{row.name}</span>
        </li>
      ))}
    </ul>
  )
}

// Lying bars, better for long names
export function BarChart({ rows, nameWidth }) {
  const highest = Math.max(...rows.map((row) => row.value))
  return (
    <ul className="bar-chart" style={{ '--name-width': `${nameWidth}px` }}>
      {rows.map((row) => (
        <li key={row.name} className={row.isMain ? 'main-bar' : undefined}>
          <span className="bar-name">{row.name}</span>
          {/* Every bar leaves the same room for its number, so the lengths stay fair */}
          <span className="bar-space">
            <span className="bar" style={{ '--share': row.value / highest }} />
            <strong>{row.label}</strong>
          </span>
        </li>
      ))}
    </ul>
  )
}

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

// One row for each vegetable, one box for each month. Each row has its own darkest box.
export function MonthMap({ rows }) {
  const best = rows.map((row) => MONTHS[row.values.indexOf(Math.max(...row.values))])
  const description = rows.map((row, i) => `${row.name} ${best[i]}`).join(', ')

  return (
    <div className="month-map" role="img" aria-label={`Best month: ${description}`}>
      {rows.map((row, i) => (
        <div key={row.name} className="month-row">
          <span className="bar-name">{row.name}</span>
          {row.values.map((value, month) => (
            <div
              key={month}
              className={value === null ? 'month none' : 'month'}
              style={value === null ? undefined : { '--dark': `${(value / Math.max(...row.values)) * 100}%` }}
            />
          ))}
          <strong>{best[i]}</strong>
        </div>
      ))}
      <div className="month-row month-names">
        <span className="bar-name" />
        {MONTHS.map((month) => (
          <span key={month}>{month[0]}</span>
        ))}
        <span className="best">Best</span>
      </div>
    </div>
  )
}

// Two lines: what was really sold, and our forecast
export function LineChart({ points, highest, description, marks }) {
  const x = (i) => (i / (points.length - 1)) * 100
  const y = (kg) => 100 - (kg / highest) * 100
  const line = (name) => points.map((point, i) => `${x(i)},${y(point[name])}`).join(' ')
  const steps = [0, 1, 2, 3].map((n) => (highest / 3) * n)

  return (
    <div>
      <div className="line-names">
        <span className="sold-line">Really sold</span>
        <span className="forecast-line">Our forecast</span>
      </div>
      <div className="line-chart" role="img" aria-label={description}>
        {steps.map((kg) => (
          <span key={kg} className="kg-line" style={{ top: `${y(kg)}%` }}>
            {kg}
          </span>
        ))}
        {/* The drawing stretches with the page, and the text stays outside it so it keeps its size */}
        <svg viewBox="0 0 100 100" preserveAspectRatio="none">
          <polyline className="sold" points={line('sold_kg')} />
          <polyline className="forecast" points={line('forecast_kg')} />
        </svg>
        {marks.map((i) => (
          <span key={i} className="day-mark" style={{ left: `${x(i)}%` }}>
            {i + 1}
          </span>
        ))}
      </div>
    </div>
  )
}
