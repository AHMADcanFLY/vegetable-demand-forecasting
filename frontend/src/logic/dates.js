const DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

const toDate = (text) => new Date(text + 'T00:00')

// "2023-06-16" becomes "Friday"
export const weekday = (text) => DAYS[toDate(text).getDay()]

// "2023-06-16" becomes "Fri 16 June 2023", short enough for a phone
export function showDate(text) {
  const date = toDate(text)
  return `${weekday(text).slice(0, 3)} ${date.getDate()} ${MONTHS[date.getMonth()]} ${date.getFullYear()}`
}

// addDays("2023-06-30", 1) gives "2023-07-01"
export function addDays(text, days) {
  const date = toDate(text)
  date.setDate(date.getDate() + days)
  const two = (n) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${two(date.getMonth() + 1)}-${two(date.getDate())}`
}

// The days an order is for: "Saturday 17 June", "Saturday 17 and Sunday 18 June"
// or "Saturday 17 to Monday 19 June"
export function orderDates(today, days) {
  const dayAndDate = (text) => `${weekday(text)} ${toDate(text).getDate()}`
  const month = (text) => MONTHS[toDate(text).getMonth()]
  const first = addDays(today, 1)
  const last = addDays(today, days)

  const end = `${dayAndDate(last)} ${month(last)}`
  if (days === 1) return end
  const start = month(first) === month(last) ? dayAndDate(first) : `${dayAndDate(first)} ${month(first)}`
  return `${start} ${days === 2 ? 'and' : 'to'} ${end}`
}
