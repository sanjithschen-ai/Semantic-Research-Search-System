import { useState } from "react";
import DashboardLayout from "../layouts/DashboardLayout";
import api from "../services/api";

function Admin() {
  const [verification, setVerification] = useState(null);
  const [uploadFiles, setUploadFiles] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  // Verify FAISS index integrity
  const handleVerify = async () => {
    setLoading(true);
    setMessage("");

    try {
      const response = await api.get("/api/verify");
      setVerification(response.data);
      setMessage("Verification completed");
    } catch (error) {
      console.error(error);
      setMessage("Verification failed");
    }

    setLoading(false);
  };

  // Rebuild FAISS index
  const handleRebuild = async () => {
    setLoading(true);
    setMessage("");

    try {
      const response = await api.post("/api/rebuild");
      setMessage(response.data.message || "FAISS index rebuilt");
    } catch (error) {
      console.error(error);
      setMessage("Rebuild failed");
    }

    setLoading(false);
  };

  // Reprocess PDFs
  const handleReprocess = async () => {
    setLoading(true);
    setMessage("");

    try {
      const response = await api.post("/api/reprocess");
      setMessage(response.data.message || "Reprocessing completed");
    } catch (error) {
      console.error(error);
      setMessage("Reprocessing failed");
    }

    setLoading(false);
  };

  // Upload PDFs
  const handleUpload = async () => {
    if (!uploadFiles || uploadFiles.length === 0) {
      alert("Please select PDF files");
      return;
    }

    const formData = new FormData();

    Array.from(uploadFiles).forEach((file) => {
      formData.append("files", file);
    });

    setLoading(true);
    setMessage("");

    try {
      const response = await api.post("/api/upload", formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });

      setMessage(response.data.message || "Upload successful");
    } catch (error) {
      console.error(error);
      setMessage("Upload failed");
    }

    setLoading(false);
  };

  return (
    <DashboardLayout>
      <div className="max-w-6xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Admin Control Panel</h1>

        {/* Upload Section */}

        <div className="bg-white shadow rounded-xl p-6 mb-8">
          <h2 className="text-lg font-semibold mb-4">Upload PDFs</h2>

          <div className="flex items-center gap-4">
            <input
              type="file"
              multiple
              accept="application/pdf"
              onChange={(e) => setUploadFiles(e.target.files)}
              className="border rounded p-2"
            />

            <button
              onClick={handleUpload}
              disabled={loading}
              className="bg-blue-600 text-white px-5 py-2 rounded-lg hover:bg-blue-700"
            >
              Upload
            </button>
          </div>
        </div>

        {/* System Controls */}

        <div className="grid grid-cols-3 gap-6 mb-8">
          {/* Verify */}

          <div className="bg-white shadow rounded-xl p-6">
            <h2 className="font-semibold mb-2">Verify Index</h2>

            <p className="text-sm text-gray-500 mb-4">
              Check if FAISS vectors match database chunks.
            </p>

            <button
              onClick={handleVerify}
              disabled={loading}
              className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700"
            >
              Verify
            </button>
          </div>

          {/* Rebuild */}

          <div className="bg-white shadow rounded-xl p-6">
            <h2 className="font-semibold mb-2">Rebuild FAISS</h2>

            <p className="text-sm text-gray-500 mb-4">
              Rebuild the FAISS vector index from database.
            </p>

            <button
              onClick={handleRebuild}
              disabled={loading}
              className="bg-yellow-600 text-white px-4 py-2 rounded-lg hover:bg-yellow-700"
            >
              Rebuild
            </button>
          </div>

          {/* Reprocess */}

          <div className="bg-white shadow rounded-xl p-6">
            <h2 className="font-semibold mb-2">Reprocess PDFs</h2>

            <p className="text-sm text-gray-500 mb-4">
              Regenerate chunks and embeddings for all PDFs.
            </p>

            <button
              onClick={handleReprocess}
              disabled={loading}
              className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700"
            >
              Reprocess
            </button>
          </div>
        </div>

        {/* Status Message */}

        {message && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
            <div className="text-blue-700">{message}</div>
          </div>
        )}

        {/* Verification Results */}

        {verification && (
          <div className="bg-white shadow rounded-xl p-6">
            <h2 className="font-semibold mb-4">Verification Result</h2>

            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>Database Chunks: {verification.verification.db_chunks}</div>

              <div>
                FAISS Vectors: {verification.verification.faiss_vectors}
              </div>

              <div>Mapping Size: {verification.verification.mapping_size}</div>

              <div>Status: {verification.status}</div>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}

export default Admin;
