import { useAppData } from '../logic/AppData.jsx'
import { showDate } from '../logic/dates.js'

// The data ends in June 2023, so the user chooses which day counts as today
export default function DayPicker() {
  const { days, day, setToday } = useAppData()
  if (!day) return null

  return (
    <div className="day-picker">
      <label htmlFor="day">
        Demo<span className="long-name">, today is</span>
      </label>
      <div className="select-box">
        <select id="day" value={day.today} onChange={(event) => setToday(event.target.value)}>
          {days.map((d) => (
            <option key={d.today} value={d.today}>
              {showDate(d.today)}
            </option>
          ))}
        </select>
        <span className="select-arrow" aria-hidden="true">
          <svg viewBox="0 0 16 10" width="16" height="10">
            <path d="M2 2l6 6 6-6" />
          </svg>
        </span>
      </div>
    </div>
  )
}
