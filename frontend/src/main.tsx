import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { StudentPage } from "./pages/StudentPage";
import { TeacherPage } from "./pages/TeacherPage";
import "./styles.css";

const isTeacher = window.location.pathname.startsWith("/teacher");

createRoot(document.getElementById("root")!).render(
  <StrictMode>{isTeacher ? <TeacherPage /> : <StudentPage />}</StrictMode>,
);
