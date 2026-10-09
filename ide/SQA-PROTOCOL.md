# Polyglot IDE — Protocol Specification & Test Matrix

## 1. Architecture Overview

```
Browser (ide/index.html)          K8s Cluster
┌─────────────────────┐           ┌──────────────────┐
│  xterm.js Terminal  │           │  API Gateway     │
│  (stdout/stderr PTY)│  WebSocket│  (:8080)         │
│                     │──────────→│                  │
│  Textarea Editor    │  ws://    │  Orchestrator    │
│  (source code)      │  /ws/     │  (worker queue)  │
│                     │  execute  │                  │
│  File Tree          │           │  Runtime Pods    │
│  (multi-file mgmt)  │           │  (cpp/python/..) │
└─────────────────────┘           └──────────────────┘
```

The IDE is a static HTML file (zero build step). All communication with the backend happens over a single WebSocket connection per execution.

## 2. Connection & Query Parameters

| Parameter | Default | Example | Description |
|-----------|---------|---------|-------------|
| `server` | `localhost:8080` | `?server=10.0.0.5:8080` | Backend host:port |
| (none) | — | — | — |

**Protocol**: `ws://` for HTTP pages, `wss://` for HTTPS pages (automatically detected).

**Endpoint**: `{protocol}//{server}/ws/execute`

## 3. Client → Backend Messages

### 3a. Execution Request

Sent once on `ws.onopen`. Launches a new execution session.

```json
{
  "source_code": "#include <iostream>\n\nint main() {\n    std::cout << \"Hello, World!\" << std::endl;\n    return 0;\n}\n",
  "env_type": "cpp-basic",
  "language": "cpp",
  "mode": "interactive",
  "student_id": "00000000-0000-0000-0000-000000000000",
  "course_code": "test"
}
```

| Field | Source | Type | Notes |
|-------|--------|------|-------|
| `source_code` | Current file textarea content | `string` | Trimmed client-side. Empty code is rejected (no WS call). |
| `env_type` | `LANG_CONFIG[key].env_type` | `string` | Maps directly to backend sandbox environment image. |
| `language` | `LANG_CONFIG[key].language` | `string` | Used by backend for syntax detection. |
| `mode` | Hardcoded `"interactive"` | `string` | Changed from `"batch"` to enable PTY stdin forwarding. |
| `student_id` | Hardcoded UUID | `string` | No authentication implemented. |
| `course_code` | Hardcoded `"test"` | `string` | Could be parameterized. |

### 3b. Stdin Forwarding

Sent during execution when the user types in the xterm.js terminal. One message per keystroke (`onData` event).

```json
{ "type": "stdin", "data": "h" }
{ "type": "stdin", "data": "e" }
{ "type": "stdin", "data": "l" }
{ "type": "stdin", "data": "\r" }
```

| Field | Value | Notes |
|-------|-------|-------|
| `type` | `"stdin"` | Fixed string identifying stdin data. |
| `data` | Single character or control code | `\r` for Enter, `\x7f` for Backspace, `\x03` for Ctrl+C. |

**Guards**:
- Only sent when `state.executionState === 'executing'`.
- Only sent when `state.ws?.readyState === WebSocket.OPEN`.
- The backend PTY echoes input back to the client as stdout (the client does NOT do local echo).

### 3c. Abort / Cancel

User clicks Stop → WebSocket is closed with code 1000.

```js
ws.close(1000, 'cancelled')
```

No JSON payload is sent. Backend receives a WebSocket close frame with reason `"cancelled"`.

## 4. Backend → Client Messages

### Status Lifecycle

The backend sends one JSON message per WebSocket frame. Expected sequence:

```
queued → provisioning → executing → [compiling] → completed
                                          ↘ compile_error
                                              ↘ error / timeout
```

Messages may include `stdout`/`stderr` fields at any stage (e.g., during `running` or `completed`).

### 4a. `queued`

```json
{ "status": "queued" }
```

| UI Element | Effect |
|------------|--------|
| Terminal | `\x1b[33m⏳ Queued...\x1b[0m` (yellow) |
| Status dot | Yellow, idle animation |
| Status bar | "Queued... waiting for resources" |

### 4b. `provisioning`

```json
{ "status": "provisioning" }
```

| UI Element | Effect |
|------------|--------|
| Terminal | `\x1b[33m🔧 Provisioning sandbox...\x1b[0m` (yellow) |
| Status dot | Blue, pulsing animation |
| Status bar | "Provisioning sandbox..." |
| `executionState` | → `'executing'` |

### 4c. `executing`

```json
{ "status": "executing", "pod_name": "cpp-pod-abc123" }
```

| Field | Required? | Description |
|-------|-----------|-------------|
| `pod_name` | Optional | Displayed in status stats bar. |

| UI Element | Effect |
|------------|--------|
| Terminal | `\x1b[33m⚙️ Executing on cpp-pod-abc123...\x1b[0m` (yellow) |
| Status dot | Blue, pulsing |
| Status bar | "Executing on cpp-pod-abc123..." |
| Status stats | `Pod: cpp-pod-abc123` |
| `executionState` | → `'executing'` (enables stdin forwarding) |

### 4d. `compiling`

```json
{ "status": "compiling" }
```

| UI Element | Effect |
|------------|--------|
| Terminal | `\x1b[33m🔨 Compiling...\x1b[0m` (yellow) |

### 4e. `compile_error`

```json
{ "status": "compile_error", "stderr": "error: 'cout' was not declared", "errors": "..." }
```

| Field | Required? | Description |
|-------|-----------|-------------|
| `stderr` | Optional | Compiler error text. |
| `errors` | Optional | Alternative error field. |

| UI Element | Effect |
|------------|--------|
| Terminal | System message `\x1b[33m❌ Compilation failed:\x1b[0m` followed by stderr in red |
| Status dot | Red |
| Status bar | "Compilation failed" |
| Run button | Restored |
| WebSocket | Closed |

### 4f. `running`

```json
{ "status": "running", "stdout_output": "Hello\n", "stderr_output": "Warning\n" }
```

| Field | Required? | Description |
|-------|-----------|-------------|
| `stdout_output` | Optional | Program stdout chunk. |
| `stderr_output` | Optional | Program stderr chunk. |

| UI Element | Effect |
|------------|--------|
| Terminal | stdout in white, stderr in `\x1b[31m...\x1b[0m` (red) |

Note: `running` is an optional streaming status. Backend may skip it and send `completed` directly.

### 4g. `stdout` / `stderr`

```json
{ "status": "stdout", "stdout": "Hello\n" }
{ "status": "stderr", "stderr": "Error\n" }
```

| UI Element | Effect |
|------------|--------|
| Terminal | `stdout` → `state.term.writeln(text)` (plain/white) |
| Terminal | `stderr` → `state.term.writeln('\x1b[31m' + text + '\x1b[0m')` (red) |

### 4h. `completed`

```json
{
  "status": "completed",
  "exit_code": 0,
  "execution_time_ms": 123.45,
  "stdout": "Hello\n",
  "stderr": ""
}
```

| Field | Required? | Description |
|-------|-----------|-------------|
| `exit_code` | Yes | 0 = success, non-zero = error. Displayed in meta bar (green/red). |
| `execution_time_ms` | Yes | Float. Displayed as "Time: 123.5 ms". |
| `stdout` | No | Final stdout output. Written to terminal. |
| `stderr` | No | Final stderr output. Written to terminal in red. |

| UI Element | Effect |
|------------|--------|
| Terminal | Final stdout/stderr written |
| Exit code | Green if 0, red if non-zero |
| Execution time | Shown in meta bar |
| Status dot | Green |
| Status bar | "✅ Completed" |
| Run button | Restored |
| WebSocket | Closed |

**WASM artifacts**: If `state.currentLang ∈ WASM_LANGS` and `msg.stdout` is present, `showWasmOutput(msg.stdout)` is called:

| Content type | Detection | Action |
|-------------|-----------|--------|
| Base64 binary | `/^[A-Za-z0-9+/=]+$/` | Download `.wasm` via Blob URL |
| Plain text | Fails base64 regex | Download `.js` via Blob URL |
| WASM download bar | — | Displayed below terminal with filename and size info |

### 4i. `timeout`

```json
{ "status": "timeout", "exit_code": -1 }
```

| UI Element | Effect |
|------------|--------|
| Terminal | `\x1b[33m⏱️ Execution timed out.\x1b[0m` (yellow) |
| Exit code | Shown in meta bar |
| Status dot | Red |
| Status bar | "⏱️ Timed out" |
| Run button | Restored |
| WebSocket | Closed |

### 4j. `error`

```json
{ "status": "error", "message": "Pod creation failed: insufficient resources" }
```

| Field | Required? | Description |
|-------|-----------|-------------|
| `message` | No | Displayed in terminal and status bar. |

| UI Element | Effect |
|------------|--------|
| Terminal | `\x1b[33m❌ Pod creation failed: insufficient resources\x1b[0m` (yellow) |
| Status dot | Red |
| Run button | Restored |
| WebSocket | Closed |

### 4k. Unknown / Unrecognized Status

```json
{ "status": "some_new_status", "stdout": "data" }
```

| UI Element | Effect |
|------------|--------|
| Terminal | Writes `msg.stdout` if present (white). Writes `msg.stderr` if present (red). |
| State machine | NOT updated. Execution state, status dot, status bar remain unchanged. |

The client does NOT crash or error on unrecognized statuses. It gracefully degrades.

## 5. UI State Machine

```
              ┌──────────────────────────────────────┐
              │          Stop clicked / error         │
              ▼                                      │
    idle ──[Run]──► queued ──► executing ──► completed ──► idle
                         │         │         │
                         │         ▼         ▼
                         │    compile_error   timeout
                         │         │         │
                         └────► error ◄──────┘
```

| State | Run Button | Stop Button | Status Dot | Terminal Input |
|-------|-----------|-------------|------------|----------------|
| `idle` | Visible | Hidden | Gray | Blocked (ignored) |
| `queued` | Hidden | Visible | Yellow pulse | Blocked |
| `executing` | Hidden | Visible | Blue pulse | **Forwarded** |
| `completed` | Visible | Hidden | Green | Blocked |
| `error` | Visible | Hidden | Red | Blocked |

**Guard**: If `state.executionState` is `'queued'` or `'executing'`, clicking Run is a no-op (checked at the top of `runCode()`).

## 6. WebSocket Lifecycle

```
┌─────────────────────────────────────────────────────────────────┐
│  new WebSocket(url)                                             │
│       │                                                         │
│       ▼                                                         │
│  ws.onopen ─────→ Send execution request JSON                   │
│       │                                                         │
│       ▼                                                         │
│  ws.onmessage ←── Receive status JSONs (multiple, streaming)    │
│       │                                                         │
│       ▼                                                         │
│  ws.onerror  ───→ "WebSocket connection error" in terminal      │
│       │                                                         │
│       ▼                                                         │
│  ws.onclose  ───→ Cleanup: state.ws = null                      │
└─────────────────────────────────────────────────────────────────┘
```

| Event | What client does |
|-------|-----------------|
| `ws.onopen` | Sends one execution request JSON. |
| `ws.onmessage` | Parses JSON, calls `handleWsMessage(msg)`. On parse error: writes "Malformed response" to terminal. |
| `ws.onerror` | Sets state to `error`, writes connection error, restores Run button. |
| `ws.onclose` | Sets `state.ws = null`. No UI changes (error/timeout/completed handle this via `finishExecution()`). |

## 7. Test Matrix

### T1: Happy Path — C++ Hello World

| Step | Action | Expected Backend | Expected UI |
|------|--------|------------------|-------------|
| 1 | Open IDE | — | Terminal shows "Polyglot IDE — run your code" |
| 2 | Confirm C++ selected | — | File tree shows `main.cpp`, editor has C++ template |
| 3 | Click Run | WS: `{source_code, env_type:"cpp-basic", language:"cpp", mode:"interactive", ...}` | Terminal clears, shows yellow "━━━ Running ───" |
| 4 | — | ← `{status:"queued"}` | Yellow "⏳ Queued..." |
| 5 | — | ← `{status:"provisioning"}` | Yellow "🔧 Provisioning sandbox..." |
| 6 | — | ← `{status:"executing", pod_name:"cpp-pod-x"}` | Yellow "⚙️ Executing on cpp-pod-x...", pod name in stats |
| 7 | — | ← `{status:"completed", exit_code:0, execution_time_ms:45.2, stdout:"Hello, World!\n"}` | Terminal: "Hello, World!", exit: 0 (green), time: 45.2 ms, green dot |
| 8 | — | — | Run button restored, Stop button hidden |

### T2: Compile Error

| Step | Action | Expected Backend | Expected UI |
|------|--------|------------------|-------------|
| 1 | Write `int main({ }` (typo: `(` instead of `(`) | — | — |
| 2 | Click Run | WS execution request | Terminal clears, "━━━ Running ───" |
| 3 | — | ← `{status:"compile_error", stderr:"expected ')'"}` | Red "expected ')'" in terminal, red dot, Run restored |

### T3: Runtime Timeout

| Step | Action | Expected Backend | Expected UI |
|------|--------|------------------|-------------|
| 1 | Write `while(1){}` | — | — |
| 2 | Click Run | WS execution request | Terminal clears |
| 3 | — | ← normal progression | Terminal shows status updates |
| 4 | — | ← `{status:"timeout", exit_code:-1}` | Yellow "⏱️ Execution timed out.", exit: -1, red dot, Run restored |

### T4: Backend Unavailable

| Step | Action | Expected Backend | Expected UI |
|------|--------|------------------|-------------|
| 1 | Stop backend | — | — |
| 2 | Click Run | No WS connection | Yellow "WebSocket connection error. Is the server running?" |
| 3 | — | — | Red dot, Run restored immediately |

### T5: Interactive Stdin

| Step | Action | Expected Backend | Expected UI |
|------|--------|------------------|-------------|
| 1 | Write C program with `getchar()` | — | — |
| 2 | Click Run | WS execution request with `mode:"interactive"` | Terminal clears |
| 3 | — | ← `{status:"executing"}` | executionState → executing (stdin forwarding active) |
| 4 | Type 'h' in terminal | → `{type:"stdin", data:"h"}` | — |
| 5 | — | ← (PTY echoes 'h' via stdout) | 'h' appears in terminal |
| 6 | Type Enter | → `{type:"stdin", data:"\r"}` | — |
| 7 | — | ← `{status:"completed", ...}` | Program output, exit code |

### T6: WASM C++

| Step | Action | Expected Backend | Expected UI |
|------|--------|------------------|-------------|
| 1 | Select WASM C++ | — | File renamed to `main.cpp`, emscripten template loaded |
| 2 | Click Run | WS: `env_type:"wasm-cpp"` | — |
| 3 | — | ← `{status:"completed", stdout:"<base64 binary>"}` | Magenta "━━━ WASM Artifact ───", download bar with `.wasm` link |
| 4 | Click Download | — | Browser downloads `output.wasm` |

### T7: Cancel Mid-Execution

| Step | Action | Expected Backend | Expected UI |
|------|--------|------------------|-------------|
| 1 | Click Run | WS execution request | Terminal clears |
| 2 | — | ← `{status:"executing"}` | Execution in progress |
| 3 | Click Stop | WS close(1000, 'cancelled') | Yellow "■ Cancelled." |
| 4 | — | — | Run restored, Stop hidden, idle dot |

### T8: Malformed Backend Message

| Step | Action | Expected Backend | Expected UI |
|------|--------|------------------|-------------|
| 1 | Click Run | WS execution request | Terminal clears |
| 2 | — | ← `not json` | Yellow "[Malformed response]" |
| 3 | — | — | Execution continues (no state change on parse error) |

### T9: Empty Code

| Step | Action | Expected Backend | Expected UI |
|------|--------|------------------|-------------|
| 1 | Delete all code in editor | — | — |
| 2 | Click Run | No WS call (blocked client-side) | Yellow "Error: No code to execute." |

### T10: Language Switch Changes File

| Step | Action | Expected Backend | Expected UI |
|------|--------|------------------|-------------|
| 1 | Switch to Python | — | File renamed to `main.py`, Python template loaded |
| 2 | Switch to Java | — | File forced to `Main.java` (Java rule) |
| 3 | Switch to C | — | File renamed to `main.c` |
| 4 | Add file `test.py` | — | Python template loaded for new file |
| 5 | Click `test.py` in file tree | — | Editor switches to Python template, file label updated |

## 8. LANG_CONFIG Reference

| Key | Label | env_type | language | ext | monaco (internal) | defaultFile | template |
|-----|-------|----------|----------|-----|-----|-------------|----------|
| `cpp` | C++ | `cpp-basic` | `cpp` | `.cpp` | `cpp` | `main.cpp` | `#include <iostream>` |
| `c` | C | `cpp-basic` | `cpp` | `.c` | `c` | `main.c` | `#include <stdio.h>` |
| `python` | Python | `python-ds` | `python` | `.py` | `python` | `main.py` | `print("Hello, World!")` |
| `java` | Java | `java-basic` | `java` | `.java` | `java` | `Main.java` | `public class Main` |
| `csharp` | C# | `csharp-dotnet` | `csharp` | `.cs` | `csharp` | `Program.cs` | `Console.WriteLine(...)` |
| `node` | Node.js | `node-js` | `javascript` | `.js` | `javascript` | `main.js` | `console.log(...)` |
| `go` | Go | `go-sys` | `go` | `.go` | `go` | `main.go` | `package main` |
| `rust` | Rust | `rust-sys` | `rust` | `.rs` | `rust` | `main.rs` | `fn main()` |
| `wasm_cpp` | WASM C++ | `wasm-cpp` | `cpp` | `.cpp` | `cpp` | `main.cpp` | `#include <emscripten.h>` |
| `wasm_rust` | WASM Rust | `wasm-rust` | `rust` | `.rs` | `rust` | `main.rs` | `fn main() {}` |
| `wasm_go` | WASM Go | `wasm-go` | `go` | `.go` | `go` | `main.go` | `package main` |

`WASM_LANGS = { 'wasm_cpp', 'wasm_rust', 'wasm_go' }`

## 9. File Management Rules

| Rule | Where Enforced | Behavior |
|------|---------------|----------|
| First file on init | `initFileSystem()` | `main.cpp` with C++ template |
| Language switch renames active file | `switchLanguage()` | Renames to `cfg.defaultFile` for new language |
| Java → force `Main.java` | `switchLanguage()` | Overrides file name unconditionally |
| Cannot delete last file | `deleteFileById()` + `renderFileList()` | Guard: `state.fileOrder.length <= 1` → return. Del button hidden in UI. |
| Duplicate filenames blocked | `promptRenameFor()` | Checks all existing file names on rename |
| New file uses extension-matching template | `createFile()` | First match in LANG_CONFIG + ext. Falls back to current lang template. |

## 10. Error / Debugging Quick Reference

| Symptom | Likely Root Cause | Where to Investigate |
|---------|------------------|---------------------|
| Terminal shows nothing after Run | WebSocket `onopen` never fires or backend doesn't respond on connection | Backend: check `/ws/execute` endpoint is reachable and accepts connections |
| "Queued..." stuck, never progresses | Backend sends `queued` but never sends next status | Backend: status progression logic (check orchestrator → worker → pod pipeline) |
| Keystrokes typed but not echoed in terminal | `executionState` not `'executing'` (guard in `onData`), or backend doesn't forward stdin to PTY | IDE: `onData` handler at line 381. Backend: stdin message handling |
| Keystrokes echoed TWICE | Backend echoes AND client does local echo | IDE: verify no local echo. Backend: verify PTY echo is correct |
| WASM download link doesn't appear | `msg.stdout` is empty or doesn't pass base64 regex | Backend: check `completed.stdout` format for WASM languages |
| "Loading editor..." never replaced | `DOMContentLoaded` fired before listener registered, or `init()` threw | IDE: check script loading order. Verify no JS syntax errors. |
| Exit code always "—" | `completed` message missing `exit_code` field, or schemas mismatch | Backend: verify `completed` JSON matches §4h |
| "Malformed response" spam | Backend sends non-JSON WebSocket frames | Backend: check WebSocket frame encoding. Verify all messages are valid JSON. |
| Run button doesn't work | `state.executionState` stuck in `'queued'` or `'executing'` | IDE: check `finishExecution()` was called. Check `stopExecution()` did complete. |
| Stop button doesn't appear | `runCode()` at line 482 sets `el.stopBtn.style.display = 'inline-block'` — did `executionState` guard return early? | IDE: check execution state guard at line 483. |
| Terminal shows nothing but status says "Completed" | `stdout`/`stderr` field is missing from `completed` message | Backend: include `stdout` field even if empty in completed response |
| xterm.js shows blank (canvas not rendering) | Container has zero size at init time | IDE: verify `#terminal-container` has non-zero height when `initTerminal()` runs |

## 11. Browser Compatibility

| Feature | Dependency | Fallback |
|---------|-----------|----------|
| xterm.js canvas rendering | `canvas` element | None (blank if blocked) |
| ResizeObserver | Modern browsers | Terminal won't auto-resize, but columns default to 80 |
| WebSocket | All modern browsers | "WebSocket connection error" shown |
| ES6 template literals | Modern browsers | None. IE11 not supported. |

## 12. Version History

| Date | Version | Changes |
|------|---------|---------|
| 2026-06-29 | 1.0 | Initial release. xterm.js PTY terminal, interactive stdin, 11 languages, file tree, WASM artifacts. |
