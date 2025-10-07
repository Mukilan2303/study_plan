import { useState } from "react";
import API from "../api/axiosConfig";
import { useNavigate } from "react-router-dom";

export default function Dashboard({ onLogout }) {
  const [topic, setTopic] = useState("");
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const generatePlan = async () => {
    if (!topic) return alert("Enter a topic first!");
    setLoading(true);
    try {
      const res = await API.post("/studyplan", { topic });
      setPlan(res.data.study_plan);
    } catch (err) {
      alert(err.response?.data?.error || "Error generating study plan");
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    localStorage.removeItem("token");
    if (onLogout) onLogout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-purple-600">Study Plan Generator</h1>
        <button onClick={logout} className="bg-red-500 text-white px-4 py-2 rounded">Logout</button>
      </div>

      <div className="bg-white p-6 rounded-xl shadow-lg max-w-2xl mx-auto">
        <input
          type="text"
          placeholder="Enter a topic (e.g., Machine Learning)"
          className="w-full border p-3 rounded mb-4"
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
        />
        <button
          onClick={generatePlan}
          disabled={loading}
          className="bg-purple-600 text-white px-6 py-2 rounded w-full hover:bg-purple-700"
        >
          {loading ? "Generating..." : "Generate Study Plan"}
        </button>
      </div>

      {plan && (
        <div className="mt-8 bg-white p-6 rounded-xl shadow-lg">
          <h2 className="text-xl font-semibold text-purple-700 mb-2">
            {plan.overview}
          </h2>
          <p className="text-sm text-gray-500 mb-4">{plan.duration}</p>

          {plan.days.map((day) => (
            <div key={day.day} className="mb-6 border-l-4 border-purple-500 pl-4">
              <h3 className="text-lg font-bold mb-1 text-gray-800">
                Day {day.day}: {day.title}
              </h3>
              <ul className="list-disc ml-5 text-sm text-gray-700">
                {day.goals.map((goal, i) => (
                  <li key={i}>{goal}</li>
                ))}
              </ul>
              <p className="mt-2 text-sm text-gray-600">
                <strong>Topics:</strong> {day.topics.join(", ")}
              </p>
              <p className="mt-2 text-sm text-gray-600">
                <strong>Practice:</strong> {day.practice.join(", ")}
              </p>
            </div>
          ))}

          <div className="mt-4">
            <h4 className="font-semibold text-gray-800">Resources:</h4>
            <ul className="list-disc ml-5 text-sm text-gray-700">
              {plan.resources.map((r, i) => (
                <li key={i}>
                  {r.type}: <span className="font-medium">{r.title}</span>{" "}
                  {r.author ? `by ${r.author}` : r.platform ? `on ${r.platform}` : ""}
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}
