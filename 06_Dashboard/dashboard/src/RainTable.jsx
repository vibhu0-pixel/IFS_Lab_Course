// The table: rain per day at the three rain gauges. The API sends it ready: one row per day.
import { useEffect, useState } from "react";

const STATIONS = ["Chapcha", "Susuna", "Watsachen"];

export default function RainTable() {
  const [rows, setRows] = useState([]);

  useEffect(() => {
    fetch("/api/rain-per-day")
      .then((answer) => answer.json())
      .then(setRows);
  }, []);

  return (
    <table>
      <thead>
        <tr>
          <th>day</th>
          {STATIONS.map((station) => <th key={station}>{station}</th>)}
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.day}>
            <td>{row.day}</td>
            {STATIONS.map((station) => <td key={station}>{row[station].toFixed(1)}</td>)}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
