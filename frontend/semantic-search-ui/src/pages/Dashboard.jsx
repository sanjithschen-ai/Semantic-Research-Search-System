import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import DashboardLayout from "../layouts/DashboardLayout";
import api from "../services/api";

function Dashboard() {
  const [stats, setStats] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await api.get("/api/statistics");
      setStats(response.data);
    } catch (error) {
      console.error("Error loading dashboard stats", error);
    }
  };

  if (!stats) {
    return (
      <DashboardLayout>
        <div className="text-gray-500">Loading dashboard...</div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <div className="max-w-6xl mx-auto">
        {/* Title */}
        <h1 className="text-3xl font-bold mb-8">Semantic Search Dashboard</h1>

        {/* System Overview */}
        <div className="grid grid-cols-4 gap-6 mb-10">
          <div className="bg-white shadow rounded-xl p-6">
            <div className="text-sm text-gray-500">Total PDFs</div>
            <div className="text-2xl font-bold">{stats.total_pdfs}</div>
          </div>

          <div className="bg-white shadow rounded-xl p-6">
            <div className="text-sm text-gray-500">Total Chunks</div>
            <div className="text-2xl font-bold">{stats.total_chunks}</div>
          </div>

          <div className="bg-white shadow rounded-xl p-6">
            <div className="text-sm text-gray-500">Total Words</div>
            <div className="text-2xl font-bold">{stats.total_words}</div>
          </div>

          <div className="bg-white shadow rounded-xl p-6">
            <div className="text-sm text-gray-500">FAISS Vectors</div>
            <div className="text-2xl font-bold">{stats.faiss_vectors}</div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-3 gap-6">
          <div className="bg-white shadow rounded-xl p-6">
            <h2 className="font-semibold mb-2">Semantic Search</h2>

            <p className="text-gray-500 text-sm mb-4">
              Search across your indexed research papers.
            </p>

            <button
              onClick={() => navigate("/search")}
              className="text-blue-600 font-medium"
            >
              Go to Search →
            </button>
          </div>

          <div className="bg-white shadow rounded-xl p-6">
            <h2 className="font-semibold mb-2">Document Library</h2>

            <p className="text-gray-500 text-sm mb-4">
              Browse uploaded research papers.
            </p>

            <button
              onClick={() => navigate("/library")}
              className="text-blue-600 font-medium"
            >
              Open Library →
            </button>
          </div>

          <div className="bg-white shadow rounded-xl p-6">
            <h2 className="font-semibold mb-2">System Statistics</h2>

            <p className="text-gray-500 text-sm mb-4">
              View indexing metrics and vector statistics.
            </p>

            <button
              onClick={() => navigate("/statistics")}
              className="text-blue-600 font-medium"
            >
              View Statistics →
            </button>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

export default Dashboard;
