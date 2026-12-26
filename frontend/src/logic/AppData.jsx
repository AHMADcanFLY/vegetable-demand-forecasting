import { createContext, useContext, useEffect, useState } from 'react'
import { load, save } from './storage.js'

const AppData = createContext(null)

// Any page can call useAppData() to get the forecasts and the chosen day
export const useAppData = () => useContext(AppData)

export function AppDataProvider({ children }) {
  const [days, setDays] = useState([])
  const [status, setStatus] = useState('loading') // loading, ready or failed
  const [today, setToday] = useState(() => load('today', '2023-06-16'))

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

  useEffect(() => save('today', today), [today])

  const day = days.find((d) => d.today === today) ?? days[0]

  return <AppData.Provider value={{ status, days, day, setToday }}>{children}</AppData.Provider>
}
