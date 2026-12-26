import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAppData } from '../logic/AppData.jsx'
import ChangeDialog from './ChangeDialog.jsx'
import Note from './Note.jsx'
import PriceTag from './PriceTag.jsx'
import SalesChart from './SalesChart.jsx'
import VegetableIcon from './VegetableIcon.jsx'

export default function VegetableDetails({ vegetable, buyDays, when }) {
  const { code, name, hint, item, result, amount, isChanged } = vegetable
  const { saveAmount } = useAppData()
  const [isChanging, setIsChanging] = useState(false)
  // What the green message says, and the amount that Undo brings back
  const [saved, setSaved] = useState(null)

  if (!result) return <NotOnSale name={name} hint={hint} />

  const difference = amount - result.order

  // Saving our own suggestion is the same as having no own amount
  const store = (kg) => saveAmount(code, kg === result.order ? undefined : kg)

  function change(kg) {
    setIsChanging(false)
    if (kg === amount) return
    store(kg)
    setSaved({ kg, before: amount })
  }

  function undo() {
    store(saved.before)
    setSaved(null)
  }

  return (
    <section className="details" aria-label={`${name} details`}>
      <Link to="/orders" className="back-link">
        All orders
      </Link>
      <div className="details-top">
        <VegetableIcon name={name} size={64} />
        <h2>
          {name} {hint && <span className="hint">({hint})</span>}
        </h2>
        <PriceTag kg={amount} isChanged={isChanged} big />
      </div>

      <div className="details-body">
        <div role="status">
          {saved && (
            <div className="saved">
              <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
                <path d="M4 12l6 6L20 6" />
              </svg>
              <span>
                {name} saved, {saved.kg} kg
              </span>
              <button type="button" onClick={undo}>
                Undo
              </button>
            </div>
          )}
        </div>
        {item.leafy && buyDays > 1 && (
          <Note warning>
            <strong>Spoils fast.</strong> Better buy it fresh each day.
          </Note>
        )}

        <dl className="steps">
          <Step name={`Should sell ${when}`} kg={result.sell} />
          <Step name="Extra, to be safe" sign="+ " kg={result.extra} />
          <Step name="Extra, because some spoils" sign="+ " kg={result.spoil} />
          <Step name="You still have" sign="− " kg={result.stock} />
          {isChanged && (
            <Step name="Your change" sign={difference > 0 ? '+ ' : '− '} kg={Math.abs(difference)} />
          )}
          <Step name="Order" kg={amount} />
        </dl>

        {result.tooMuch > 0 && !isChanged && (
          <Note>
            <strong>Nothing to buy.</strong> You have about {result.tooMuch} kg more than you need.
          </Note>
        )}
        <Note>
          <strong>Why {result.sell} kg?</strong> {result.reason}.
        </Note>

        <SalesChart item={item} buyDays={buyDays} />

        <div className="details-buttons">
          {isChanged && (
            <button type="button" className="button second" onClick={() => change(result.order)}>
              Back to {result.order} kg
            </button>
          )}
          <button type="button" className="button second" onClick={() => setIsChanging(true)}>
            {isChanged ? 'Change again' : 'Change amount'}
          </button>
        </div>
      </div>

      {isChanging && (
        <ChangeDialog
          name={name}
          when={when}
          suggested={result.order}
          amount={amount}
          onSave={change}
          onClose={() => setIsChanging(false)}
        />
      )}
    </section>
  )
}

function Step({ name, sign = '', kg }) {
  return (
    <div>
      <dt>{name}</dt>
      <dd>
        {sign}
        {kg} kg
      </dd>
    </div>
  )
}

function NotOnSale({ name, hint }) {
  return (
    <section className="details not-on-sale" aria-label={`${name} details`}>
      <Link to="/orders" className="back-link">
        All orders
      </Link>
      <div className="details-body">
        <VegetableIcon name={name} size={140} />
        <h2>
          No order for {name} {hint && <span className="hint">({hint})</span>}
        </h2>
        <p>It was not on sale in the last 3 days, so there is nothing to forecast.</p>
        <Note>
          <strong>When does it come back?</strong>
          <br />
          When you sell it again, its amount shows here by itself.
        </Note>
        <Note>
          <strong>Want to buy it anyway?</strong>
          <br />
          Add it to the WhatsApp message before you press send.
        </Note>
      </div>
    </section>
  )
}
