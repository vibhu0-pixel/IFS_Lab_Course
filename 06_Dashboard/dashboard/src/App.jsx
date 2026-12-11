// The page: a title with the dam status, then three boxes (map, flow chart, rain table).
import { useEffect, useState } from "react";
import BasinMap from "./BasinMap.jsx";
import FlowChart from "./FlowChart.jsx";
import RainTable from "./RainTable.jsx";

export default function App() {
  const [warning, setWarning] = useState(null);

  // ask the API once, when the page opens
  useEffect(() => {
    fetch("/api/warning")
      .then((answer) => answer.json())
      .then(setWarning);
  }, []);

  return (
    <div className="page">
      <header>
        <h1>Wang Chhu basin: river forecast</h1>
        {warning && (
          <span className={"status " + warning.status}>
            Chhukha dam: {warning.status} (highest {warning.dam_peak_m3s} m³/s)
          </span>
        )}
      </header>

      <main>
        <section className="box map">
          <h2>Forecast rain, next 72 hours</h2>
          <BasinMap />
        </section>
        <section className="box">
          <h2>Chhukha dam: forecast flow</h2>
          <FlowChart />
        </section>
        <section className="box">
          <h2>Rain gauges: rain per day (mm)</h2>
          <RainTable />
        </section>
      </main>
    </div>
  );
}
