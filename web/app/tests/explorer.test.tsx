import { readFileSync } from "node:fs";
import { MemoryRouter } from "react-router-dom";
import { render, screen, within, cleanup } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, it, vi } from "vitest";
import { StaticEvidenceProvider } from "../src/data/provider";
import { Explorer } from "../src/features/explorer/Explorer";
vi.mock("../src/visualization/EvidenceChart", () => ({
  default: () => <div aria-label="Chart placeholder" />,
}));
afterEach(cleanup);

it("keeps discovery independent from the entry cards and explains unreviewed data", async () => {
  const provider = new StaticEvidenceProvider(async (asset) =>
    JSON.parse(readFileSync("public/evidence/" + asset, "utf8")),
  );
  const user = userEvent.setup();
  render(
    <MemoryRouter>
      <Explorer provider={provider} />
    </MemoryRouter>,
  );
  await screen.findByText("6 of 152");
  await user.type(screen.getByRole("searchbox"), "tech jobs");
  await user.click(
    await screen.findByRole("button", { name: /Information payrolls/ }),
  );
  const result = screen.getByRole("region", { name: "Investigation" });
  await within(result).findByRole("heading", { name: "not reviewed" });
  expect(
    within(result).queryByText("Selected level", { selector: ".stat span" }),
  ).toBeNull();
  await user.click(
    screen.getByRole("checkbox", { name: "Only indicators with cleared data" }),
  );
  await screen.findByText(
    "No indicators match. Try a different topic or search.",
  );
});
