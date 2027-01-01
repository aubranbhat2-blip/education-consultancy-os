import { useRef } from "react";
import { api } from "../api/client";

export default function DocActions({ doc, onDone, onError }) {
  const inputRef = useRef(null);

  async function handleUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      await api.uploadDocument(doc.id, file);
      onDone(`Uploaded ${file.name}`);
    } catch (err) {
      onError(err.message || "Upload failed");
    } finally {
      e.target.value = "";
    }
  }

  async function handleDownload() {
    try {
      const blob = await api.downloadDocument(doc.id);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = doc.file_name || doc.title || `document-${doc.id}`;
      a.click();
      URL.revokeObjectURL(url);
      onDone("Downloaded");
    } catch (err) {
      onError(err.message || "Download failed");
    }
  }

  async function handleDelete() {
    try {
      await api.deleteDocument(doc.id);
      onDone("Document deleted");
    } catch (err) {
      onError(err.message || "Delete failed");
    }
  }

  return (
    <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
      <input ref={inputRef} type="file" onChange={handleUpload} style={{ display: "none" }} />
      <button onClick={() => inputRef.current?.click()} style={btnGhost}>Upload</button>
      <button onClick={handleDownload} style={btnGhost}>Download</button>
      <button onClick={handleDelete} style={btnDanger}>Delete</button>
    </div>
  );
}

const btnGhost = {
  padding: "6px 10px",
  borderRadius: 8,
  border: "1px solid #334155",
  background: "transparent",
  color: "#cbd5e1",
  fontSize: 12,
  fontWeight: 600,
  cursor: "pointer",
};

const btnDanger = {
  padding: "6px 10px",
  borderRadius: 8,
  border: "1px solid #7f1d1d",
  background: "#450a0a",
  color: "#fecaca",
  fontSize: 12,
  fontWeight: 600,
  cursor: "pointer",
};
