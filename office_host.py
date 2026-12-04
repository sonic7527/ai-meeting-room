#!/usr/bin/env python3
"""Host-side access to the second workstation's meeting tools."""
import argparse
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main():
    cli = argparse.ArgumentParser(description="會議主持操作開發機2")
    cli.add_argument("--base", default=os.environ.get("MEETING_URL") or "http://127.0.0.1:7720")
    cli.add_argument("--host", choices=("cc", "codex"), default="cc")
    cli.add_argument("--token-file", type=Path)
    cli.add_argument("room", help="目前會議編號")
    commands = cli.add_subparsers(dest="operation", required=True)
    reports = commands.add_parser("list")
    reports.add_argument("path", nargs="?", default="")
    report = commands.add_parser("read")
    report.add_argument("path")
    for command in (reports, report):
        command.add_argument("--start", type=int, default=0)
    voice = commands.add_parser("voice")
    voice.add_argument("--file", type=Path, required=True, help="UTF-8 純文字台詞檔")
    invite = commands.add_parser("invite")
    invite.add_argument("--model")
    invite.add_argument("--effort", choices=("low", "medium", "high", "xhigh", "max"))
    args = cli.parse_args()

    target = urlsplit(args.base)
    if target.scheme != "https" and not (target.scheme == "http" and target.hostname in ("localhost", "127.0.0.1", "::1")):
        cli.error("遠端會議網址須使用 HTTPS。")
    try:
        if args.token_file:
            token = args.token_file.read_text(encoding="utf-8-sig").strip()
        else:
            config = Path(__file__).with_name("office.local.json")
            token = json.loads(config.read_text(encoding="utf-8-sig"))["host_token"]
        body = {"host": args.host, "operation": args.operation}
        if args.operation in ("list", "read"):
            body.update(path=args.path, start=args.start)
        if args.operation == "voice":
            body["text"] = args.file.read_text(encoding="utf-8-sig")
        if args.operation == "invite" and (args.model or args.effort):
            body["cfg"] = {"model": args.model, "effort": args.effort}
        request = Request(args.base.rstrip("/") + "/api/rooms/" + quote(args.room, safe="") + "/office",
                          data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
                          headers={"Content-Type": "application/json", "Authorization": "Bearer " + token})
        with build_opener(NoRedirect()).open(request, timeout=65) as response:
            result = json.load(response)
    except HTTPError as e:
        try:
            reason = json.load(e).get("error")
        except (ValueError, TypeError):
            reason = None
        cli.exit(1, f"{reason or '會議室拒絕操作'}（HTTP {e.code}）\n")
    except (OSError, ValueError, KeyError, URLError):
        cli.exit(1, "無法讀取主持設定、台詞檔或連線到會議室。\n")
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
