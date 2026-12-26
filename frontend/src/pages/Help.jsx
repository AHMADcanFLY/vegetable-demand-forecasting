import { Link } from 'react-router-dom'
import './Help.css'

const STEPS = [
  {
    title: 'Enter what is left',
    text: 'At closing time, open Stock and type the kg you still have.',
    to: '/stock',
    link: 'Open Stock',
  },
  {
    title: 'See your orders',
    text: 'The yellow tags show how much to buy of each vegetable.',
    to: '/orders',
    link: 'Open Orders',
  },
  {
    title: 'Change it if you want',
    text: 'You know your shop. Press a vegetable, then Change amount.',
    to: '/orders',
    link: 'Pick a vegetable',
  },
  {
    title: 'Send it',
    text: 'Check the list, then send it on WhatsApp.',
    to: '/send',
    link: 'Open Check and send',
  },
]

const PROBLEMS = [
  {
    title: 'I changed something by mistake',
    text: 'Press Undo right after the change. To go back to our amounts later, open Check and send and press Use our amounts.',
  },
  {
    title: 'I sent the wrong order',
    text: 'Correct the amounts, then send again. The new message says "Changed order", so your supplier knows which one to use.',
  },
  {
    title: 'The amount looks wrong',
    text: 'First check Stock, because a wrong number there changes the order. If you still disagree, press Change amount. You always decide.',
  },
  {
    title: 'It says No order',
    text: 'That vegetable was not on sale in the last 3 days, so there is nothing to forecast.',
  },
  {
    title: 'There is a yellow bar at the top of Orders',
    text: 'You have not entered stock yet, or a festival is close and sales are harder to predict. Read the bar, then check the amounts.',
  },
  {
    title: 'WhatsApp does not open',
    text: 'Press Copy as text, then paste the order into any message.',
  },
  {
    title: 'I want to buy for more than 1 day',
    text: 'On Orders, press 2 days or 3 days. Leafy vegetables spoil fast, so buy those fresh each day.',
  },
]

const WORDS = [
  { word: 'Should sell', meaning: 'What we think customers will buy.' },
  { word: 'Extra, to be safe', meaning: 'A little more, so you do not run out.' },
  { word: 'Extra, because some spoils', meaning: 'Covers what usually goes bad.' },
  { word: 'You still have', meaning: 'Your stock, taken off the order.' },
  { word: 'Your change', meaning: 'What you added or took away yourself.' },
]

export default function Help() {
  return (
    <main className="page help">
      <div>
        <h1>Need help?</h1>
        <p>First time here? Follow these 4 steps each evening.</p>
      </div>

      <ol className="help-steps">
        {STEPS.map((step, i) => (
          <li key={step.title}>
            <span className="step-number" aria-hidden="true">
              {i + 1}
            </span>
            <h2>{step.title}</h2>
            <p>{step.text}</p>
            <Link to={step.to}>{step.link}</Link>
          </li>
        ))}
      </ol>

      <div className="help-columns">
        <section className="problems">
          <h2>Stuck? Press your problem</h2>
          {/* <details> is part of HTML: it opens and closes by itself, with the keyboard too.
              The same name on all of them keeps only one open. */}
          {PROBLEMS.map((problem, i) => (
            <details key={problem.title} name="problem" open={i === 0}>
              <summary>{problem.title}</summary>
              <p>{problem.text}</p>
            </details>
          ))}
        </section>

        <section className="words">
          <h2>What the words mean</h2>
          <dl>
            {WORDS.map(({ word, meaning }) => (
              <div key={word}>
                <dt>{word}</dt>
                <dd>{meaning}</dd>
              </div>
            ))}
          </dl>
        </section>
      </div>
    </main>
  )
}
