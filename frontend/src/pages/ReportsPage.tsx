import { useState } from "react";

import { useReport, useReportList } from "../hooks/useCatalog";
import { reportService } from "../services/reports";

export function ReportsPage() {
  const reports = useReportList();
  const [selected, setSelected] = useState("stock_valuation");
  const report = useReport(selected);
  const columns = report.data?.results.length
    ? Object.keys(report.data.results[0])
    : [];

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Reports</h1>
        <p className="text-sm text-stone-500">
          All figures come from actual organization-scoped database records.
        </p>
      </div>

      <div className="card flex flex-wrap items-center gap-3 p-4">
        <select
          className="input-field"
          value={selected}
          onChange={(event) => setSelected(event.target.value)}
        >
          {(reports.data ?? []).map((name) => (
            <option key={name} value={name}>
              {name.replace(/_/g, " ")}
            </option>
          ))}
        </select>
        {(["csv", "xlsx", "pdf"] as const).map((format) => (
          <button
            key={format}
            type="button"
            className="btn-secondary"
            onClick={() => void reportService.download(selected, format)}
          >
            Download {format.toUpperCase()}
          </button>
        ))}
      </div>

      {report.isPending && <p>Loading report…</p>}
      {report.isError && <p className="text-rose-700">Could not load report.</p>}
      {report.isSuccess && (
        <div className="overflow-x-auto rounded-2xl border border-stone-200 bg-white shadow-sm">
          <table className="w-full text-sm">
            <thead className="bg-stone-100 text-left">
              <tr>
                {columns.map((column) => (
                  <th key={column} className="p-2">{column.replace(/_/g, " ")}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {report.data.results.map((row, index) => (
                <tr key={index} className="border-t border-stone-200">
                  {columns.map((column) => (
                    <td key={column} className="p-2">{String(row[column])}</td>
                  ))}
                </tr>
              ))}
              {report.data.results.length === 0 && (
                <tr>
                  <td colSpan={columns.length || 1} className="p-4 text-center text-stone-500">
                    No data for this report yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
