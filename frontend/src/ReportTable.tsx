import type { Row } from "./api";

// "total_bill" -> "Total bill"
function toHeading(column: string) {
  const words = column.replaceAll("_", " ");
  return words[0].toUpperCase() + words.slice(1);
}

function toText(value: string | number | null) {
  if (value === null) return "—";
  return typeof value === "number"
    ? value.toLocaleString("en-US", { maximumFractionDigits: 2 })
    : value;
}

// Shows any report: the columns come from the data itself
export default function ReportTable({ rows }: { rows: Row[] }) {
  if (rows.length === 0) return <p>No data to show.</p>;

  const columns = Object.keys(rows[0]);
  const align = (column: string) =>
    typeof rows[0][column] === "number" ? "number" : undefined;

  return (
    <table>
      <thead>
        <tr>
          {columns.map((column) => (
            <th key={column} className={align(column)}>{toHeading(column)}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row, index) => (
          <tr key={index}>
            {columns.map((column) => (
              <td key={column} className={align(column)}>{toText(row[column])}</td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
