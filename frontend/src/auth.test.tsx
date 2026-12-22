import { render, screen } from "@testing-library/react";
import { AxiosError } from "axios";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { vi } from "vitest";

import { api, tokenStore } from "./api";
import { AuthProvider, RequireAuth } from "./auth";

it("a temporary server failure keeps the session and offers a retry", async () => {
  tokenStore.set("good-token");
  vi.spyOn(api, "get").mockRejectedValue(new AxiosError("Network Error"));
  render(
    <MemoryRouter>
      <AuthProvider>
        <Routes>
          <Route path="/" element={<RequireAuth>gizli</RequireAuth>} />
          <Route path="/login" element={<p>giriş</p>} />
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  );
  expect(await screen.findByText("Yenidən yoxla")).toBeInTheDocument();
  expect(screen.queryByText("giriş")).not.toBeInTheDocument();
  expect(tokenStore.get()).toBe("good-token");
});
