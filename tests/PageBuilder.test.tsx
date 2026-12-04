import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import PageBuilder from "../components/PageBuilder";
import cmsData from "../data/data.json";

const hero = {
  type: "hero",
  props: {
    title: "Hello world",
    subtitle: "A subtitle",
    cta: "Click me",
  },
};

const pricing = {
  type: "pricing",
  props: {
    title: "Plans",
    plans: [{ name: "Starter", price: "$0", features: ["One page"] }],
  },
};

afterEach(() => {
  vi.restoreAllMocks();
});

describe("PageBuilder", () => {
  it("renders the components listed in the CMS data", () => {
    render(<PageBuilder sections={[hero, pricing]} />);

    expect(
      screen.getByRole("heading", { name: "Hello world" }),
    ).toBeInTheDocument();
    expect(screen.getByText("Starter")).toBeInTheDocument();
  });

  it("does not crash when the CMS requests an unknown component type", () => {
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});

    expect(() =>
      render(
        <PageBuilder
          sections={[{ type: "slider", props: { images: [] } }, hero]}
        />,
      ),
    ).not.toThrow();

    expect(
      screen.getByRole("heading", { name: "Hello world" }),
    ).toBeInTheDocument();
    expect(warn).toHaveBeenCalledWith(
      'PageBuilder: unknown component type "slider" skipped.',
    );
  });

  it("renders nothing for an unknown component type", () => {
    vi.spyOn(console, "warn").mockImplementation(() => {});

    const { container } = render(
      <PageBuilder sections={[{ type: "slider", props: {} }]} />,
    );

    expect(container).toBeEmptyDOMElement();
  });

  it("handles the real data.json file, including its unsupported slider", () => {
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});

    render(<PageBuilder sections={cmsData} />);

    expect(
      screen.getByRole("heading", {
        name: "Ship pages without shipping code.",
      }),
    ).toBeInTheDocument();
    expect(screen.getByText("Simple pricing")).toBeInTheDocument();
    expect(warn).toHaveBeenCalledWith(
      'PageBuilder: unknown component type "slider" skipped.',
    );
  });
});
