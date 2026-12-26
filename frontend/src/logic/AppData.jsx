import { createContext, useContext, useEffect, useState } from 'react'
import { workOutDay } from './order.js'
import { load, save } from './storage.js'

const AppData = createContext(null)

// "21:05"
const timeNow = () => new Date().toTimeString().slice(0, 5)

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
  // The order that was sent on each demo day: { '2023-06-16': { time, buyDays, kg: { code: 23 } } }
  const [allSent, setAllSent] = useState(() => load('sent', {}))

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
  useEffect(() => save('sent', allSent), [allSent])

  const day = days.find((d) => d.today === today) ?? days[0]
  const stock = day && allStock[day.today]
  const changesKey = day && `${day.today}, ${buyDays} day`
  const changes = allChanges[changesKey] ?? {}
  // Worked out again every time the day, the stock, the number of days or an own amount changes
  const vegetables = day ? workOutDay(day, buyDays, stock?.kg, changes) : []

  const sent = day && allSent[day.today]
  // True when the order is no longer the same as what the supplier got
  const changedSinceSent =
    sent !== undefined &&
    (sent.buyDays !== buyDays || vegetables.some((v) => v.amount !== (sent.kg[v.code] ?? 0)))

  function saveStock(kg) {
    setAllStock({ ...allStock, [day.today]: { kg, time: timeNow() } })
  }

  // kg is the shopkeeper's own amount. undefined goes back to our suggestion.
  function saveAmount(code, kg) {
    setAllChanges({ ...allChanges, [changesKey]: { ...changes, [code]: kg } })
  }

  // All own amounts at once. {} goes back to our suggestions.
  function saveChanges(newChanges) {
    setAllChanges({ ...allChanges, [changesKey]: newChanges })
  }

  // Keeps a copy of the order, so later changes do not change what was sent
  function markSent() {
    const ordered = vegetables.filter((v) => v.amount > 0)
    const kg = Object.fromEntries(ordered.map((v) => [v.code, v.amount]))
    setAllSent({ ...allSent, [day.today]: { time: timeNow(), buyDays, kg } })
  }

  // Goes back to the order the supplier already has
  function restoreSent() {
    const onSale = vegetables.filter((v) => v.result)
    const amounts = Object.fromEntries(onSale.map((v) => [v.code, sent.kg[v.code] ?? 0]))
    setBuyDays(sent.buyDays)
    setAllChanges({ ...allChanges, [`${day.today}, ${sent.buyDays} day`]: amounts })
  }

  const value = {
    status,
    days,
    day,
    setToday,
    buyDays,
    setBuyDays,
    stock,
    saveStock,
    vegetables,
    changes,
    saveAmount,
    saveChanges,
    sent,
    changedSinceSent,
    markSent,
    restoreSent,
  }
  return <AppData.Provider value={value}>{children}</AppData.Provider>
}
