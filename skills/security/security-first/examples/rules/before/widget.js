// Deliberately unsafe example for review_rules.py (never deploy this).
export function showName(el, name) {
  el.innerHTML = "<b>" + name + "</b>";
}

export async function orders(db, userId) {
  return db.query(`SELECT * FROM orders WHERE user_id = ${userId}`);
}

export function readToken(jwt, token) {
  return jwt.decode(token);
}
