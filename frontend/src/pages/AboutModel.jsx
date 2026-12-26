import AboutSection from '../components/AboutSection.jsx'
import { BarChart, LineChart } from '../components/Charts.jsx'
import about from '../data/about.json'
import { nameOf } from '../logic/vegetables.js'

const { model } = about

const better = Math.round((1 - model.test_error_kg / model.simple_error_kg) * 100)

const models = model.models.map(({ name, error_kg }) => ({
  name: name === 'LightGBM' ? 'LightGBM, our choice' : name,
  value: error_kg,
  label: `${error_kg.toFixed(2)} kg`,
  isMain: name === 'LightGBM',
}))

const items = model.items.map(({ item_code, error_kg, sold_kg }) => ({
  name: nameOf(item_code),
  value: error_kg,
  label: `${error_kg.toFixed(1)} of ${Math.round(sold_kg)} kg`,
}))

// Easier words for the clue names in our results
const CLUES = {
  '7-day average': 'Average of the last 7 days',
  'Sold yesterday': 'Sales yesterday',
  Weekday: 'Day of the week',
  'Which item': 'Which vegetable',
}
const clues = model.clues.map(({ name, error_grows_by_kg: kg }) => ({
  name: CLUES[name] ?? name,
  value: kg,
  label: `+${kg.toFixed(1)} kg`,
}))

const enough = [
  { name: 'Forecast only', value: model.enough_pct.forecast_only, label: `${model.enough_pct.forecast_only}%` },
  {
    name: 'With the safety extra',
    value: model.enough_pct.with_extra,
    label: `${model.enough_pct.with_extra}%`,
    isMain: true,
  },
]

const PARTS = [
  { name: 'Learn', rows: model.rows.train, when: 'July 2020 to Dec 2022' },
  { name: 'Choose', rows: model.rows.validation, when: 'Jan to Mar 2023' },
  { name: 'Test', rows: model.rows.test, when: 'Apr to June 2023' },
]

// The day we were most wrong about broccoli. We show our mistakes too.
const jump = model.broccoli.find((day) => day.date === '2023-06-17')
const jumpText = `On 17 June broccoli sold ${Math.round(jump.sold_kg)} kg and we said ${Math.round(jump.forecast_kg)} kg.`

export default function AboutModel() {
  return (
    <>
      <div>
        <h1>On average, our forecast is {model.test_error_kg.toFixed(1)} kg off</h1>
        <p>
          The best simple guess, the average of the last 7 days, is {model.simple_error_kg.toFixed(1)} kg off. Our
          forecast is {better}% better.
        </p>
      </div>

      <div className="about-columns">
        <AboutSection
          title="Which model won?"
          info="Average mistake per vegetable per day (MAE), on the days used for choosing"
          wide
        >
          <BarChart rows={models} nameWidth={196} />
        </AboutSection>
        <AboutSection title="Is it close to real sales?" info="Broccoli in the final test, June 2023, in kg">
          <LineChart
            points={model.broccoli}
            highest={30}
            marks={[0, 9, 16, 24, 29]}
            description={`Broccoli in June 2023: the forecast follows real sales, but misses jumps. ${jumpText}`}
          />
        </AboutSection>
      </div>
      <p className="note about-note">
        <span>
          <strong>Why not CatBoost?</strong> It was a little better in this one run. Over 5 runs, LightGBM was slightly
          lower on average, {model.five_runs.LightGBM} kg against {model.five_runs.CatBoost} kg.
        </span>
      </p>

      <div className="about-columns">
        <AboutSection title="Mistake for each vegetable" info="Average mistake, out of what it sells in a day" wide>
          <BarChart rows={items} nameWidth={120} />
        </AboutSection>
        <section className="about-section limits">
          <h2>When not to trust it</h2>
          <ul className="points">
            <li>It cannot see when an item sold out, so real demand may be higher.</li>
            <li>It learned from one shop in China. A shop here needs its own sales data.</li>
            <li>The final test covers April to June only, not winter or New Year.</li>
            <li>It misses sudden jumps. {jumpText}</li>
          </ul>
        </section>
      </div>

      <div className="about-columns">
        <AboutSection
          title="What the model uses most"
          info="How much bigger the mistake gets if we scramble that clue"
          wide
        >
          <BarChart rows={clues} nameWidth={222} />
        </AboutSection>
        <AboutSection
          title="Does the order cover the sales?"
          info="Share of days with enough to sell, in the final test"
        >
          <BarChart rows={enough} nameWidth={184} />
          <p className="note formula">
            <span>
              <strong>Order</strong> = forecast + safety extra + extra for spoiling − stock left
            </span>
          </p>
        </AboutSection>
      </div>

      <AboutSection
        title="How we tested it"
        info="Like an exam: learn, practise, then a final test on days it never saw."
      >
        <ol className="parts">
          {PARTS.map(({ name, rows, when }) => (
            <li key={name}>
              <strong>
                {name}: {rows.toLocaleString('en-US')} rows
              </strong>
              <span>{when}</span>
            </li>
          ))}
        </ol>
      </AboutSection>
    </>
  )
}
