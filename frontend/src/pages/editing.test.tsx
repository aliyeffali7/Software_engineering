import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { vi } from "vitest";

import { api, type Customer } from "../api";
import { useLoad } from "../components/ui";
import CustomersPage from "./CustomersPage";
import OrdersPage from "./OrdersPage";

vi.mock("../auth", () => ({ useAuth: () => ({ user: { role: "ADMIN" } }) }));
vi.mock("../api", async (orig) => ({
  ...(await orig<typeof import("../api")>()),
  api: { get: vi.fn(), post: vi.fn(), patch: vi.fn() },
}));

const customer: Customer = { id: 4, full_name: "Murad", phone: "+994500000001", car_brand: "Kia", car_model: "Rio", plate: "10AA123", note: "" };

beforeEach(() => {
  vi.clearAllMocks();
  window.scrollTo = vi.fn();
});

describe("editing and paging", () => {
  it("US-4: editing a customer sends a PATCH with the changed fields", async () => {
    vi.mocked(api.get).mockResolvedValue({ data: [customer] });
    vi.mocked(api.patch).mockResolvedValue({ data: customer });
    render(<CustomersPage />);
    fireEvent.click(await screen.findByLabelText("Düzəlt: Murad"));
    fireEvent.change(screen.getByLabelText("Ad, soyad"), { target: { value: "Murad H." } });
    fireEvent.click(screen.getByText("Yadda saxla"));
    await waitFor(() => expect(api.patch).toHaveBeenCalledWith("/customers/4/", expect.objectContaining({ full_name: "Murad H." })));
    await waitFor(() => expect(screen.queryByText("Yadda saxla")).not.toBeInTheDocument());
    expect(api.post).not.toHaveBeenCalled();
  });

  it("orders: the next page is requested, and a new search goes back to page 1", async () => {
    vi.mocked(api.get).mockResolvedValue({ data: [], headers: { "x-total-count": "120" } });
    render(
      <MemoryRouter>
        <OrdersPage />
      </MemoryRouter>,
    );
    expect(await screen.findByText("Səhifə 1 / 3")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Növbəti →"));
    expect(await screen.findByText("Səhifə 2 / 3")).toBeInTheDocument();
    fireEvent.change(screen.getByRole("textbox"), { target: { value: "Murad" } });
    expect(await screen.findByText("Səhifə 1 / 3")).toBeInTheDocument();
    await waitFor(() => expect(api.get).toHaveBeenLastCalledWith("/orders/", { params: { status: undefined, q: "Murad", page: 1 } }));
  });

  it("useLoad ignores a slow answer to an older search", async () => {
    const resolvers: Record<string, (value: string) => void> = {};
    function Probe({ q }: { q: string }) {
      const [data] = useLoad(() => new Promise<string>((resolve) => (resolvers[q] = resolve)), [q]);
      return <p>{data ?? "…"}</p>;
    }
    const { rerender } = render(<Probe q="old" />);
    rerender(<Probe q="new" />);
    await act(async () => resolvers.new("new result"));
    await act(async () => resolvers.old("old result"));
    expect(screen.getByText("new result")).toBeInTheDocument();
  });
});
