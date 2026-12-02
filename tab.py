import base64
import json
import sys
import time

import fastbrowse  # noqa: F401
from browser_harness.helpers import cdp
from laya_ultrafast.browser import Browser, ensure_daemon


class Tab(Browser):
    def __init__(self, target):
        ensure_daemon()
        self.target = target
        self.session = cdp("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]


def run(cmd, args):
    if cmd == "new":
        browser = Browser(args[0])
        time.sleep(4)
        return browser.target
    tab = Tab(args[0])
    if cmd == "js":
        return tab.evaluate(args[1])
    if cmd == "insert":
        tab.call("Input.insertText", text=open(args[1], encoding="utf-8").read())
    elif cmd == "upload":
        root = tab.call("DOM.getDocument", depth=-1, pierce=True)["root"]["nodeId"]
        node = tab.call("DOM.querySelector", nodeId=root, selector=args[1])["nodeId"]
        tab.call("DOM.setFileInputFiles", nodeId=node, files=args[2:])
    elif cmd == "key":
        for kind in ("keyDown", "keyUp"):
            tab.call("Input.dispatchKeyEvent", type=kind, key=args[1], code=args[1], windowsVirtualKeyCode=int(args[2]))
    elif cmd == "mouse":
        x, y = (float(v) for v in tab.evaluate(args[1]))
        for kind in ("mouseMoved", "mousePressed", "mouseReleased"):
            tab.call("Input.dispatchMouseEvent", type=kind, x=x, y=y, button="left", clickCount=1)
    elif cmd == "shot":
        open(args[1], "wb").write(base64.b64decode(tab.call("Page.captureScreenshot", format="png")["data"]))
    elif cmd == "close":
        tab.close()
    else:
        raise SystemExit(f"unknown command: {cmd}")
    return "ok"


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], sys.argv[2:]), ensure_ascii=False))
