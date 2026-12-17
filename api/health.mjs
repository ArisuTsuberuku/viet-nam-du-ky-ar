import { describeStoreKind } from '../src/server/OnlineRoomStore.mjs';

export async function GET() {
  try {
    return Response.json(
      {
        ok: true,
        mode: 'vercel-online',
        store: describeStoreKind(),
        region: process.env.VERCEL_REGION || 'local'
      },
      { headers: { 'Cache-Control': 'no-store' } }
    );
  } catch (err) {
    console.error('[api/health] Error:', err);
    return Response.json(
      { ok: false, error: err?.message || 'Health check error' },
      { status: 500, headers: { 'Cache-Control': 'no-store' } }
    );
  }
}
