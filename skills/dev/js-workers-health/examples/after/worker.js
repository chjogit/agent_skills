// The same Worker, written for the Workers runtime.
async function logVisit(env, path) {
  const res = await fetch(env.LOG_URL, { method: "POST", body: path });
  if (!res.ok) console.warn("visit log failed", res.status);
}

async function reserve(env, item) {
  const res = await fetch(`${env.STOCK_URL}/reserve/${item.id}`, { method: "POST" });
  if (!res.ok) throw new Error(`reserve ${item.id} failed: ${res.status}`);
}

async function readOrder(request) {
  try {
    return await request.json();
  } catch {
    return null;
  }
}

async function handleOrder(request, env) {
  const body = await readOrder(request);
  if (!body || !Array.isArray(body.items)) return Response.json({ error: "items required" }, { status: 400 });
  const wanted = body.items.filter((item) => item.qty > 0 && item.price);
  await Promise.all(wanted.map((item) => reserve(env, item)));
  return Response.json({ ok: true, reserved: wanted.length });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    ctx.waitUntil(logVisit(env, url.pathname));
    try {
      if (url.pathname === "/order") return await handleOrder(request, env);
      return new Response("not found", { status: 404 });
    } catch (err) {
      console.error("request failed", err);
      return Response.json({ error: "temporarily unavailable" }, { status: 503 });
    }
  },
};
