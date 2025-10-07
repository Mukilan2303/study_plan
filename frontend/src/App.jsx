import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useEffect, useState } from "react";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
// import WorkSchedulePage from "./pages/WorkSchedulePage";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));

  // Listen for token changes (e.g., after login or logout)
  useEffect(() => {
    const handleStorageChange = () => {
      setToken(localStorage.getItem("token"));
    };
    window.addEventListener("storage", handleStorageChange);
    return () => window.removeEventListener("storage", handleStorageChange);
  }, []);

  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={token ? <Navigate to="/dashboard" /> : <Navigate to="/login" />}
        />
        <Route path="/login" element={<Login onLogin={() => setToken(localStorage.getItem("token"))} />} />
        <Route path="/register" element={<Register />} />
        <Route
          path="/dashboard"
          element={token ? <Dashboard onLogout={() => setToken(null)} /> : <Navigate to="/login" />}
        />
      </Routes>
      {/* <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/work-schedule" element={<WorkSchedulePage />} />
      </Routes> */}
    </BrowserRouter>
  );
}


