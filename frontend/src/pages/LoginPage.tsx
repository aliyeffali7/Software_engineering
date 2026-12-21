import { BarChart3, Boxes, ClipboardList, HandCoins } from "lucide-react";
import { useState, type FormEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";

import { errorMessage } from "../api";
import { useAuth } from "../auth";
import { ErrorBox } from "../components/ui";

export default function LoginPage() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/" replace />;

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await login(email.trim(), password);
      navigate("/");
    } catch (err) {
      const msg = errorMessage(err);
      setError(msg.includes("401") || msg.includes("No active") ? "E-poçt və ya şifrə yanlışdır." : msg);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login-page">
      <section className="login-hero" aria-hidden>
        <div className="brand brand-lg">
          <img src="/favicon.svg" alt="" width={40} height={40} />
          <span>
            Servo <b>Lite</b>
          </span>
        </div>
        <div className="hero-copy">
          <h2>Avtoservisin bütün işi bir yerdə</h2>
          <ul>
            <li>
              <ClipboardList size={18} /> Sifarişlər, xidmətlər və ustalar
            </li>
            <li>
              <Boxes size={18} /> Anbar: partiyalar və FIFO maya dəyəri
            </li>
            <li>
              <HandCoins size={18} /> Müştəri ödənişləri və borclar
            </li>
            <li>
              <BarChart3 size={18} /> Aylıq gəlir və mənfəət hesabatları
            </li>
          </ul>
        </div>
        <p className="hero-foot">Proqram mühəndisliyi · semestr layihəsi</p>
      </section>
      <main className="login-side">
        <form className="login-card" onSubmit={submit}>
          <h1>Daxil olun</h1>
          <p className="muted">Hesabınızın e-poçtu və şifrəsi ilə</p>
          <ErrorBox message={error} />
          <label>
            E-poçt
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoFocus />
          </label>
          <label>
            Şifrə
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </label>
          <button className="btn btn-primary btn-lg" disabled={busy}>
            {busy ? "Gözləyin…" : "Daxil ol"}
          </button>
          <div className="hint">
            <b>Demo hesablar</b>
            <span>
              Rəhbər: <code>admin@servo.az</code> / <code>admin12345</code>
            </span>
            <span>
              Usta: <code>rashad@servo.az</code> / <code>usta12345</code>
            </span>
          </div>
        </form>
      </main>
    </div>
  );
}
