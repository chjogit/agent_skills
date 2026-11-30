// Deliberately unhealthy Worker for js_health.mjs (never deploy this).
import fs from "node:fs";

let requestCount = 0;
var lastUser = null;
setInterval(() => console.log("alive"), 60000);

async function logVisit(env, path) {
  await fetch(env.LOG_URL, { method: "POST", body: path });
}

export default {
  async fetch(request, env, ctx) {
    requestCount++;
    const url = new URL(request.url);
    logVisit(env, url.pathname);
    if (url.pathname == "/order") {
      const body = await request.json();
      lastUser = body.user;
      if (body.items) {
        for (const item of body.items) {
          if (item.qty > 0) {
            if (item.price) {
              try {
                await fetch(process.env.STOCK_URL + "/reserve/" + item.id);
              } catch (e) {}
            }
          }
        }
      }
      return new Response(JSON.stringify({ ok: true, count: requestCount }));
    }
    fetch(env.METRICS_URL).catch(() => {});
    return new Response("not found", { status: 404 });
  },
};
