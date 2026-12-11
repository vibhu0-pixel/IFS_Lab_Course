// The chart (ApexCharts): forecast flow at the dam, with the warning level.
import { useEffect, useState } from "react";
import Chart from "react-apexcharts";

export default function FlowChart() {
  const [points, setPoints] = useState([]);

  useEffect(() => {
    fetch("/api/forecast/Chhukha dam")
      .then((answer) => answer.json())
      .then((rows) =>
        // one point per row: x = time (Bhutan Time; the "Z" stops the chart from shifting it), y = flow
        setPoints(rows.map((row) => ({ x: Date.parse(row.time.replace(" ", "T") + "Z"), y: row.flow_m3s })))
      );
  }, []);

  const options = {
    chart: { toolbar: { show: false } },
    xaxis: { type: "datetime" },
    yaxis: { min: 0, max: 900, title: { text: "flow (m³/s)" }, labels: { formatter: (v) => v.toFixed(0) } },
    stroke: { width: 2 },
    colors: ["#000000"],
    annotations: {
      yaxis: [{ y: 850, borderColor: "red", label: { text: "warning (850)", style: { color: "red" } } }],
    },
  };

  return <Chart type="line" height={260} options={options} series={[{ name: "flow", data: points }]} />;
}
