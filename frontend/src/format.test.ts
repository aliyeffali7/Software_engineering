import { date, money } from "./format";

describe("money", () => {
  it("formats with two decimals, thousands spaces and the manat sign", () => {
    expect(money("1234.5")).toBe("1 234.50 ₼");
    expect(money(0)).toBe("0.00 ₼");
    expect(money("-3")).toBe("-3.00 ₼");
  });

  it("shows a dash for values that are not numbers", () => {
    expect(money("abc")).toBe("—");
  });
});

describe("date", () => {
  it("formats an ISO date as dd.mm.yyyy", () => {
    expect(date("2026-12-05T10:00:00")).toBe("05.12.2026");
  });

  it("shows a dash for empty values", () => {
    expect(date(null)).toBe("—");
  });
});
