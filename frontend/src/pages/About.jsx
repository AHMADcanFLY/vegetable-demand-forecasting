import { NavLink } from 'react-router-dom'
import AboutData from './AboutData.jsx'
import AboutModel from './AboutModel.jsx'
import './About.css'

// Two tabs with their own address: /about for the data, /about/model for the model
export default function About({ tab }) {
  return (
    <main className="page about">
      <nav className="tabs" aria-label="About">
        <NavLink to="/about" end>
          The data
        </NavLink>
        <NavLink to="/about/model">The model</NavLink>
      </nav>
      {tab === 'model' ? <AboutModel /> : <AboutData />}
    </main>
  )
}
