import { Link } from 'react-router-dom'
import Stall from '../components/Stall.jsx'
import { useAppData } from '../logic/AppData.jsx'
import { addDays, weekday } from '../logic/dates.js'
import { totalOrder } from '../logic/order.js'
import './Home.css'

export default function Home() {
  const { day, buyDays, stock, vegetables } = useAppData()

  const tomorrow = weekday(addDays(day.today, 1))
  const total = totalOrder(vegetables)
  const when = buyDays === 1 ? tomorrow : `${buyDays}\u00a0days` // \u00a0 keeps "2 days" on one line

  const seeOrders = { to: '/orders', text: 'See the orders' }
  const enterStock = { to: '/stock', text: 'Enter what is left' }
  // The yellow button is always the next thing to do
  const [first, second] = stock ? [seeOrders, enterStock] : [enterStock, seeOrders]

  return (
    <main className="home">
      <section className="welcome">
        <div className="welcome-columns">
          <div className="welcome-text">
            <h1>
              {total === 0 ? 'Nothing to buy' : <>Buy <span>{total} kg</span></>} for {when}
            </h1>
            <p>
              {stock
                ? 'Worked out from what usually sells and what you still have.'
                : 'You have not entered stock today, so this is for an empty shop.'}
            </p>
            <div className="welcome-buttons">
              <Link to={first.to} className="button yellow">
                {first.text}
              </Link>
              <Link to={second.to} className="button outline">
                {second.text}
              </Link>
            </div>
          </div>
          <Stall vegetables={vegetables} />
        </div>
      </section>

      <section className="today" aria-label="Today">
        <StockFact stock={stock} />
        <TomorrowFact day={day} tomorrow={tomorrow} />
        <Fact title="Order not sent yet" text="Check it, then send it on WhatsApp." to="/send" link="Check and send" />
        <Fact title="First time here?" text="Learn Taza in 4 short steps." to="/help" link="Show me how" />
      </section>
    </main>
  )
}

function StockFact({ stock }) {
  if (!stock) {
    return <Fact title="Stock not entered yet" text="The amounts may be too high." to="/stock" link="Enter stock" />
  }
  const left = Object.values(stock.kg).reduce((sum, kg) => sum + kg, 0)
  return (
    <Fact title={`${left} kg left in the shop`} text={`Entered at ${stock.time}.`} to="/stock" link="Update stock" />
  )
}

function TomorrowFact({ day, tomorrow }) {
  const festival = day.festivals.find((f) => f.date === addDays(day.today, 1))
  let title = `Tomorrow is ${tomorrow}`
  let text = 'Weekdays usually sell less than weekends.'
  if (festival) {
    title = `Tomorrow is ${festival.name}`
    text = 'Festival sales are harder to predict.'
  } else if (tomorrow === 'Saturday' || tomorrow === 'Sunday') {
    title = 'Tomorrow is a weekend'
    text = 'Weekends usually sell more.'
  }
  return <Fact title={title} text={text} to="/about" link="See why" />
}

function Fact({ title, text, to, link }) {
  return (
    <div className="fact">
      <h2>{title}</h2>
      <p>{text}</p>
      <Link to={to}>{link}</Link>
    </div>
  )
}
