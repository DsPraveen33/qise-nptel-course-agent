import { Router, type IRouter, type Request, type Response } from "express";
import {
  GetLessonParams,
  ListQuestionsQueryParams,
  UpdateAutomationBody,
} from "@workspace/api-zod";

type AutomationState = "paused" | "running" | "manual_action" | "complete";

const lessons = Array.from({ length: 12 }, (_, index) => {
  const number = index + 1;
  const completed = number <= 7;
  const inProgress = number === 8;
  return {
    id: number,
    number,
    title: [
      "Foundations of Computer Networks",
      "Layered Architecture & Protocols",
      "Data Link Layer Essentials",
      "Error Detection and Correction",
      "Multiple Access Protocols",
      "Routing Fundamentals",
      "Transport Layer Concepts",
      "Congestion Control in Practice",
      "Application Layer Protocols",
      "Network Security Primer",
      "Distributed Systems Overview",
      "Final Review & Case Study",
    ][index],
    chapter: number <= 3 ? "Network foundations" : number <= 6 ? "Data movement" : "Reliable systems",
    durationMinutes: 38 + (index % 4) * 7,
    status: completed ? "completed" : inProgress ? "in_progress" : "available",
    progress: completed ? 100 : inProgress ? 42 : 0,
  };
});

const topics = [
  { name: "Protocol layering", lessonCount: 3, mastery: 86, trend: "up" },
  { name: "Error control", lessonCount: 2, mastery: 72, trend: "flat" },
  { name: "Routing", lessonCount: 3, mastery: 64, trend: "down" },
  { name: "Congestion control", lessonCount: 2, mastery: 48, trend: "down" },
  { name: "Network security", lessonCount: 2, mastery: 38, trend: "up" },
];

const questions = [
  {
    id: "L7-Q001",
    lessonId: 7,
    type: "application",
    difficulty: 3,
    prompt: "A transport protocol uses acknowledgements and a retransmission timer. Which failure is this mechanism primarily designed to recover from?",
    options: ["A corrupted or lost segment", "A full DNS cache", "A damaged fibre cable", "An expired login session"],
    answer: "A corrupted or lost segment",
    explanation: "Acknowledgements and retransmission timers provide end-to-end recovery when a segment is lost or arrives corrupted.",
    source: "Lesson 7 — Transport Layer Concepts",
  },
  {
    id: "L6-Q002",
    lessonId: 6,
    type: "scenario",
    difficulty: 4,
    prompt: "Two routes reach the same destination. One has a lower hop count but a congested link; the other has more hops and spare capacity. What should a congestion-aware method consider?",
    options: ["Only hop count", "Only the route age", "Both path cost and current load", "The lesson number"],
    answer: "Both path cost and current load",
    explanation: "The lecture's routing method weighs the static path metric together with the state of the network.",
    source: "Lesson 6 — Routing Fundamentals",
  },
  {
    id: "L4-Q003",
    lessonId: 4,
    type: "numerical",
    difficulty: 2,
    prompt: "A parity check protects a block containing 7 data bits. How many parity bits are added for even parity?",
    options: ["1", "2", "7", "8"],
    answer: "1",
    explanation: "A single parity bit is enough for even parity over one block; it detects an odd number of bit flips.",
    source: "Lesson 4 — Error Detection and Correction",
  },
  {
    id: "L2-Q004",
    lessonId: 2,
    type: "conceptual",
    difficulty: 1,
    prompt: "What is the main benefit of separating networking responsibilities into layers?",
    options: ["Every layer must know all implementation details", "Changes can be isolated behind stable interfaces", "It removes the need for protocols", "It guarantees zero latency"],
    answer: "Changes can be isolated behind stable interfaces",
    explanation: "Layering limits coupling and lets one layer evolve without rewriting the entire system.",
    source: "Lesson 2 — Layered Architecture & Protocols",
  },
];

let automation: {
  state: AutomationState;
  lessonNumber: number;
  totalLessons: number;
  message: string;
  lastConfirmedAt: string | null;
  selectorsReady: boolean;
} = {
  state: "paused",
  lessonNumber: 8,
  totalLessons: 76,
  message: "Ready to resume from the last confirmed lesson.",
  lastConfirmedAt: new Date(Date.now() - 1000 * 60 * 28).toISOString(),
  selectorsReady: false,
};

const activity = [
  { label: "Lesson 07 confirmed", detail: "Transport Layer Concepts", time: "28 min ago", kind: "lesson" },
  { label: "Practice set reviewed", detail: "8 questions · 75% accuracy", time: "Yesterday", kind: "practice" },
  { label: "Notes generated", detail: "Error Detection and Correction", time: "Yesterday", kind: "knowledge" },
  { label: "Selector check paused", detail: "QISe selectors need local verification", time: "2 days ago", kind: "system" },
];

const send = (res: Response, body: unknown, status = 200) => res.status(status).json(body);

const courseRouter: IRouter = Router();

courseRouter.get("/course/overview", (_req, res) =>
  send(res, {
    courseTitle: "Computer Networks",
    instructor: "Dr. Ananya Rao",
    totalLessons: 76,
    completedLessons: 7,
    inProgressLesson: 8,
    studyMinutes: 486,
    mastery: 68,
    recentActivity: activity,
    chapterProgress: [
      { name: "Network foundations", completed: 3, total: 3, color: "teal" },
      { name: "Data movement", completed: 4, total: 3 + 3, color: "orange" },
      { name: "Reliable systems", completed: 0, total: 6, color: "purple" },
    ],
  }),
);

courseRouter.get("/course/lessons", (_req, res) => send(res, lessons));

courseRouter.get("/course/lessons/:lessonId", (req: Request, res: Response) => {
  const parsed = GetLessonParams.safeParse({ lessonId: Number(req.params.lessonId) });
  if (!parsed.success) return send(res, { error: "Invalid lesson id" }, 400);
  const lesson = lessons.find((item) => item.id === parsed.data.lessonId);
  if (!lesson) return send(res, { error: "Lesson not found" }, 404);
  return send(res, {
    ...lesson,
    summary: lesson.status === "completed"
      ? `A structured walkthrough of ${lesson.title.toLowerCase()}, with the core model, worked reasoning, and exam-oriented applications captured from the available course material.`
      : "This lesson has not been processed yet. Complete it through the normal course interface to unlock source-aware notes.",
    concepts: lesson.status === "completed"
      ? ["Layered reasoning", "Failure modes", "Trade-offs", "Worked examples"]
      : [],
    transcriptAvailable: lesson.status === "completed",
    lastActivity: lesson.status === "completed" ? new Date(Date.now() - lesson.number * 86400000).toISOString() : null,
  });
});

courseRouter.get("/course/topics", (_req, res) => send(res, topics));

courseRouter.get("/course/questions", (req, res) => {
  const parsed = ListQuestionsQueryParams.safeParse({
    lessonId: req.query.lessonId ? Number(req.query.lessonId) : undefined,
    limit: req.query.limit ? Number(req.query.limit) : 20,
  });
  if (!parsed.success) return send(res, { error: "Invalid question filters" }, 400);
  const filtered = parsed.data.lessonId
    ? questions.filter((question) => question.lessonId === parsed.data.lessonId)
    : questions;
  return send(res, filtered.slice(0, parsed.data.limit ?? 20));
});

courseRouter.get("/course/automation", (_req, res) => send(res, automation));

courseRouter.post("/course/automation", (req, res) => {
  const parsed = UpdateAutomationBody.safeParse(req.body);
  if (!parsed.success) return send(res, { error: "Invalid automation action" }, 400);
  automation = parsed.data.action === "start"
    ? { ...automation, state: "manual_action", message: "Paused for local selector verification before the first automated action." }
    : { ...automation, state: "paused", message: "Automation paused. Confirmed progress is preserved." };
  return send(res, automation);
});

export default courseRouter;