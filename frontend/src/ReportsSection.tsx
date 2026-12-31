import { useState } from "react";
import { getReport, REPORTS } from "./api";
import type { Row } from "./api";
import { downloadCsv } from "./downloadCsv";
import ReportTable from "./ReportTable";

// One button per report, the chosen report's table, and its CSV download
export default function ReportsSection() {
  const [selected, setSelected] = useState<(typeof REPORTS)[number] | null>(null);
  const [rows, setRows] = useState<Row[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function showReport(report: (typeof REPORTS)[number]) {
    setSelected(report);
    setRows(null);
    setError("");
    setLoading(true);
    try {
      setRows(await getReport(report.name));
    } catch (err) {
      setError(`Could not load "${report.label}": ${(err as Error).message}`);
    }
    setLoading(false);
  }

  return (
    <section>
      <h2>Reports</h2>
      <div className="row">
        {REPORTS.map((report) => (
          <button
            key={report.name}
            className="secondary"
            aria-pressed={selected === report}
            disabled={loading}
            onClick={() => showReport(report)}
          >
            {report.label}
          </button>
        ))}
      </div>

      {loading && <p>Loading...</p>}
      {error && <p className="error" role="alert">{error}</p>}

      {selected && rows && (
        <>
          <h3>{selected.label}</h3>
          <ReportTable rows={rows} />
          {rows.length > 0 && (
            <button onClick={() => downloadCsv(`${selected.name}_report.csv`, rows)}>
              Download CSV
            </button>
          )}
        </>
      )}
    </section>
  );
}
