#!/usr/bin/env python3
"""Citadelraven pilot. Standard library; no service installs or credential storage."""
import argparse
import base64
import getpass
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

PROJECT = "RPG_Publishing_Holder"
SOURCE = "https://github.com/khantroll/RPG_Publishing_Holder.git"
MIN_FREE = 10 * 1024**3

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def base_url(value):
    p = urllib.parse.urlsplit(value.strip())
    if p.scheme != "https" or not p.hostname or p.username or p.password or p.query or p.fragment:
        raise ValueError("Use the actual HTTPS application URL, without credentials/query/fragment.")
    return value.strip().rstrip("/")

def segment(value):
    if not value or value in (".", "..") or "/" in value or "\\" in value:
        raise ValueError("Invalid path segment")
    return urllib.parse.quote(value, safe="")

def request(url, method="GET", auth=None, data=None, headers=None):
    hdr = {"User-Agent":"citadelraven-rpg-pilot/0.1"}
    if headers: hdr.update(headers)
    if auth: hdr["Authorization"] = auth
    req = urllib.request.Request(url, data=data, headers=hdr, method=method)
    # Do not follow redirects; in particular never forward credentials to another origin.
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=120) as resp:
            return resp.status, resp.read(4*1024*1024+1)
    except urllib.error.HTTPError as e:
        return e.code, b""

def expect_json(url, auth, statuses=(200,), method="GET", payload=None):
    status, body = request(url, method, auth, None if payload is None else json.dumps(payload).encode(),
                           {"Accept":"application/json","Content-Type":"application/json"})
    if status not in statuses:
        raise RuntimeError(f"API {method} returned HTTP {status}; inspect the application locally (no credentials logged).")
    if len(body)>4*1024*1024: raise RuntimeError("Unexpectedly large API response")
    return json.loads(body)

def require_space(path):
    free=shutil.disk_usage(path).free
    if free < MIN_FREE:
        raise RuntimeError(f"Less than 10 GiB free on {path}; stop and investigate.")
    print(f"Space check {path}: {free/1024**3:.1f} GiB free.")

def audit(args):
    for path in ("/", "/home", "/var", "/var/lib"):
        if os.path.exists(path): require_space(path)
    for command in (["df","-hT","/","/home","/var"], ["free","-h"], ["yunohost","app","list"], ["systemctl","is-active","tailscaled"]):
        if shutil.which(command[0]):
            print("\n---", " ".join(command), flush=True)
            subprocess.run(command, check=False)
    print("Read-only audit. Confirm actual Forgejo and Nextcloud data mounts and old Nextcloud data/backups separately.")

def mirror(args):
    require_space(args.data_path)
    base=base_url(args.url)+"/api/v1"
    auth="token "+getpass.getpass("Forgejo repository token (not saved): ").strip()
    if auth=="token ": raise ValueError("Token required")
    user=expect_json(base+"/user",auth)["login"]
    owner=args.owner or user
    repo=base+"/repos/"+segment(owner)+"/"+segment(PROJECT)
    status,body=request(repo,auth=auth)
    if status==200:
        meta=json.loads(body)
        if not meta.get("mirror") or not meta.get("private"):
            raise RuntimeError("Existing destination is not a private pull mirror; no changes made.")
        original=meta.get("original_url","")
        if original.rstrip("/").removesuffix(".git") != SOURCE.removesuffix(".git"):
            raise RuntimeError("Cannot establish matching upstream on existing repository; inspect locally.")
        print("Matching private mirror already exists.")
    elif status==404:
        if not args.apply:
            print(f"Dry run: would create private pull mirror {owner}/{PROJECT} from {SOURCE}; no changes made.")
            return
        if input(f"Create private pull mirror {owner}/{PROJECT}? Type YES: ")!="YES":
            print("Cancelled."); return
        meta=expect_json(base+"/repos/migrate",auth,(201,), "POST",
                         {"clone_addr":SOURCE,"repo_name":PROJECT,"repo_owner":owner,
                          "service":"git","mirror":True,"private":True,"mirror_interval":"8h",
                          "issues":False,"pull_requests":False,"releases":False,"wiki":False,
                          "lfs":False})
        if not meta.get("mirror") or not meta.get("private"):
            raise RuntimeError("Unexpected mirror/privacy response; inspect immediately. No further actions.")
        print("Forgejo returned private pull mirror creation success.")
    else:
        raise RuntimeError(f"Repository lookup HTTP {status}; check token rights and URL.")
    upstream=expect_json("https://api.github.com/repos/khantroll/"+PROJECT+"/branches/main",None)["commit"]["sha"]
    mirrored=expect_json(repo+"/branches/main",auth)["commit"]["id"]
    print("GitHub main :",upstream)
    print("Forgejo main:",mirrored)
    if upstream!=mirrored:
        raise RuntimeError("Heads differ; check mirror sync in Forgejo before declaring success.")
    print("Pilot main branch matches. Full refs, LFS, metadata and restore not verified.")

def storage(args):
    base=base_url(args.url)
    user=args.user
    auth="Basic "+base64.b64encode((user+":"+getpass.getpass("Nextcloud app password (not saved): ")).encode()).decode()
    root=base+"/remote.php/dav/files/"+segment(user)
    status,_=request(root+"/","PROPFIND",auth,headers={"Depth":"0"})
    if status!=207: raise RuntimeError(f"WebDAV authentication/root check HTTP {status}")
    dirs=["Projects",PROJECT]
    children=["source","references","artifacts","evaluations","handoffs"]
    if not args.apply:
        print("Dry run: WebDAV root accessible. Would create Projects/"+PROJECT+" and "+", ".join(children)+".")
        return
    if input("Create pilot folders and a tiny synthetic verification file? Type YES: ")!="YES":
        print("Cancelled.");return
    def mkdir(url):
        status,_=request(url,"MKCOL",auth)
        if status==201:return
        if status==405:
            status,_=request(url+"/","PROPFIND",auth,headers={"Depth":"0"})
            if status==207:return
        raise RuntimeError(f"MKCOL failed HTTP {status}")
    path=root
    for part in dirs:
        path+="/"+segment(part);mkdir(path)
    for part in children:mkdir(path+"/"+segment(part))
    data=("RPG publishing infrastructure proof "+str(uuid.uuid4())+"\n").encode()
    name="pilot-"+uuid.uuid4().hex+".txt"
    url=path+"/evaluations/"+name
    status,_=request(url,"PUT",auth,data,{"Content-Type":"text/plain","If-None-Match":"*"})
    if status not in (201,204):raise RuntimeError(f"Proof upload HTTP {status}")
    status,received=request(url,auth=auth)
    if status!=200 or received!=data:raise RuntimeError("Proof readback mismatch")
    print("Verified readback:", "Projects/"+PROJECT+"/evaluations/"+name)
    print("SHA256:",hashlib.sha256(received).hexdigest())
    print("Proof retained. Check user quota, external sharing settings and access with a separate account.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("audit");a.set_defaults(fn=audit)
    m=sub.add_parser("mirror");m.add_argument("--url",required=True);m.add_argument("--owner")
    m.add_argument("--data-path",required=True,help="Actual Forgejo repository storage mount/path on this server")
    m.add_argument("--apply",action="store_true");m.set_defaults(fn=mirror)
    s=sub.add_parser("storage");s.add_argument("--url",required=True);s.add_argument("--user",required=True)
    s.add_argument("--apply",action="store_true");s.set_defaults(fn=storage)
    args=p.parse_args()
    try:args.fn(args)
    except (ValueError,RuntimeError,OSError,KeyError) as e:
        print("STOP:",str(e),file=sys.stderr);return 1
    return 0

if __name__=="__main__":sys.exit(main())
