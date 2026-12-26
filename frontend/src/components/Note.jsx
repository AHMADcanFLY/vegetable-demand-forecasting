// A message box. A warning has an icon too, so colour is never the only sign.
export default function Note({ warning = false, children }) {
  return (
    <div className={warning ? 'note warning' : 'note'}>
      {warning && (
        <svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true">
          <path d="M12 3l10 18H2zM12 10v5M12 17.6v.6" />
        </svg>
      )}
      <div>{children}</div>
    </div>
  )
}
