// The same functions written safely.
export function showName(el, name) {
  const b = document.createElement("b");
  b.textContent = name;
  el.replaceChildren(b);
}

export async function orders(db, userId) {
  return db.query("SELECT * FROM orders WHERE user_id = $1", [userId]);
}

export function readToken(jwt, token, key) {
  return jwt.verify(token, key, { algorithms: ["HS256"] });
}
