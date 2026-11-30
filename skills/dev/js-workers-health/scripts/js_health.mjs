#!/usr/bin/env node
// Code health for JavaScript / TypeScript, with Cloudflare Workers runtime rules.
//
// Usage: node js_health.mjs <file|folder> [...] [--max-lines 40] [--max-depth 3] [--max-params 5] [--today YYYY-MM-DD]
// Parses with the TypeScript compiler API (npm i -g typescript, or a local node_modules/typescript).
// A file is a Worker when it has `export default { fetch ... }` or addEventListener('fetch', ...);
// wrangler.toml / wrangler.json(c) in a scanned folder are checked too.
//
// FAIL (every file)
//   silent-failure   empty catch block, or .catch(() => {}) / .catch(() => null) that drops the error
//   long-function    body over 2x --max-lines           deep-nesting  over --max-depth + 1
// FAIL (Worker files)
//   floating-promise fetch() or a same-file async function called without await / return / ctx.waitUntil
//                    (the runtime may cancel it once the response is sent)
//   request-state    a module-level let/var assigned inside a function (isolates are reused across requests)
//   node-only        import of fs, child_process, net, tls, dgram, cluster, worker_threads (not in Workers)
//   process-env      process.env.X (Workers get values from the env binding: fetch(request, env, ctx))
//   global-timer     setInterval at module level, or any timer started at module level
// FAIL (wrangler config)
//   no compatibility_date; a secret-looking name (KEY, SECRET, TOKEN, PASSWORD) with a value in [vars]
// WARN
//   long-function / deep-nesting at the lower bound, many-params, loose-equality (== / !=), var,
//   json-body (await request.json() outside try: bad JSON becomes a 500), no-top-catch (fetch handler
//   without try/catch), json-response (new Response(JSON.stringify(...)) without content-type: Response.json),
//   compatibility_date older than 400 days, legacy node_compat
// Exit 0 = no FAIL, 1 = FAIL, 2 = usage or TypeScript not found.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { execSync } from "node:child_process";

function loadTs() {
  const tries = [];
  if (process.env.TYPESCRIPT_PATH) tries.push(process.env.TYPESCRIPT_PATH);
  for (let d = process.cwd(); ; d = path.dirname(d)) {
    tries.push(path.join(d, "node_modules", "typescript"));
    if (path.dirname(d) === d) break;
  }
  try { tries.push(path.join(execSync("npm root -g", { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim(), "typescript")); } catch {}
  const req = createRequire(import.meta.url);
  for (const t of tries) { try { if (fs.existsSync(t)) return req(t); } catch {} }
  return null;
}

const args = process.argv.slice(2);
const opt = (name, dflt) => { const i = args.indexOf(name); if (i < 0) return dflt; const v = args[i + 1]; args.splice(i, 2); return v; };
const MAX_LINES = +opt("--max-lines", 40), MAX_DEPTH = +opt("--max-depth", 3), MAX_PARAMS = +opt("--max-params", 5);
const TODAY = new Date(opt("--today", new Date().toISOString().slice(0, 10)));
if (!args.length) { console.log("usage: node js_health.mjs <file|folder> [...] [--max-lines 40] [--max-depth 3] [--max-params 5]"); process.exit(2); }
const ts = loadTs();
if (!ts) { console.log("TypeScript compiler not found: npm install -g typescript (or set TYPESCRIPT_PATH)"); process.exit(2); }

const EXT = /\.(m?js|cjs|jsx|m?ts|cts|tsx)$/;
const SKIP = new Set(["node_modules", ".git", "dist", "build", ".wrangler", "coverage"]);
const NODE_ONLY = new Set(["fs", "child_process", "net", "tls", "dgram", "cluster", "worker_threads", "fs/promises"]);
const found = [];
const add = (sev, file, line, rule, msg) => found.push({ sev, file, line, rule, msg });
const files = [], configs = [];
for (const a of args) walk(a);
function walk(p) {
  if (!fs.existsSync(p)) { add("FAIL", p, 0, "missing", "path does not exist"); return; }
  const st = fs.statSync(p);
  if (st.isDirectory()) { for (const n of fs.readdirSync(p).sort()) if (!SKIP.has(n)) walk(path.join(p, n)); return; }
  const b = path.basename(p);
  if (/^wrangler\.(toml|json|jsonc)$/.test(b)) configs.push(p);
  else if (EXT.test(b) && !b.endsWith(".d.ts")) files.push(p);
}

const NEST = new Set([ts.SyntaxKind.IfStatement, ts.SyntaxKind.ForStatement, ts.SyntaxKind.ForInStatement, ts.SyntaxKind.ForOfStatement,
  ts.SyntaxKind.WhileStatement, ts.SyntaxKind.DoStatement, ts.SyntaxKind.TryStatement, ts.SyntaxKind.SwitchStatement]);
const isFn = n => ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n) || ts.isMethodDeclaration(n);

for (const file of files) checkFile(file);
for (const cfg of configs) checkConfig(cfg);

function checkFile(file) {
  const text = fs.readFileSync(file, "utf8");
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, file.match(/x$/) ? ts.ScriptKind.TSX : undefined);
  const line = n => sf.getLineAndCharacterOfPosition(n.getStart(sf)).line + 1;
  const worker = /export\s+default\s*\{[\s\S]*?\bfetch\s*[(:]/.test(text) || /addEventListener\(\s*["']fetch["']/.test(text) ||
    /export\s+default\s+\w+\s*;?/.test(text) && /\basync\s+fetch\s*\(/.test(text);
  const asyncFns = new Set();
  const moduleLets = new Set();
  for (const st of sf.statements) {
    if (ts.isFunctionDeclaration(st) && st.name && st.modifiers?.some(m => m.kind === ts.SyntaxKind.AsyncKeyword)) asyncFns.add(st.name.text);
    if (ts.isVariableStatement(st)) {
      const isConst = st.declarationList.flags & ts.NodeFlags.Const;
      for (const d of st.declarationList.declarations) {
        if (ts.isIdentifier(d.name) && d.initializer && (ts.isArrowFunction(d.initializer) || ts.isFunctionExpression(d.initializer))
            && d.initializer.modifiers?.some(m => m.kind === ts.SyntaxKind.AsyncKeyword)) asyncFns.add(d.name.text);
        if (!isConst && ts.isIdentifier(d.name)) moduleLets.add(d.name.text);
      }
      if (!(st.declarationList.flags & (ts.NodeFlags.Let | ts.NodeFlags.Const)) && st.declarationList.declarations.length)
        add("WARN", file, line(st), "var", "var: use const, or let when it is reassigned");
    }
    if (worker && ts.isExpressionStatement(st) && ts.isCallExpression(st.expression)) {
      const c = st.expression.expression.getText(sf);
      if (/^(setInterval|setTimeout)$/.test(c)) add("FAIL", file, line(st), "global-timer", `${c} at module level: Workers have no long-lived process; use a Cron Trigger or Durable Object alarm`);
    }
  }
  const visit = (node, depth, fnDepth, inTry) => {
    if (ts.isImportDeclaration(node) && worker) {
      const m = node.moduleSpecifier.text.replace(/^node:/, "");
      if (NODE_ONLY.has(m)) add("FAIL", file, line(node), "node-only", `import '${node.moduleSpecifier.text}': not available in Workers`);
    }
    if (ts.isCatchClause(node) && node.block.statements.length === 0)
      add("FAIL", file, line(node), "silent-failure", "empty catch: handle it, rethrow, or log why it is safe to ignore");
    if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression) && node.expression.name.text === "catch") {
      const h = node.arguments[0];
      if (h && (ts.isArrowFunction(h) || ts.isFunctionExpression(h))) {
        const b = h.body;
        const empty = ts.isBlock(b) ? b.statements.length === 0 : /^(null|undefined|void 0|false|\{\}|\[\])$/.test(b.getText(sf));
        if (empty) add("FAIL", file, line(node), "silent-failure", ".catch() drops the error: log it or return an error response");
      }
    }
    if (ts.isBinaryExpression(node) && [ts.SyntaxKind.EqualsEqualsToken, ts.SyntaxKind.ExclamationEqualsToken].includes(node.operatorToken.kind)
        && !/^null$/.test(node.right.getText(sf)))
      add("WARN", file, line(node), "loose-equality", `'${node.operatorToken.getText(sf)}' coerces types: use ${node.operatorToken.getText(sf)}=`);
    if (worker && ts.isPropertyAccessExpression(node) && node.expression.getText(sf) === "process.env")
      add("FAIL", file, line(node), "process-env", `process.env.${node.name.text}: read it from the env binding (env.${node.name.text})`);
    if (worker && fnDepth > 0 && ts.isBinaryExpression(node) && node.operatorToken.kind >= ts.SyntaxKind.FirstAssignment
        && node.operatorToken.kind <= ts.SyntaxKind.LastAssignment && ts.isIdentifier(node.left) && moduleLets.has(node.left.text))
      add("FAIL", file, line(node), "request-state", `module-level '${node.left.text}' changed inside a handler: the isolate is shared across requests (and users)`);
    if (worker && fnDepth > 0 && (ts.isPostfixUnaryExpression(node) || ts.isPrefixUnaryExpression(node)) && ts.isIdentifier(node.operand) && moduleLets.has(node.operand.text)
        && [ts.SyntaxKind.PlusPlusToken, ts.SyntaxKind.MinusMinusToken].includes(node.operator))
      add("FAIL", file, line(node), "request-state", `module-level '${node.operand.text}' changed inside a handler: the isolate is shared across requests (and users)`);
    if (worker && fnDepth > 0 && ts.isExpressionStatement(node)) {
      let e = node.expression;
      while (ts.isCallExpression(e) && ts.isPropertyAccessExpression(e.expression) && ["then", "catch", "finally"].includes(e.expression.name.text)) e = e.expression.expression;
      if (ts.isCallExpression(e)) {
        const callee = e.expression.getText(sf);
        if (callee === "fetch" || asyncFns.has(callee))
          add("FAIL", file, line(node), "floating-promise", `${callee}() is not awaited, returned or passed to ctx.waitUntil: it may be cancelled`);
      }
    }
    if (worker && ts.isAwaitExpression(node) && /^\w+\.json\(\)$/.test(node.expression.getText(sf)) && /request|req/i.test(node.expression.getText(sf)) && !inTry)
      add("WARN", file, line(node), "json-body", `${node.expression.getText(sf)} outside try: bad JSON becomes a 500, catch it and return 400`);
    if (ts.isNewExpression(node) && node.expression.getText(sf) === "Response" && node.arguments?.[0]?.getText(sf).startsWith("JSON.stringify")
        && !(node.arguments[1] && /content-type/i.test(node.arguments[1].getText(sf))))
      add("WARN", file, line(node), "json-response", "JSON body without content-type: use Response.json(value)");
    if (isFn(node)) {
      const s = sf.getLineAndCharacterOfPosition(node.getStart(sf)).line, e = sf.getLineAndCharacterOfPosition(node.end).line;
      const name = node.name?.getText(sf) || (ts.isVariableDeclaration(node.parent) ? node.parent.name.getText(sf) : ts.isPropertyAssignment(node.parent) ? node.parent.name.getText(sf) : "(anonymous)");
      const n = e - s + 1;
      if (n > 2 * MAX_LINES) add("FAIL", file, s + 1, "long-function", `${name}: ${n} lines (limit ${MAX_LINES}): split it by step`);
      else if (n > MAX_LINES) add("WARN", file, s + 1, "long-function", `${name}: ${n} lines (limit ${MAX_LINES})`);
      if (node.parameters.length > MAX_PARAMS) add("WARN", file, s + 1, "many-params", `${name}: ${node.parameters.length} parameters: pass an object`);
      if (worker && name === "fetch" && node.body && ts.isBlock(node.body) && !node.body.statements.some(ts.isTryStatement))
        add("WARN", file, s + 1, "no-top-catch", "fetch handler without try/catch: an uncaught error shows the generic error page");
      ts.forEachChild(node, c => visit(c, 0, fnDepth + 1, false));
      return;
    }
    let d = depth;
    if (NEST.has(node.kind) && !(ts.isIfStatement(node) && ts.isIfStatement(node.parent) && node.parent.elseStatement === node)) {
      d = depth + 1;
      if (d > MAX_DEPTH + 1) add("FAIL", file, line(node), "deep-nesting", `nesting depth ${d} (limit ${MAX_DEPTH}): return early or extract a function`);
      else if (d === MAX_DEPTH + 1) add("WARN", file, line(node), "deep-nesting", `nesting depth ${d} (limit ${MAX_DEPTH})`);
    }
    const tryHere = inTry || (ts.isBlock(node) && ts.isTryStatement(node.parent) && node.parent.tryBlock === node);
    ts.forEachChild(node, c => visit(c, d, fnDepth, tryHere));
  };
  ts.forEachChild(sf, c => visit(c, 0, 0, false));
  found.push({ sev: "INFO", file, worker });
}

function checkConfig(cfg) {
  const text = fs.readFileSync(cfg, "utf8");
  const date = text.match(/compatibility_date["']?\s*[=:]\s*["'](\d{4}-\d{2}-\d{2})["']/);
  if (!date) add("FAIL", cfg, 0, "compat-date", "no compatibility_date: pin the runtime behaviour");
  else if ((TODAY - new Date(date[1])) / 864e5 > 400) add("WARN", cfg, 0, "compat-date", `compatibility_date ${date[1]} is over 400 days old: review the changes and move it forward`);
  if (/node_compat\s*[=:]\s*true/.test(text)) add("WARN", cfg, 0, "node-compat", "legacy node_compat: use compatibility_flags = [\"nodejs_compat\"]");
  const vars = cfg.endsWith(".toml") ? (text.match(/^\[vars\]\s*\n([\s\S]*?)(?=^\[|$(?![\s\S]))/m) || [, ""])[1]
    : ((text.match(/"vars"\s*:\s*\{([^}]*)\}/) || [, ""])[1]);
  for (const m of vars.matchAll(/["']?([A-Za-z_][\w]*)["']?\s*[=:]\s*["']([^"']+)["']/g))
    if (/key|secret|token|password|passwd/i.test(m[1]))
      add("FAIL", cfg, 0, "secret-in-vars", `${m[1]} has a value in vars (committed in plain text): use 'wrangler secret put ${m[1]}'`);
}

const order = { FAIL: 0, WARN: 1 };
const shown = found.filter(f => f.sev !== "INFO").sort((a, b) => order[a.sev] - order[b.sev] || a.file.localeCompare(b.file) || a.line - b.line);
for (const f of shown) console.log(`[${f.sev}] ${path.relative(process.cwd(), f.file) || f.file}${f.line ? ":" + f.line : ""}  ${f.rule}  ${f.msg}`);
const nf = shown.filter(f => f.sev === "FAIL").length, nw = shown.length - nf;
const workers = found.filter(f => f.sev === "INFO" && f.worker).length;
console.log(`files: ${files.length} (${workers} worker), configs: ${configs.length}  result: ${nf ? "FAIL" : "PASS"} (${nf} fail, ${nw} warn)`);
process.exit(nf ? 1 : 0);
