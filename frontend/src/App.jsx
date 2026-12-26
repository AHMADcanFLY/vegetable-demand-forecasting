import { Navigate, Route, Routes } from 'react-router-dom'
import Menu from './components/Menu.jsx'
import Home from './pages/Home.jsx'
import Orders from './pages/Orders.jsx'
import Stock from './pages/Stock.jsx'
import Send from './pages/Send.jsx'
import Sent from './pages/Sent.jsx'
import About from './pages/About.jsx'
import Help from './pages/Help.jsx'

// The menu stays on screen. Only the page inside <Routes> changes.
export default function App() {
  return (
    <div className="app">
      <Menu />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/orders" element={<Orders />} />
        <Route path="/stock" element={<Stock />} />
        <Route path="/send" element={<Send />} />
        <Route path="/sent" element={<Sent />} />
        <Route path="/about" element={<About />} />
        <Route path="/help" element={<Help />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  )
}
