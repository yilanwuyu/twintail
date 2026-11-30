#!/usr/bin/env python3
"""Solve the AWS WAF captcha that the game added in app version 7.1.1 and print the token.

twintail needs the token once, to register the account it uses for downloading
assets. After that the account is cached and the captcha is no longer needed.

Usage:
    python tools/get_waf_token.py "<captcha url printed by twintail>"

The captcha page is opened in Microsoft Edge. Solve the puzzle in that window;
the script grabs the token the page receives and prints it. Pass the value on:

    twintail fetch suite --version <ver> --hash <hash> --waf-token <token> <out>

Requires the `websocket-client` package (pip install websocket-client).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

try:
    import websocket  # type: ignore
except ImportError:  # pragma: no cover
    sys.exit("websocket-client is missing: python -m pip install websocket-client")

BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

# Wraps AwsWafCaptcha.renderCaptcha so that the token handed to the page is
# stored on window.__wafToken instead of being passed to the myapp:// handler.
HOOK_SCRIPT = r"""
(() => {
  let real;
  Object.defineProperty(window, 'AwsWafCaptcha', {
    configurable: true,
    get() { return real; },
    set(value) {
      real = value;
      if (value && typeof value.renderCaptcha === 'function' && !value.__hooked) {
        const original = value.renderCaptcha;
        value.__hooked = true;
        value.renderCaptcha = function (element, options) {
          options = options || {};
          options.onSuccess = function (token) { window.__wafToken = token; };
          return original.call(this, element, options);
        };
      }
    }
  });
})();
"""


def find_browser() -> str:
    for path in BROWSER_CANDIDATES:
        if os.path.exists(path):
            return path

    for name in ("msedge", "chrome"):
        path = shutil.which(name)
        if path:
            return path

    sys.exit("could not find Edge or Chrome")


def http_json(url: str):
    with urllib.request.urlopen(url, timeout=2) as response:
        return json.load(response)


def wait_for_target(port: int, timeout: float = 25.0) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            for target in http_json(f"http://127.0.0.1:{port}/json/list"):
                if target.get("type") == "page" and target.get("webSocketDebuggerUrl"):
                    return target
        except Exception:
            pass
        time.sleep(0.3)

    sys.exit("browser did not expose a debuggable page in time")


def send(ws, message_id: int, method: str, params: dict | None = None) -> None:
    payload = {"id": message_id, "method": method}
    if params is not None:
        payload["params"] = params
    ws.send(json.dumps(payload))


def evaluate(ws, message_id: int, expression: str, timeout: float = 5.0) -> str:
    send(ws, message_id, "Runtime.evaluate", {"expression": expression})
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            message = json.loads(ws.recv())
        except websocket.WebSocketTimeoutException:
            continue
        if message.get("id") == message_id:
            return message.get("result", {}).get("result", {}).get("value") or ""
    return ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Solve the game's AWS WAF captcha")
    parser.add_argument("url", help="captcha url printed by twintail")
    parser.add_argument("--port", type=int, default=9333)
    parser.add_argument("--timeout", type=int, default=600, help="seconds to wait for the captcha")
    parser.add_argument(
        "--proxy",
        help="proxy the browser should use, e.g. http://127.0.0.1:7890 (must be the same one twintail uses)",
    )
    args = parser.parse_args(argv)

    browser = find_browser()
    profile = tempfile.mkdtemp(prefix="twintail-captcha-")

    browser_args = [
        browser,
        f"--remote-debugging-port={args.port}",
        f"--user-data-dir={profile}",
        "--no-first-run",
        "--no-default-browser-check",
    ]

    if args.proxy:
        browser_args.append(f"--proxy-server={args.proxy}")
    else:
        # the token is bound to the ip that solved the captcha, so the browser
        # must use the same connection as twintail
        browser_args.append("--no-proxy-server")

    browser_args.append("about:blank")

    print(
        "opening the captcha page, solve it in the browser window...",
        file=sys.stderr,
    )
    process = subprocess.Popen(
        browser_args,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    ws = None
    try:
        target = wait_for_target(args.port)
        ws = websocket.create_connection(target["webSocketDebuggerUrl"], timeout=1)

        send(ws, 1, "Page.enable")
        send(ws, 2, "Page.addScriptToEvaluateOnNewDocument", {"source": HOOK_SCRIPT})
        send(ws, 3, "Page.navigate", {"url": args.url})

        deadline = time.time() + args.timeout
        message_id = 10
        while time.time() < deadline:
            message_id += 1
            token = evaluate(ws, message_id, "window.__wafToken || ''")
            if token:
                print(token)
                return 0
            time.sleep(1)

        print("timed out waiting for the captcha to be solved", file=sys.stderr)
        return 1
    finally:
        if ws is not None:
            try:
                ws.close()
            except Exception:
                pass
        process.terminate()


if __name__ == "__main__":
    raise SystemExit(main())
