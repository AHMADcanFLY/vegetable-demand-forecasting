import { createContext, useContext, useEffect, useState } from 'react'
import { workOutDay } from './order.js'
import { load, save } from './storage.js'

const AppData = createContext(null)

// Any page can call useAppData() to get the forecasts, the stock and the orders
export const useAppData = () => useContext(AppData)

export function AppDataProvider({ children }) {
  const [days, setDays] = useState([])
  const [status, setStatus] = useState('loading') // loading, ready or failed
  const [today, setToday] = useState(() => load('today', '2023-06-16'))
  const [buyDays, setBuyDays] = useState(() => load('buyDays', 1))
  // Each demo day keeps its own stock: { '2023-06-16': { kg: { code: 6 }, time: '21:05' } }
  const [allStock, setAllStock] = useState(() => load('stock', {}))

  // Own amounts, kept for each demo day and number of days: { '2023-06-16, 1 day': { code: 21 } }
  const [allChanges, setAllChanges] = useState(() => load('changes', {}))

  // Read the forecasts once, when the app opens
  useEffect(() => {
    fetch('./forecasts.json')
      .then((answer) => {
        if (!answer.ok) throw new Error('forecasts.json not found')
        return answer.json()
      })
      .then((file) => {
        setDays(file.days)
        setStatus('ready')
      })
      .catch(() => setStatus('failed'))
  }, [])

  // Remember the choices after a refresh
  useEffect(() => save('today', today), [today])
  useEffect(() => save('buyDays', buyDays), [buyDays])
  useEffect(() => save('stock', allStock), [allStock])
  useEffect(() => save('changes', allChanges), [allChanges])

  const day = days.find((d) => d.today === today) ?? days[0]
  const stock = day && allStock[day.today]
  const changesKey = day && `${day.today}, ${buyDays} day`
  const changes = allChanges[changesKey] ?? {}
  // Worked out again every time the day, the stock, the number of days or an own amount changes
  const vegetables = day ? workOutDay(day, buyDays, stock?.kg, changes) : []

  function saveStock(kg) {
    const time = new Date().toTimeString().slice(0, 5)
    setAllStock({ ...allStock, [day.today]: { kg, time } })
  }

  // kg is the shopkeeper's own amount. undefined goes back to our suggestion.
  function saveAmount(code, kg) {
    setAllChanges({ ...allChanges, [changesKey]: { ...changes, [code]: kg } })
  }

  const value = { status, days, day, setToday, buyDays, setBuyDays, stock, saveStock, vegetables, saveAmount }
  return <AppData.Provider value={value}>{children}</AppData.Provider>
}
