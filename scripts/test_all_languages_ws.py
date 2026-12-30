import asyncio
import websockets
import json
import urllib.request

req = urllib.request.Request(
    'http://127.0.0.1:8000/api/v1/auth/login', 
    data=json.dumps({'email': 'student@polyglot.edu', 'password': 'student123'}).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req) as resp:
    token = json.loads(resp.read().decode('utf-8'))['access_token']

languages = [
    ('python-ds', 'print("Hello from Python: %d" % (40 + 2))'),
    ('node-js', 'console.log("Hello from Node.js: " + (20 + 22));'),
    ('cpp-basic', '#include <iostream>\nint main() { std::cout << "Hello from C++: " << (30 + 12) << std::endl; return 0; }'),
    ('go-sys', 'package main\nimport "fmt"\nfunc main() { fmt.Println("Hello from Go:", 42) }'),
    ('rust-sys', 'fn main() { println!("Hello from Rust: {}", 42); }'),
]

async def run_lang(env_type, code):
    uri = 'ws://127.0.0.1:8000/ws/execute'
    async with websockets.connect(uri) as ws:
        payload = {
            'token': token,
            'source_code': code,
            'env_type': env_type,
            'mode': 'interactive',
            'stdin_data': ''
        }
        await ws.send(json.dumps(payload))
        out = ''
        status = ''
        while True:
            resp = await asyncio.wait_for(ws.recv(), timeout=15.0)
            data = json.loads(resp)
            if data.get('status') in ['completed', 'error']:
                status = data.get('status')
                out = data.get('stdout') or data.get('stderr') or data.get('message')
                break
        return env_type, status, out.strip()

async def main():
    print("Testing multi-language WebSocket code execution...")
    for env, code in languages:
        try:
            res_env, status, out = await run_lang(env, code)
            print(f"[{status.upper()}] {res_env} -> Output: {out}")
        except Exception as e:
            print(f"[FAIL] {env} -> Error: {e}")

if __name__ == '__main__':
    asyncio.run(main())
