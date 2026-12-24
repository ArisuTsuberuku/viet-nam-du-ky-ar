// Lỗi chi tiết chỉ ghi vào nhật ký máy chủ, vì có thể chứa địa chỉ cơ sở dữ liệu.
import { getRoomDelta, handleAction } from '../src/server/OnlineRoomService.mjs';

export async function GET(request) {
  try {
    const url = new URL(request.url);
    const roomCode = url.searchParams.get('roomCode') || '';
    const reconnectToken = url.searchParams.get('token') || '';
    const sinceEventSeq = Number(url.searchParams.get('sinceEventSeq') || 0);
    const clientVersion = Number(url.searchParams.get('version') || 0);

    const res = await getRoomDelta({
      roomCode,
      reconnectToken,
      sinceEventSeq,
      clientVersion
    });
    return Response.json(res, {
      status: res.ok ? 200 : 400,
      headers: { 'Cache-Control': 'no-store' }
    });
  } catch (err) {
    console.error('[api/room GET] Error:', err);
    return Response.json(
      { ok: false, error: 'Lỗi máy chủ khi đồng bộ phòng.' },
      { status: 500, headers: { 'Cache-Control': 'no-store' } }
    );
  }
}

export async function POST(request) {
  try {
    const body = await request.json();
    const res = await handleAction({
      event: body?.event,
      payload: body?.payload || {},
      roomCode: body?.roomCode || '',
      reconnectToken: body?.reconnectToken || ''
    });
    return Response.json(res, {
      status: 200,
      headers: { 'Cache-Control': 'no-store' }
    });
  } catch (err) {
    console.error('[api/room POST] Error:', err);
    return Response.json(
      { ok: false, error: 'Lỗi máy chủ khi xử lý hành động.' },
      { status: 500, headers: { 'Cache-Control': 'no-store' } }
    );
  }
}
