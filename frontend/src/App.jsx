import { useEffect } from 'react'
import { Navigate, Route, Routes, useLocation } from 'react-router-dom'
import Menu from './components/Menu.jsx'
import { useAppData } from './logic/AppData.jsx'
import About from './pages/About.jsx'
import Help from './pages/Help.jsx'
import Home from './pages/Home.jsx'
import Orders from './pages/Orders.jsx'
import Send from './pages/Send.jsx'
import Sent from './pages/Sent.jsx'
import Stock from './pages/Stock.jsx'

// The menu stays on screen. Only the page below it changes.
export default function App() {
  const { status } = useAppData()
  const page = useLocation().pathname.split('/')[1]

  // Every page starts at the top
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [page])

  return (
    <div className="app">
      <Menu />
      {status === 'loading' && <Message title="Loading the forecast" text="This takes a moment." />}
      {status === 'failed' && (
        <Message title="We could not load the forecast" text="Check your internet, then open Taza again." />
      )}
      {status === 'ready' && (
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/orders/:code?" element={<Orders />} />
          <Route path="/stock" element={<Stock />} />
          <Route path="/send" element={<Send />} />
          <Route path="/sent" element={<Sent />} />
          <Route path="/about" element={<About />} />
          <Route path="/about/model" element={<About tab="model" />} />
          <Route path="/help" element={<Help />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      )}
    </div>
  )
}

function Message({ title, text }) {
  return (
    <main className="page" role="status">
      <h1>{title}</h1>
      <p>{text}</p>
    </main>
  )
}
