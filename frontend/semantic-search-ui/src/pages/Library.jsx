import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import DashboardLayout from "../layouts/DashboardLayout";
import api from "../services/api";

function Library() {
  const [pdfs, setPdfs] = useState([]);
  const [loading, setLoading] = useState(true);

  const navigate = useNavigate();

  useEffect(() => {
    fetchPDFs();
  }, []);

  const fetchPDFs = async () => {
    try {
      const response = await api.get("/api/pdfs");
      setPdfs(response.data.pdfs);
    } catch (error) {
      console.error("Error loading PDFs", error);
    }

    setLoading(false);
  };

  return (
    <DashboardLayout>
      <div className="max-w-5xl mx-auto">
        {/* Title */}
        <h1 className="text-3xl font-bold mb-6">PDF Library</h1>

        {/* Loading */}
        {loading && <div className="text-gray-500">Loading PDFs...</div>}

        {/* Empty state */}
        {!loading && pdfs.length === 0 && (
          <div className="text-gray-500">No PDFs uploaded yet.</div>
        )}

        {/* PDF list */}
        <div className="space-y-4">
          {pdfs.map((pdf) => (
            <div
              key={pdf.pdf_id}
              className="bg-white shadow rounded-xl p-5 flex justify-between items-center"
            >
              <div>
                <div className="font-semibold text-lg">{pdf.filename}</div>

                <div className="text-sm text-gray-500">
                  Chunks: {pdf.total_chunks} | Words: {pdf.total_words}
                </div>
              </div>

              {/* View Button */}
              <button
                onClick={() => navigate(`/pdf/${pdf.pdf_id}`)}
                className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
              >
                View
              </button>
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}

export default Library;
