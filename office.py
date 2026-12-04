"""Scoped meeting tools for the user's second development computer."""
import base64
import hashlib
import hmac
import json

from pathlib import Path
import re
import secrets
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


SEAT = "開發機2"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
VOICE_LOCK = threading.Lock()
PART = re.compile(r"[\w][\w.-]{0,127}")


def config():
    try:
        return json.loads(Path(__file__).with_name("office.local.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}


def enabled():
    return bool(config().get("ssh_host"))


def authorized_host(header):
    token = config().get("host_token")
    return (isinstance(token, str) and len(token) >= 32 and token.isascii()
            and hmac.compare_digest((header or "").encode("utf-8"), b"Bearer " + token.encode("ascii")))


def ssh(cfg, script, forward=None):
    args = ["ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8",
            "-o", "StrictHostKeyChecking=yes", "-o", "ServerAliveInterval=15",
            "-o", "ServerAliveCountMax=2"]
    if forward:
        args += ["-o", "ExitOnForwardFailure=yes", "-R", forward]
    return args + [cfg["ssh_host"], "powershell", "-NoProfile", "-EncodedCommand",
                   base64.b64encode(script.encode("utf-16-le")).decode("ascii")]


REMOTE = r"""
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$q=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String([Console]::ReadLine())) | ConvertFrom-Json
function Emit($v) { 'MEETING_RESULT:' + [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes((ConvertTo-Json -InputObject $v -Depth 6 -Compress))) }
function SafeItem($path) {
    $item=Get-Item -LiteralPath $path -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Unsupported report link' }
    $item
}
function ReportFile($item) {
    !$item.PSIsContainer -and !($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -and
      $item.Extension -in '.csv','.json','.md','.txt' -and
      $item.Name -notmatch 'secret|credential|(^|[._-])(env|key|token|password|live_xrel)([._-]|$)'
}
if ($q.op -eq 'voice') {
    Add-Type -AssemblyName System.Speech
    $s=New-Object System.Speech.Synthesis.SpeechSynthesizer
    $stream=New-Object IO.MemoryStream
    try {
        $v=@($s.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'zh-TW' })
        if (!$v.Count) { throw 'No zh-TW voice installed' }
        $s.SelectVoice($v[0].VoiceInfo.Name)
        $s.SetOutputToWaveStream($stream)
        $s.Speak([string]$q.text)
        $s.SetOutputToNull()
        Emit @{wav=[Convert]::ToBase64String($stream.ToArray());voice=$v[0].VoiceInfo.Name}
    } finally { $s.Dispose(); $stream.Dispose() }
    exit
}
$path=SafeItem $q.root
foreach ($segment in $q.parts) { $path=SafeItem (Join-Path $path.FullName $segment) }
if ($q.op -eq 'list') {
    if (!$path.PSIsContainer) { throw 'Not a report directory' }
    $files=@(Get-ChildItem -LiteralPath $path.FullName | Where-Object {
        ($_.PSIsContainer -and !($_.Attributes -band [IO.FileAttributes]::ReparsePoint)) -or (ReportFile $_)
    } | Sort-Object Name | Select-Object -Skip $q.start -First 61)
    Emit @{entries=@($files | Select-Object -First 60 | ForEach-Object {
        @{name=$_.Name; directory=$_.PSIsContainer; bytes=$_.Length; updated=$_.LastWriteTimeUtc.ToString('o')}
    }); has_more=($files.Count -gt 60)}
    exit
}
if (!(ReportFile $path)) { throw 'Not a supported report file' }
$reader=[IO.StreamReader]::new($path.FullName,[Text.Encoding]::UTF8,$true)
try {
    for ($i=0; $i -lt $q.start -and !$reader.EndOfStream; $i++) { $null=$reader.ReadLine() }
    $lines=@()
    $chars=0
    while (!$reader.EndOfStream -and $lines.Count -lt 30 -and $chars -lt 7000) {
        $line=$reader.ReadLine()
        if ($line.Length -gt 4000) { $line=$line.Substring(0,4000)+'…（本行截短）' }
        $lines+=$line
        $chars+=$line.Length
    }
    Emit @{lines=$lines;has_more=(!$reader.EndOfStream)}
} finally { $reader.Dispose() }
"""


def request(payload, timeout):
    cfg = config()
    if not cfg.get("ssh_host"):
        raise RuntimeError("開發機2尚未設定。")
    arg = base64.b64encode(json.dumps(payload, ensure_ascii=False).encode("utf-8")) + b"\n"
    try:
        p = subprocess.run(ssh(cfg, REMOTE), input=arg, capture_output=True,
                           timeout=timeout, creationflags=NO_WINDOW)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise RuntimeError("開發機2未能回應，請確認連線及工作狀態。") from e
    prefix = b"MEETING_RESULT:"
    result = next((line[len(prefix):] for line in p.stdout.splitlines() if line.startswith(prefix)), None)
    if p.returncode or result is None:
        raise RuntimeError("開發機2無法完成這項工作，請確認報告路徑或繁中語音。")
    return json.loads(base64.b64decode(result))


def report(op, path, start):
    parts = path.split("/") if path else []
    if len(parts) > 8 or any(not PART.fullmatch(p) or p in {".", ".."} for p in parts):
        raise ValueError("請使用清單中的相對路徑。")
    if not isinstance(start, int) or isinstance(start, bool) or not 0 <= start <= 500000:
        raise ValueError("起始位置必須是有效的非負整數。")
    root = config().get("report_root")
    if not root:
        raise RuntimeError("尚未指定開發機2的回測報告目錄。")
    result = request({"op": op, "root": root, "parts": parts, "start": start}, 25)
    rows = result["entries" if op == "list" else "lines"]
    return {"path": path, **result, "next_start": start + len(rows) if result["has_more"] else None}


def voice(room_dir, text):
    text = text.strip()
    if not 1 <= len(text) <= 300:
        raise ValueError("每次配音請輸入 1～300 字純文字。")
    output = Path(room_dir) / ("office_voice_" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:24] + ".wav")
    if not VOICE_LOCK.acquire(blocking=False):
        raise RuntimeError("開發機2正在處理另一份配音，請稍後再試。")
    try:
        if not output.is_file():
            result = request({"op": "voice", "text": text}, 55)
            wav = base64.b64decode(result["wav"], validate=True)
            if len(wav) < 44 or len(wav) > 12_000_000 or wav[:4] != b"RIFF" or wav[8:12] != b"WAVE":
                raise RuntimeError("開發機2回傳的音訊格式或大小不符。")
            pending = output.with_suffix(".tmp")
            pending.write_bytes(wav)
            pending.replace(output)
    finally:
        VOICE_LOCK.release()
    return output.name


REMOTE_SEAT = r"""
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$q=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String([Console]::ReadLine())) | ConvertFrom-Json
$pkg=Get-AppxPackage -Name 'OpenAI.Codex'
$cmd=if($pkg) { Join-Path $pkg.InstallLocation 'app\resources\codex.exe' } else { (Get-Command codex).Source }
$root=Join-Path $env:LOCALAPPDATA 'ai-meeting-room\office-seat'
New-Item -ItemType Directory -Path $root -Force | Out-Null
$OutputEncoding=[Text.UTF8Encoding]::new($false)
$config="mcp_servers.meeting.url='"+$q.url+"'"
$modelArgs=@()
if ($q.model) { $modelArgs+=@('-m',[string]$q.model) }
if ($q.effort) { $modelArgs+=@('-c',("model_reasoning_effort='"+$q.effort+"'")) }
$q.prompt | & $cmd -a never exec --json --ephemeral --skip-git-repo-check -C $root -s read-only -c $config `
    -c 'mcp_servers.meeting.tool_timeout_sec=300' -c "mcp_servers.meeting.default_tools_approval_mode='approve'" @modelArgs -
exit $LASTEXITCODE
"""


def seat_process(room, ticket, prompt, log, dispatch, model_cfg):
    cfg = config()
    if not cfg.get("ssh_host"):
        raise RuntimeError("開發機2尚未設定。")
    access = "/" + secrets.token_urlsafe(32)

    class SeatMcp(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            self.send_error(405)

        def do_POST(self):
            if not hmac.compare_digest(self.path, access):
                self.send_error(404)
                return
            try:
                n = int(self.headers.get("Content-Length", "0"))
                if not 1 <= n <= 262144:
                    raise ValueError("invalid content length")
                rpc = json.loads(self.rfile.read(n))
                if rpc.get("method") == "tools/call":
                    params = rpc["params"]
                    args = params.setdefault("arguments", {})
                    args.update(room=room.id, name=SEAT, ticket=ticket)
                    if params.get("name") == "send_message":
                        args.pop("attach_path", None)
                        args.pop("image_path", None)
                result = dispatch(rpc)
            except (ValueError, KeyError, AttributeError):
                self.send_error(400)
                return
            self.send_response(202 if result is None else 200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            if rpc.get("method") == "initialize":
                self.send_header("Mcp-Session-Id", secrets.token_hex(16))
            self.end_headers()
            if result is not None:
                self.wfile.write(json.dumps(result, ensure_ascii=False).encode("utf-8"))

    server = ThreadingHTTPServer(("127.0.0.1", 0), SeatMcp)
    port = server.server_port
    bridge = threading.Thread(target=server.serve_forever, daemon=True)
    bridge.start()
    try:
        payload = {"url": f"http://127.0.0.1:{port}{access}", "prompt": prompt,
                   "model": model_cfg.get("model"), "effort": model_cfg.get("effort")}
        p = subprocess.Popen(ssh(cfg, REMOTE_SEAT, f"127.0.0.1:{port}:127.0.0.1:{port}"),
                             stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT, creationflags=NO_WINDOW)
        p.stdin.write(base64.b64encode(json.dumps(payload, ensure_ascii=False).encode("utf-8")) + b"\n")
        p.stdin.close()
    except BaseException:
        if "p" in locals() and p.poll() is None:
            p.terminate()
        server.shutdown()
        server.server_close()
        raise

    def close_bridge():
        p.wait()
        server.shutdown()
        server.server_close()

    threading.Thread(target=close_bridge, daemon=True).start()
    return p
