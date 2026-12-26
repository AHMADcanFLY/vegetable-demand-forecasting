// The drawings of the 8 vegetables, as SVG so they stay sharp at any size
const DRAWINGS = {
  Eggplant: (
    <>
      <path d="M27 11c8 6 8 24-7 25C6 36 5 24 13 19c6-4 6-10 14-8z" fill="#5b2a6b" />
      <path d="M22 9c2 4 6 6 10 6 1-5-1-8-4-9l2-4-4 1-1 3z" fill="#3f9a4f" />
    </>
  ),
  'Green pepper': (
    <>
      <path d="M12 9c10-3 17 2 16 11-1 8-6 13-15 16 5-6 6-10 4-14-2-5-7-7-5-13z" fill="#3f9a4f" />
      <path d="M13 10c0-4-2-5-4-7" stroke="#1f6b34" strokeWidth="3" fill="none" strokeLinecap="round" />
    </>
  ),
  Zhuyecai: (
    <>
      <path d="M13 36C3 28 3 14 12 6c9 8 10 21 1 30z" fill="#5aae4a" />
      <path d="M27 36c-10-9-9-22 1-30 9 8 9 22-1 30z" fill="#7cc163" />
      <path d="M13 34V13M27 34V13" stroke="#1f6b34" strokeWidth="1.6" strokeLinecap="round" />
    </>
  ),
  Broccoli: (
    <>
      <path d="M16 22h8l2 14H14z" fill="#8fc36b" />
      <g fill="#1f6b34">
      <circle cx="11" cy="17" r="7" />
      <circle cx="29" cy="17" r="7" />
      <circle cx="20" cy="11" r="8" />
      <circle cx="20" cy="20" r="6" />
      </g>
    </>
  ),
  Amaranth: (
    <>
      <path d="M20 36C6 28 5 12 20 4c15 8 14 24 0 32z" fill="#4d8f45" />
      <path d="M20 36V9M20 26l-7-6M20 26l7-6M20 18l-5-4M20 18l5-4" stroke="#b8285a" strokeWidth="2.4" fill="none" strokeLinecap="round" />
    </>
  ),
  Shanghaiqing: (
    <>
      <path d="M20 4c12 0 14 12 8 18H12C6 16 8 4 20 4z" fill="#3f9a4f" />
      <path d="M12 21h16c1 8-2 15-8 15s-9-7-8-15z" fill="#d9efc4" />
      <path d="M20 9v26" stroke="#ffffff" strokeWidth="2" />
    </>
  ),
  'Lotus root': (
    <>
      <circle cx="20" cy="20" r="16" fill="#ecd3b5" stroke="#b98a5e" strokeWidth="2" />
      <g fill="#8a5d38">
      <circle cx="20" cy="20" r="2.4" />
      <circle cx="20" cy="11" r="3" />
      <circle cx="28" cy="16" r="3" />
      <circle cx="27" cy="25.5" r="3" />
      <circle cx="20" cy="29" r="3" />
      <circle cx="12.5" cy="25" r="3" />
      <circle cx="12" cy="15.5" r="3" />
      </g>
    </>
  ),
  Huangbaicai: (
    <>
      <path d="M20 4c14 0 15 32 0 32S6 4 20 4z" fill="#cfe08a" />
      <path d="M20 10v24M20 20l-7-6M20 20l7-6M20 28l-7-5M20 28l7-5" stroke="#8aa63c" strokeWidth="1.8" fill="none" strokeLinecap="round" />
    </>
  ),
}

// The name is always written next to the picture, so screen readers skip the picture
export default function VegetableIcon({ name, size = 38 }) {
  return (
    <svg className="vegetable-icon" viewBox="0 0 40 40" width={size} height={size} aria-hidden="true">
      {DRAWINGS[name]}
    </svg>
  )
}
