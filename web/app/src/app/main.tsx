import { createRoot } from "react-dom/client";
import { HashRouter } from "react-router-dom";
import { Explorer } from "../features/explorer/Explorer";
import { createStaticProvider } from "../data/provider";
import "../styles/app.css";

const provider = createStaticProvider();
createRoot(document.getElementById("root")!).render(
  <HashRouter>
    <Explorer provider={provider} />
  </HashRouter>,
);
