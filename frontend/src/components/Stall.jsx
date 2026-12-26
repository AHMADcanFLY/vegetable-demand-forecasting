import { Link } from 'react-router-dom'
import VegetableIcon from './VegetableIcon.jsx'

// 13 stripes on a laptop. The phone hides 4, so the shade always ends in yellow.
const STRIPES = Array.from({ length: 13 }, (_, i) => i)

export default function Stall({ vegetables }) {
  return (
    <div className="stall">
      <div className="shade" aria-hidden="true">
        {STRIPES.map((i) => (
          <span key={i} />
        ))}
      </div>
      <ul className="shelf">
        {vegetables.map(({ code, name, result, amount, isChanged }) => (
          <li key={code}>
            <Link to={`/orders/${code}`} className={result ? 'crate' : 'crate off'}>
              <VegetableIcon name={name} size={106} />
              <strong>{name}</strong>
              {result ? (
                <span className={isChanged ? 'crate-kg changed' : 'crate-kg'}>
                  <span>{amount}</span> kg
                </span>
              ) : (
                <span className="crate-kg none">No order</span>
              )}
            </Link>
          </li>
        ))}
      </ul>
    </div>
  )
}
