import {
  BarChart3,
  Boxes,
  ClipboardList,
  HandCoins,
  LayoutDashboard,
  LogOut,
  ReceiptText,
  Truck,
  Users,
  Wrench,
  type LucideIcon,
} from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../auth";

interface NavItem {
  to: string;
  label: string;
  icon: LucideIcon;
  end?: boolean;
}

interface NavGroup {
  title?: string;
  items: NavItem[];
}

const ADMIN_NAV: NavGroup[] = [
  {
    items: [
      { to: "/", label: "Panel", icon: LayoutDashboard, end: true },
      { to: "/orders", label: "Sifarişlər", icon: ClipboardList },
      { to: "/customers", label: "Müştərilər", icon: Users },
    ],
  },
  {
    title: "Maliyyə",
    items: [
      { to: "/debts", label: "Müştəri borcları", icon: HandCoins },
      { to: "/reports", label: "Hesabatlar", icon: BarChart3 },
    ],
  },
  {
    title: "Anbar",
    items: [
      { to: "/products", label: "Anbar", icon: Boxes },
      { to: "/purchases", label: "Alışlar (qaimə)", icon: ReceiptText },
      { to: "/suppliers", label: "Tədarükçülər", icon: Truck },
    ],
  },
  {
    title: "Komanda",
    items: [{ to: "/mechanics", label: "Ustalar", icon: Wrench }],
  },
];

const MECHANIC_NAV: NavGroup[] = [{ items: [{ to: "/orders", label: "Mənim sifarişlərim", icon: ClipboardList }] }];

function initials(name?: string) {
  return (name ?? "?")
    .split(" ")
    .map((w) => w[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();
}

export default function Layout() {
  const { user, logout } = useAuth();
  const groups = user?.role === "ADMIN" ? ADMIN_NAV : MECHANIC_NAV;

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <img src="/favicon.svg" alt="" width={32} height={32} />
          <span>
            Servo <b>Lite</b>
          </span>
        </div>
        <nav>
          {groups.map((group, i) => (
            <div className="nav-group" key={i}>
              {group.title && <div className="nav-title">{group.title}</div>}
              {group.items.map(({ to, label, icon: Icon, end }) => (
                <NavLink key={to} to={to} end={end} className="nav-link">
                  <Icon size={18} strokeWidth={2} aria-hidden />
                  <span>{label}</span>
                </NavLink>
              ))}
            </div>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="user-chip">
            <span className="avatar" aria-hidden>
              {initials(user?.full_name)}
            </span>
            <span className="user-meta">
              <strong>{user?.full_name}</strong>
              <span>{user?.role === "ADMIN" ? "Rəhbər" : "Usta"}</span>
            </span>
            <button className="icon-btn icon-btn-dark" onClick={logout} aria-label="Çıxış" title="Çıxış">
              <LogOut size={18} />
            </button>
          </div>
        </div>
      </aside>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
