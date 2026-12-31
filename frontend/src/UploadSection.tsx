import { useRef, useState } from "react";
import type { ChangeEvent } from "react";
import { getReport, uploadCsv } from "./api";
import type { Row, UploadResult } from "./api";
import ReportTable from "./ReportTable";

// File picker, upload button, and the results of the last upload
export default function UploadSection({ onUploaded }: { onUploaded: () => void }) {
  const picker = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<UploadResult | null>(null);
  const [reasons, setReasons] = useState<Row[] | null>(null);
  const [error, setError] = useState("");

  function handlePick(event: ChangeEvent<HTMLInputElement>) {
    const picked = event.target.files?.[0] ?? null;
    // Some browsers let people get around accept=".csv", so check again
    const isCsv = !picked || picked.name.toLowerCase().endsWith(".csv");
    setFile(isCsv ? picked : null);
    setError(isCsv ? "" : "Please choose a .csv file.");
  }

  async function handleUpload() {
    if (!file) return;
    setUploading(true);
    setError("");
    setResult(null);
    setReasons(null);

    try {
      setResult(await uploadCsv(file));
    } catch (err) {
      setError(`Upload failed: ${(err as Error).message}`);
      setUploading(false);
      return;
    }

    // Clear the picker: uploading the same file twice saves its rows twice
    setFile(null);
    if (picker.current) picker.current.value = "";
    onUploaded();

    // Separate from the upload, so a problem here doesn't look like a failed upload
    try {
      setReasons(await getReport("rejected"));
    } catch (err) {
      setError(
        `Your file was uploaded, but the rejection reasons could not be loaded: ${(err as Error).message}`,
      );
    }
    setUploading(false);
  }

  return (
    <section>
      <h2>Upload admissions</h2>
      <div className="row">
        <input
          ref={picker}
          type="file"
          accept=".csv"
          aria-label="Admissions CSV file"
          disabled={uploading}
          onChange={handlePick}
        />
        <button onClick={handleUpload} disabled={!file || uploading}>
          {uploading ? "Uploading..." : "Upload"}
        </button>
      </div>

      {error && <p className="error" role="alert">{error}</p>}

      {result && (
        <>
          <h3>Results</h3>
          <p>
            <strong>{result.saved.toLocaleString("en-US")}</strong> rows saved,{" "}
            <strong>{result.rejected.toLocaleString("en-US")}</strong> rejected
          </p>
        </>
      )}
      {reasons && (
        <>
          <h3>Rejection reasons (all uploads so far)</h3>
          <ReportTable rows={reasons} />
        </>
      )}
    </section>
  );
}
