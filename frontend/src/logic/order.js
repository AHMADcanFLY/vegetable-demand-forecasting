import { VEGETABLES } from './vegetables.js'

// order = forecast x (1 + safety extra) / (1 - loss rate) - stock left, never below 0
// Everything is in whole kg, so the steps on the screen always add up.
export function workOutOrder(item, days, stock = 0) {
  const plan = item.plans.find((p) => p.days === days)
  const withExtra = plan.forecast_kg * (1 + plan.extra_share)
  const needed = Math.round(withExtra / (1 - item.loss_rate_pct / 100))

  const sell = Math.round(plan.forecast_kg)
  // Rounding can make the parts 1 kg too big, so the extra never goes past what is needed
  const extra = Math.min(Math.round(withExtra - plan.forecast_kg), needed - sell)

  return {
    sell,
    extra,
    spoil: needed - sell - extra,
    stock,
    order: Math.max(needed - stock, 0),
    tooMuch: Math.max(stock - needed, 0),
    reason: plan.reason,
  }
}

// One entry for each vegetable of a day. "result" is null when it is not on sale.
// "result.order" is what we suggest. "amount" is what will be ordered: the shopkeeper's own
// amount if there is one, or else our suggestion.
export function workOutDay(day, days, stock = {}, changes = {}) {
  return VEGETABLES.map((vegetable) => {
    const item = day.items.find((i) => i.item_code === vegetable.code)
    const result = item.on_sale ? workOutOrder(item, days, stock[vegetable.code]) : null
    const amount = result ? (changes[vegetable.code] ?? result.order) : 0
    return { ...vegetable, item, result, amount, isChanged: result !== null && amount !== result.order }
  })
}

export function totalOrder(vegetables) {
  return vegetables.reduce((sum, v) => sum + v.amount, 0)
}
