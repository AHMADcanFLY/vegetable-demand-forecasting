import { Link } from 'react-router-dom'
import Note from '../components/Note.jsx'
import Stall from '../components/Stall.jsx'
import { useAppData } from '../logic/AppData.jsx'
import { addDays, weekday } from '../logic/dates.js'
import { totalOrder } from '../logic/order.js'
import './Home.css'

export default function Home() {
  const { sent, changedSinceSent } = useAppData()
  if (!sent) return <BeforeSending />
  return changedSinceSent ? <ChangedAfterSending /> : <AfterSending />
}

function BeforeSending() {
  const { day, buyDays, stock, vegetables } = useAppData()

  const total = totalOrder(vegetables)
  const when = buyDays === 1 ? weekday(addDays(day.today, 1)) : `${buyDays}\u00a0days` // \u00a0 keeps "2 days" on one line

  const seeOrders = { to: '/orders', text: 'See the orders' }
  const enterStock = { to: '/stock', text: 'Enter what is left' }

  return (
    <Layout
      title={
        <>
          {total === 0 ? 'Nothing to buy' : <>Buy <span>{total} kg</span></>} for {when}
        </>
      }
      text={
        stock
          ? 'Worked out from what usually sells and what you still have.'
          : 'You have not entered stock today, so this is for an empty shop.'
      }
      // The first button is yellow. It is always the next thing to do.
      buttons={stock ? [seeOrders, enterStock] : [enterStock, seeOrders]}
      vegetables={vegetables}
      orderFact={{ title: 'Order not sent yet', text: 'Check it, then send it on WhatsApp.', to: '/send', link: 'Check and send' }}
    />
  )
}

function AfterSending() {
  const { day, vegetables, sent } = useAppData()

  const ordered = vegetables.map((v) => ({ ...v, amount: sent.kg[v.code] ?? 0, isChanged: false }))
  const lastDay = weekday(addDays(day.today, sent.buyDays))

  return (
    <Layout
      title={sent.buyDays === 1 ? `${lastDay} is ordered` : `${sent.buyDays} days are ordered`}
      text={`${totalOrder(ordered)} kg, sent today at ${sent.time}. On ${lastDay} evening, come back and enter what is left.`}
      buttons={[
        { to: '/sent', text: 'See what you ordered', short: 'See the order' },
        { to: '/orders', text: 'Change the order', short: 'Change it' },
      ]}
      vegetables={ordered}
      orderFact={{ title: 'Order sent', text: `Today at ${sent.time}.`, to: '/sent', link: 'See it' }}
    />
  )
}

// The supplier has other amounts than the app, so this is the first thing to fix
function ChangedAfterSending() {
  const { vegetables, buyDays, sent, restoreSent } = useAppData()

  const sentTotal = Object.values(sent.kg).reduce((sum, kg) => sum + kg, 0)
  const days = buyDays === sent.buyDays ? '' : ` for ${buyDays} ${buyDays === 1 ? 'day' : 'days'}`
  // Dark in the stall: not the same as what the supplier has
  const marked = vegetables.map((v) => ({ ...v, isChanged: v.amount !== (sent.kg[v.code] ?? 0) }))

  return (
    <Layout
      title="Your change is not sent"
      text={
        <Note warning>
          <strong>Your supplier still has the old order</strong> of {sentTotal} kg, sent at {sent.time}. Your order
          is now {totalOrder(vegetables)} kg{days}.
        </Note>
      }
      buttons={[
        { to: '/send', text: 'Check and send again', short: 'Send again' },
        { onClick: restoreSent, text: 'Keep the old order', short: 'Keep old order' },
      ]}
      vegetables={marked}
      orderFact={{ title: 'Old order sent', text: `Today at ${sent.time}.`, to: '/sent', link: 'See it' }}
    />
  )
}

// The same page before and after sending. Only the words and the amounts are different.
function Layout({ title, text, buttons, vegetables, orderFact }) {
  const { day, stock } = useAppData()
  const [first, second] = buttons

  return (
    <main className="home">
      <section className="welcome">
        <div className="welcome-columns">
          <div className="welcome-text">
            <h1>{title}</h1>
            <div className="welcome-info">{text}</div>
            <div className="welcome-buttons">
              <HomeButton {...first} look="yellow" />
              <HomeButton {...second} look="outline" />
            </div>
          </div>
          <Stall vegetables={vegetables} />
        </div>
      </section>

      <section className="today" aria-label="Today">
        <StockFact stock={stock} />
        <TomorrowFact day={day} />
        <Fact {...orderFact} />
        <Fact title="First time here?" text="Learn Taza in 4 short steps." to="/help" link="Show me how" />
      </section>
    </main>
  )
}

// "short" is for a phone, where the two buttons share one row
function HomeButton({ to, onClick, text, short = text, look }) {
  const words = (
    <>
      <span className="long-name">{text}</span>
      <span className="short-name">{short}</span>
    </>
  )
  const className = `button ${look}`

  // A link opens a page, a button does something on this page
  if (to) return <Link to={to} className={className}>{words}</Link>
  return <button type="button" onClick={onClick} className={className}>{words}</button>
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

function TomorrowFact({ day }) {
  const tomorrow = weekday(addDays(day.today, 1))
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
