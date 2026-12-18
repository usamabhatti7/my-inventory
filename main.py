"""MyInventory launcher: starts the local server and opens the app in its own window."""
import os, secrets, shutil, subprocess, sys, threading, time, webbrowser
import server

def find_app_browser():
    cands = []
    for env in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
        base = os.environ.get(env)
        if base:
            cands += [os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
                      os.path.join(base, "Google", "Chrome", "Application", "chrome.exe")]
    cands += [shutil.which(x) for x in ("msedge", "chrome", "google-chrome", "chromium", "chromium-browser")]
    return next((c for c in cands if c and os.path.exists(c)), None)

def main():
    token, boot = secrets.token_urlsafe(32), secrets.token_urlsafe(24)   # session secret / one-time first-load code
    srv = server.make_server(0, token, boot)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}/?k={boot}"
    exe = find_app_browser()
    if exe:
        profile = os.path.join(server.data_dir(), "window-profile")
        subprocess.Popen([exe, f"--app={url}", f"--user-data-dir={profile}", "--window-size=1360,820",
                          "--no-first-run", "--disable-features=Translate", "--disable-extensions"])
    else:
        webbrowser.open(url)
    H = server.Handler
    started = time.time()
    while True:                                   # exit when the window is closed
        time.sleep(1)
        if H.bye_at and time.time() > H.bye_at: break
        if time.time() - H.last_ping > 120 and time.time() - started > 120: break
    os._exit(0)

if __name__ == "__main__":
    main()
