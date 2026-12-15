import { useState, type FormEvent } from "react";

import { api, type Supplier } from "../api";
import { Empty, ErrorBox, PageHeader, useAction, useLoad } from "../components/ui";
import { money } from "../format";

export default function SuppliersPage() {
  const [suppliers, error, reload] = useLoad(() => api.get<Supplier[]>("/warehouse/suppliers/").then((r) => r.data));
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const action = useAction();

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (await action.run(() => api.post("/warehouse/suppliers/", { name, phone }))) {
      setName("");
      setPhone("");
      reload();
    }
  }

  return (
    <>
      <PageHeader title="Tədarükçülər" subtitle="Borc = aktiv qaimələrin ödənilməmiş hissəsi (R6)" />
      <form className="card row gap" onSubmit={submit}>
        <input placeholder="Ad" value={name} onChange={(e) => setName(e.target.value)} required />
        <input placeholder="Telefon" value={phone} onChange={(e) => setPhone(e.target.value)} />
        <button className="btn btn-primary" disabled={action.busy}>
          Əlavə et
        </button>
      </form>
      <ErrorBox message={error || action.error} />
      <section className="card">
        {suppliers?.length === 0 && <Empty>Tədarükçü yoxdur.</Empty>}
        {!!suppliers?.length && (
          <table>
            <thead>
              <tr>
                <th>Ad</th>
                <th>Telefon</th>
                <th className="num">Borc</th>
              </tr>
            </thead>
            <tbody>
              {suppliers.map((s) => (
                <tr key={s.id}>
                  <td>{s.name}</td>
                  <td>{s.phone || "—"}</td>
                  <td className={`num ${Number(s.debt) > 0 ? "danger" : ""}`}>{money(s.debt)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}
