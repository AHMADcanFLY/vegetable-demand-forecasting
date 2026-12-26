import AboutSection from '../components/AboutSection.jsx'
import { BarChart, ColumnChart, MonthMap } from '../components/Charts.jsx'
import about from '../data/about.json'
import { nameOf } from '../logic/vegetables.js'

// about.json is written by src/make_about.py, so these are always the numbers of our own project
const { data, patterns } = about

const count = (number) => number.toLocaleString('en-US')

const STEPS = [
  { number: data.sales_in_file, text: 'sales in the original file' },
  { number: data.sales_used, text: `sales used, from the ${data.items_kept} items we kept` },
  { number: data.daily_records, text: 'daily records after adding sales up per day' },
]

const FIXED = [
  { number: data.returns, text: 'returns subtracted' },
  { number: data.large_totals, text: 'very large daily totals limited' },
  { number: data.wrong_prices, text: 'impossible buying prices replaced' },
  { number: data.closed_days, text: 'days the shop was closed, kept separate' },
]

const weekdays = patterns.weekdays.map(({ day, index }) => ({
  name: day,
  value: index,
  label: index,
  isMain: index > 100,
}))

const seasons = patterns.seasons.map((item) => ({ name: nameOf(item.item_code), values: item.kg_per_month }))

// "5 days before" on a laptop, "5 before" on a phone
const daysWord = <span className="long-name">days </span>
const DAY_NAMES = { '-5': <>5 {daysWord}before</>, 0: 'New Year', 5: <>5 {daysWord}after</> }
const newYear = patterns.new_year.map(({ day, times_normal: times }) => {
  const isRush = times >= 3
  return { name: DAY_NAMES[day], value: times, label: isRush && <>{times.toFixed(1)}<span className="long-name">×</span></>, isMain: isRush }
})

const festivals = [
  { name: 'A normal day', value: 1, label: '1×' },
  ...patterns.festivals.map(({ name, times_normal: times }) => ({
    name,
    value: times,
    label: `${times.toFixed(1)}×`,
    isMain: true,
  })),
]

export default function AboutData() {
  return (
    <>
      <div>
        <h1>{count(data.daily_records)} daily records, built from real sales</h1>
        <p>One supermarket in China, July 2020 to June 2023.</p>
      </div>

      <ol className="flow">
        {STEPS.map(({ number, text }) => (
          <li key={text}>
            <strong className="big-number">{count(number)}</strong>
            {text}
          </li>
        ))}
      </ol>

      <div className="about-columns">
        <AboutSection title="Weekends sell more" info="100 is a usual day, average of our 8 vegetables">
          <ColumnChart rows={weekdays} />
        </AboutSection>
        <AboutSection title="Each vegetable has its season" info="Darker means it sells more in that month" wide>
          <MonthMap rows={seasons} />
        </AboutSection>
      </div>

      <div className="about-columns">
        <AboutSection
          title="Sales jump before Chinese New Year"
          info="Compared with a normal day, average of 3 years. The gap is the day before New Year, when the shop was closed."
          wide
        >
          <ColumnChart rows={newYear} className="new-year" />
        </AboutSection>
        <AboutSection title="Smaller festivals also matter" info="Sales on the day, average of 3 years">
          <BarChart rows={festivals} nameWidth={112} />
        </AboutSection>
      </div>

      <div className="about-columns">
        <AboutSection title="What we fixed" wide>
          <ul className="fixed">
            {FIXED.map(({ number, text }) => (
              <li key={text}>
                <strong className="big-number">{count(number)}</strong>
                {text}
              </li>
            ))}
          </ul>
        </AboutSection>
        <AboutSection title="What we were careful about">
          <ul className="points">
            <li>
              <strong>We only used items sold on at least 365 days,</strong> so the model has enough days to learn from.
            </li>
            <li>
              <strong>Festival rushes stayed in,</strong> because they are real sales, not mistakes.
            </li>
            <li>
              <strong>Every clue comes from before the day we predict,</strong> so the model never sees the answer.
            </li>
          </ul>
        </AboutSection>
      </div>
    </>
  )
}
