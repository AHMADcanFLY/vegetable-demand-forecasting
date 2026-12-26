import { Link, Navigate } from 'react-router-dom'
import Note from '../components/Note.jsx'
import VegetableIcon from '../components/VegetableIcon.jsx'
import { useAppData } from '../logic/AppData.jsx'
import { addDays, weekday } from '../logic/dates.js'
import './Send.css'

export default function Sent() {
  const { day, vegetables, sent, changedSinceSent } = useAppData()

  // Without a sent order there is nothing to show here
  if (!sent) return <Navigate to="/send" replace />

  const ordered = vegetables.filter((v) => sent.kg[v.code])
  const total = ordered.reduce((sum, v) => sum + sent.kg[v.code], 0)
  const when = sent.buyDays === 1 ? weekday(addDays(day.today, 1)) : `${sent.buyDays} days`

  return (
    <main className="page sent">
      <section className="sent-text">
        <div className="sent-title">
          <svg className="sent-check" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M6 12.5l4 4L18 8" />
          </svg>
          <h1>Order for {when} is sent</h1>
        </div>
        {changedSinceSent ? (
          <Note warning>
            <strong>You changed the order after sending it at {sent.time}.</strong> Your supplier still has the
            amounts on this page. <Link to="/send">Send it again</Link>
          </Note>
        ) : (
          <p>You marked it as sent today at {sent.time}. Nothing else to do tonight.</p>
        )}
        <div className="sent-buttons">
          <Link to="/" className="button">
            Back to Home
          </Link>
          <Link to="/orders" className="button second">
            Change and send again
          </Link>
        </div>
      </section>

      <section className="sent-list">
        <h2>What you ordered</h2>
        <ul>
          {ordered.map(({ code, name, hint }) => (
            <li key={code}>
              <VegetableIcon name={name} size={40} />
              <span>
                <strong>{name}</strong> {hint && <span className="hint">({hint})</span>}
              </span>
              <strong>{sent.kg[code]} kg</strong>
            </li>
          ))}
        </ul>
        <div className="sent-total">
          <span>Total</span>
          <span>{total} kg</span>
        </div>
      </section>
    </main>
  )
}
