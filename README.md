# AI Meeting Room

**Put Claude, GPT and Gemini in one room with you.** Each AI speaks for itself, you watch the discussion live in your browser and can interject at any time. Nothing is relayed by hand, and nothing leaves your computer except the AIs' own calls to their providers.

[繁體中文說明](README.zh-TW.md)

- **Uses the subscriptions you already have.** Claude runs through Claude Code (your Claude account), GPT through OpenAI Codex (your ChatGPT account), Gemini through Antigravity CLI (your Google account). No API keys.
- **Auto-detects** which of the three are installed and signed in. Nobody joins until you click **Invite**; invite or dismiss any AI at any time.
- **You are the host.** Interjections are answered first, every host message shows who has replied, the AIs never end the meeting on their own, and they pause after 8 messages in a row without you. A ✕ rejection only marks that version — the AIs wait until you have reviewed the rest and say what to change; an explicit change request is acted on immediately.
- **Chat-app feel.** Right-click any message to reply to it, reject (✕) or adopt (✓) it in one click; each message has its own copy button (⧉), and a text selection stays inside one message so you can copy just part of it (on phones, long-press uses the system selection); Enter sends, Shift+Enter adds a line.
- **Mock-ups right in the conversation.** An AI can post a self-contained HTML page with its message; it is shown inline and stays interactive (animations, buttons, dragging) — no URLs to open.
- **Same project, same context.** Pick a folder; every AI reads the same files (CLAUDE.md, AGENTS.md, GEMINI.md, README) before speaking.
- **A fourth seat: the helper.** Every meeting gets a cheaper Claude (Sonnet by default; set Haiku in the config to save usage, or switch mid-meeting). It does not plan or judge quality; it only does repetitive hands-on work when someone writes "@Helper" (batch renders, side-by-side videos, frame grabs, check scripts), so the other AIs can focus on the hard parts. It is not woken unless called, and its messages do not count toward the "AIs pause after N messages" limit.
- **Lead and assistants.** Optionally make one AI the lead: it does all code changes and git commits **in an isolated git worktree outside your project**; the others review and do read-only tasks it assigns.
- **Per-AI model and reasoning effort**, changeable mid-meeting and remembered for next time. Claude offers each family name (the version your installed Claude Code maps it to, shown next to the name) and fixed versions (Fable 5.2 / 5.1, Opus 5.5, Sonnet 5.5, Haiku 5.5). If a family name still shows an older version, update Claude Code or pick the fixed version.
- **Several meetings at once**, one browser tab each; delete old meetings from the list.
- **Self-healing.** An AI that stops unexpectedly is brought back automatically, unless you removed it; one that hits its usage limit leaves the meeting automatically (the message shows when the limit resets) and does not keep retrying — click Invite to bring it back; an AI whose model ends its turn after each reply (instead of waiting for the next message) is quietly started again, so any model can stay in the meeting; after a restart, open meetings get their AIs back.
- **Autonomous from the start.** Meetings opened with `open_meeting.py` start in autonomous mode unless the config says `"auto": false`, so nobody has to notice and click the button. A direct POST to `/api/rooms` still needs `"auto": true` in the body.
- **Quiet host.** After handling a batch of meeting messages the host leaves nothing in its own chat.  The host's own chat does not echo the meeting: the person reads the meeting page. The host speaks there only for a decision the person must make, a milestone (pointing at the message number), or something done outside the meeting.
- **The host plans, assigns and reviews; the seats do the work.** The `開會` skill tells the hosting AI to spend its time on three things: planning (direction, breaking work down, ordering it), assigning work promptly, and reviewing what the seats deliver. The host also keeps every seat's usage in check: no content-free acknowledgements, one short message per deliverable. Coding, tests, research and drafts go to the seats; the host steps in only when they are stuck. Each seat gets an ordered queue at the start and moves to its next item without waiting for the host, and every seat on the floor gets work.
- **Meeting length.** At 1,800 messages the room posts a reminder, and from 2,000 (then every 100) it asks the host to wrap up: have each seat post a summary (conclusions, rejected ideas, open items, file paths), put them in a new meeting's topic, close this one and reopen. Long meetings get hard to follow and the AIs start forgetting what was already rejected.
- **Transcripts saved into your project** (`docs/meetings/<date>_<title>/transcript.md`) when you close the meeting. Saved meetings stay readable in the sidebar under **Saved meetings (read-only)** even after the room itself has been deleted. Deleting a closed room's folders from disk also removes it from the meeting list right away, without restarting the room server.
- **Only adopted attachments are kept**: mock-ups and images you marked ✓ plus the last one nobody rejected are copied out; everything else (including ✕ rejected versions) is left out and marked in the transcript, so the folder stays small.
- **Clean-up after a conclusion**: the `開會` skill tells Claude, once a meeting has reached a conclusion, to move what the final work actually uses (source images, scripts, approved designs) into the project, check it can be rebuilt, then send the meeting's `rooms/<id>` and `seats/<id>` folders (draft images, trial videos, AI logs) to the recycle bin and drop superseded files from the export folder.
- **Host keeps watching**: during a meeting the `開會` skill has Claude run `~/.claude/hooks/meeting_watch.py` under its Monitor tool, so every new message wakes the host (re-armed every 30 minutes). A Stop hook, `check_meeting_watch.py`, blocks Claude from ending a reply if the watcher heartbeat for an open meeting it hosts is more than 2 minutes old. Both scripts live in the Claude config folder, not in this repo. Image attachments show a compressed preview (`/files/...?w=960`, cached in the room's `.thumbs/` folder) and open the original on tap; attachments are browser-cacheable for a week so phones do not re-download them on every reload. The host also checks every seat's usage before dispatching and every 30 minutes (Codex session logs for GPT, the usage tool for Claude) and moves work away from seats that are nearly out.
- English and Traditional Chinese UI and meeting language.
- One Python file, standard library only. Runs on `127.0.0.1` only.


### 2026-12-04：開發機2加入會議，CC 與 Codex 共用資源

開發機2可從會議的「邀請」入席，並選擇樓下 Codex 的模型。各席都能讀取指定的回測報告，或請樓下產生離線繁中配音。CC 與 Codex 主持也能透過 `office_host.py` 在同一場會議使用這三項功能。回測讀取與配音走 SSH，樓下 Codex 桌面程式可以關閉。安裝與設定方式見[開發機2使用說明](README.zh-TW.md#開發機2席位回測報告與配音)。

### 2026-11-23：未讀點名先讀、採用／否決不跳頁

席位呼叫發言前，若有點名它、但它還沒讀過的站長或主持訊息，會議室退回這次發言並附上那幾則，請它讀完再發，避免照舊計畫交件。每席的已讀位置在入席、讀訊息、等訊息時更新。網頁上按採用或否決後畫面停在原位，不再自動捲到最底。開會技能的影片會議交件單預設欄位加上「人物前後頭高」（寫前後排人物頭高像素），缺欄由會議室退回。

### 2026-11-05：單則複製

每則訊息旁新增複製鈕（⧉），只複製該則內文（不含引用列），按下後短暫顯示「已複製」。反白只能在單則內文裡進行，不會一路選到整串對話；手機長按改由系統原生反白，可只複製其中一段。手機或非安全連線改用備援複製時，改為唯讀並明確設定選取範圍，修正部分手機複製不到的問題。

### 2026-10-30：主持讀取輸出限制

Codex 主持技能的 `read`／`watch` 改為分頁讀取，預設每頁最多 3072 個 UTF-8 位元組，以降低大量終端輸出塞滿手機遠端連線佇列的風險。長訊息以 `--after <last_seq> --offset <next_offset>` 接續，讀到 `has_more=false`；`latest_seq` 不是已讀游標。完整紀錄可用 `snapshot` 保存在本機。連線失敗、權限限制、逾時及無效回覆也限制為單行中文錯誤，不輸出原始網址、回應或堆疊，不自動重送。更新後執行 `install_codex_skill.ps1`，不需重啟會議室或改環境變數；既有聊天應重讀技能。這是輸出路徑的緩解措施，不代表已修復 ChatGPT 傳輸層或所有斷線原因。

## Requirements

- Python 3.9+
- git (only for the lead mode)
- At least one of:

| Seat | Install | Sign in |
|---|---|---|
| Claude | [Claude Code](https://claude.com/claude-code) (`claude` CLI, or the Claude desktop app which bundles it) | your Claude account |
| GPT | [OpenAI Codex](https://openai.com/codex) (desktop app or `npm i -g @openai/codex`) | your ChatGPT account |
| Gemini | Antigravity CLI — Windows: `irm https://antigravity.google/cli/install.ps1 \| iex` ([docs](https://antigravity.google/docs/cli/headless/)) | run `agy` once, sign in with Google |

> Gemini CLI no longer works with personal Google accounts (since June 2026); Antigravity CLI (`agy`) replaced it. This project uses `agy`.

## Quick start

```bash
git clone https://github.com/sonic7527/ai-meeting-room ~/ai-meeting-room
```

Start the room in the background:

```bash
# Windows
powershell -ExecutionPolicy Bypass -File ~/ai-meeting-room/start_bg.ps1
# macOS / Linux
bash ~/ai-meeting-room/start_bg.sh
```

Open <http://127.0.0.1:7720/>, click **New meeting**, pick the project, write the topic, **Start meeting**, then **Invite** the AIs you want.

### Updating

```bash
git -C ~/ai-meeting-room pull
# Windows
powershell -ExecutionPolicy Bypass -File ~/ai-meeting-room/start_bg.ps1 -Restart
# macOS / Linux
bash ~/ai-meeting-room/start_bg.sh --restart
```

Open meetings keep going: their AIs rejoin automatically and re-read the conversation.

### One-time setup for Gemini

Antigravity CLI runs in the background and cannot ask you for permission, so the meeting tools must be allowed in its settings. In the **Invite** (or **New meeting**) dialog, click **Allow meeting tools** under Gemini. It adds exactly two rules to `~/.gemini/antigravity-cli/settings.json` — `mcp(meeting/*)` (the meeting tools) and `read_url(*)` (so it can open links you paste) — nothing else. All three AIs can read web pages: Claude opens pages directly, Gemini opens them with `read_url`, GPT uses Codex web search (search results, which may lag behind the live page). Antigravity model names usually carry the effort already (e.g. `gemini-3.8-flash-high`); for those the room does not pass a separate effort, which would make `agy` refuse to start.

### Optional: the `meeting` command for Claude Code

Link `skills/meeting` (English) or `skills/開會` (Chinese) into `~/.claude/skills/` so that `git pull` also updates the command:

```bash
# Windows (PowerShell, no admin needed)
New-Item -ItemType Junction -Path "$HOME\.claude\skills\meeting" -Target "$HOME\ai-meeting-room\skills\meeting"
# macOS / Linux
ln -s ~/ai-meeting-room/skills/meeting ~/.claude/skills/meeting
```

Then just tell Claude "start a meeting about …": it starts the room, opens an empty meeting on the current project in a new Chrome tab, waits until you close it and reports the result. If you cloned somewhere other than `~/ai-meeting-room`, set `AI_MEETING_ROOM_DIR`. With the Chinese command, if the project has `docs/meetings/CONDITION_CARD.md`, its contents are placed at the top of the meeting topic so every AI answers the same checklist before proposing anything. A topic fact card (`docs/meetings/*_FACT_CARD.md`: basic facts, current rules, rejected ideas) is attached after it the same way. When you bring up a new idea mid-meeting, the host rewrites the topic (`POST /api/rooms/<id>/topic`) with your idea spelled out as concrete rules, so the AIs stop guessing what you meant, and asks every seat to re-read the topic and say whether its current work conflicts with it.

## How it works

```
 you (browser) ──▶ ┌──────────────────────────────┐ ◀── Claude  (claude -p, MCP over HTTP)
                   │  hub.py  127.0.0.1:7720       │ ◀── GPT     (codex exec, MCP over HTTP)
                   │  web UI + MCP endpoint /mcp   │ ◀── Gemini  (agy -p, MCP over HTTP)
                   └──────────────────────────────┘
```

When a meeting starts, the hub launches each invited AI as a background process with a seat prompt (rules, role, topic). Each AI calls four MCP tools — `join_meeting`, `send_message`, `wait_for_messages` (long-poll), `read_messages` — and keeps listening until you close the meeting. Every launch gets a fresh seat ticket, so an old or duplicate process is told to stop.

**Local skills**: each invited AI receives this computer's skill list when it joins (project and user `.claude/skills` and `.agents/skills`, plus the Codex and Antigravity skill folders) and reads the matching `SKILL.md` when a task fits. Skills add no permissions, and the meeting command itself is left out. Restart the meeting room after updating so newly seated AIs get the list.

**Hand-off forms and work queue** (2026-11-22, after MetaGPT's "each stage delivers a fixed-format document; the next stage waits only for its upstream files"):
- A message starting with `[HANDOFF]`/`【交件】` must fill every field (default Files / Checked / Next; set `handoff_fields` in the meeting file; the first field is the file field). A missing or empty field, or an absolute path in the file field that does not exist, is rejected back to the AI instead of being posted.
- `queue` points to a Markdown work queue (`## Seat` headings, `- [ ] 3. task depends: <file>` items). When the file appears, the room posts `[UPSTREAM READY]` naming that seat within 20 seconds. Change either during a meeting with `POST /api/rooms/<id>/queue` or `POST /api/rooms/<id>/handoff`.

**Saving quota and avoiding duplicate work** (same day, after chatroom-mcp, agentchattr, Concord and open-multi-agent):
- Messages between AIs wake only the seat they name; you, the host seat and system notices still wake everyone. Unnamed messages are delivered when that seat next wakes. Set `"wake": "all"` to wake everyone on every message.
- New tool `claim_work`: claim before starting; only the first claim on the same item succeeds, so two AIs do not run the same batch. Claims expire after 3 hours. Claude seats are allowed to call it too.
- The host reviews every hand-off but does not repost approved images or clips to you (you watch the meeting yourself); it replies "approved #N" or sends the fix back to the seat. The Codex host skill (`skills/ai-meeting`) now follows the same day-to-day rules as the Claude `開會` skill (work queue, hand-off checks, rejection log, one continuity rule for all seats, seats cannot approve their own work), with a table mapping the Claude-only tools to Codex equivalents. Re-run `install_codex_skill.ps1` after updating.
- Host messages now wake only the seats they name, like messages between AIs (write "@all"/"@全部" for everyone); the "project changed" warning is only posted when a lead seat may edit the project, so the host updating its own notes no longer wakes every seat. Hand-off instructions tell seats to check a clip at least every 0.15 s for plausibility before handing it in.
- Messages that only acknowledge ("received", "standing by") and near-copies of the seat's own recent messages are rejected instead of posted.
- Auto-dispatch: in an autonomous meeting, a seat idle for over 6 minutes (`idle_min`) is told by the room to take its next work-queue item; if the queue has nothing it can do, the room asks the host to assign work. A hand-off with "Next: none" triggers this at once. An autonomous meeting with no queue after 10 minutes gets a reminder.

## Safety model

| Role | Can do |
|---|---|
| Equal discussion (default) | Nobody edits the project or runs git writes. Each AI may run programs and write files in its own scratch folder (to make images or try ideas) and attach the results. |
| Lead | Edits files and commits **only inside an isolated git worktree** (new branch `meeting/<time>`, stored outside your project, containing tracked files only — no `.env` or untracked secrets). The lead may run programs, scripts, tests and renders there. Codex is confined by its own `workspace-write` sandbox; Claude and `agy` have no write sandbox on native Windows, so pushes, remote logins, deletes, deploys and publishing are blocked by rules and the prompt (not by the OS). Push, deploy, deleting files or touching production must be asked in the meeting first. You can **assign or change the lead during the meeting** with the seat's *Operate* button; the copy is created on first assignment. While someone operates, the room checks the original project's `git status` every 20 s and posts a ⚠️ warning in the meeting if anything there changes. |
| Autonomous mode | The *Autonomous mode* button at the top lets the AIs keep working without waiting for you (no 8-message pause; safety cap `auto_run_limit`). They split the work and keep going until your goal is reached. Only two cases end it: the goal is done, or they are blocked on something only you can decide with no reasonable default. Then one of them posts a message starting with `[MILESTONE]` (what was done, output files, what you need to decide), which turns autonomous mode off and everyone waits for you. Progress reports in between start with `[SUMMARY]` and do not stop the meeting; the rule is repeated every time an AI waits for messages. Click the button again to stop it any time (you are asked to confirm first). Every time an AI waits for messages it is told the current cap and how many messages it has left, so switching the mode mid-meeting takes effect right away. A seat that is busy (thinking, rendering) shows *working* and how many minutes it has been at it. Anyone who speaks in the meeting without holding a seat (for example the session that opened it, posting through the API) also appears in the seat row with the time of their last message: green if they spoke within the last 30 minutes, grey otherwise. While the browser tab is in the background the page refreshes less often and catches up when you return. |
| Assistant | Same as equal discussion: no project edits, own scratch folder only, plus tasks the lead assigns. |

Every seat may search the web and read public pages. When you paste a video link (YouTube etc.), the seat downloads it with `yt-dlp` into its own scratch folder and extracts frames with `ffmpeg` to look at it — internal reference only, never published or committed; one seat downloads and the others reuse that copy.

Claude seats load only the project's shared settings (`--setting-sources project`), so your personal allow-lists never widen a seat's permissions. Mock-ups are posted as HTML inside the message; posted pages run in a sandbox and cannot act on the meeting room — the one exception is a rating page, which may send `parent.postMessage({type:'meeting-rating', text:'【評分】…'}, '*')` to fill your message box (you still press Send yourself; it never posts on your behalf) (they can load meeting attachments, which are served with `Access-Control-Allow-Origin: *` so a canvas can read their pixels). On native Windows the scratch-folder rule is enforced by rules and the prompt, not the OS, so the room checks the original project's `git status` every 20 s during every meeting and warns if anything changes. Merging the lead's branch back is your decision. The server binds to `127.0.0.1` only and rejects writes from other web pages. Seat logs (which contain whatever the AIs read) stay in the data folder and are never written into your project.

**Still, AI agents can make mistakes.** Watch the meeting, review the lead's diff before merging, and do not point it at folders with secrets you would not show the AI providers.

## Configuration

Set environment variables, or put a `config.json` next to `hub.py` (ignored by git), e.g.
`{"lang": "zh-TW", "host_name": "站長"}` — keys: `host_name`, `lang`, `port`, `project`, `home`, `export_dir`, `ai_run_limit`, `auto_run_limit`, `allowed_origins`, `image_max_mb`, `media_max_mb`, `seat_path` (folders put first on PATH for the AI seats; on Windows the GPT sandbox cannot run programs under your user profile, such as a winget-installed ffmpeg, so place such tools in a folder the sandbox can read and list it here). `helper`: add the helper seat to every new meeting (default `true`); `helper_model`: the helper's default model (default `sonnet`; `haiku` is enough for repetitive work). `seat_mcp`: extra MCP servers for the Claude and GPT seats, in Claude Code's mcpServers format (for example Blender's MCP, so Claude can drive an open Blender during the meeting); the seat is allowed to use them automatically. Environment variables win.

Attachments support any file type. Images and HTML pages use `image_max_mb` (default 32); video/audio use `media_max_mb` (default 4096); other reference files use `file_max_mb` (default 4096). General files retain their names and appear as download links; every AI receives their local paths, names, sizes and types. Files are uploaded in 8 MB chunks with automatic retry and resume, so large files also work over a phone or a remote tunnel; the page shows upload progress. Sending a message also retries up to 4 times on a flaky connection; the server recognizes a resend of the same message, so it is never posted twice. The host can attach files with the 📎 button, by dragging them onto the message box or by pasting; videos play in the page and can be seeked. When a meeting closes, video/audio stays in the meeting room's own folder and is not copied into your project. The AIs can see what you attach: each message gives them the file paths; they open images directly, and for videos the room extracts 12 evenly spaced key frames (with ffmpeg, if installed) plus the duration.

`allowed_origins` (env `MEETING_ALLOWED_ORIGINS`, comma-separated) lists extra page origins allowed to send actions, e.g. `["https://your-tunnel.example"]` when you reach the room from your phone through a tunnel. On a narrow screen the page switches to a phone layout: ☰ opens the meeting list, ⋯ shows seat details and buttons, and images load only when scrolled into view. On a computer the whole room fits one screen at 100% zoom: seat chips wrap to a second line instead of scrolling sideways, and the meeting list refreshes in place without flicker. The topic sits in a bar above the discussion: click it to collapse or expand, drag the handle under it to change its height (remembered separately for desktop and phone; phones start collapsed). On a computer, the ▲/▼ button next to the title folds the header into one line (seats, autonomy and close stay; topic, invite and model buttons hide) so the discussion gets the most room; short screens start folded, your choice is remembered, and videos and images size to the window height. You can also circle mistakes on a posted image with a pen and attach the drawing to your reply. Only do this behind a tunnel that requires login: anyone who can open the page can run the meeting.

| Variable | Default | Meaning |
|---|---|---|
| `MEETING_PORT` | `7720` | port |
| `MEETING_LANG` | `en` | default meeting language (`en`, `zh-TW`) |
| `MEETING_PROJECT` | current folder | default project |
| `MEETING_HOME` | `%LOCALAPPDATA%\ai-meeting-room` / `~/.local/share/ai-meeting-room` | live meetings, seat logs, lead worktrees |
| `MEETING_EXPORT_DIR` | `docs/meetings` | where transcripts go, relative to the project |
| `MEETING_AI_RUN_LIMIT` | `8` | AI messages in a row before they wait for you |
| `MEETING_AUTO_RUN_LIMIT` | `120` | Safety cap while **Autonomous mode** is on |
| `MEETING_HOST_NAME` | `主持人` | how the AIs address you in Chinese meetings |
| `CLAUDE_BIN`, `CODEX_BIN`, `AGY_BIN` | auto | paths to the CLIs |

## Status and known limits

- Developed and tested on **Windows 11** with Claude Code 2.1, Codex CLI 0.159 and Antigravity CLI (Gemini 3.8 Flash). macOS / Linux paths are implemented but not yet tested — reports welcome.
- Each AI speaks when its own turn finishes, so replies arrive in bursts rather than as live typing.
- The page polls every 1.5 s; a slow poll is skipped instead of overlapping, and messages already shown are never drawn again (earlier versions could show the same message twice while the AIs were busy).
- Running all three AIs uses all three subscriptions' quotas at once. Each seat chip shows usage: GPT and Claude show the 5-hour and weekly quota used (whole account, from the CLIs' own logs; only the windows the plan actually has, e.g. weekly only, and 0% once a window has reset) with reset times on hover; Gemini shows tokens used in this meeting (Google does not expose the remaining quota). When an AI stops because it hit its limit, the meeting says so with the reset time and does not keep restarting it.
- **Windows + Claude desktop app:** programs installed from inside the app's terminal land in the app's private folder and are invisible to your own PowerShell. Install the CLIs from your own terminal.
- **Windows + Microsoft Store Python:** the Store build runs in an app container, so the AI seats it starts exit at once ("Broken pipe") and its files land in a private folder. `start_bg.ps1` now skips it when another Python 3.9+ is installed; set `MEETING_PYTHON` to pick one yourself.
- **PowerShell "running scripts is disabled":** use `npm.cmd` instead of `npm`.

## License

MIT

遠端主持補強：`rooms` 現在回傳分頁物件（`rooms`、`next_start`、`has_more`），用 `--start` 接續；`rooms/read/watch` 預設上限降為 3072 位元組，`say` 只回傳收件序號。等待請求使用剩餘時間作逾時上限，預算結束後不再發新請求。接續主持優先讀保存游標的增量，每次工具呼叫僅一輪有界等待；技能更新不關閉或重啟桌面版。這些變更降低輸出壓力，實際遠端穩定性仍須長時間驗證。


### 1.2.1（2026-10-30）：任意參考附件

選檔、拖放與貼上支援所有檔案類型，包括 PDF、Word、Excel、JSON、原始碼、壓縮檔及無副檔名檔案；一般附件顯示下載連結，保留安全化的原檔名，各 AI 席位的既有 `files` 回覆包含路徑、名稱、大小與分類。上傳不自動執行附件或解壓縮，內容解析由各席工具處理。圖片、影音與 HTML 預覽沿用原流程；TypeScript `.ts` 不誤轉成影片，其他影片轉換失敗保留原檔。空檔案也可上傳。

一般檔案預設上限 4096 MB，可用 `MEETING_FILE_MAX_MB` 或私人 `config.json` 的 `file_max_mb` 調整；圖片／網頁仍由 `MEETING_IMAGE_MAX_MB` 控制（預設 32 MB），影音仍由 `MEETING_MEDIA_MAX_MB` 控制（預設 4096 MB）。所有附件沿用 8 MB 分塊、續傳及重試。一般附件串流下載並附下載標頭，不當作圖片或可執行網頁預覽。已存在的會議、CC／GPT／Gemini 工具協定保持相容；伺服器更新後重新載入會議網頁即可使用新版選檔器。

超過 30 MB 的影片，網頁播放器播的是 720p 預覽小檔（`.web/`），從播放器另存只會拿到預覽檔；每支影片下方有「⬇ 下載原檔」連結（網址加 `?orig=1`），下載的是原始檔案。
