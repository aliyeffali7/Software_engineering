import { useState, type FormEvent } from "react";
import { Link, useParams } from "react-router-dom";

import { api, type Order, type PaymentBalance, type PaymentMethod, type Product, type User } from "../api";
import { useAuth } from "../auth";
import { Empty, ErrorBox, PageHeader, useAction, useLoad } from "../components/ui";
import { date, money, paymentClass, statusClass } from "../format";

export default function OrderDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const isAdmin = user?.role === "ADMIN";
  const [order, loadError, reload] = useLoad(() => api.get<Order>(`/orders/${id}/`).then((r) => r.data), [id]);
  const { busy, error, run } = useAction();
  const [editing, setEditing] = useState(false);

  if (loadError) return <ErrorBox message={loadError} />;
  if (!order) return <div className="page-loading">Yüklənir…</div>;

  const open = order.status === "OPEN";
  const act = async (path: string, body?: object) => {
    const ok = await run(() => api.post(`/orders/${order.id}/${path}/`, body));
    reload();
    return ok;
  };
  const save = async (body: { mechanic: number | null; complaint: string }) => {
    if (await run(() => api.patch(`/orders/${order.id}/`, body))) setEditing(false);
    reload();
  };
  const remove = async (path: string) => {
    await run(() => api.delete(`/orders/${order.id}/${path}/`));
    reload();
  };

  return (
    <>
      <Link to="/orders" className="back">
        ← Sifarişlər
      </Link>
      <PageHeader
        title={`Sifariş #${order.id}`}
        subtitle={`${order.customer_name} · ${order.customer_phone} · ${date(order.created_at)}`}
        actions={
          <>
            <span className={statusClass[order.status]}>{order.status_label}</span>
            {order.payment && <span className={paymentClass[order.payment.status]}>{order.payment.status_label}</span>}
            {isAdmin && open && (
              <>
                <button className="btn btn-primary" disabled={busy} onClick={() => act("complete")}>
                  Tamamla
                </button>
                <button
                  className="btn btn-danger"
                  disabled={busy}
                  onClick={() => window.confirm("Sifariş ləğv edilsin? Hissələr anbara qayıdacaq.") && act("cancel")}
                >
                  Ləğv et
                </button>
              </>
            )}
            {isAdmin && order.status === "COMPLETED" && (
              <button className="btn" disabled={busy} onClick={() => act("reopen")}>
                Yenidən aç
              </button>
            )}
          </>
        }
      />
      <ErrorBox message={error} />
      {!open && (
        <div className="alert alert-info">
          {order.status === "COMPLETED"
            ? "Sifariş tamamlanıb və kilidlidir (R4). Dəyişmək üçün rəhbər onu yenidən aça bilər."
            : "Sifariş ləğv edilib, hissələr anbara qaytarılıb (R3)."}
        </div>
      )}

      <div className="grid-2">
        <section className="card">
          <div className="card-head">
            <h2>Avtomobil</h2>
            {isAdmin && open && !editing && (
              <button className="btn-link" onClick={() => setEditing(true)}>
                Usta / şikayəti dəyiş
              </button>
            )}
          </div>
          <dl className="facts">
            <dt>Marka / model</dt>
            <dd>
              {order.car_brand} {order.car_model}
            </dd>
            <dt>Nömrə</dt>
            <dd>
              <span className="plate">{order.plate || "—"}</span>
            </dd>
            {!editing && (
              <>
                <dt>Usta</dt>
                <dd>{order.mechanic_name ?? "—"}</dd>
                <dt>Şikayət</dt>
                <dd>{order.complaint || "—"}</dd>
              </>
            )}
          </dl>
          {editing && open && <EditOrderForm order={order} busy={busy} onSave={save} onCancel={() => setEditing(false)} />}
        </section>
        <Totals order={order} isAdmin={isAdmin} onDiscount={(d) => act("discount", { discount: d })} busy={busy} />
      </div>

      {isAdmin && order.status === "COMPLETED" && <PaymentsPanel orderId={order.id} onChange={reload} />}

      <section className="card">
        <h2>Xidmətlər</h2>
        {order.services?.length ? (
          <table>
            <tbody>
              {order.services.map((s) => (
                <tr key={s.id}>
                  <td>{s.name}</td>
                  <td className="num">{money(s.price)}</td>
                  <td className="actions">
                    {open && (
                      <button className="btn-link danger" onClick={() => remove(`services/${s.id}`)}>
                        Sil
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <Empty>Xidmət yoxdur.</Empty>
        )}
        {open && <AddServiceForm onAdd={(name, price) => act("services", { name, price })} busy={busy} />}
      </section>

      <section className="card">
        <h2>Ehtiyat hissələri</h2>
        {order.products?.length ? (
          <table>
            <thead>
              <tr>
                <th>Hissə</th>
                <th className="num">Say</th>
                <th className="num">Qiymət</th>
                <th className="num">Cəm</th>
                {isAdmin && <th className="num">Maya (FIFO)</th>}
                <th />
              </tr>
            </thead>
            <tbody>
              {order.products.map((p) => (
                <tr key={p.id}>
                  <td>
                    {p.product_name} <span className="mono muted">{p.product_code}</span>
                  </td>
                  <td className="num">{p.quantity}</td>
                  <td className="num">{money(p.unit_price)}</td>
                  <td className="num">{money(p.line_total)}</td>
                  {isAdmin && <td className="num muted">{money(p.cost_total)}</td>}
                  <td className="actions">
                    {open && (
                      <button className="btn-link danger" onClick={() => remove(`products/${p.id}`)}>
                        Qaytar
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <Empty>Hissə yoxdur.</Empty>
        )}
        {open && (
          <AddProductForm
            // Remount after each change so the stock numbers in the list are fresh.
            key={order.products?.map((p) => `${p.id}:${p.quantity}`).join(",")}
            onAdd={(product, quantity) => act("products", { product, quantity })}
            busy={busy}
          />
        )}
      </section>
    </>
  );
}

/** US-5. Admin assigns or changes the mechanic and the complaint while the order is open (R4). */
function EditOrderForm({
  order,
  busy,
  onSave,
  onCancel,
}: {
  order: Order;
  busy: boolean;
  onSave: (body: { mechanic: number | null; complaint: string }) => void;
  onCancel: () => void;
}) {
  const [mechanics, error] = useLoad(() => api.get<User[]>("/auth/mechanics/").then((r) => r.data));
  const [mechanic, setMechanic] = useState(String(order.mechanic ?? ""));
  const [complaint, setComplaint] = useState(order.complaint);

  if (error) return <ErrorBox message={error} />;
  if (!mechanics) return <p className="muted">Yüklənir…</p>;
  return (
    <form
      className="stack"
      onSubmit={(e) => {
        e.preventDefault();
        onSave({ mechanic: mechanic ? Number(mechanic) : null, complaint });
      }}
    >
      <label>
        Usta
        <select value={mechanic} onChange={(e) => setMechanic(e.target.value)}>
          <option value="">Təyin edilməyib</option>
          {mechanics.map((m) => (
            <option key={m.id} value={m.id}>
              {m.full_name}
            </option>
          ))}
        </select>
      </label>
      <label>
        Şikayət
        <input maxLength={500} value={complaint} onChange={(e) => setComplaint(e.target.value)} />
      </label>
      <div className="row gap">
        <button className="btn btn-primary" disabled={busy}>
          Yadda saxla
        </button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>
          İmtina
        </button>
      </div>
    </form>
  );
}

function Totals({
  order,
  isAdmin,
  onDiscount,
  busy,
}: {
  order: Order;
  isAdmin: boolean;
  onDiscount: (d: string) => Promise<boolean>;
  busy: boolean;
}) {
  const [discount, setDiscount] = useState(order.discount);
  const t = order.totals;
  return (
    <section className="card">
      <h2>Hesab</h2>
      <dl className="facts">
        <dt>Xidmətlər</dt>
        <dd className="num">{money(t.services)}</dd>
        <dt>Hissələr</dt>
        <dd className="num">{money(t.products)}</dd>
        <dt>Endirim</dt>
        <dd className="num">{Number(t.discount) > 0 ? `-${money(t.discount)}` : money(0)}</dd>
        <dt>
          <b>Yekun</b>
        </dt>
        <dd className="num">
          <b>{money(t.total)}</b>
        </dd>
        {t.profit !== undefined && (
          <>
            <dt>Maya dəyəri</dt>
            <dd className="num muted">{money(t.cost)}</dd>
            <dt>Mənfəət</dt>
            <dd className="num success">{money(t.profit)}</dd>
          </>
        )}
      </dl>
      {isAdmin && order.status === "OPEN" && (
        <form
          className="row gap"
          onSubmit={(e) => {
            e.preventDefault();
            onDiscount(discount);
          }}
        >
          <input type="number" step="0.01" min="0" value={discount} onChange={(e) => setDiscount(e.target.value)} />
          <button className="btn" disabled={busy}>
            Endirimi yaz
          </button>
        </form>
      )}
    </section>
  );
}

function AddServiceForm({ onAdd, busy }: { onAdd: (name: string, price: string) => Promise<boolean>; busy: boolean }) {
  const [name, setName] = useState("");
  const [price, setPrice] = useState("");
  async function submit(e: FormEvent) {
    e.preventDefault();
    if (await onAdd(name, price)) {
      setName("");
      setPrice("");
    }
  }
  return (
    <form className="row gap add-row" onSubmit={submit}>
      <input placeholder="Xidmət adı" value={name} onChange={(e) => setName(e.target.value)} required />
      <input type="number" step="0.01" min="0" placeholder="Qiymət" value={price} onChange={(e) => setPrice(e.target.value)} required />
      <button className="btn" disabled={busy}>
        + Xidmət
      </button>
    </form>
  );
}

function AddProductForm({ onAdd, busy }: { onAdd: (product: number, quantity: number) => Promise<boolean>; busy: boolean }) {
  const [products] = useLoad(() => api.get<Product[]>("/warehouse/products/").then((r) => r.data));
  const [product, setProduct] = useState("");
  const [quantity, setQuantity] = useState("1");
  async function submit(e: FormEvent) {
    e.preventDefault();
    if (await onAdd(Number(product), Number(quantity))) setQuantity("1");
  }
  return (
    <form className="row gap add-row" onSubmit={submit}>
      <select value={product} onChange={(e) => setProduct(e.target.value)} required>
        <option value="">Hissə seçin…</option>
        {products?.map((p) => (
          <option key={p.id} value={p.id}>
            {p.name} ({p.code}) — qalıq {p.stock_quantity}, {money(p.sell_price)}
          </option>
        ))}
      </select>
      <input type="number" min="1" value={quantity} onChange={(e) => setQuantity(e.target.value)} required />
      <button className="btn" disabled={busy}>
        + Hissə
      </button>
    </form>
  );
}

const METHODS: { value: PaymentMethod; label: string }[] = [
  { value: "CASH", label: "Nağd" },
  { value: "CARD", label: "Kart" },
  { value: "TRANSFER", label: "Köçürmə" },
];

/** US-11 / R9. Customer pays a completed order, in one go or in parts. */
export function PaymentsPanel({ orderId, onChange }: { orderId: number; onChange: () => void }) {
  const [balance, loadError, reload] = useLoad(
    () => api.get<PaymentBalance>(`/payments/orders/${orderId}/`).then((r) => r.data),
    [orderId],
  );
  const { busy, error, run } = useAction();
  const [amount, setAmount] = useState("");
  const [method, setMethod] = useState<PaymentMethod>("CASH");

  async function submit(e: FormEvent) {
    e.preventDefault();
    const ok = await run(() => api.post(`/payments/orders/${orderId}/`, { amount, method }));
    if (ok) {
      setAmount("");
      reload();
      onChange();
    }
  }

  return (
    <section className="card">
      <h2>Ödənişlər</h2>
      <ErrorBox message={loadError ?? error} />
      {balance && (
        <>
          <dl className="facts facts-inline">
            <dt>Yekun</dt>
            <dd className="num">{money(balance.total)}</dd>
            <dt>Ödənilib</dt>
            <dd className="num success">{money(balance.paid)}</dd>
            <dt>Borc</dt>
            <dd className={`num ${Number(balance.debt) > 0 ? "danger" : ""}`}>
              <b>{money(balance.debt)}</b>
            </dd>
            <dt>Vəziyyət</dt>
            <dd>
              <span className={paymentClass[balance.status]}>{balance.status_label}</span>
            </dd>
          </dl>
          {balance.payments.length > 0 ? (
            <table>
              <thead>
                <tr>
                  <th>Tarix</th>
                  <th>Üsul</th>
                  <th>Qəbul edən</th>
                  <th className="num">Məbləğ</th>
                </tr>
              </thead>
              <tbody>
                {balance.payments.map((p) => (
                  <tr key={p.id}>
                    <td>{date(p.created_at)}</td>
                    <td>{p.method_label}</td>
                    <td>{p.created_by_name ?? "—"}</td>
                    <td className="num">{money(p.amount)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <Empty>Hələ ödəniş yoxdur.</Empty>
          )}
          {Number(balance.debt) > 0 && (
            <form className="row gap add-row" onSubmit={submit}>
              <input
                type="number"
                step="0.01"
                min="0.01"
                placeholder={`Məbləğ (borc ${money(balance.debt)})`}
                aria-label="Ödəniş məbləği"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                required
              />
              <select value={method} onChange={(e) => setMethod(e.target.value as PaymentMethod)} aria-label="Ödəniş üsulu">
                {METHODS.map((m) => (
                  <option key={m.value} value={m.value}>
                    {m.label}
                  </option>
                ))}
              </select>
              <button type="button" className="btn btn-ghost" onClick={() => setAmount(balance.debt)}>
                Tam borc
              </button>
              <button className="btn btn-primary" disabled={busy}>
                Ödənişi qəbul et
              </button>
            </form>
          )}
        </>
      )}
    </section>
  );
}
