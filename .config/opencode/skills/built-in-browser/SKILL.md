---
name: built-in-browser
description: Use when the user asks to use the built-in browser, in-app browser, or browser pane in OpenCode.
---

This setup uses the paired Browse browser for these requests. Tell the user it uses their real browser profile. If they ask for an isolated session, confirm the separate Playwright profile is suitable before opening it.

Load `chrome-browser` with `skill` and follow its Browse connection, tab and verification steps. If Browse is missing or disconnected, stop and explain what is needed. Do not claim an embedded browser pane is open.
