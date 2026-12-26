// Remembers things in the browser, so a refresh does not lose them.
// If the browser blocks storage, the app still works but forgets after a refresh.
const KEY = 'taza-'

export function load(name, fallback) {
  try {
    const saved = localStorage.getItem(KEY + name)
    return saved === null ? fallback : JSON.parse(saved)
  } catch {
    return fallback
  }
}

export function save(name, value) {
  try {
    localStorage.setItem(KEY + name, JSON.stringify(value))
  } catch {
    // Nothing to do: the value stays in the app until it is closed
  }
}
