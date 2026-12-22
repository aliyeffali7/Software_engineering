import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { api, type Customer, type Order, type User } from "../api";
import { useAuth } from "../auth";
import { Plus } from "lucide-react";

import { Empty, ErrorBox, FormCard, PageHeader, Pager, SearchBox, useAction, useLoad } from "../components/ui";
import { date, money, paymentClass, statusClass } from "../format";

const PAGE_SIZE = 50; // same as PAGE_SIZE in backend/orders/views.py

export default function OrdersPage() {
  const { user } = useAuth();
  const isAdmin = user?.role === "ADMIN";
  const [status, setStatus] = useState("");
  const [q, setQ] = useState("");
  const [showForm, setShowForm] = useState(false);

  const [page, setPage] = useState(1);

  const [result, error, reload] = useLoad(
    () =>
      api
        .get<Order[]>("/orders/", { params: { status: status || undefined, q: q || undefined, page } })
        .then((r) => ({ orders: r.data, total: Number(r.headers["x-total-count"] ?? r.data.length) })),
    [status, q, page],
  );
  const orders = result?.orders;

  const search = (value: string) => {
    setQ(value);
    setPage(1);
  };
  const filter = (value: string) => {
    setStatus(value);
    setPage(1);
  };

  return (
    <>
      <PageHeader
        title={isAdmin ? "Sifarişlər" : "Mənim sifarişlərim"}
        subtitle={isAdmin ? (result ? `${result.total} sifariş` : undefined) : "Yalnız sizə təyin olunan sifarişlər görünür (R8)"}
        actions={
          isAdmin &&
          !showForm && (
            <button className="btn btn-primary" onClick={() => setShowForm(true)}>
              <Plus size={16} /> Yeni sifariş
            </button>
          )
        }
      />
      {showForm && <NewOrderForm onCreated={reload} onClose={() => setShowForm(false)} />}

      <div className="toolbar">
        <SearchBox placeholder="Nömrə, müştəri və ya sifariş №" value={q} onChange={search} />
        <div className="segmented" role="group" aria-label="Status">
          {[
            ["", "Hamısı"],
            ["OPEN", "Açıq"],
            ["COMPLETED", "Tamamlanıb"],
            ["CANCELLED", "Ləğv edilib"],
          ].map(([value, label]) => (
            <button type="button" key={value} className={status === value ? "on" : ""} onClick={() => filter(value)} aria-pressed={status === value}>
              {label}
            </button>
          ))}
        </div>
      </div>

      <ErrorBox message={error} />
      <section className="card card-table">
        {orders && orders.length === 0 && <Empty>Sifariş yoxdur.</Empty>}
        {orders && orders.length > 0 && (
          <table>
            <thead>
              <tr>
                <th>№</th>
                <th>Müştəri</th>
                <th>Avtomobil</th>
                <th>Usta</th>
                <th>Status</th>
                <th>Tarix</th>
                <th className="num">Məbləğ</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((o) => (
                <tr key={o.id}>
                  <td>
                    <Link to={`/orders/${o.id}`} className="id-link">
                      #{o.id}
                    </Link>
                  </td>
                  <td>{o.customer_name}</td>
                  <td>
                    {o.car_brand} {o.car_model} {o.plate && <span className="plate">{o.plate}</span>}
                  </td>
                  <td>{o.mechanic_name ?? "—"}</td>
                  <td>
                    <span className={statusClass[o.status]}>{o.status_label}</span>
                    {o.payment && o.payment.status !== "PAID" && (
                      <span className={paymentClass[o.payment.status]}> {o.payment.status_label}</span>
                    )}
                  </td>
                  <td>{date(o.created_at)}</td>
                  <td className="num">{money(o.totals.total)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
      {result && <Pager page={page} pageSize={PAGE_SIZE} total={result.total} onChange={setPage} />}
    </>
  );
}

function NewOrderForm({ onCreated, onClose }: { onCreated: () => void; onClose: () => void }) {
  const navigate = useNavigate();
  const [customers] = useLoad(() => api.get<Customer[]>("/customers/").then((r) => r.data));
  const [mechanics] = useLoad(() => api.get<User[]>("/auth/mechanics/").then((r) => r.data));
  const [customer, setCustomer] = useState("");
  const [mechanic, setMechanic] = useState("");
  const [complaint, setComplaint] = useState("");
  const { busy, error, run } = useAction();

  async function submit(e: FormEvent) {
    e.preventDefault();
    let id = 0;
    const ok = await run(async () => {
      const res = await api.post<Order>("/orders/", {
        customer: Number(customer),
        mechanic: mechanic ? Number(mechanic) : null,
        complaint,
      });
      id = res.data.id;
    });
    if (ok) {
      onCreated();
      navigate(`/orders/${id}`);
    }
  }

  return (
    <FormCard title="Yeni sifariş" onClose={onClose} onSubmit={submit} className="form-grid">
      <ErrorBox message={error} />
      <label>
        Müştəri
        <select value={customer} onChange={(e) => setCustomer(e.target.value)} required>
          <option value="">Seçin…</option>
          {customers?.map((c) => (
            <option key={c.id} value={c.id}>
              {c.full_name} — {c.plate || c.phone}
            </option>
          ))}
        </select>
      </label>
      <label>
        Usta
        <select value={mechanic} onChange={(e) => setMechanic(e.target.value)}>
          <option value="">Təyin edilməyib</option>
          {mechanics?.map((m) => (
            <option key={m.id} value={m.id}>
              {m.full_name}
            </option>
          ))}
        </select>
      </label>
      <label className="span-2">
        Şikayət
        <input maxLength={500} value={complaint} onChange={(e) => setComplaint(e.target.value)} placeholder="Məs.: əyləcdən səs gəlir" />
      </label>
      <div className="span-2">
        <button className="btn btn-primary" disabled={busy}>
          Sifariş aç
        </button>
      </div>
    </FormCard>
  );
}
