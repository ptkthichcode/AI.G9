<!-- impeccable:product-schema 1 -->

# Adaptive Study Flow

## Product definition

- **Platform:** Web application built with Streamlit.
- **Purpose:** Turn a student's learning document, deadline, and target result into a realistic daily study plan, then help the student follow through without procrastinating.
- **Primary users:** University students who need structure, focus, and source-grounded help while studying from course material.
- **Language:** Vietnamese-first.

## Core user journey

1. Register or sign in.
2. Add a document or assignment and choose a target outcome.
3. Review the generated roadmap and adaptive daily plan.
4. Work through scheduled tasks with focused study sessions.
5. Ask the AI assistant about the supplied learning material; the assistant supports thinking and does not do the work for the student.
6. Check out completed work, handle overdue items, and maintain study progress over time.

## Product capabilities

- Document ingestion and learning-roadmap generation.
- Diagnostic questions and recognition of material the student already knows.
- Feasibility checks and target tiers for study outcomes.
- Adaptive scheduling with start dates, deadlines, daily tasks, review tasks, and overdue handling.
- Focus timer and session progress.
- Source-grounded AI study assistant with selectable providers when configured.
- End-of-day checkout, progress tracking, and study streaks.
- Separate student and administrator roles.
- Persistent, user-isolated data storage.

## Product principles

- Make the next useful study action obvious.
- Prefer clarity, accountability, and realistic planning over novelty or gamification.
- Keep the student in control; AI explains, guides, and retrieves from source material rather than completing assessed work for them.
- Treat study progress and saved plans as durable user data.
- Keep administrative tools separate from the student experience.

## Non-negotiable constraints

- Preserve current authentication, data persistence, AI integration, scheduling logic, widget state, and role permissions.
- The interface must remain responsive on desktop and mobile and support the existing light and dark modes.
- Do not expose developer-only controls or technical diagnostics in the normal student experience.
- Do not invent commercial claims, institutional endorsements, or unsupported learning outcomes.
- Use native Streamlit interaction semantics wherever possible and keep keyboard focus and readable contrast visible.

## Open product questions

- No institution-specific brand, logo, or photography has been supplied.
- No formal accessibility conformance target has been confirmed; the implementation should preserve Streamlit's accessibility baseline and avoid introducing obvious regressions.
