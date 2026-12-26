import assert from 'node:assert/strict'
import test from 'node:test'
import { orderDates } from './dates.js'
import { orderMessage, whatsAppLink } from './message.js'

const VEGETABLES = [
  { name: 'Eggplant', amount: 23 },
  { name: 'Broccoli', amount: 21 },
  { name: 'Lotus root', amount: 0 },
]

test('the dates of an order for 1, 2 and 3 days', () => {
  assert.equal(orderDates('2023-06-16', 1), 'Saturday 17 June')
  assert.equal(orderDates('2023-06-16', 2), 'Saturday 17 and Sunday 18 June')
  assert.equal(orderDates('2023-06-16', 3), 'Saturday 17 to Monday 19 June')
  assert.equal(orderDates('2023-06-29', 2), 'Friday 30 June and Saturday 1 July')
})

test('the message leaves out vegetables with 0 kg', () => {
  const lines = orderMessage(VEGETABLES, '2023-06-16', 1, false)
  assert.deepEqual(lines, ['Order for Saturday 17 June', 'Eggplant: 23 kg', 'Broccoli: 21 kg', 'Total: 44 kg'])
})

test('a second message says that the order changed', () => {
  assert.equal(orderMessage(VEGETABLES, '2023-06-16', 1, true)[0], 'Changed order for Saturday 17 June')
})

test('WhatsApp gets the same text back from the link', () => {
  const lines = orderMessage(VEGETABLES, '2023-06-16', 1, false)
  assert.equal(new URL(whatsAppLink(lines)).searchParams.get('text'), lines.join('\n'))
})
