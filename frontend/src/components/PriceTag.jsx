// The yellow tag with the order amount, the biggest thing on the screen
export default function PriceTag({ kg, big = false }) {
  return (
    <span className={big ? 'price-tag big' : 'price-tag'}>
      <span className="price-tag-kg">{kg}</span> kg
    </span>
  )
}
