import axios, { AxiosError } from "axios";

const TOKEN_KEY = "servo_token";

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token: string) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

export const api = axios.create({ baseURL: "/api" });

api.interceptors.request.use((config) => {
  const token = tokenStore.get();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (error: AxiosError) => {
    if (error.response?.status === 401 && tokenStore.get()) {
      tokenStore.clear();
      window.location.assign("/login");
    }
    return Promise.reject(error);
  },
);

/**
 * Turns any API error into one readable sentence.
 * Business-rule errors come as {rule, detail}; we show "R1: ..." so the user
 * (and the teacher in the demo) can see which rule refused the action.
 */
export function errorMessage(error: unknown): string {
  if (!axios.isAxiosError(error)) return "Gözlənilməz xəta baş verdi.";
  const data = error.response?.data as Record<string, unknown> | undefined;
  if (!error.response) return "Serverə qoşulmaq olmadı.";
  if (data && typeof data.detail === "string") {
    return typeof data.rule === "string" ? `${data.rule}: ${data.detail}` : data.detail;
  }
  if (data && typeof data === "object") {
    const parts = Object.entries(data).map(([field, value]) => {
      const text = Array.isArray(value) ? value.join(" ") : String(value);
      return field === "non_field_errors" ? text : `${field}: ${text}`;
    });
    if (parts.length) return parts.join(" · ");
  }
  return `Xəta (${error.response.status}).`;
}

// ---------------------------------------------------------------- types

export type Role = "ADMIN" | "MECHANIC";

export interface User {
  id: number;
  email: string;
  full_name: string;
  first_name: string;
  last_name: string;
  role: Role;
  phone: string;
}

export interface Customer {
  id: number;
  full_name: string;
  phone: string;
  car_brand: string;
  car_model: string;
  plate: string;
  note: string;
}

export interface Product {
  id: number;
  name: string;
  code: string;
  unit: string;
  sell_price: string;
  stock_quantity: number;
  low_stock_threshold: number;
  is_low_stock: boolean;
}

export interface Batch {
  id: number;
  unit_cost: string;
  quantity: number;
  remaining_quantity: number;
  received_at: string;
  purchase_id: number | null;
}

export interface Supplier {
  id: number;
  name: string;
  phone: string;
  debt: string;
}

export interface Purchase {
  id: number;
  supplier: number;
  supplier_name: string;
  invoice_no: string;
  total: string;
  paid_amount: string;
  debt: string;
  status: "ACTIVE" | "CANCELLED";
  created_at: string;
  lines: { id: number; product_name: string; quantity: number; unit_cost: string; line_total: string }[];
}

export type OrderStatus = "OPEN" | "COMPLETED" | "CANCELLED";

export interface OrderTotals {
  services: string;
  products: string;
  subtotal: string;
  discount: string;
  total: string;
  cost?: string; // hidden from mechanics (R8)
  profit?: string; // hidden from mechanics (R8)
}

export interface Order {
  id: number;
  customer: number;
  customer_name: string;
  customer_phone: string;
  mechanic: number | null;
  mechanic_name: string | null;
  car_brand: string;
  car_model: string;
  plate: string;
  complaint: string;
  status: OrderStatus;
  status_label: string;
  discount: string;
  created_at: string;
  completed_at: string | null;
  totals: OrderTotals;
  payment: OrderPayment | null; // only completed orders have a balance (R9)
  services?: { id: number; name: string; price: string }[];
  products?: {
    id: number;
    product: number;
    product_name: string;
    product_code: string;
    quantity: number;
    unit_price: string;
    line_total: string;
    cost_total?: string;
  }[];
}

export type PaymentStatus = "UNPAID" | "PARTIAL" | "PAID";
export type PaymentMethod = "CASH" | "CARD" | "TRANSFER";

export interface OrderPayment {
  paid: string;
  debt: string;
  status: PaymentStatus;
  status_label: string;
}

export interface Payment {
  id: number;
  amount: string;
  method: PaymentMethod;
  method_label: string;
  note: string;
  created_at: string;
  created_by_name: string | null;
}

export interface PaymentBalance {
  order: number;
  total: string;
  paid: string;
  debt: string;
  status: PaymentStatus;
  status_label: string;
  payments: Payment[];
}

export interface DebtRow {
  order: number;
  customer: number;
  customer_name: string;
  customer_phone: string;
  plate: string;
  completed_at: string;
  total: string;
  paid: string;
  debt: string;
  status: PaymentStatus;
  status_label: string;
}

export interface Debts {
  total_debt: string;
  count: number;
  orders: DebtRow[];
}

export interface MonthReport {
  month: string;
  label: string;
  orders: number;
  revenue: string;
  cost: string;
  profit: string;
  collected: string;
}

export interface ProductReport {
  code: string;
  name: string;
  quantity: number;
  revenue: string;
  cost: string;
  profit: string;
}

export interface MechanicReport {
  mechanic: string;
  orders: number;
  services: string;
  revenue: string;
}

export interface Dashboard {
  open_orders: number;
  month_revenue: string;
  month_profit: string;
  month_collected: string;
  stock_value: string;
  supplier_debt: string;
  customer_debt: string;
  low_stock: Product[];
}
