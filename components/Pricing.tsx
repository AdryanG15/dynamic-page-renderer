type Plan = {
  name: string;
  price: string;
  description?: string;
  features: string[];
};

export type PricingProps = {
  title?: string;
  plans: Plan[];
};

export default function Pricing({ title, plans }: PricingProps) {
  return (
    <section className="pricing">
      {title && <h2>{title}</h2>}
      <div className="plans">
        {plans.map((plan) => (
          <article className="plan" key={plan.name}>
            <h3>{plan.name}</h3>
            <p className="price">{plan.price}</p>
            {plan.description && (
              <p className="plan-description">{plan.description}</p>
            )}
            <ul>
              {plan.features.map((feature) => (
                <li key={feature}>{feature}</li>
              ))}
            </ul>
          </article>
        ))}
      </div>
    </section>
  );
}
