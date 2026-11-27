# TRAFFIX | Final Product Review — Presenter Guide

**Scope:** A local, working traffic simulation with a Python backend. No live CCTV, YOLOv8 inference, trained accident prediction, or physical traffic-light control.

## Running the dashboard

1. Install Python 3.9+. No external Python packages required.
2. Open a terminal in the folder containing `server.py` and `index.html`.
3. Run `python server.py` (or `py server.py` on Windows).
4. Open `http://localhost:8000` in Chrome or Edge. Do not open `index.html` directly.
5. Have the PowerPoint open and switch to the browser after slide 7.

## Presenter script (15 slides)

### Slide 1: Project Introduction

Good morning. Our project proposes AI-powered smart traffic monitoring and accident risk estimation. Today we demonstrate a working simulation, not deployed road infrastructure.

### Slide 2: Traffic Problem

Three challenges motivate this work: congestion from poorly matched signal times, risky road conditions, and delays in incident response. Our objective is earlier situational awareness.

### Slide 3: Proposed Solution

The proposed pipeline is monitor, analyse, predict, alert, respond. Actual camera detections and learned prediction are future work; today's dashboard uses synthetic traffic input.

### Slide 4: Architecture

The production concept has input, processing, AI analytics and action layers. In the implemented prototype, the Python server replaces actual camera and AI model inputs with synthetic data.

### Slide 5: AI Opportunities

Computer vision, traffic forecasting, risk scoring and anomaly detection are future capabilities. The displayed risk indicator is a heuristic and does not estimate the probability of an accident.

### Slide 6: Working Process

Capture road observations, derive movement counts, check context, calculate alerts and inform an operator. Our simulator follows an analogous control flow without CCTV or weather feeds.

### Slide 7: Dashboard Concept

This slide is an illustrative mock-up, not live evidence. Now switch to the TRAFFIX dashboard running locally and demonstrate the controls.

### Slide 8: Implemented Prototype

The frontend polls GET /api/state every second. The Python backend updates four synthetic queues, calculates adaptive green duration and provides commands. No YOLOv8 or hardware integration.

### Slide 9: Live Demo Walkthrough

Set Rush Hour and observe counts. Switch Incident to highlight the heuristic warning. Choose North and activate 30-second priority, then clear. Demonstrate pause/resume and download CSV.

### Slide 10: Testing & Evaluation

We tested API outputs and invalid input handling. Metrics such as vehicle detection accuracy, accident prediction quality and waiting-time reduction cannot be claimed without a real experimental pilot.

### Slide 11: AI-Assisted Coding

For the AI-Assisted Coding course, discuss your team's actual use of coding assistants: how prompts were developed, code reviewed, tests run, and issues corrected. Do not fabricate a tool or prompt.

### Slide 12: Expected Benefits

Potential benefits include faster awareness and better planning; these have not been measured in this prototype. Emphasize expected rather than achieved impact.

### Slide 13: Feasibility & Limitations

Limits include privacy, camera occlusion, false alerts and safe operation. Local simulation does not operate any physical signals. Deployment requires oversight and field testing.

### Slide 14: Future Scope & Conclusion

Conclude: we built a working dashboard-to-backend simulation. Future work includes validated detection models, trained risk estimation, multi-junction coordination and pilot metrics.

### Slide 15: Research & References

Research sources include WHO road safety materials and programming libraries. They provide context, not validation of our particular system. Thank the panel and invite questions.

## Live demo checklist (3–4 minutes)

1. Confirm the backend indicator reads **Backend connected** and SIMULATED is visible.
2. Start in Normal flow. Explain the four direction counts, total, risk indicator, phase countdown and green duration.
3. Change to Rush Hour; show rising simulated traffic demand and adaptive green duration.
4. Change to Incident; show the heuristic risk indicator. Do not call it an accident probability.
5. Select North in the emergency control and activate priority. Show the North signal, 30-second timer and event log. Clear priority.
6. Pause and resume; reset; download a CSV and show its four columns: time, total, risk and green.
7. Open Review & API Tests and press Run backend self-check. Explain that a deliberately invalid scenario is rejected.
8. Open Architecture and Project Overview; distinguish production concept from working implementation.

## Technical working — frontend and backend

**Frontend:** `index.html` is a dependency-free HTML/CSS/JavaScript application. It fetches `/api/state` each second, renders a four-way intersection, draws a history canvas chart, and sends operator commands to `/api/control`. The Review tab tests `/api/health`, `/api/state`, invalid scenario handling and `/api/export`.

**Backend:** `server.py` uses Python's `ThreadingHTTPServer`. Once per second it generates queue counts for North, East, South and West from an artificial scenario scale (normal 1.0, rush 1.75, incident 1.32, clear 0.48), a periodic wave and bounded random variation. It maintains in-memory state under a thread lock, determines alternating North–South and East–West signal phases, and supports simulated emergency priority by approach.

**Adaptive duration (demonstration rule):** green seconds = clamp(round(20 + 0.3 × total vehicles), 18, 75). The controller does not actuate real signal hardware. **Risk indicator (demonstration rule):** clamp(round(9 + 0.53 × total vehicles + 17 if incident), 4, 99). This is a heuristic display score, not a trained prediction or actual probability.

**API:** `GET /api/health`; `GET /api/state`; `GET /api/export`; `POST /api/control` with actions `scenario`, `pause`, `resume`, `reset`, `emergency`, `clear_emergency`. Invalid scenarios and emergency routes return an HTTP 400 error. CSV history is in memory and resets when the server restarts.

## Faculty Q&A

**What has been implemented?** A working local frontend, REST-style backend, synthetic traffic generator, countdown and phase controller, operator actions, event log, history graph, CSV export, and API checks.

**Where is AI?** The PowerPoint describes the planned computer-vision and predictive stages. They are not implemented in the current prototype. The current algorithms are simulation rules, not trained AI models.

**Why call this an accident-prediction project?** Accident-risk estimation is the research goal. The available artifact is an initial proof of concept; developing and validating actual predictive models is a future milestone.

**Why Python HTTP instead of FastAPI or Streamlit?** The delivered demonstration uses a dependency-free Python server and a custom browser frontend. Those named frameworks are technology options, not included implementations.

**What was the role of AI-assisted coding?** State only what your group actually did. For example, if true: used an assistant to suggest an initial layout, then reviewed code, corrected API wiring and tested edge cases. Bring real prompts or commits if your faculty asks.

**How can we verify the backend?** The green backend indicator, changing JSON-derived metrics, responsive controls, rejected invalid scenario test, and CSV output provide observable evidence of API functionality.

**Is it safe for real traffic lights?** No. It is a simulation restricted to localhost. Real deployment would require traffic-safety engineering, authentication, audited controls and authorized hardware integration.

**How would you measure success?** Collect labeled video, validate detection precision/recall, measure alert false-positive rates, compare baseline and adaptive waiting times in controlled studies, and evaluate emergency response timing.

## Final pre-presentation checklist

- Open the PPT in slideshow mode and verify all 15 slides render.
- Start Python server before opening the dashboard browser.
- Confirm browser reaches `http://localhost:8000`.
- Run the Review tab checks; demonstrate a scenario and emergency action.
- Avoid unmeasured claims about accident reduction or time savings.
- Add your **actual** AI coding tool name(s), prompts, and team contributions before speaking.
- Keep screenshots or a screen recording as a fallback if the computer does not run Python during review.
