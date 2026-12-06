import json, os, re, subprocess

def load_env(path=".env"):
    if not os.path.exists(path): return
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
def resolve_host(acct):
    a = acct.strip().lower().rstrip("/")
    m = re.search(r"app\.snowflake\.com/([^/]+)/([^/]+)", a)
    if m: return f"{m.group(1)}-{m.group(2)}.snowflakecomputing.com"
    a = re.sub(r"^https?://", "", a).split("/")[0]
    if a.endswith(".snowflakecomputing.com"): return a
    a = a.replace("_", "-")
    regions = (".us-", ".eu-", ".ap-", ".ca-", ".sa-", ".me-", ".af-")
    if "." in a and not any(r in a for r in regions):
        a = a.replace(".", "-")
    return f"{a}.snowflakecomputing.com"
def run_sql(stmt):
    load_env()
    host = resolve_host(os.environ["SNOWFLAKE_ACCOUNT"])
    url = f"https://{host}/api/v2/statements"
    body = json.dumps({
        "statement": stmt,
        "warehouse": os.environ["SNOWFLAKE_WAREHOUSE"],
        "database": os.environ["SNOWFLAKE_DATABASE"],
        "schema": os.environ["SNOWFLAKE_SCHEMA"],
        "role": "ACCOUNTADMIN"
    })
    cmd = [
        "curl", "-sS", "--socks5-hostname", "127.0.0.1:1080",
        "-w", "\n%{http_code}", "-H", "Expect:",
        "-H", "Content-Type: application/json",
        "-H", "Accept: application/json", "-H", "User-Agent: MigDemo/1.0",
        "-H", f"Authorization: Bearer {os.environ['SNOWFLAKE_PAT']}",
        "-H", "X-Snowflake-Authorization-Token-Type: PROGRAMMATIC_ACCESS_TOKEN",
        "-X", "POST", url, "--data-binary", "@-"
    ]
    res = subprocess.run(cmd, input=body, text=True, capture_output=True, check=True)
    raw, code = res.stdout.rsplit("\n", 1)
    try:
        data = json.loads(raw)
    except Exception:
        raise RuntimeError(f"Non-JSON HTTP {code} from {url}: {raw[:300]!r}")
    if data.get("code") != "090001":
        raise RuntimeError(f"HTTP {code} Snowflake error: {data}")
    return data
