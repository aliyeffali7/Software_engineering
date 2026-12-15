import { useState, type FormEvent } from "react";

import { api, type User } from "../api";
import { Empty, ErrorBox, PageHeader, useAction, useLoad } from "../components/ui";

const EMPTY = { first_name: "", last_name: "", email: "", phone: "", password: "" };

export default function MechanicsPage() {
  const [mechanics, error, reload] = useLoad(() => api.get<User[]>("/auth/mechanics/").then((r) => r.data));
  const [form, setForm] = useState(EMPTY);
  const action = useAction();

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (await action.run(() => api.post("/auth/mechanics/", form))) {
      setForm(EMPTY);
      reload();
    }
  }

  const field = (key: keyof typeof EMPTY, label: string, type = "text") => (
    <label>
      {label}
      <input type={type} value={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.value })} required={key !== "phone"} />
    </label>
  );

  return (
    <>
      <PageHeader title="Ustalar" subtitle="Usta yalnız ona təyin olunan sifarişləri görür, alış qiymətlərini görmür (R8)" />
      <form className="card form-grid" onSubmit={submit}>
        <ErrorBox message={action.error} />
        {field("first_name", "Ad")}
        {field("last_name", "Soyad")}
        {field("email", "E-poçt (giriş üçün)", "email")}
        {field("phone", "Telefon")}
        {field("password", "Şifrə (min. 8)", "password")}
        <div className="span-2">
          <button className="btn btn-primary" disabled={action.busy}>
            Usta əlavə et
          </button>
        </div>
      </form>
      <ErrorBox message={error} />
      <section className="card">
        {mechanics?.length === 0 && <Empty>Usta yoxdur.</Empty>}
        {!!mechanics?.length && (
          <table>
            <thead>
              <tr>
                <th>Ad</th>
                <th>E-poçt</th>
                <th>Telefon</th>
              </tr>
            </thead>
            <tbody>
              {mechanics.map((m) => (
                <tr key={m.id}>
                  <td>{m.full_name}</td>
                  <td>{m.email}</td>
                  <td>{m.phone || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}
