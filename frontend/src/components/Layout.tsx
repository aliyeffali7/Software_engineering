import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../auth";

interface NavItem {
  to: string;
  label: string;
  end?: boolean;
}

const ADMIN_LINKS: NavItem[] = [
  { to: "/", label: "Panel", end: true },
  { to: "/orders", label: "Sifarişlər" },
  { to: "/customers", label: "Müştərilər" },
  { to: "/debts", label: "Müştəri borcları" },
  { to: "/reports", label: "Hesabatlar" },
  { to: "/products", label: "Anbar" },
  { to: "/purchases", label: "Alışlar (qaimə)" },
  { to: "/suppliers", label: "Tədarükçülər" },
  { to: "/mechanics", label: "Ustalar" },
];

const MECHANIC_LINKS: NavItem[] = [{ to: "/orders", label: "Mənim sifarişlərim" }];

export default function Layout() {
  const { user, logout } = useAuth();
  const links = user?.role === "ADMIN" ? ADMIN_LINKS : MECHANIC_LINKS;

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <img src="/favicon.svg" alt="" width={30} height={30} />
          <span>
            Servo <b>Lite</b>
          </span>
        </div>
        <nav>
          {links.map((link) => (
            <NavLink key={link.to} to={link.to} end={link.end} className="nav-link">
              {link.label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="user-chip">
            <strong>{user?.full_name}</strong>
            <span className="muted">{user?.role === "ADMIN" ? "Rəhbər" : "Usta"}</span>
          </div>
          <button className="btn btn-ghost" onClick={logout}>
            Çıxış
          </button>
        </div>
      </aside>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
