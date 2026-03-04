import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

import {
  LayoutDashboard,
  Search,
  BookOpen,
  BarChart3,
  Shield,
  LogOut,
} from "lucide-react";

function Sidebar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  const navClass = ({ isActive }) =>
    `flex items-center gap-3 px-3 py-2 rounded-lg transition
     ${
       isActive ? "bg-blue-600 text-white" : "text-gray-600 hover:bg-gray-100"
     }`;

  return (
    <div className="w-64 bg-white border-r p-6 flex flex-col justify-between">
      <div>
        <h1 className="text-xl font-bold mb-10">Semantic Search</h1>

        <nav className="space-y-3">
          <NavLink to="/dashboard" className={navClass}>
            <LayoutDashboard size={18} />
            Dashboard
          </NavLink>

          <NavLink to="/search" className={navClass}>
            <Search size={18} />
            Search
          </NavLink>

          <NavLink to="/library" className={navClass}>
            <BookOpen size={18} />
            Library
          </NavLink>

          <NavLink to="/statistics" className={navClass}>
            <BarChart3 size={18} />
            Statistics
          </NavLink>

          {user?.role === "admin" && (
            <NavLink to="/admin" className={navClass}>
              <Shield size={18} />
              Admin
            </NavLink>
          )}
        </nav>
      </div>

      <button
        onClick={handleLogout}
        className="flex items-center gap-3 text-red-500 hover:text-red-700"
      >
        <LogOut size={18} />
        Logout
      </button>
    </div>
  );
}

export default Sidebar;
