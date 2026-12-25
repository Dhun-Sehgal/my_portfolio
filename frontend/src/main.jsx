import { StrictMode, Suspense, lazy } from "react";
import { createRoot } from "react-dom/client";
import "@fontsource/jersey-10/latin-400.css";
import "@fontsource/jersey-10/latin-ext-400.css";
import "@fontsource-variable/figtree";
import "./styles.css";
import SiteLoader from "./site/SiteLoader";

// Visitors never download the dashboard code. (Access is enforced by the server either way.)
const Admin = lazy(() => import("./admin/Admin"));
const path = window.location.pathname;
const isAdmin = path === "/admin" || path.startsWith("/admin/");

createRoot(document.getElementById("root")).render(
  <StrictMode>
    {path === "/admin/preview" ? (
      <SiteLoader source="/api/admin/preview" />
    ) : isAdmin ? (
      <Suspense fallback={<p className="p-8">Loading the dashboard…</p>}>
        <Admin />
      </Suspense>
    ) : (
      <SiteLoader source="/api/site" />
    )}
  </StrictMode>
);
