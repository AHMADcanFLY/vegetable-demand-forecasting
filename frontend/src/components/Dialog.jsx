import { useEffect, useRef } from 'react'
import './Dialog.css'

// Every pop-up uses this box, so they all look and close the same way.
// <dialog> is part of HTML. showModal() keeps the keyboard inside it, and Escape closes it.
export default function Dialog({ title, onClose, children }) {
  const dialog = useRef(null)

  useEffect(() => {
    const box = dialog.current
    box.showModal()
    return () => box.close()
  }, [])

  return (
    <dialog ref={dialog} className="dialog" aria-labelledby="dialog-title" onCancel={onClose}>
      <div className="dialog-content">
        <div className="dialog-top">
          <button type="button" aria-label="Back" onClick={onClose}>
            <svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true">
              <path d="M15 5l-7 7 7 7" />
            </svg>
          </button>
          <h2 id="dialog-title">{title}</h2>
        </div>
        {children}
      </div>
    </dialog>
  )
}
