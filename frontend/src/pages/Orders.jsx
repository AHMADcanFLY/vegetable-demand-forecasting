import { Link, useParams } from 'react-router-dom'
import DayButtons from '../components/DayButtons.jsx'
import Note from '../components/Note.jsx'
import VegetableDetails from '../components/VegetableDetails.jsx'
import VegetableRow from '../components/VegetableRow.jsx'
import { useAppData } from '../logic/AppData.jsx'
import { addDays, weekday } from '../logic/dates.js'
import { totalOrder } from '../logic/order.js'
import './Orders.css'

// Laptop: the list and the details side by side.
// Phone: only the list, or only the details when the address holds a vegetable code.
export default function Orders() {
  const { day, buyDays, stock, vegetables, sent } = useAppData()
  const { code } = useParams()

  const chosen = vegetables.find((v) => String(v.code) === code)
  const open = chosen ?? vegetables.find((v) => v.result)

  const first = weekday(addDays(day.today, 1))
  const lastDate = addDays(day.today, buyDays)
  const last = weekday(lastDate)
  const festivals = day.festivals.filter((f) => f.date <= lastDate)

  return (
    <main className={chosen ? 'orders showing-details' : 'orders'}>
      {festivals.map((f) => (
        <Note key={f.date} warning>
          <strong>
            {f.date === addDays(day.today, 1) ? `Tomorrow is ${f.name}.` : `${f.name} is on ${weekday(f.date)}.`}
          </strong>{' '}
          Festival sales are harder to predict. Check the amounts before you send.
        </Note>
      ))}
      {!stock && (
        <Note warning>
          <strong>You have not entered stock today.</strong> These amounts are for an empty shop, so they may be
          too high. <Link to="/stock">Enter what is left</Link>
        </Note>
      )}

      <div className="orders-columns">
        <section className="list" aria-label="Order list">
          <div className="list-top">
            <div>
              <h1>Order for {buyDays === 1 ? first : `${buyDays} days`}</h1>
              <p aria-live="polite">
                {/* Short names here, so the line never wraps and the buttons never move */}
                {buyDays > 1 && `${first.slice(0, 3)} ${buyDays === 2 ? 'and' : 'to'} ${last.slice(0, 3)}, `}
                {totalOrder(vegetables)} kg in total
              </p>
            </div>
            <DayButtons />
          </div>
          <ul className="rows">
            {vegetables.map((v) => (
              <VegetableRow key={v.code} vegetable={v} buyDays={buyDays} isOpen={v === open} />
            ))}
          </ul>
          <div className="list-bottom">
            <Link to="/send" className="button">
              {sent ? 'Check and send again' : 'Check and send order'}
            </Link>
          </div>
        </section>

        {/* The key closes old messages when another vegetable, day or number of days is chosen */}
        <VegetableDetails
          key={`${day.today} ${buyDays} ${open.code}`}
          vegetable={open}
          buyDays={buyDays}
          when={buyDays === 1 ? `on ${first}` : `in ${buyDays} days`}
        />
      </div>
    </main>
  )
}
