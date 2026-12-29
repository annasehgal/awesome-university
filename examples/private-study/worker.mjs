// Cloudflare Access must enforce the email policy on every path.
// These checks alone cannot authenticate a request.
export default {
  fetch(request, env) {
    const { hostname, pathname } = new URL(request.url);
    const owner = env.OWNER_EMAIL?.trim().toLowerCase();
    const email = request.headers.get("Cf-Access-Authenticated-User-Email");
    const headers = {
      "Cache-Control": "private, no-store",
      "Referrer-Policy": "no-referrer",
      "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'; base-uri 'none'",
    };

    if (hostname !== "study.example.com" || !owner || email?.toLowerCase() !== owner) {
      return new Response("Forbidden", { status: 403, headers });
    }
    if (!["/", "/papers", "/papers/"].includes(pathname)) {
      return new Response("Not found", { status: 404, headers });
    }
    return new Response(page, {
      headers: { ...headers, "Content-Type": "text/html; charset=utf-8" },
    });
  },
};

const page = `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My study library</title>
<main>
  <h1>My study library</h1>
  <section>
    <h2>Week 1 · How the web works</h2>
    <p>Read <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/302">HTTP 302 Found</a>.</p>
    <p>Practice — Open this page signed out. Where does the first request go next?
    What changes after you sign in?</p>
  </section>
</main>
</html>`;
