import { useEffect, useRef, useState } from 'react'
import { findMistake } from '../logic/checkStock.js'
import Note from './Note.jsx'

// <dialog> is part of HTML. showModal() keeps the keyboard inside it, and Escape closes it.
export default function ChangeDialog({ name, when, suggested, amount, onSave, onClose }) {
  const dialog = useRef(null)
  const [typed, setTyped] = useState(String(amount))

  useEffect(() => {
    const box = dialog.current
    box.showModal()
    return () => box.close()
  }, [])

  const mistake = typed.trim() === '' ? 'Enter how many kg to order.' : findMistake(typed)
  const kg = mistake ? 0 : Number(typed)
  const difference = kg - suggested
  const canSave = !mistake && kg !== amount

  function submit(event) {
    event.preventDefault()
    if (canSave) onSave(kg)
  }

  return (
    <dialog ref={dialog} className="change-dialog" aria-labelledby="change-title" onCancel={onClose}>
      <form onSubmit={submit} noValidate>
        <div className="change-top">
          <button type="button" aria-label="Back" onClick={onClose}>
            <svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true">
              <path d="M15 5l-7 7 7 7" />
            </svg>
          </button>
          <h2 id="change-title">
            {name} {when}
          </h2>
        </div>
        <div className="change-amount">
          <button type="button" aria-label="1 kg less" onClick={() => setTyped(String(Math.max(kg - 1, 0)))}>
            −
          </button>
          <div className="price-tag big">
            <input
              className="price-tag-kg"
              inputMode="numeric"
              autoComplete="off"
              aria-label="Your order in kg"
              aria-invalid={mistake ? 'true' : undefined}
              // Wide enough for every digit, so 120 never looks like 20
              style={{ width: `${Math.min(Math.max(typed.length, 1), 5) + 0.3}ch` }}
              value={typed}
              onChange={(event) => setTyped(event.target.value)}
              onFocus={(event) => event.target.select()}
            />{' '}
            kg
          </div>
          <button type="button" aria-label="1 kg more" onClick={() => setTyped(String(kg + 1))}>
            +
          </button>
        </div>
        <p>We suggest {suggested} kg</p>

        <div className="change-message" role="status">
          {mistake && <strong className="change-mistake">{mistake}</strong>}
          {!mistake && difference === 0 && <Note>Press + or −, or type the amount.</Note>}
          {!mistake && difference > 0 && (
            <Note warning>
              <strong>{difference} kg more than suggested.</strong> Some may spoil.
            </Note>
          )}
          {!mistake && difference < 0 && (
            <Note warning>
              <strong>{-difference} kg less than suggested.</strong> You may run out.
            </Note>
          )}
        </div>

        <div className="change-buttons">
          <button type="button" className="button second" onClick={onClose}>
            Keep {amount} kg
          </button>
          <button type="submit" className="button" aria-disabled={!canSave}>
            {canSave ? `Save ${kg} kg` : 'Save'}
          </button>
        </div>
      </form>
    </dialog>
  )
}
