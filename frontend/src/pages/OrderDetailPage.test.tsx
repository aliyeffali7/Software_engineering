import { fireEvent, render, screen } from "@testing-library/react";
import { AxiosError, AxiosHeaders } from "axios";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { vi } from "vitest";

import { api, type Order, type PaymentBalance, type User } from "../api";
import OrderDetailPage from "./OrderDetailPage";

const order: Order = {
  id: 7,
  customer: 1,
  customer_name: "Murad",
  customer_phone: "+994501234567",
  mechanic: 2,
  mechanic_name: "Rəşad",
  car_brand: "Toyota",
  car_model: "Prius",
  plate: "10AA123",
  complaint: "",
  status: "COMPLETED",
  status_label: "Tamamlanıb",
  discount: "0.00",
  created_at: "2026-12-01T10:00:00",
  completed_at: "2026-12-01T12:00:00",
  totals: { services: "20.00", products: "18.00", subtotal: "38.00", discount: "0.00", total: "38.00" },
  payment: { paid: "10.00", debt: "28.00", status: "PARTIAL", status_label: "Qismən ödənilib" },
  services: [{ id: 1, name: "Yağ dəyişmə", price: "20.00" }],
  products: [
    { id: 3, product: 9, product_name: "Yağ filtri", product_code: "OF-1", quantity: 1, unit_price: "18.00", line_total: "18.00" },
  ],
};

const balance: PaymentBalance = {
  order: 7,
  total: "38.00",
  paid: "10.00",
  debt: "28.00",
  status: "PARTIAL",
  status_label: "Qismən ödənilib",
  payments: [{ id: 1, amount: "10.00", method: "CASH", method_label: "Nağd", note: "", created_at: "2026-12-01T12:00:00", created_by_name: "Əli" }],
};

let currentUser: User;

vi.mock("../auth", () => ({ useAuth: () => ({ user: currentUser }) }));
vi.mock("../api", async (orig) => {
  const actual = await orig<typeof import("../api")>();
  return {
    ...actual,
    api: {
      get: vi.fn((url: string) => Promise.resolve({ data: url.startsWith("/payments/") ? balance : order })),
      post: vi.fn(),
      delete: vi.fn(),
    },
  };
});

function renderPage() {
  render(
    <MemoryRouter initialEntries={["/orders/7"]}>
      <Routes>
        <Route path="/orders/:id" element={<OrderDetailPage />} />
      </Routes>
    </MemoryRouter>,
  );
}

const mechanic: User = { id: 2, email: "u@x", full_name: "Rəşad", first_name: "", last_name: "", role: "MECHANIC", phone: "" };

describe("OrderDetailPage", () => {
  it("R4: a completed order shows the lock message and no edit forms", async () => {
    currentUser = { ...mechanic, role: "ADMIN" };
    renderPage();
    expect(await screen.findByText(/kilidlidir \(R4\)/)).toBeInTheDocument();
    expect(screen.queryByText("+ Hissə")).not.toBeInTheDocument();
    expect(screen.getByText("Yenidən aç")).toBeInTheDocument();
  });

  it("R8: a mechanic sees no cost column and cannot reopen", async () => {
    currentUser = mechanic;
    renderPage();
    expect(await screen.findByText("Yağ filtri")).toBeInTheDocument();
    expect(screen.queryByText("Maya (FIFO)")).not.toBeInTheDocument();
    expect(screen.queryByText("Mənfəət")).not.toBeInTheDocument();
    expect(screen.queryByText("Yenidən aç")).not.toBeInTheDocument();
  });

  it("R9: admin sees the debt, and an overpayment shows the rule error", async () => {
    currentUser = { ...mechanic, role: "ADMIN" };
    const response = {
      status: 400,
      data: { rule: "R9", detail: "Ödəniş (50 AZN) sifarişin borcundan (28 AZN) çox ola bilməz." },
      statusText: "",
      headers: {},
      config: { headers: new AxiosHeaders() },
    };
    vi.mocked(api.post).mockRejectedValueOnce(new AxiosError("bad", "400", undefined, undefined, response));
    renderPage();
    expect(await screen.findByText("Ödənişlər")).toBeInTheDocument();
    expect(screen.getAllByText("Qismən ödənilib").length).toBeGreaterThan(0);
    fireEvent.change(await screen.findByLabelText("Ödəniş məbləği"), { target: { value: "50" } });
    fireEvent.click(screen.getByText("Ödənişi qəbul et"));
    expect(await screen.findByText(/R9: Ödəniş \(50 AZN\)/)).toBeInTheDocument();
  });

  it("R8: a mechanic gets no payments panel", async () => {
    currentUser = mechanic;
    renderPage();
    expect(await screen.findByText("Yağ filtri")).toBeInTheDocument();
    expect(screen.queryByText("Ödənişlər")).not.toBeInTheDocument();
  });
});
