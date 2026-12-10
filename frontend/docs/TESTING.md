# Testing results

- ESLint, TypeScript, Prettier, and the Next.js production build passed.
- The standalone production server started on port 3000. The home page, authentication page, and all three custom images returned HTTP 200. The admin dashboard redirected to authentication.
- All five Playwright tests passed using headless Chromium. The tests cover mobile navigation, login-form validation and feedback, donor and hospital registration modes, the seven protected-route redirects, and all nine layouts at 390px, 768px, and 1440px without page-wide horizontal overflow.
- Browser captures for the home page, authentication page, and donor and admin layout previews are in [screenshots](./screenshots/).
- Live account, database, and chatbot workflows require the original backend. Docker verification requires a Docker runtime.
