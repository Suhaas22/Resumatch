import { render, screen } from "@testing-library/react";
import App from "./App";

describe("ResuMatch application", () => {
  test("renders the main application heading", () => {
    render(<App />);

    expect(
      screen.getByRole("heading", {
        name: /know your\s*perfect fit score/i,
      })
    ).toBeInTheDocument();
  });
});