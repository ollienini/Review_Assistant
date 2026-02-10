export async function register() {
  // #region agent log
  fetch('http://127.0.0.1:7246/ingest/e6274bbd-aeb1-4b59-b989-2c546a2969f5', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      location: 'instrumentation.ts:register',
      message: 'Next.js process started',
      data: { env: process.env.NODE_ENV },
      timestamp: Date.now(),
      hypothesisId: 'H1',
    }),
  }).catch(() => {});
  // #endregion
}
