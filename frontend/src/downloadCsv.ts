import type { Row } from "./api";

function toCell(value: string | number | null) {
  let cell = String(value ?? "");
  // Stop Excel from running text that looks like a formula
  if (typeof value === "string" && /^[=+\-@]/.test(cell)) cell = "'" + cell;
  // Quote the cell, doubling any quotes inside it
  return `"${cell.replaceAll('"', '""')}"`;
}

// Turn report rows into a CSV file and download it
export function downloadCsv(filename: string, rows: Row[]) {
  const columns = Object.keys(rows[0]);
  const lines = [
    columns.map(toCell).join(","),
    ...rows.map((row) => columns.map((column) => toCell(row[column])).join(",")),
  ];

  // "\uFEFF" tells Excel the file is UTF-8, so accents display correctly
  const blob = new Blob(["\uFEFF" + lines.join("\r\n")], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}
