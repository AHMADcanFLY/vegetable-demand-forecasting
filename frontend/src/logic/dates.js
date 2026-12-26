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
