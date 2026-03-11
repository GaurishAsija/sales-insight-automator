import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";

// Mount the single-page React application into the Vite root element.
ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
