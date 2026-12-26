import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import StockCard from '../components/StockCard.jsx'
import { useAppData } from '../logic/AppData.jsx'
import { findMistake } from '../logic/checkStock.js'
import './Stock.css'

export default function Stock() {
  const { day } = useAppData()
  // The key starts a fresh form when the demo day changes
  return <StockForm key={day.today} />
}

function StockForm() {
  const { stock, saveStock, vegetables } = useAppData()
  const navigate = useNavigate()

  // What is in the boxes now, as text. Nothing changes in the orders until it is saved.
  const [typed, setTyped] = useState(() =>
    Object.fromEntries(vegetables.map((v) => [v.code, String(stock?.kg[v.code] ?? '')])),
  )
  const [confirmed, setConfirmed] = useState({})

  const wrong = vegetables.filter((v) => findMistake(typed[v.code]))

  function change(code, text) {
    setTyped({ ...typed, [code]: text })
    setConfirmed({ ...confirmed, [code]: false })
  }

  function setAllToZero() {
    setTyped(Object.fromEntries(vegetables.map((v) => [v.code, '0'])))
  }

  function submit(event) {
    event.preventDefault()
    if (wrong.length > 0) {
      document.getElementById(`stock-${wrong[0].code}`).focus()
      return
    }
    saveStock(Object.fromEntries(vegetables.map((v) => [v.code, Number(typed[v.code])])))
    navigate('/orders')
  }

  return (
    <main className="page stock">
      <div>
        <h1>What is left today?</h1>
        <p>Enter the kg of each vegetable you still have. A good guess is enough. Empty means nothing is left.</p>
      </div>

      <form onSubmit={submit} noValidate>
        <ul className="stock-cards">
          {vegetables.map((v) => (
            <StockCard
              key={v.code}
              vegetable={v}
              typed={typed[v.code]}
              onChange={(text) => change(v.code, text)}
              isConfirmed={confirmed[v.code]}
              onConfirm={() => setConfirmed({ ...confirmed, [v.code]: true })}
            />
          ))}
        </ul>
        <div className="stock-bottom">
          <button type="submit" className="button" aria-disabled={wrong.length > 0}>
            Save and see orders
          </button>
          <button type="button" className="button second" onClick={setAllToZero}>
            Set all to 0
          </button>
          {wrong.length > 0 ? (
            <strong className="mistake-text">Fix {wrong[0].name} first, then you can save.</strong>
          ) : (
            stock && <span className="small">Last saved at {stock.time}</span>
          )}
        </div>
      </form>
    </main>
  )
}
