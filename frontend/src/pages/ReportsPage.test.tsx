import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { vi } from "vitest";

import { api } from "../api";
import ReportsPage from "./ReportsPage";

const monthly = [
  { month: "2026-11", label: "Noy 2026", orders: 3, revenue: "300.00", cost: "100.00", profit: "200.00", collected: "250.00" },
  { month: "2026-12", label: "Dek 2026", orders: 1, revenue: "100.00", cost: "40.00", profit: "60.00", collected: "0" },
];

vi.mock("../api", async (orig) => {
  const actual = await orig<typeof import("../api")>();
  return {
    ...actual,
    api: {
      get: vi.fn((url: string) => {
        if (url.includes("monthly")) return Promise.resolve({ data: { months: monthly } });
        if (url.includes("top-products"))
          return Promise.resolve({
            data: { products: [{ code: "OF-1", name: "Yağ filtri", quantity: 7, revenue: "126.00", cost: "70.00", profit: "56.00" }] },
          });
        return Promise.resolve({ data: { mechanics: [{ mechanic: "Rəşad Usta", orders: 4, services: "80.00", revenue: "400.00" }] } });
      }),
    },
  };
});

describe("ReportsPage", () => {
  it("shows period totals, the chart, its table and the bar lists", async () => {
    render(
      <MemoryRouter>
        <ReportsPage />
      </MemoryRouter>,
    );
    expect(await screen.findByRole("img", { name: /Aylıq gəlir/ })).toBeInTheDocument();
    expect(screen.getAllByText("400.00 ₼").length).toBeGreaterThan(0); // revenue total
    expect(screen.getByText("Noy 2026", { selector: "td" })).toBeInTheDocument();
    expect(await screen.findByText("7 əd.")).toBeInTheDocument();
    expect(await screen.findByText("4 sifariş")).toBeInTheDocument();
  });

  it("asks the API again when the period changes", async () => {
    render(
      <MemoryRouter>
        <ReportsPage />
      </MemoryRouter>,
    );
    await screen.findByRole("img", { name: /Aylıq gəlir/ });
    fireEvent.change(screen.getByLabelText("Hesabat dövrü"), { target: { value: "12" } });
    expect(vi.mocked(api.get)).toHaveBeenCalledWith("/reports/monthly/", { params: { months: 12 } });
  });

  it("shows a tooltip when a month gets focus", async () => {
    render(
      <MemoryRouter>
        <ReportsPage />
      </MemoryRouter>,
    );
    const band = await screen.findByLabelText(/^Dek 2026: Gəlir/);
    fireEvent.focus(band);
    expect(screen.getByRole("status")).toHaveTextContent("Sifariş: 1");
  });
});
