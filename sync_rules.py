import concurrent.futures
import datetime
import itertools
import json
import re
import time
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parent
UPSTREAM = "ACL4SSR/ACL4SSR"
BRANCH = "master"
PROVIDERS = {
    "Clash/LocalAreaNetwork.list": "DIRECT",
    "Clash/UnBan.list": "DIRECT",
    "Clash/BanAD.list": "REJECT",
    "Clash/BanProgramAD.list": "REJECT",
    "Clash/GoogleCN.list": "DIRECT",
    "Clash/Ruleset/SteamCN.list": "DIRECT",
    "Clash/Telegram.list": "PROXY",
    "Clash/ProxyMedia.list": "PROXY",
    "Clash/ProxyLite.list": "PROXY",
    "Clash/ChinaDomain.list": "DIRECT",
    "Clash/ChinaCompanyIp.list": "DIRECT",
}
DOMAIN_TYPES = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD"}
RULE_TYPES = DOMAIN_TYPES | {
    "DOMAIN-REGEX", "DOMAIN-WILDCARD", "GEOIP", "GEOSITE", "IP-ASN",
    "IP-CIDR", "IP-CIDR6", "PROCESS-NAME", "PROCESS-PATH", "URL-REGEX",
}
OVERRIDES = {"PROXY": "custom/proxy.list", "DIRECT": "custom/direct.list"}
MAX_BYTES = 2 * 1024 * 1024


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "clash-rules-sync"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                data = response.read(MAX_BYTES + 1)
            if not data or len(data) > MAX_BYTES:
                raise ValueError(f"Unexpected response size for {url}")
            return data
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def read_rules(data, path, allowed_types):
    rules = []
    for number, row in enumerate(data.decode("utf-8-sig").splitlines(), 1):
        line = row.strip()
        if not line or line.startswith(("#", "//", ";")):
            continue
        kind, separator, value = line.partition(",")
        if not separator or kind not in allowed_types or not value.strip():
            raise ValueError(f"{path}:{number}: unsupported or empty rule: {line}")
        rules.append((kind, value.strip().lower()))
    if not rules:
        raise ValueError(f"{path}: rule list is empty")
    return rules


def matches(host, rule):
    kind, value = rule
    if kind == "DOMAIN":
        return host == value
    if kind == "DOMAIN-SUFFIX":
        return host == value or host.endswith("." + value)
    if kind == "DOMAIN-KEYWORD":
        return value in host
    return False


def label(rule):
    return ",".join(rule)


def write(path, data):
    dest = ROOT / path
    if dest.is_file() and dest.read_bytes() == data:
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return True


def conflict_report(providers):
    local_tz = datetime.timezone(datetime.timedelta(hours=8))
    verified_month = datetime.datetime.now(local_tz).strftime("%Y-%m")
    rows = [
        "# ACL4SSR 规则冲突",
        "",
        f"最近一次例行校验月份为 {verified_month}。",
        "",
        "表格列出自定义规则和上游规则对同一域名给出不同分流结果的情况。",
        "订阅将自定义规则集放在所有上游规则集前面。",
        "",
        "| 域名 | 自定义决策 | 上游规则集 | 上游命中 | 上游决策 |",
        "| --- | --- | --- | --- | --- |",
    ]
    conflicts = []
    for local_policy, path in OVERRIDES.items():
        local = read_rules((ROOT / path).read_bytes(), path, {"DOMAIN", "DOMAIN-SUFFIX"})
        for local_rule, (upstream_path, rules) in itertools.product(local, providers.items()):
            upstream_policy = PROVIDERS[upstream_path]
            if local_policy == upstream_policy:
                continue
            for rule in rules:
                examples = [local_rule[1]]
                if rule[0] in {"DOMAIN", "DOMAIN-SUFFIX"}:
                    examples.append(rule[1])
                for host in examples:
                    if re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", host) and matches(host, local_rule) and matches(host, rule):
                        conflicts.append((host, local_policy, upstream_path, label(rule), upstream_policy))
                        break
    if not conflicts:
        return "\n".join(rows[:7] + ["未发现显式域名规则冲突。", ""])
    for host, local_policy, path, upstream_rule, upstream_policy in sorted(set(conflicts)):
        url = f"https://github.com/{UPSTREAM}/blob/{BRANCH}/{path}"
        rows.append(f"| `{host}` | {local_policy} | [{Path(path).name}]({url}) | `{upstream_rule}` | {upstream_policy} |")
    return "\n".join(rows) + "\n"


def main():
    head = f"https://api.github.com/repos/{UPSTREAM}/commits/{BRANCH}"
    revision = json.loads(download(head))["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Invalid ACL4SSR commit hash")
    source = f"https://raw.githubusercontent.com/{UPSTREAM}/{revision}"
    files = [*PROVIDERS, "LICENCE"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as workers:
        data = dict(zip(files, workers.map(lambda path: download(f"{source}/{path}"), files)))

    parsed = {path: read_rules(data[path], path, RULE_TYPES) for path in PROVIDERS}
    if b"Creative Commons" not in data["LICENCE"]:
        raise ValueError("Unrecognized ACL4SSR licence")
    report = conflict_report(parsed)
    changed = [path for path in files if write(f"upstream/{path}", data[path])]
    if changed:
        write("upstream/REVISION", f"{revision}\n".encode())
    write("SYNC_REPORT.md", report.encode())
    print(f"Validated {len(parsed)} ACL4SSR rule sets at {revision}")
    print("Updated snapshots:", ", ".join(changed) or "none")


if __name__ == "__main__":
    main()
