# Interactive portal redesign

The authenticated donor, hospital and administrator interfaces now follow the supplied charcoal/crimson references. Existing routes, authorization and database records are preserved. The public landing/auth artwork is retained, with a shared entrance transition.

Implemented: branded session-restoration animation; page entrance and staggered card animation; animated numeric metrics; real Recharts availability/distribution charts; recent request table; clickable eight-group compatibility explorer using the FastAPI compatibility endpoint; real-time form preview and urgency radio controls; animated confirmed-unit progress and milestone indicators; donor availability action; direct hospital verify/reject controls; user activation controls; donor editing; responsive notification/chat controls.

All counts, compatibility results, donor records and progress values come from existing authorized backend APIs. Progress has no editable simulation slider: actual donation confirmations determine received units. No extra application pages were added.

Verification: production Docker build, TypeScript and ESLint passed. The interactive browser check passed 38 assertions with no runtime errors, covering donor/hospital/admin login and logout, refresh restoration, 390/768/1440-width layouts, compatibility selection (AB- gives four compatible groups from the backend), live request preview/urgency changes, six admin metrics, chart rendering, verified SADA BAHAR KOHISTAN controls, and real Gemini chat. Browser screenshots are under ignored `frontend/test-results/integration/`.

For live verification, with installed frontend dependencies and local Chrome, run `node frontend/tests/interactive-redesign.cjs` from the repository root. It reads the private seed/demo credentials from root .env and requires running services. It creates a chat conversation but does not edit donor/hospital/request records.

CSS and motion components respect reduced-motion preferences. Chart totals refresh from the backend every 30 seconds. Reload http://localhost:3000 to load the new frontend build.
