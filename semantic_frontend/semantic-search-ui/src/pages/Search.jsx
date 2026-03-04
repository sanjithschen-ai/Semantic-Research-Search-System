import { useState } from "react";
import DashboardLayout from "../layouts/DashboardLayout";
import api from "../services/api";
import { Search as SearchIcon, FileText, ExternalLink } from "lucide-react";

function Search() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [expanded, setExpanded] = useState({});

  const handleSearch = async () => {
    if (!query.trim()) return;

    setLoading(true);
    setResults([]);

    try {
      const response = await api.post("/api/search", {
        query: query,
        top_k: 5,
        faiss_candidates: 20,
        use_query_expansion: true,
        use_mmr: true,
        use_reranking: true,
      });

      setResults(response.data.results);
    } catch (error) {
      console.error(error);
    }

    setLoading(false);
  };

  // highlight query words

  const highlightText = (text) => {
    if (!query) return text;

    const words = query.split(" ");

    let highlighted = text;

    words.forEach((word) => {
      const regex = new RegExp(`(${word})`, "gi");

      highlighted = highlighted.replace(
        regex,
        `<span class="bg-yellow-200">$1</span>`
      );
    });

    return highlighted;
  };

  return (
    <DashboardLayout>
      <div className="max-w-5xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Semantic Research Search</h1>

        {/* Search Bar */}

        <div className="bg-white shadow rounded-xl flex items-center px-4 py-3 gap-3 mb-10">
          <SearchIcon size={20} className="text-gray-400" />

          <input
            type="text"
            placeholder="Search research papers..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="flex-1 outline-none"
            onKeyDown={(e) => {
              if (e.key === "Enter") handleSearch();
            }}
          />

          <button
            onClick={handleSearch}
            className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700"
          >
            Search
          </button>
        </div>

        {/* Loading */}

        {loading && (
          <div className="text-center text-gray-500">
            Searching semantic index...
          </div>
        )}

        {/* Results */}

        <div className="space-y-6">
          {results.map((r, index) => {
            const isExpanded = expanded[index];

            const previewText = isExpanded
              ? r.text
              : r.text.slice(0, 250) + "...";

            return (
              <div
                key={index}
                className="bg-white shadow hover:shadow-md transition rounded-xl p-6"
              >
                {/* Header */}

                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2 font-semibold text-lg">
                    <FileText size={18} className="text-blue-600" />

                    {r.filename}
                  </div>

                  <div className="flex gap-3 items-center">
                    <div className="text-xs bg-gray-100 px-3 py-1 rounded-full">
                      Similarity {r.similarity_score}
                    </div>

                    {r.rerank_score && (
                      <div className="text-xs bg-blue-100 px-3 py-1 rounded-full">
                        Rerank {r.rerank_score.toFixed(3)}
                      </div>
                    )}
                  </div>
                </div>

                {/* Text */}

                <p
                  className="text-gray-700 leading-relaxed mb-4"
                  dangerouslySetInnerHTML={{
                    __html: highlightText(previewText),
                  }}
                />

                {/* Actions */}

                <div className="flex gap-4 text-sm">
                  <button
                    onClick={() =>
                      setExpanded({
                        ...expanded,
                        [index]: !isExpanded,
                      })
                    }
                    className="text-blue-600 hover:underline"
                  >
                    {isExpanded ? "Show less" : "Show more"}
                  </button>

                  <button className="flex items-center gap-1 text-gray-600 hover:text-black">
                    <ExternalLink size={14} />
                    Open Source PDF
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </DashboardLayout>
  );
}

export default Search;
