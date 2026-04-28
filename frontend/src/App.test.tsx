import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { App } from "./App";

describe("App", () => {
  it("renders virtual office dashboard chrome", () => {
    render(<App />);

    expect(screen.getByText("AI Company")).toBeInTheDocument();
    expect(screen.getByText("Channels")).toBeInTheDocument();
    expect(screen.getByText("Show Panel")).toBeInTheDocument();
    expect(screen.getByPlaceholderText("Tulis pesan, contoh: @finance cek budget MVP")).toBeInTheDocument();
  });
});




