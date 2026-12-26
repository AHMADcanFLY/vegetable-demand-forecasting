import { Link, NavLink, useLocation } from 'react-router-dom'
import DayPicker from './DayPicker.jsx'

// "short" is the name on the phone, where five buttons share one row
const PAGES = [
  { to: '/', name: 'Home', short: 'Home', icon: 'M4 11l8-7 8 7v9h-5v-6H9v6H4z' },
  { to: '/orders', name: 'Orders', short: 'Orders', icon: 'M5 3h14v18l-3.5-2-3.5 2-3.5-2L5 21zM9 8h6M9 12h6' },
  { to: '/stock', name: 'Stock', short: 'Stock', icon: 'M3 8l9-5 9 5v9l-9 5-9-5zM3 8l9 5 9-5M12 13v9' },
  { to: '/about', name: 'About', short: 'About', icon: 'M12 3a9 9 0 100 18 9 9 0 000-18zM12 11v6M12 7.5v.5' },
  {
    to: '/help',
    name: 'Need help?',
    short: 'Help?',
    icon: 'M12 3a9 9 0 100 18 9 9 0 000-18zM9.5 9.5a2.5 2.5 0 113.8 2.1c-.8.5-1.3 1-1.3 1.9M12 16.5v.3',
  },
]

// One menu for both sizes: a top bar on a laptop, a bottom bar on a phone (see styles.css)
export default function Menu() {
  // Checking and sending is a part of Orders, so Orders stays marked there
  const isSending = ['/send', '/sent'].includes(useLocation().pathname)

  return (
    <header className="top-bar">
      <Link to="/" className="logo" aria-label="Taza, home">
        Taza
      </Link>
      <nav className="menu" aria-label="Main">
        {PAGES.map((page) => (
          <NavLink
            key={page.to}
            to={page.to}
            className={({ isActive }) =>
              isActive || (isSending && page.to === '/orders') ? 'menu-link active' : 'menu-link'
            }
          >
            <svg className="menu-icon" viewBox="0 0 24 24" aria-hidden="true">
              <path d={page.icon} />
            </svg>
            <span className="long-name">{page.name}</span>
            <span className="short-name">{page.short}</span>
          </NavLink>
        ))}
      </nav>
      <DayPicker />
    </header>
  )
}
