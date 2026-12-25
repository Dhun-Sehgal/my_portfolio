/** Every write carries the CSRF token the server issued at login. */
let csrf = "";
export const setCsrf = (t) => { csrf = t || ""; };

export async function api(path, method = "GET", body) {
  const isFile = body instanceof FormData;
  let res;
  try {
    res = await fetch(`/api/${path}`, {
      method,
      credentials: "same-origin",
      headers: { ...(method !== "GET" && { "X-CSRF-Token": csrf }), ...(body !== undefined && !isFile && { "Content-Type": "application/json" }) },
      body: body === undefined ? undefined : isFile ? body : JSON.stringify(body),
    });
  } catch {
    throw Object.assign(new Error("The server can't be reached. Check your connection and try again."), { status: 0 });
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 401 && path.startsWith("admin")) dispatchEvent(new Event("logged-out"));
    throw Object.assign(new Error(data.error || "Something went wrong. Try again."), { status: res.status, fields: data.fields });
  }
  return data;
}
