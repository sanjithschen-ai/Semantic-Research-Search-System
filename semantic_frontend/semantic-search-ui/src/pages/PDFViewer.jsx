import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import DashboardLayout from "../layouts/DashboardLayout";
import api from "../services/api";

function PDFViewer() {
  const { id } = useParams();
  const [pdf, setPdf] = useState(null);
  const [chunks, setChunks] = useState([]);

  useEffect(() => {
    fetchPDF();
  }, []);

  const fetchPDF = async () => {
    try {
      const response = await api.get(`/api/pdf/${id}`);
      setPdf(response.data.pdf);
      setChunks(response.data.chunks);
    } catch (error) {
      console.error(error);
    }
  };

  return (
    <DashboardLayout>
      <div className="max-w-5xl mx-auto">
        {pdf && (
          <>
            <h1 className="text-3xl font-bold mb-6">{pdf.filename}</h1>

            <div className="text-sm text-gray-500 mb-6">
              Chunks: {pdf.total_chunks} | Words: {pdf.total_words}
            </div>
          </>
        )}

        <div className="space-y-4">
          {chunks.map((chunk, index) => (
            <div
              key={chunk.chunk_id}
              className="bg-white shadow rounded-xl p-4"
            >
              <div className="text-xs text-gray-400 mb-2">
                Chunk {index + 1}
              </div>

              <p className="text-gray-700">{chunk.text}</p>
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}

export default PDFViewer;
