// All requests to the FastAPI backend live here.

const API_URL = "http://127.0.0.1:8000";

// One row of a report, e.g. { reason: "Duplicate entry", total_rejections: 5488 }
export type Row = Record<string, string | number | null>;

export type UploadResult = { saved: number; rejected: number };

// One entry per report route in routes/db_analysis.py
export const REPORTS = [
  { name: "billing", label: "Billing by insurance provider" },
  { name: "stay", label: "Length of stay by condition" },
  { name: "rejected", label: "Rejected rows by reason" },
];

// Send a request and turn any failure into a readable Error
async function request<T>(path: string, options?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(API_URL + path, options);
  } catch {
    // The browser gives no details here: the server is off, or it crashed
    throw new Error(
      "No response from the server. Check that the backend is running, and look for errors in its terminal.",
    );
  }

  if (!response.ok) {
    // FastAPI puts its error message in "detail"
    const body = await response.json().catch(() => null);
    const detail = typeof body?.detail === "string" ? body.detail : "Unknown error";
    throw new Error(`${detail} (status ${response.status})`);
  }
  return response.json();
}

export function uploadCsv(file: File) {
  const form = new FormData();
  form.append("file", file); // "file" matches the parameter name in upload.py
  return request<UploadResult>("/upload", { method: "POST", body: form });
}

export function getReport(name: string) {
  return request<Row[]>(`/reports/${name}`);
}
