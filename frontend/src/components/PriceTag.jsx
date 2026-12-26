// The tag with the order amount, the biggest thing on the screen.
// Yellow is our suggestion, dark is the shopkeeper's own amount.
export default function PriceTag({ kg, big = false, isChanged = false }) {
  return (
    <span className={`price-tag${big ? ' big' : ''}${isChanged ? ' changed' : ''}`}>
      <span className="price-tag-kg">{kg}</span> kg
    </span>
  )
}
