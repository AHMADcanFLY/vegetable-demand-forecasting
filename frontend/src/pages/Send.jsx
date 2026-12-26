import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import Dialog from '../components/Dialog.jsx'
import Note from '../components/Note.jsx'
import { useAppData } from '../logic/AppData.jsx'
import { addDays, weekday } from '../logic/dates.js'
import { orderMessage, whatsAppLink } from '../logic/message.js'
import { totalOrder } from '../logic/order.js'
import './Send.css'

export default function Send() {
  const { day, buyDays, vegetables, sent, markSent } = useAppData()
  const navigate = useNavigate()
  const [isAsking, setIsAsking] = useState(false)

  const when = buyDays === 1 ? weekday(addDays(day.today, 1)) : `${buyDays} days`

  if (totalOrder(vegetables) === 0) {
    return (
      <main className="page nothing">
        <h1>Nothing to send</h1>
        <p>Every amount is 0 kg, so there is no order for {when}.</p>
        <Link to="/orders" className="button">
          Back to orders
        </Link>
      </main>
    )
  }

  const message = orderMessage(vegetables, day.today, buyDays, sent !== undefined)

  function finish() {
    markSent()
    navigate('/sent')
  }

  return (
    <main className="page send">
      <section className="check">
        <Link to="/orders" className="back-to-orders">
          <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
            <path d="M15 5l-7 7 7 7" />
          </svg>
          Back to orders
        </Link>
        <h1>
          <span className="long-name">Check the order for {when}</span>
          <span className="short-name">Check and send</span>
        </h1>
        {sent && (
          <Note warning>
            <strong>You already sent an order at {sent.time}.</strong> This message says "Changed order", so your
            supplier knows to use the new one.
          </Note>
        )}
        <OwnAmounts />
        <CheckTable vegetables={vegetables} />
      </section>

      <section className="message">
        <h2>Send it to your supplier</h2>
        <div className="bubble">
          {message.map((line) => (
            <div key={line}>{line}</div>
          ))}
        </div>
        <p className="small">Nothing is sent until you press send in WhatsApp.</p>
        <div className="send-buttons">
          <a
            className="button"
            href={whatsAppLink(message)}
            target="_blank"
            rel="noreferrer"
            onClick={() => setIsAsking(true)}
          >
            Open WhatsApp
          </a>
          <CopyButton text={message.join('\n')} onSent={finish} />
        </div>
      </section>

      {isAsking && (
        <Dialog title="Did you send the order?" onClose={() => setIsAsking(false)}>
          <p>We opened WhatsApp with your order. Taza cannot see if you pressed send.</p>
          <div className="dialog-buttons">
            <button type="button" className="button second" onClick={() => setIsAsking(false)}>
              Not yet
            </button>
            <button type="button" className="button" onClick={finish}>
              Yes, it is sent
            </button>
          </div>
        </Dialog>
      )}
    </main>
  )
}

// Says how many amounts are the shopkeeper's own, and can put ours back
function OwnAmounts() {
  const { vegetables, changes, saveChanges } = useAppData()
  const [before, setBefore] = useState(null)

  function useOurs() {
    setBefore(changes)
    saveChanges({})
  }

  function undo() {
    saveChanges(before)
    setBefore(null)
  }

  const changed = vegetables.filter((v) => v.isChanged)
  const difference = changed.reduce((sum, v) => sum + v.amount - v.result.order, 0)
  let compared = 'The total is still the same.'
  if (difference > 0) compared = `${difference} kg more than we suggested.`
  if (difference < 0) compared = `${-difference} kg less than we suggested.`

  return (
    <div role="status">
      {changed.length > 0 && (
        <Note>
          <strong>
            You changed {changed.length} {changed.length === 1 ? 'item' : 'items'}.
          </strong>{' '}
          {compared}{' '}
          <button type="button" className="text-button" onClick={useOurs}>
            Use our amounts
          </button>
        </Note>
      )}
      {changed.length === 0 && before && (
        <Note>
          <strong>These are our amounts again.</strong>{' '}
          <button type="button" className="text-button" onClick={undo}>
            Undo
          </button>
        </Note>
      )}
    </div>
  )
}

function CheckTable({ vegetables }) {
  const onSale = vegetables.filter((v) => v.result)
  const suggested = onSale.reduce((sum, v) => sum + v.result.order, 0)

  return (
    <table className="check-table">
      <thead>
        <tr>
          <th scope="col">Vegetable</th>
          <th scope="col">Suggested</th>
          <th scope="col">Your order</th>
        </tr>
      </thead>
      <tbody>
        {onSale.map((v) => (
          <tr key={v.code}>
            <th scope="row">
              {v.name} {v.hint && <span className="hint">({v.hint})</span>}
            </th>
            <td>{v.result.order} kg</td>
            <td className={v.isChanged ? 'changed' : undefined}>
              {v.amount} kg{v.isChanged && ' (changed)'}
            </td>
          </tr>
        ))}
      </tbody>
      <tfoot>
        <tr>
          <th scope="row">Total</th>
          <td>{suggested} kg</td>
          <td>{totalOrder(vegetables)} kg</td>
        </tr>
      </tfoot>
    </table>
  )
}

// For a supplier who does not use WhatsApp
function CopyButton({ text, onSent }) {
  // The copied text, so the button starts again when the order changes
  const [copied, setCopied] = useState(null)
  const [failed, setFailed] = useState(false)

  async function copy() {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(text)
      setFailed(false)
    } catch {
      setFailed(true) // Some browsers block copying
    }
  }

  return (
    <>
      <button type="button" className="button second" onClick={copy}>
        {copied === text ? 'Copied. Paste it in any message' : 'Copy as text'}
      </button>
      <div className="copy-result" role="status">
        {copied === text && (
          <>
            Did you send it?{' '}
            <button type="button" className="text-button" onClick={onSent}>
              Yes, it is sent
            </button>
          </>
        )}
        {failed && 'This browser does not allow copying. Hold or drag over the green message to copy it yourself.'}
      </div>
    </>
  )
}
