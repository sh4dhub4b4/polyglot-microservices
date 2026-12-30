# GUI Execution Sandbox: Architecture, I/O, & Security Testing

This document provides a deep dive into how the Polyglot GUI Sandbox works under the hood, how the WebSocket I/O streams visual data, and how the system is fortified against malicious attackers. It also provides testing scenarios to validate these claims.

---

## 1. The Execution Payload (What is sent?)

When a user clicks "Run" on a GUI app (Java, Python, C++), the frontend sends an HTTP `POST` request to the API Gateway, which routes it to the K8s Orchestrator, and finally to the `gui-processing-engine` container running on Port 8080.

### JSON Payload Structure:
```json
{
    "project_id": "demo_project_123",
    "language": "cpp-opengl",
    "files": {
        "main.cpp": "#include <GL/glew.h>\nint main() { ... }"
    }
}
```
**How it works:**
1. The `gui_server.py` receives this payload.
2. It dynamically creates a folder (`/tmp/gui_project_demo_project_123`).
3. It saves the `main.cpp` string into an actual file.
4. It compiles and executes the file using the specified `language` rules.

---

## 2. The WebSocket I/O Architecture (How does it stream?)

Unlike algorithmic tasks that stream `stdout` (text) over terminal web sockets, graphical tasks stream **pixels and mouse/keyboard events** using the VNC protocol.

### The Streaming Pipeline:
1. **Xvfb (X Virtual Framebuffer):** Creates an invisible, hardware-agnostic 3D virtual monitor inside the container (`DISPLAY :99` at `1024x768x24` resolution).
2. **User Code Execution:** The user's Java/Python/C++ code executes and paints windows/pixels onto this invisible `:99` monitor.
3. **x11vnc:** An internal server that takes 30+ screenshots per second of the `:99` monitor and translates them into the raw VNC (RFB) protocol.
4. **websockify:** Browsers cannot read raw VNC TCP streams. `websockify` intercepts the VNC stream (Port 5900) and wraps it inside a WebSocket stream (Port 6080).
5. **noVNC (Frontend):** A JavaScript library in the user's browser connects to the WebSocket (Port 6080), unwraps the VNC packets, draws the pixels on an HTML5 `<canvas>`, and sends back user Mouse/Keyboard clicks to the container.

---

## 3. Security & Attacker-Proofing (Threat Model)

Allowing users to run arbitrary C++ or Java code on your cloud infrastructure is inherently dangerous. Here is how we have attacker-proofed the GUI Engine:

> [!CAUTION]
> **Threat:** A user writes C++ code to read server passwords (`std::ifstream("/etc/shadow")`) or modifies the internal `gui_server.py`.

### Security Guardrails Implemented:
1. **Unprivileged Execution (User Dropping):**
   Even though the container starts as `root` (to initialize Xvfb and networking), `gui_server.py` explicitly drops privileges before compiling or running user code.
   ```python
   # Inside gui_server.py
   subprocess.Popen(
       cmd, 
       user="sandboxuser",  # Maps to UID 10002
       group="sandboxuser"
   )
   ```
   **Result:** The attacker code runs as `sandboxuser`. They cannot read `/etc/shadow`, install packages, or crash the container.

2. **Isolated Filesystem (`chown` Jail):**
   The `/tmp/gui_project_*` directory is specifically `chown`ed to `sandboxuser:sandboxuser`. The attacker can only read/write to their own temporary folder. They cannot modify `/app/gui_server.py` to hijack other users' sessions.

3. **Scale-to-Zero Timeout Guard:**
   If an attacker writes an infinite `while(true)` loop to drain Cloud CPU/RAM, the `Scale-to-Zero Monitor` running on a separate thread checks `last_activity_time`. If 10 minutes pass without a new API request, the container automatically kills itself.

---

## 4. How to Test & Confirm Features

You can manually verify these security and architecture features by running malicious or structural tests in the sandbox.

### Test A: The "Escape the Sandbox" Security Test
Let's try to read the sensitive `/etc/shadow` file using Python inside the GUI engine.

**Payload to send via Postman/cURL to `localhost:8085/execute`:**
```json
{
    "project_id": "hack_test",
    "language": "python-tk",
    "files": {
        "main.py": "import tkinter as tk\nroot = tk.Tk()\ntry:\n    with open('/etc/shadow', 'r') as f:\n        data = f.read()\nexcept Exception as e:\n    data = str(e)\nlabel = tk.Label(root, text=data, font=('Arial', 14), fg='red')\nlabel.pack()\nroot.mainloop()"
    }
}
```
**Expected Result:** When you connect to VNC, the Tkinter window will pop up in bright red saying: `Permission denied: '/etc/shadow'`. This proves the `sandboxuser` implementation is active and attacker-proof.

### Test B: The "Hot Reload" Test
Proves that updating code does not require killing the container.
1. Send a payload to run a "Red Square" in Python Tkinter.
2. While the Red Square is visible in the browser, send a new payload to run a "Blue Triangle".
3. **Expected Result:** The internal `kill_current_app()` will instantly terminate the Red Square process and spawn the Blue Triangle, while your WebSocket VNC connection never drops.

### Test C: The Scale-to-Zero Test
Proves the container destroys itself to save Cloud RAM.
1. Run any of the manual test scripts (`run_live_test_java.py`).
2. Wait exactly 10 minutes.
3. Check the container logs: `docker logs test-gui-pod`.
4. **Expected Result:** You will see `Idle timeout reached. Committing Seppuku to save RAM...` and the container will automatically stop existing.
