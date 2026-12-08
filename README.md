# Main Dot

**Turn Dot into your persistent main-session assistant.**

A compact desktop chat that keeps your main Codex conversation within reach, with the Codex window tucked away.

**Experimental community project.** Main Dot is free and open source under the MIT license. It is not an OpenAI product and is not affiliated with OpenAI. It does not provide free model access: a compatible Codex installation and your own account/access are still required.

## What it does

- Keeps one existing chat available in a compact, always-on-top window.
- Displays left/right text-message bubbles with a Dot sender label, local-time timestamps, and automatic scrolling. Older messages include their date; entries without a recorded timestamp are left unlabeled.
- Saves your draft and attached images between launches.
- Sends with Enter and clears the composer immediately; Shift+Enter adds a line. Failed sends restore an empty composer or save a separate recovery draft without overwriting your next message.
- Reopening the shortcut brings back the existing companion instead of launching a duplicate.
- Requests Codex background startup through its native wake-chat link before opening the companion.
- Accepts pasted screenshots, image files, and screenshot-tool paths, with small attachment previews.
- Hides the chat with the top-right minus button and reopens it from the message button beside the pet toolbar.
- Matches compact native controls with a 24-pixel message button, with older joined toolbar styles available in the tools row.
- Requires deliberate header dragging, keeps a screen-edge margin, and leaves attachment preferences unchanged on ordinary clicks.
- Follows the pet's saved position and estimates live movement during a mouse drag.
- Supports negative monitor coordinates, per-monitor side/height preferences, and edge-aware placement with taskbar clearance.
- Includes an optional, on-demand external messaging bridge to a locally running Garden Claude orchestrator.

Main Dot uses its own windows. It does not insert controls into the native pet toolbar or modify the installed Codex application. No pet artwork is included; the native app supplies its pet.

## Requirements

- Windows 10 or 11, with Python 3.11 or newer including Tk and the Python launcher (`py` and `pyw`). Development testing used Windows 11 and Python 3.14.
- Pillow from `requirements.txt`.
- A running Codex desktop installation whose bundled executable supports `queue --thread <id> --message <text>` and whose chat is recorded in a local JSONL conversation log.
- Native pet positioning additionally requires the desktop app's saved `electron-avatar-overlay-bounds` setting in its local SQLite state database.

The queue command, log schema, saved settings, and native toolbar geometry are private implementation details. Compatibility can break with app updates. The standalone Codex CLI is not necessarily interchangeable with the desktop-bundled executable. Setup checks the advertised queue command before saving configuration.

## Install and connect

1. Download this repository or clone it, then open a terminal in its folder.
2. Install the dependency:

   ```powershell
   py -3 -m pip install -r requirements.txt
   ```

3. Open your intended chat in Codex and keep Codex running.
4. Run **Set up Main Dot.cmd**, or `py -3 setup_dot.py`.
5. Supply your compatible Codex executable and existing chat ID. The ID is normally also present in that chat's local rollout filename. Setup searches your Codex sessions directory for a matching JSONL file, or lets you specify it explicitly. Do not select someone else's log or account data.
6. Run **Open Main Dot.cmd**, or `pyw -3 companion.pyw`.

Setup defaults to `%USERPROFILE%\.codex` for Codex data and honors `CODEX_HOME` when set. Configuration and all Main Dot runtime data go to `%LOCALAPPDATA%\MainDot`. Set `MAIN_DOT_HOME` to a different private folder if needed. Do not use the source checkout as that folder.

If setup fails, fix the executable or log path first. Main Dot does not start a new chat, sign you in, launch a model service, or automatically restart Codex.

## Controls

| Control | Action |
| --- | --- |
| Enter | Send to the configured chat |
| Shift+Enter | Insert a line |
| Image icon or paste | Attach up to four images |
| Top-right minus | Hide the conversation and preserve its draft |
| Message button beside pet | Show or hide the conversation |
| Drag the Dot header | Choose the side and height on the current monitor; automatic placement keeps the bubble near the face |
| Right-click the Dot header | Show settings: expand, follow/unlink, toolbar width, close |
| Bar: 2 icons / Bar: 3 icons | Match the current native toolbar width |
| Latest | Return to the newest message after scrolling upward |
| Right-click a message | Copy its text |

Image paths become local copied attachments. Captions remain in the input. A path typed directly is converted when sent. Invalid files and attachments beyond the four-image limit are not silently removed from the text.

## Current limitations

- Toolbar joining is an overlay approximation. Native shadows, width changes, animations, and app updates can create a visible seam. Automatic toolbar-width detection is not implemented. Select two or three icons manually when native controls change.
- Native toolbar visibility is controlled by Codex independently of the companion message button. Closing the main Codex window can leave the message button visible while native controls disappear.
- The native Codex window has been reported to reopen during use; the trigger remains unresolved. Hidden queue-process startup does not guarantee the native window stays hidden.
- Native activity pills move above the pet near the bottom of a display. Collision avoidance can move the chat farther away or to the other side. Main Dot cannot force the native activity stack below the pet.
- Edge placement reserves a 12-pixel margin inside the usable monitor area. The bubble prioritizes a short connection to the face; an extended speech tail appears when there is a clear path.
- Live following estimates movement from the pointer and recalculates the expected activity direction during dragging. It is not a native parent/child attachment and can lag or settle on release. A mouse press inside the estimated pet rectangle can be mistaken for a pet drag if another window covers that spot.
- The app does not handle Codex approval prompts or model selection. Use Codex for those.
- Chat output is plain text, not a full Markdown renderer. Large logs are loaded in memory at startup.
- One companion runs per local data folder. Repeated launches reopen that instance.
- Background startup uses the private `codex://threads/wake/<chat-id>` route. It is best-effort: cold-start pet visibility and readiness have not been verified, and you may still need to open Codex manually. It does not submit a new message.
- The app is a working prototype, not a signed installer or a promise of pixel-perfect multi-monitor behavior.

## Privacy and local storage

The public repository contains source code, synthetic tests, and documentation only. It contains no chat logs, real configuration, screenshots, credentials, or pet assets.

Main Dot locally stores drafts, failed-send recovery records (`failed-drafts.jsonl`), copied images, attachment lists, window positions, and diagnostic/error files in its private data folder. These are not encrypted. The app reads only two named pet-position settings from the native state database, plus the conversation log you select. The live drag helper records only the latest mouse-down coordinate in memory. It does not record keyboard input or mouse history.

Sending a message or screenshot passes it to your configured Codex chat. Codex then processes it according to your account and service settings. Main Dot adds no analytics or independent upload service.

To remove Main Dot, stop it, remove the source folder, and delete its private data folder if you no longer want its drafts and image copies. Your native Codex conversation remains separate.

## Optional Garden bridge

This separate CLI uses Node.js 22 or newer with built-in WebSocket support. It connects only to a loopback Garden server that you already started. It neither creates a Garden board card nor draws a visual wire.

Create `garden.json` in your **private Main Dot data folder**, not this repository:

```json
{
  "endpoint": "ws://127.0.0.1:5178/ws",
  "session_id": "YOUR_GARDEN_ORCHESTRATOR_SESSION_ID",
  "cwd": "C:/path/to/your/Garden/project",
  "owner_key_file": "C:/path/to/your/Garden/data/owner.key"
}
```

Use only your own Garden installation. The bridge reads its existing owner key for local authentication without printing or copying it. That key has owner authority; keep the configuration and key private. The adapter and working directory are checked before sending to the configured session.

```powershell
node garden_bridge.mjs --check
node garden_bridge.mjs --file path/to/message.txt
node garden_bridge.mjs --read
```

`--check` sends no message. `--file` submits one explicit message through Garden's `session.line` route. Submission is not a delivery acknowledgement; use `--read` to verify the message and reply in the transcript. The bridge does not start stopped sessions, bypass usage limits, or poll in the background. Natural-language routing from the companion is not built in: an assistant with local tool access can invoke this CLI when asked, or you can invoke it directly.

## Development and tests

Run from the repository root on Windows:

```powershell
py -3 tests/check_companion.py
py -3 tests/check_live_drag.py
py -3 tests/check_screenshot_paths.py
py -3 tests/check_toolbar_activity.py
py -3 -m unittest discover -s tests -p "test_*.py"
node --check garden_bridge.mjs
```

The UI check creates temporary local state and mocks message sending. It may briefly show a test window. Tests cover behavior and geometry; they do not establish visual equivalence with every native app version.

Contributions are welcome through issues and pull requests. Please use synthetic examples and remove personal data from screenshots, logs, and configuration before sharing them.
