import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { api, type Customer, type Order, type User } from "../api";
import { useAuth } from "../auth";
import { Empty, ErrorBox, PageHeader, useAction, useLoad } from "../components/ui";
import { date, money, paymentClass, statusClass } from "../format";

export default function OrdersPage() {
  const { user } = useAuth();
  const isAdmin = user?.role === "ADMIN";
  const [status, setStatus] = useState("");
  const [q, setQ] = useState("");
  const [showForm, setShowForm] = useState(false);

  const [orders, error, reload] = useLoad(
    () => api.get<Order[]>("/orders/", { params: { status: status || undefined, q: q || undefined } }).then((r) => r.data),
    [status, q],
  );

  return (
    <>
      <PageHeader
        title={isAdmin ? "Sifarişlər" : "Mənim sifarişlərim"}
        subtitle={isAdmin ? undefined : "Yalnız sizə təyin olunan sifarişlər görünür (R8)"}
        actions={
          isAdmin && (
            <button className="btn btn-primary" onClick={() => setShowForm((v) => !v)}>
              {showForm ? "Bağla" : "+ Yeni sifariş"}
            </button>
          )
        }
      />
      {showForm && <NewOrderForm onCreated={reload} />}

      <div className="toolbar">
        <input placeholder="Nömrə, müştəri və ya sifariş №" value={q} onChange={(e) => setQ(e.target.value)} />
        <select value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">Hamısı</option>
          <option value="OPEN">Açıq</option>
          <option value="COMPLETED">Tamamlanıb</option>
          <option value="CANCELLED">Ləğv edilib</option>
        </select>
      </div>

      <ErrorBox message={error} />
      <section className="card">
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
                    <Link to={`/orders/${o.id}`}>#{o.id}</Link>
                  </td>
                  <td>{o.customer_name}</td>
                  <td>
                    {o.car_brand} {o.car_model} <span className="plate">{o.plate}</span>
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
    </>
  );
}

function NewOrderForm({ onCreated }: { onCreated: () => void }) {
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
    <form className="card form-grid" onSubmit={submit}>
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
        <input value={complaint} onChange={(e) => setComplaint(e.target.value)} placeholder="Məs.: əyləcdən səs gəlir" />
      </label>
      <div className="span-2">
        <button className="btn btn-primary" disabled={busy}>
          Sifariş aç
        </button>
      </div>
    </form>
  );
}
