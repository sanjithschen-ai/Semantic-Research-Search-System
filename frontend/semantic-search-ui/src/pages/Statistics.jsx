import { useEffect, useState } from "react";
import DashboardLayout from "../layouts/DashboardLayout";
import api from "../services/api";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts";

function Statistics() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await api.get("/api/statistics");
      setStats(response.data);
    } catch (error) {
      console.error("Error loading statistics", error);
    }
  };

  if (!stats) {
    return (
      <DashboardLayout>
        <div className="text-gray-500">Loading statistics...</div>
      </DashboardLayout>
    );
  }

  const barData = [
    { name: "PDFs", value: stats.total_pdfs },
    { name: "Chunks", value: stats.total_chunks },
    { name: "Words", value: stats.total_words },
    { name: "Vectors", value: stats.faiss_vectors },
  ];

  const pieData = [
    { name: "Chunks", value: stats.total_chunks },
    { name: "Vectors", value: stats.faiss_vectors },
  ];

  const COLORS = ["#2563eb", "#16a34a"];

  return (
    <DashboardLayout>
      <div className="max-w-6xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">System Statistics</h1>

        {/* Metrics Cards */}

        <div className="grid grid-cols-4 gap-6 mb-10">
          <div className="bg-white shadow rounded-xl p-6">
            <div className="text-gray-500 text-sm">Total PDFs</div>
            <div className="text-2xl font-bold">{stats.total_pdfs}</div>
          </div>

          <div className="bg-white shadow rounded-xl p-6">
            <div className="text-gray-500 text-sm">Total Chunks</div>
            <div className="text-2xl font-bold">{stats.total_chunks}</div>
          </div>

          <div className="bg-white shadow rounded-xl p-6">
            <div className="text-gray-500 text-sm">Total Words</div>
            <div className="text-2xl font-bold">{stats.total_words}</div>
          </div>

          <div className="bg-white shadow rounded-xl p-6">
            <div className="text-gray-500 text-sm">Embedding Dim</div>
            <div className="text-2xl font-bold">
              {stats.embedding_dimension}
            </div>
          </div>
        </div>

        {/* Charts */}

        <div className="grid grid-cols-2 gap-8">
          {/* Bar Chart */}

          <div className="bg-white shadow rounded-xl p-6">
            <h2 className="font-semibold mb-4">Dataset Overview</h2>

            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={barData}>
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#2563eb" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Pie Chart */}

          <div className="bg-white shadow rounded-xl p-6">
            <h2 className="font-semibold mb-4">Vector Distribution</h2>

            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  dataKey="value"
                  nameKey="name"
                  outerRadius={100}
                  label
                >
                  {pieData.map((entry, index) => (
                    <Cell key={index} fill={COLORS[index]} />
                  ))}
                </Pie>

                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

export default Statistics;
