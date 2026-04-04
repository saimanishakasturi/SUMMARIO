import { useState } from "react";
import "./App.css";

function App() {
  const [url, setUrl] = useState("");
  const [language, setLanguage] = useState("Hindi");
  const [data, setData] = useState(null);

  const handleSubmit = async () => {
    const res = await fetch("http://127.0.0.1:8000/process", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ url, language }),
    });

    const result = await res.json();
    setData(result);
  };

  return (
    <div className="app">
      <h1>🎬 YouTube AI Tool</h1>

      <input
        type="text"
        placeholder="Paste YouTube URL"
        onChange={(e) => setUrl(e.target.value)}
      />

      <select onChange={(e) => setLanguage(e.target.value)}>
        <option>Hindi</option>
        <option>Telugu</option>
        <option>Tamil</option>
        <option>French</option>
      </select>

      <button onClick={handleSubmit}>Process</button>

      {data && (
        <div className="results">
          <h2>📄 Transcript</h2>
          <p>{data.transcript}</p>

          <h2>🧠 Summary</h2>
          <p>{data.summary}</p>

          <h2>🌐 Translation</h2>
          <p>{data.translation}</p>
        </div>
      )}
    </div>
  );
}

export default App;