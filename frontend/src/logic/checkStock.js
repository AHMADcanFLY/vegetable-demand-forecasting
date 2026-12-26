// Checks what the shopkeeper typed. Empty is fine and means nothing is left.
export function findMistake(typed) {
  const text = typed.trim()
  if (/^\d{0,4}$/.test(text)) return null
  if (/^\d+[.,]\d+$/.test(text)) return 'Use whole kg, like 3.'
  return 'Use numbers only, like 6.'
}

// Fresh vegetables do not last long, so stock for 3 days or more is probably a typing mistake
export function isUnusual(typed, sellInOneDay) {
  const kg = Number(typed)
  return !findMistake(typed) && kg > 0 && kg >= 3 * sellInOneDay
}
