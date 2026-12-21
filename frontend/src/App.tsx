import { Navigate, Route, Routes } from "react-router-dom";

import { RequireAuth, useAuth } from "./auth";
import Layout from "./components/Layout";
import CustomersPage from "./pages/CustomersPage";
import DebtsPage from "./pages/DebtsPage";
import DashboardPage from "./pages/DashboardPage";
import LoginPage from "./pages/LoginPage";
import MechanicsPage from "./pages/MechanicsPage";
import OrderDetailPage from "./pages/OrderDetailPage";
import OrdersPage from "./pages/OrdersPage";
import ProductsPage from "./pages/ProductsPage";
import PurchasesPage from "./pages/PurchasesPage";
import ReportsPage from "./pages/ReportsPage";
import SuppliersPage from "./pages/SuppliersPage";

function Home() {
  const { user } = useAuth();
  return user?.role === "ADMIN" ? <DashboardPage /> : <Navigate to="/orders" replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        element={
          <RequireAuth>
            <Layout />
          </RequireAuth>
        }
      >
        <Route index element={<Home />} />
        <Route path="orders" element={<OrdersPage />} />
        <Route path="orders/:id" element={<OrderDetailPage />} />
        <Route path="customers" element={<RequireAuth adminOnly><CustomersPage /></RequireAuth>} />
        <Route path="products" element={<RequireAuth adminOnly><ProductsPage /></RequireAuth>} />
        <Route path="purchases" element={<RequireAuth adminOnly><PurchasesPage /></RequireAuth>} />
        <Route path="suppliers" element={<RequireAuth adminOnly><SuppliersPage /></RequireAuth>} />
        <Route path="debts" element={<RequireAuth adminOnly><DebtsPage /></RequireAuth>} />
        <Route path="reports" element={<RequireAuth adminOnly><ReportsPage /></RequireAuth>} />
        <Route path="mechanics" element={<RequireAuth adminOnly><MechanicsPage /></RequireAuth>} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
