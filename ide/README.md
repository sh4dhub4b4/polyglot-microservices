# Polyglot IDE

Single-file web IDE for the polyglot microservices platform.

## Serve

```bash
npx serve ide
# or
python -m http.server 3000 -d ide
```

Open `http://localhost:3000`. The IDE connects to `ws://localhost:8080/ws/execute` by default. Override with `?server=`:

```
http://localhost:3000/?server=192.168.1.5:8080
```

Backend must be running (`make dev`). See [SQA-PROTOCOL.md](./SQA-PROTOCOL.md) for the WebSocket message contract.
