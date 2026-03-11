import { useState } from "react";

// Frontend form that submits a sales file and email address to the backend API.
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function App() {
  const [file, setFile] = useState(null);
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!file) {
      setError("Please select a file.");
      setSuccess("");
      return;
    }

    setLoading(true);
    setSuccess("");
    setError("");

    const formData = new FormData();
    // The backend expects multipart fields named `file` and `email`.
    formData.append("file", file);
    formData.append("email", email);

    try {
      const response = await fetch(`${API_BASE_URL}/analyze`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Request failed.");
      }

      setSuccess(data.executive_summary || "Analysis completed successfully.");
    } catch (requestError) {
      setError(requestError.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "24px",
        fontFamily: "Arial, sans-serif",
        backgroundColor: "#f4f4f4",
      }}
    >
      <form
        onSubmit={handleSubmit}
        style={{
          width: "100%",
          maxWidth: "420px",
          backgroundColor: "#ffffff",
          padding: "24px",
          borderRadius: "8px",
          boxShadow: "0 2px 8px rgba(0, 0, 0, 0.08)",
        }}
      >
        <h1 style={{ marginTop: 0, fontSize: "24px" }}>Sales Insight Tool</h1>

        <div style={{ marginBottom: "16px" }}>
          <label htmlFor="file" style={{ display: "block", marginBottom: "8px" }}>
            Upload file
          </label>
          <input
            id="file"
            type="file"
            accept=".csv,.xlsx"
            onChange={(event) => setFile(event.target.files?.[0] || null)}
          />
        </div>

        <div style={{ marginBottom: "16px" }}>
          <label htmlFor="email" style={{ display: "block", marginBottom: "8px" }}>
            Email
          </label>
          <input
            id="email"
            type="email"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="name@example.com"
            style={{ width: "100%", padding: "8px", boxSizing: "border-box" }}
          />
        </div>

        <button type="submit" disabled={loading} style={{ padding: "10px 16px" }}>
          {loading ? "Loading..." : "Submit"}
        </button>

        {success ? <p style={{ color: "green", marginTop: "16px" }}>Success: {success}</p> : null}
        {error ? <p style={{ color: "red", marginTop: "16px" }}>Error: {error}</p> : null}
      </form>
    </div>
  );
}

export default App;
