import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { ProjectorPage } from "./pages/ProjectorPage";
import { StudentPage } from "./pages/StudentPage";
import { TeacherPage } from "./pages/TeacherPage";
import "./styles.css";

const path = window.location.pathname;
const isProjector = path.startsWith("/teacher/projector");
const isTeacher = path.startsWith("/teacher");

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    {isProjector ? (
      <ProjectorPage activityId={new URLSearchParams(window.location.search).get("activity")} />
    ) : isTeacher ? (
      <TeacherPage />
    ) : (
      <StudentPage />
    )}
  </StrictMode>,
);
