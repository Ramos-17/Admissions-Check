import { useState } from "react";
import ReportsSection from "./ReportsSection";
import UploadSection from "./UploadSection";

export default function App() {
  // Changing the key resets the reports, so old numbers don't stay on screen
  // after new rows are uploaded
  const [uploads, setUploads] = useState(0);

  return (
    <main>
      <h1>Admissions Check</h1>
      <UploadSection onUploaded={() => setUploads((count) => count + 1)} />
      <ReportsSection key={uploads} />
    </main>
  );
}
