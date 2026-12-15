import { AxiosError, AxiosHeaders } from "axios";

import { errorMessage } from "./api";

function axiosError(status: number, data: unknown) {
  const headers = new AxiosHeaders();
  return new AxiosError("fail", "ERR", { headers }, null, {
    status,
    statusText: "",
    headers: {},
    config: { headers },
    data,
  });
}

describe("errorMessage", () => {
  it("shows the broken business rule first", () => {
    const err = axiosError(400, { rule: "R1", detail: "Anbarda kifayət qədər qalıq yoxdur." });
    expect(errorMessage(err)).toBe("R1: Anbarda kifayət qədər qalıq yoxdur.");
  });

  it("shows a plain detail without a rule", () => {
    expect(errorMessage(axiosError(409, { detail: "Bu kodla məhsul artıq var." }))).toBe(
      "Bu kodla məhsul artıq var.",
    );
  });

  it("joins field validation errors", () => {
    expect(errorMessage(axiosError(400, { phone: ["Bu sahə məcburidir."] }))).toBe("phone: Bu sahə məcburidir.");
  });

  it("explains a network failure", () => {
    expect(errorMessage(new AxiosError("Network Error"))).toBe("Serverə qoşulmaq olmadı.");
  });

  it("handles errors that are not from axios", () => {
    expect(errorMessage(new Error("x"))).toBe("Gözlənilməz xəta baş verdi.");
  });
});
