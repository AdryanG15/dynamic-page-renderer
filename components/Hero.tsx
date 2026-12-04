export type HeroProps = {
  eyebrow?: string;
  title: string;
  subtitle?: string;
  cta?: string;
};

export default function Hero({ eyebrow, title, subtitle, cta }: HeroProps) {
  return (
    <section className="hero">
      {eyebrow && <p className="eyebrow">{eyebrow}</p>}
      <h1>{title}</h1>
      {subtitle && <p className="subtitle">{subtitle}</p>}
      {cta && (
        <button className="cta" type="button">
          {cta}
        </button>
      )}
    </section>
  );
}
