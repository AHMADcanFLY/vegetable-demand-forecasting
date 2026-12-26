import { Link } from 'react-router-dom'
import PriceTag from './PriceTag.jsx'
import VegetableIcon from './VegetableIcon.jsx'

// One line of the order list. Pressing it opens the details of that vegetable.
export default function VegetableRow({ vegetable, buyDays, isOpen }) {
  const { code, name, hint, item, result, amount, isChanged } = vegetable

  let info
  if (!result) info = 'Not on sale in the last 3 days'
  else if (isChanged) info = `You changed this from ${result.order} kg`
  else if (result.order === 0) info = 'You already have enough'
  else info = `Should sell ${result.sell}, you have ${result.stock}`

  return (
    <li>
      <Link
        to={`/orders/${code}`}
        className={result ? 'row' : 'row off'}
        aria-current={isOpen ? 'true' : undefined}
      >
        <VegetableIcon name={name} />
        <span className="row-text">
          <strong>{name}</strong> {hint && <span className="hint">({hint})</span>}
          {item.leafy && buyDays > 1 && result && <span className="badge">Spoils fast</span>}
          <span className="row-info">{info}</span>
        </span>
        {result ? <PriceTag kg={amount} isChanged={isChanged} /> : <strong className="no-order">No order</strong>}
      </Link>
    </li>
  )
}
