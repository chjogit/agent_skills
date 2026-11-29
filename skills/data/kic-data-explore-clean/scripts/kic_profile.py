#!/usr/bin/env python3
"""Read-only exploration of KIC Neon data: null rates, freshness, safe SELECT.

Usage:
  python kic_profile.py profile <schema.table> [--date-col COL] [--fresh-days 3]
  python kic_profile.py query "<SELECT ...>" [--limit 50]
Connection: DATABASE_URL environment variable (Neon connection string).
Requires: pip install "psycopg[binary]"

Safety:
  - every session runs as SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY,
    so a write fails even if it slips through
  - `query` accepts a single SELECT / WITH statement only
Report rule: label these results as "DB 직접 조회" (not "코드·문서 기준").
"""
import os, re, sys

try:
    import psycopg
    from psycopg import sql
except ImportError:
    sys.exit('psycopg is missing: pip install "psycopg[binary]"')


def connect():
    url = os.environ.get("DATABASE_URL")
    if not url:
        sys.exit("DATABASE_URL is not set")
    conn = psycopg.connect(url, autocommit=True)
    conn.execute("SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY")
    conn.execute("SET statement_timeout = '30s'")
    return conn


def opt(args, name, default):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default


def profile(conn, target, date_col, fresh_days):
    schema, _, table = target.partition(".")
    if not table:
        schema, table = "public", schema
    cols = conn.execute("""SELECT column_name, data_type FROM information_schema.columns
                           WHERE table_schema=%s AND table_name=%s ORDER BY ordinal_position""",
                        (schema, table)).fetchall()
    if not cols:
        sys.exit(f"table not found: {schema}.{table}")
    ident = sql.Identifier(schema, table)
    parts = [sql.SQL("count(*)")] + [sql.SQL("count(*) - count({})").format(sql.Identifier(c)) for c, _ in cols]
    row = conn.execute(sql.SQL("SELECT {} FROM {}").format(sql.SQL(", ").join(parts), ident)).fetchone()
    total = row[0]
    print(f"{schema}.{table}: {total:,} rows  [DB 직접 조회]")
    print(f"{'column':32} {'type':18} {'nulls':>10} {'null%':>7}")
    for (c, t), n in zip(cols, row[1:]):
        pct = n / total * 100 if total else 0
        flag = "  <- 전부 비어 있음" if total and n == total else ("  <- 50% 이상" if pct >= 50 else "")
        print(f"{c:32} {t[:18]:18} {n:>10,} {pct:6.1f}%{flag}")
    if date_col:
        r = conn.execute(sql.SQL("SELECT max({c}), (current_date - max({c})::date) FROM {t}")
                         .format(c=sql.Identifier(date_col), t=ident)).fetchone()
        age = r[1]
        state = "FRESH" if age is not None and age <= fresh_days else "STALE"
        print(f"freshness: latest {date_col} = {r[0]} ({age} days ago, FRESH_DAYS={fresh_days}) -> {state}")


def query(conn, q, limit):
    body = re.sub(r"--[^\n]*|/\*.*?\*/", "", q, flags=re.S).strip().rstrip(";")
    if ";" in body or not re.match(r"(?is)^(select|with)\b", body):
        sys.exit("only a single SELECT / WITH statement is allowed")
    if re.search(r"(?i)\b(insert|update|delete|drop|alter|truncate|create|grant|copy)\b", body):
        sys.exit("write keywords are not allowed in query mode")
    cur = conn.execute(sql.SQL("SELECT * FROM ({}) q LIMIT {}").format(sql.SQL(body), sql.Literal(limit)))
    names = [d.name for d in cur.description]
    print(" | ".join(names))
    for r in cur.fetchall():
        print(" | ".join("NULL" if v is None else str(v) for v in r))
    print("[DB 직접 조회]")


def main():
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in ("profile", "query"):
        print(__doc__); sys.exit(2)
    with connect() as conn:
        if args[0] == "profile":
            date_col = opt(args, "--date-col", None); fresh = int(opt(args, "--fresh-days", "3"))
            profile(conn, args[1], date_col, fresh)
        else:
            limit = int(opt(args, "--limit", "50"))
            query(conn, args[1], limit)


if __name__ == "__main__":
    main()
