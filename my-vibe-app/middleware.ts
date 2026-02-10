import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function middleware(request: NextRequest) {
  // #region agent log
  const path = request.nextUrl.pathname;
  fetch('http://127.0.0.1:7246/ingest/e6274bbd-aeb1-4b59-b989-2c546a2969f5', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      location: 'middleware.ts',
      message: 'Request received',
      data: { path },
      timestamp: Date.now(),
      hypothesisId: 'H2',
    }),
  }).catch(() => {});
  // #endregion
  return NextResponse.next();
}
