import { orderDates } from './dates.js'
import { totalOrder } from './order.js'

// The WhatsApp message, one line for each vegetable we really order.
// A second message says "Changed order", so the supplier knows which one to use.
export function orderMessage(vegetables, today, days, sentBefore) {
  return [
    `${sentBefore ? 'Changed order' : 'Order'} for ${orderDates(today, days)}`,
    ...vegetables.filter((v) => v.amount > 0).map((v) => `${v.name}: ${v.amount} kg`),
    `Total: ${totalOrder(vegetables)} kg`,
  ]
}

// WhatsApp opens with the text ready. The shopkeeper picks the supplier and presses send.
// encodeURIComponent keeps spaces and new lines safe inside a web address.
export const whatsAppLink = (lines) => `https://wa.me/?text=${encodeURIComponent(lines.join('\n'))}`
