import { Link } from 'react-router-dom'
import Note from './Note.jsx'
import PriceTag from './PriceTag.jsx'
import SalesChart from './SalesChart.jsx'
import VegetableIcon from './VegetableIcon.jsx'

export default function VegetableDetails({ vegetable, buyDays, when }) {
  const { name, hint, item, result } = vegetable
  if (!result) return <NotOnSale name={name} hint={hint} />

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
        <PriceTag kg={result.order} big />
      </div>

      <div className="details-body">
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
          <Step name="Order" kg={result.order} />
        </dl>

        {result.tooMuch > 0 && (
          <Note>
            <strong>Nothing to buy.</strong> You have about {result.tooMuch} kg more than you need.
          </Note>
        )}
        <Note>
          <strong>Why {result.sell} kg?</strong> {result.reason}.
        </Note>

        <SalesChart item={item} buyDays={buyDays} />
      </div>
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
