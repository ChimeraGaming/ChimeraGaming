import json
import html
import os
import re
import urllib.request
import urllib.error
from pathlib import Path
from urllib.parse import quote


def api(url, payload=None):
    request = urllib.request.Request(url, data=json.dumps(payload).encode() if payload else None, headers={
        "Authorization": "Bearer " + os.environ["METRICS_TOKEN"],
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "User-Agent": "ChimeraGaming-profile"
    })
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def render(nodes):
    rows = ["| License Type | Project | Stars |", "| :--- | :--- | ---: |"]
    for repo in nodes:
        if repo.get("isPrivate"):
            continue
        name, url = repo["name"], repo["url"]
        info = repo.get("licenseInfo")
        if info:
            label = info.get("spdxId") or info.get("name") or "Custom License"
            if label == "NOASSERTION":
                label = "Custom License"
            license_url = url + "/blob/" + quote(repo["defaultBranchRef"]["name"], safe="") + "/" + quote(repo["licenseFile"]["path"], safe="/") if repo.get("licenseFile") and repo.get("defaultBranchRef") else url
            license_cell = f"[{label}]({license_url})"
        else:
            license_cell = "No License Detected"
        rows.append(f"| {license_cell} | [{name}]({url}) | [★ {repo['stargazerCount']}]({url}/stargazers) |")
    if len(rows) == 2:
        rows.append("| - | No public repositories | - |")
    return "\n".join(rows)


def top_projects(repos):
    public = [r for r in repos if not r.get('private')]
    return [dict(name=r['name'], nameWithOwner=r['full_name'], url=r['html_url'], isPrivate=False, stargazerCount=r['stargazers_count'], licenseInfo={'spdxId':r['license'].get('spdx_id'), 'name':r['license'].get('name')} if r.get('license') else None, defaultBranchRef={'name':r['default_branch']}) for r in sorted(public,key=lambda r:(-r['stargazers_count'],r['name'].casefold()))[:6]]


def main():
    repos=[]
    page=1
    while True:
        batch=api(f'https://api.github.com/users/ChimeraGaming/repos?type=owner&per_page=100&page={page}')
        repos.extend(r for r in batch if not r.get('private'))
        if len(batch)<100: break
        page+=1
    nodes=top_projects(repos)
    for repo in nodes:
        if repo.get("isPrivate"):
            continue
        try:
            license_file = api("https://api.github.com/repos/" + repo["nameWithOwner"] + "/license")
            repo["licenseFile"] = license_file
            if not repo.get("licenseInfo"):
                repo["licenseInfo"] = license_file.get("license") or {"name": "Custom License"}
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
    user = api("https://api.github.com/users/ChimeraGaming")
    repos = []
    page = 1
    while True:
        batch = api(f"https://api.github.com/users/ChimeraGaming/repos?type=owner&per_page=100&page={page}")
        repos.extend(r for r in batch if not r.get("private"))
        if len(batch) < 100:
            break
        page += 1
    stats = [("stars", sum(r["stargazers_count"] for r in repos), "repositories"), ("repositories", len(repos), "repositories"), ("followers", user["followers"], "followers")]
    badges = []
    for label, count, tab in stats:
        badges.append(f'<a href="https://github.com/ChimeraGaming?tab={tab}"><img src="./assets/{label}.svg" alt="" width="18" height="18"> <strong>{count:,}</strong> {label.title()}</a>')
    stats_html = '<p align="center">' + ' &nbsp; · &nbsp; '.join(badges) + '</p>'
    path = Path("README.md")
    original = path.read_text(encoding="utf-8")
    updated, count = re.subn(r"(?s)(<!-- featured:start -->).*?(<!-- featured:end -->)", lambda m: m[1] + "\n" + render(nodes) + "\n" + m[2], original)
    if count != 1:
        raise RuntimeError("Expected exactly one featured projects block")
    updated, count = re.subn(r"(?s)(<!-- stats:start -->).*?(<!-- stats:end -->)", lambda m: m[1] + "\n" + stats_html + "\n" + m[2], updated)
    if count != 1:
        raise RuntimeError("Expected exactly one stats block")
    path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
