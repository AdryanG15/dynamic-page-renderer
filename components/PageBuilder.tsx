import type { ComponentType } from "react";

import Hero from "./Hero";
import Pricing from "./Pricing";

export type Section = {
  type: string;
  props: Record<string, unknown>;
};

// Allowlist: only components registered here can ever be rendered.
// Any unknown "type" coming from the CMS is skipped safely.
const registry: Record<string, ComponentType<any>> = {
  hero: Hero,
  pricing: Pricing,
};

type PageBuilderProps = {
  sections: Section[];
};

export default function PageBuilder({ sections }: PageBuilderProps) {
  return (
    <>
      {sections.map((section, index) => {
        const Component = registry[section.type];

        if (!Component) {
          console.warn(
            `PageBuilder: unknown component type "${section.type}" skipped.`,
          );
          return null;
        }

        return <Component key={`${section.type}-${index}`} {...section.props} />;
      })}
    </>
  );
}
