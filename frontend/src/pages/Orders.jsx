import { useAppData } from '../logic/AppData.jsx'
import { totalOrder, workOutDay } from '../logic/order.js'

// A plain table for now, to see that the formula works. Step 3 turns it into the designed page.
export default function Orders() {
  const { day } = useAppData()
  const vegetables = workOutDay(day, 1)

  return (
    <main className="page">
      <h1>Orders</h1>
      <p>{totalOrder(vegetables)} kg in total, with no stock entered yet</p>
      <div className="table-box">
        <table>
          <thead>
            <tr>
              <th>Vegetable</th>
              <th>Should sell</th>
              <th>Extra, to be safe</th>
              <th>Extra, because some spoils</th>
              <th>Order</th>
            </tr>
          </thead>
          <tbody>
            {vegetables.map(({ code, name, result }) => (
              <tr key={code}>
                <th scope="row">{name}</th>
                {result ? (
                  <>
                    <td>{result.sell} kg</td>
                    <td>{result.extra} kg</td>
                    <td>{result.spoil} kg</td>
                    <td>
                      <strong>{result.order} kg</strong>
                    </td>
                  </>
                ) : (
                  <td colSpan="4">Not on sale</td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  )
}
