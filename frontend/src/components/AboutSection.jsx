// One part of the About page: a title, a short line about how to read it, and the chart or text below
export default function AboutSection({ title, info, wide = false, children }) {
  return (
    <section className={wide ? 'about-section wide' : 'about-section'}>
      <h2>{title}</h2>
      {info && <p className="about-info">{info}</p>}
      {children}
    </section>
  )
}
