"""Constrain the pygbag canvas so the game isn't stretched to the whole window.

pygbag's default template renders ``#canvas`` at ``width:100%; height:100%`` of
the viewport, and its Python bootstrap sets the page background to gray. This
injects a style override into the generated ``index.html`` so the canvas sits
centred in a 16:9 box, capped at 1280px and the viewport height, on the game's
dark background — the same look as the desktop build.

Run it after ``pygbag --build``:

    python tools/fit_canvas.py build/web/index.html

It is idempotent and upgrade-safe (re-running replaces the previous override),
and version-agnostic: it only touches CSS, never pygbag's markup.
"""

import re
import sys
from pathlib import Path

STYLE = """    <style id="fit-canvas">
        html, body { height: 100%; }
        body {
            margin: 0;
            /* !important beats the inline gray pygbag sets at runtime */
            background: #060911 !important;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }
        /* loading text sits above the canvas */
        #transfer { position: fixed; top: 14px; left: 0; right: 0; z-index: 20; }
        #status, #progress { font-family: system-ui, sans-serif; }
        #status { color: #8fb4d6; }
        /* 16:9 box, capped at 1280px wide and the viewport height, centred */
        #canvas {
            position: static !important;
            inset: auto !important;
            width: min(1280px, 100vw, 177.78vh) !important;
            height: auto !important;
            aspect-ratio: 16 / 9;
            background: #060911;
            box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
        }
    </style>
"""

_BLOCK = re.compile(r'\n?[ \t]*<style id="fit-canvas">.*?</style>\n?', re.DOTALL)


def fit(path):
    path = Path(path)
    html = path.read_text(encoding="utf-8")
    if "</head>" not in html:
        raise SystemExit(f"no </head> in {path} — is this a pygbag build?")
    html = _BLOCK.sub("\n", html)                 # drop any previous override
    html = html.replace("</head>", STYLE + "</head>", 1)
    path.write_text(html, encoding="utf-8")
    print(f"fitted canvas in {path}")


def main(argv):
    fit(argv[1] if len(argv) > 1 else "build/web/index.html")


if __name__ == "__main__":
    main(sys.argv)
