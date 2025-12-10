import React, { useState } from "react";
import axios from "axios";

export default function App() {
  const [story, setStory] = useState("");
  const [project, setProject] = useState(null);
  const [loading, setLoading] = useState(false);

  const submit = async () => {
    setLoading(true);
    try {
      const res = await axios.post("http://localhost:8000/create", {
        story,
        project_name: "mvp",
      });
      setProject(res.data);
    } catch (err) {
      console.error(err);
      alert("Error: " + (err?.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: 24 }}>
      <h2>AIForge MVP</h2>
      <textarea
        rows={6}
        cols={80}
        value={story}
        onChange={(e) => setStory(e.target.value)}
        placeholder="Describe the app you want (e.g., 'A todo app with create/view/delete')"
      />
      <br />
      <button onClick={submit} disabled={loading || !story.trim()}>
        {loading ? "Generating..." : "Generate Project"}
      </button>

      {project && (
        <div style={{ marginTop: 20 }}>
          <h3>Project created</h3>
          <p>Path: {project.project_path}</p>
          <h4>Files created:</h4>
          <ul>
            {project.created_files.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
          <h4>Tasks:</h4>
          <ol>
            {project.tasks.map((t) => (
              <li key={t.id}><b>{t.title}</b> — {t.desc}</li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}