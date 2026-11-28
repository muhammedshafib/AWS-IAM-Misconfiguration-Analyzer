import { useState } from "react";
import Sidebar from "./components/Sidebar";
import Topbar from "./components/Topbar";
import Dashboard from "./pages/Dashboard";

const PAGE_TITLES = {
  dashboard: "Overview",
  findings: "Security Findings",
  scan: "IAM Scanner",
  settings: "Settings",
};

export default function App() {
  const [activePage, setActivePage] = useState("dashboard");

  return (
    <div className="app-layout">
      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
      />

      <main className="main-area">
        <Topbar
          title={PAGE_TITLES[activePage]}
          scanStatus="API workspace"
        />

        <Dashboard activePage={activePage} />
      </main>
    </div>
  );
}