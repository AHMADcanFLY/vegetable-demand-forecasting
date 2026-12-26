import { useAppData } from '../logic/AppData.jsx'

export default function DayButtons() {
  const { buyDays, setBuyDays } = useAppData()

  return (
    <div className="day-buttons">
      <span id="buying-for">Buying for</span>
      <div role="group" aria-labelledby="buying-for">
        {[1, 2, 3].map((n) => (
          <button key={n} type="button" aria-pressed={n === buyDays} onClick={() => setBuyDays(n)}>
            {n} {n === 1 ? 'day' : 'days'}
          </button>
        ))}
      </div>
    </div>
  )
}
