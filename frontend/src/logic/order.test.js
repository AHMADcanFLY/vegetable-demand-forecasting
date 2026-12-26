// Run with: npm test
// Checks the formula with the real forecasts and the numbers in our design.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import { totalOrder, workOutDay, workOutOrder } from './order.js'
import { VEGETABLES } from './vegetables.js'

const { days } = JSON.parse(readFileSync(new URL('../../public/forecasts.json', import.meta.url)))
const dayOf = (date) => days.find((d) => d.today === date)
const code = (name) => VEGETABLES.find((v) => v.name === name).code

const STOCK = {
  [code('Eggplant')]: 6,
  [code('Green pepper')]: 8,
  [code('Zhuyecai')]: 3,
  [code('Broccoli')]: 5,
  [code('Amaranth')]: 0,
  [code('Shanghaiqing')]: 1,
  [code('Lotus root')]: 3,
}
const friday = (buyDays, stock = STOCK) => workOutDay(dayOf('2023-06-16'), buyDays, stock)

test('a simple example worked out by hand', () => {
  // 10 kg + 50% extra = 15 kg. 25% spoils, so 15 / 0.75 = 20 kg. 4 kg are left, so buy 16 kg.
  const item = { loss_rate_pct: 25, plans: [{ days: 1, forecast_kg: 10, extra_share: 0.5, reason: '' }] }
  const { sell, extra, spoil, order } = workOutOrder(item, 1, 4)
  assert.deepEqual({ sell, extra, spoil, order }, { sell: 10, extra: 5, spoil: 5, order: 16 })
})

test('broccoli has the same steps as in the design', () => {
  const { sell, extra, spoil, stock, order } = friday(1).find((v) => v.name === 'Broccoli').result
  assert.deepEqual({ sell, extra, spoil, stock, order }, { sell: 16, extra: 5, spoil: 2, stock: 5, order: 18 })
})

test('every order for Saturday is the same as in the design', () => {
  const orders = friday(1).map((v) => v.result && v.result.order)
  assert.deepEqual(orders, [23, 25, 28, 18, 16, 10, 9, null])
})

test('the totals for 1, 2 and 3 days, no stock and the festival are the same as in the design', () => {
  assert.equal(totalOrder(friday(1)), 129)
  assert.equal(totalOrder(friday(2)), 271)
  assert.equal(totalOrder(friday(3)), 359)
  assert.equal(totalOrder(friday(1, {})), 155)
  assert.equal(totalOrder(workOutDay(dayOf('2023-06-21'), 1, STOCK)), 147)
})

test('an own amount replaces our suggestion, and the total follows', () => {
  const vegetables = workOutDay(dayOf('2023-06-16'), 1, STOCK, { [code('Broccoli')]: 21 })
  const broccoli = vegetables.find((v) => v.name === 'Broccoli')
  assert.equal(broccoli.amount, 21)
  assert.equal(broccoli.result.order, 18)
  assert.equal(broccoli.isChanged, true)
  assert.equal(totalOrder(vegetables), 132)
})

test('with more stock than needed the order is 0, never negative', () => {
  const eggplant = friday(1, { [code('Eggplant')]: 40 })[0].result
  assert.equal(eggplant.order, 0)
  assert.equal(eggplant.tooMuch, 11)
})

test('the steps always add up, for every day, vegetable and stock', () => {
  for (const day of days)
    for (const buyDays of [1, 2, 3])
      for (const kg of [0, 1, 7, 25, 90])
        for (const v of workOutDay(day, buyDays, Object.fromEntries(VEGETABLES.map((x) => [x.code, kg])))) {
          if (!v.result) continue
          const { sell, extra, spoil, stock, order, tooMuch } = v.result
          assert.equal(sell + extra + spoil - stock, order - tooMuch)
          assert.ok(sell >= 0 && extra >= 0 && spoil >= 0 && order >= 0)
        }
})
