import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import App from "@/App";

describe("MusePilot Web Application", () => {
  beforeEach(() => {
    localStorage.clear();
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({ results: [] }),
      })
    );
  });

  it("renders the public landing page as the first page for unauthenticated visitors", () => {
    render(<App />);
    expect(screen.getByText(/Your Entire Creator Business\. One Intelligent Platform\./i)).toBeInTheDocument();
    expect(screen.getAllByRole("link", { name: /Get Started/i }).length).toBeGreaterThan(0);
    expect(screen.getByText(/Everything Your Creator Business Needs/i)).toBeInTheDocument();
  });

  it("renders login page at /login", () => {
    window.history.pushState({}, "", "/login");
    render(<App />);
    expect(screen.getByText(/Welcome back/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Sign In/i })).toBeInTheDocument();
  });

  it("redirects unauthenticated /dashboard access to /login", () => {
    window.history.pushState({}, "", "/dashboard");
    render(<App />);
    expect(screen.getByText(/Welcome back/i)).toBeInTheDocument();
  });
});
