# Steps 3-5: small text files at the pinned revision, and safetensors JSON headers by HTTP range.
# Uses /usr/bin/curl only (plain HTTPS, default User-Agent, no token, no hub library). Run with python3 -I.
# Guards: a range response must be HTTP 206 with exactly the requested length; header length N must be <= 20,000,000;
# curl --max-filesize refuses a body larger than the request when the server states a length.
import subprocess, json, hashlib, struct, pathlib, datetime, sys
O = pathlib.Path("/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_source_verification_20261130")
PINS = {"Qwen/Qwen2.5-0.5B-Instruct":"7ae557604adf67be50417f59c2c2f167def9a775","Qwen/Qwen2.5-1.5B-Instruct":"989aa7980e4cf806f80c7fef2b1adb7bc71aa306","Qwen/Qwen2.5-7B-Instruct":"a09a35458c702b33eeacc393d103063234e8bc28","zai-org/GLM-4-9B-0414":"645b8482494e31b6b752272bf7f7f273ef0f3caf"}
trees = json.loads((O/"raw/api/parsed_trees.json").read_text())
SMALL = ["LICENSE","config.json","generation_config.json","tokenizer_config.json","chat_template.jinja"]
LIMIT = 20_000_000
log = []
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def curl(url, out, rng=None, maxsize=None):
    cmd = ["/usr/bin/curl","-sS","-L","--max-time","120","--max-redirs","5","-D",str(out)+".headers.txt","-o",str(out),
           "-w","%{http_code}\t%{size_download}\t%{num_redirects}\t%{url_effective}"]
    if rng: cmd += ["-r", rng]
    if maxsize: cmd += ["--max-filesize", str(maxsize)]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=150)
    code, size, nred, eff = (r.stdout.split("\t") + ["","","",""])[:4]
    host = eff.split("/")[2] if eff.count("/")>=2 else ""
    return {"rc": r.returncode, "http": code, "size_download": int(size or 0), "redirects": nred, "final_host": host, "stderr": r.stderr.strip()}
def git_blob_sha1(b): return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
for repo, sha in PINS.items():
    n = repo.replace("/","_")
    d = O/"raw/files"/n; d.mkdir(parents=True, exist_ok=True)
    files = {f["path"]: f for f in trees[repo]["files"]}
    for p in SMALL:
        if p not in files: continue
        url = f"https://huggingface.co/{repo}/resolve/{sha}/{p}"
        out = d/p
        r = curl(url, out, maxsize=1_000_000)
        b = out.read_bytes() if out.exists() else b""
        rec = {"time": now(), "kind": "small_file", "repo": repo, "revision": sha, "path": p, "url": url, **r,
               "bytes_on_disk": len(b), "sha256": hashlib.sha256(b).hexdigest(), "git_blob_sha1": git_blob_sha1(b),
               "tree_size": files[p]["size"], "tree_git_oid": files[p]["git_oid"],
               "size_matches_tree": len(b)==files[p]["size"], "git_oid_matches_tree": git_blob_sha1(b)==files[p]["git_oid"]}
        log.append(rec); print(json.dumps(rec))
    hd = O/"raw/headers"/n; hd.mkdir(parents=True, exist_ok=True)
    for p, f in files.items():
        if not p.endswith(".safetensors"): continue
        url = f"https://huggingface.co/{repo}/resolve/{sha}/{p}"
        o8 = hd/(p+".first8.bin")
        r = curl(url, o8, rng="0-7", maxsize=LIMIT)
        b8 = o8.read_bytes() if o8.exists() else b""
        rec = {"time": now(), "kind": "safetensors_first8", "repo": repo, "revision": sha, "path": p, "url": url, "range": "0-7", **r,
               "bytes_on_disk": len(b8), "sha256": hashlib.sha256(b8).hexdigest()}
        if r["http"] != "206" or len(b8) != 8:
            rec["STOP"] = "range not honoured or wrong length"; log.append(rec); print(json.dumps(rec)); continue
        N = struct.unpack("<Q", b8)[0]; rec["header_len_N"] = N
        log.append(rec); print(json.dumps(rec))
        if N > LIMIT - 8:
            log.append({"time": now(), "kind": "safetensors_header", "repo": repo, "path": p, "STOP": f"header length {N} over the 20 MB limit; not fetched"}); continue
        oh = hd/(p+".header.json")
        rng = f"8-{8+N-1}"
        r = curl(url, oh, rng=rng, maxsize=LIMIT)
        bh = oh.read_bytes() if oh.exists() else b""
        rec = {"time": now(), "kind": "safetensors_header", "repo": repo, "revision": sha, "path": p, "url": url, "range": rng, **r,
               "bytes_on_disk": len(bh), "sha256": hashlib.sha256(bh).hexdigest(), "length_ok": len(bh)==N and r["http"]=="206",
               "file_size_tree": f["size"], "lfs_sha256_tree": f["lfs_sha256"]}
        log.append(rec); print(json.dumps(rec))
(O/"raw/files/fetch_log_small_files_and_headers.json").write_text(json.dumps(log, indent=1))
print("total body bytes", sum(x.get("size_download",0) for x in log))
