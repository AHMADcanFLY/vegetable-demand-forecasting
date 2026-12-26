import { findMistake, isUnusual } from '../logic/checkStock.js'
import VegetableIcon from './VegetableIcon.jsx'

export default function StockCard({ vegetable, typed, onChange, isConfirmed, onConfirm }) {
  const { code, name, hint, item, result } = vegetable
  const id = `stock-${code}`

  const title = (
    <>
      {name} {hint && <span className="hint">({hint})</span>}
    </>
  )

  if (!result) {
    return (
      <li className="stock-card off">
        <VegetableIcon name={name} size={54} />
        <div className="stock-text">
          <strong>{title}</strong>
          <span className="row-info">Not on sale in the last 3 days</span>
        </div>
        <strong>Nothing to enter</strong>
      </li>
    )
  }

  const mistake = findMistake(typed)
  const sellTomorrow = Math.round(item.next_days[0].forecast_kg)
  const unusual = !isConfirmed && isUnusual(typed, sellTomorrow)
  const soldToday = item.history.at(-1).sold_kg
  const kg = mistake ? 0 : Number(typed)

  return (
    <li className="stock-card">
      <VegetableIcon name={name} size={54} />
      <div className="stock-text">
        <label htmlFor={id}>{title}</label>
        <span className="row-info">
          {soldToday === null ? 'Not sold today' : `Sold today: ${Math.round(soldToday)} kg`}
        </span>
      </div>
      <div className="stepper">
        <button type="button" aria-label={`${name}, 1 kg less`} onClick={() => onChange(String(Math.max(kg - 1, 0)))}>
          −
        </button>
        <input
          id={id}
          inputMode="numeric"
          autoComplete="off"
          placeholder="0"
          value={typed}
          onChange={(event) => onChange(event.target.value)}
          aria-invalid={mistake ? 'true' : undefined}
          aria-describedby={mistake || unusual ? `${id}-message` : undefined}
        />
        <button type="button" aria-label={`${name}, 1 kg more`} onClick={() => onChange(String(kg + 1))}>
          +
        </button>
      </div>

      {mistake && (
        <p className="stock-message mistake" id={`${id}-message`} role="alert">
          {mistake}
        </p>
      )}
      {unusual && (
        <div className="stock-message unusual" id={`${id}-message`} role="alert">
          <span>
            {kg} kg is a lot. You should sell about {sellTomorrow} kg tomorrow.
          </span>
          <button type="button" onClick={onConfirm}>
            {kg} is right
          </button>
        </div>
      )}
    </li>
  )
}
