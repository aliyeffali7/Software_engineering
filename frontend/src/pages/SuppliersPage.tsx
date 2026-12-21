import { useState, type FormEvent } from "react";

import { api, type Supplier } from "../api";
import { Plus } from "lucide-react";

import { Empty, ErrorBox, FormCard, PageHeader, useAction, useLoad } from "../components/ui";
import { money } from "../format";

export default function SuppliersPage() {
  const [suppliers, error, reload] = useLoad(() => api.get<Supplier[]>("/warehouse/suppliers/").then((r) => r.data));
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [showForm, setShowForm] = useState(false);
  const action = useAction();

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (await action.run(() => api.post("/warehouse/suppliers/", { name, phone }))) {
      setName("");
      setPhone("");
      setShowForm(false);
      reload();
    }
  }

  return (
    <>
      <PageHeader
        title="Tədarükçülər"
        subtitle="Borc = aktiv qaimələrin ödənilməmiş hissəsi (R6)"
        actions={
          !showForm && (
            <button className="btn btn-primary" onClick={() => setShowForm(true)}>
              <Plus size={16} /> Yeni tədarükçü
            </button>
          )
        }
      />
      {showForm && (
      <FormCard title="Yeni tədarükçü" onClose={() => setShowForm(false)} onSubmit={submit}>
        <div className="row gap">
        <input placeholder="Ad" value={name} onChange={(e) => setName(e.target.value)} required />
        <input placeholder="Telefon" value={phone} onChange={(e) => setPhone(e.target.value)} />
        <button className="btn btn-primary" disabled={action.busy}>
          Əlavə et
        </button>
        </div>
      </FormCard>
      )}
      <ErrorBox message={error || action.error} />
      <section className="card card-table">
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
