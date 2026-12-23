"""KC DELI Video Downloader - © KC DELI"""
import ctypes, json, os, shutil, subprocess, sys, tempfile, threading, time, traceback
from pathlib import Path
import webview, yt_dlp, yt_dlp_ejs

NAME, VERSION = "KC DELI Video Downloader", "2.0.0"
WIN = os.name == "nt"
ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
DATA = Path(os.getenv("APPDATA", str(Path.home()))) / "KC DELI" / "Video Downloader"
NOWIN = 0x08000000 if WIN else 0

def tool(name):
    p = ROOT / "bin" / (name + (".exe" if WIN else ""))
    return str(p) if p.exists() else shutil.which(name)

def load(name, default):
    try: return json.loads((DATA / name).read_text("utf-8"))
    except (OSError, ValueError): return default

def save(name, value):
    DATA.mkdir(parents=True, exist_ok=True)
    tmp = DATA / (name + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False), "utf-8")
    tmp.replace(DATA / name)

def options(**extra):
    o = {"noplaylist": True, "quiet": True, "no_warnings": True, "noprogress": True,
         "color": "never", "windowsfilenames": True, "socket_timeout": 30,
         "ffmpeg_location": tool("ffmpeg")}
    if tool("qjs"): o["js_runtimes"] = {"quickjs": {"path": tool("qjs")}}
    return {**o, **extra}

def friendly(e):
    m = str(e).replace("ERROR: ", "")
    for key, text in (("Unsupported URL", "Ce lien n’est pas pris en charge."),
                      ("Private video", "Cette vidéo est privée."),
                      ("Sign in", "Le site demande une connexion pour cette vidéo."),
                      ("getaddrinfo", "Connexion impossible. Vérifiez Internet."),
                      ("not available", "Cette vidéo ou cette qualité n’est pas disponible."),
                      ("No space", "Le disque est plein.")):
        if key in m: return f"{text}\n\nDétail : {m[:300]}"
    return m[:500]

class Api:
    def __init__(self):
        self._window = None
        self._cancel = threading.Event()
        self._busy = threading.Lock()

    def state(self):
        folder = load("settings.json", {}).get("folder") or str(Path.home() / "Downloads")
        return {"folder": folder, "history": load("history.json", []), "version": VERSION}

    def paste(self):
        if not WIN: return ""
        u, k = ctypes.windll.user32, ctypes.windll.kernel32
        u.GetClipboardData.restype = k.GlobalLock.restype = ctypes.c_void_p
        k.GlobalLock.argtypes = k.GlobalUnlock.argtypes = [ctypes.c_void_p]
        if not u.OpenClipboard(None): return ""
        try:
            h = u.GetClipboardData(13)
            p = h and k.GlobalLock(h)
            if not p: return ""
            text = ctypes.wstring_at(p); k.GlobalUnlock(h)
            return text.strip()
        finally: u.CloseClipboard()

    def choose_folder(self):
        r = self._window.create_file_dialog(webview.FileDialog.FOLDER)
        if r: save("settings.json", {"folder": r[0]})
        return r[0] if r else None

    def analyze(self, url):
        if not url.lower().startswith(("http://", "https://")):
            return {"error": "Collez un lien commençant par http:// ou https://"}
        try:
            with yt_dlp.YoutubeDL(options()) as y:
                i = y.extract_info(url, download=False)
            if i.get("entries") is not None:
                return {"error": "Ce lien est une liste. Collez le lien d’une seule vidéo."}
            hs = sorted({f["height"] for f in i.get("formats", [])
                         if f.get("height") and f.get("vcodec") != "none"}, reverse=True)
            return {"title": i.get("title"), "duration": i.get("duration_string"),
                    "thumbnail": i.get("thumbnail"), "heights": hs}
        except Exception as e:
            return {"error": friendly(e)}

    def cancel(self):
        self._cancel.set()

    def download(self, url, mode, quality, folder):
        if not self._busy.acquire(blocking=False):
            return {"error": "Un téléchargement est déjà en cours."}
        self._cancel.clear()
        last = [0.0]
        def hook(d):
            if self._cancel.is_set(): raise yt_dlp.utils.DownloadCancelled()
            done = d.get("status") == "finished"
            if not done and time.time() - last[0] < 0.25: return
            last[0] = time.time()
            self._push({"got": d.get("downloaded_bytes"),
                "total": d.get("total_bytes") or d.get("total_bytes_estimate"),
                "speed": d.get("speed"), "eta": d.get("eta"),
                "step": "Audio" if d.get("info_dict", {}).get("vcodec") == "none" else "Vidéo"})
        def post(d):
            if d["status"] == "started": self._push({"step": "Conversion et finalisation"})
        try:
            o = options(progress_hooks=[hook], postprocessor_hooks=[post])
            if mode == "mp3":
                o.update(format="ba/b", overwrites=True,
                    outtmpl="%(title).150B [%(id)s].%(ext)s",
                    postprocessors=[{"key": "FFmpegExtractAudio", "preferredcodec": "mp3",
                                     "preferredquality": str(int(quality))}])
            else:
                h = int(quality)
                o.update(format=f"bv*[height<={h}]+ba/b[height<={h}]/b" if h else "bv*+ba/b",
                    format_sort=["res", "vcodec:h264", "acodec:m4a"], merge_output_format="mp4",
                    outtmpl="%(title).150B [%(id)s %(height|0)sp].%(ext)s",
                    postprocessors=[{"key": "FFmpegVideoRemuxer", "preferedformat": "mp4"}])
            o["paths"] = {"home": folder}
            with yt_dlp.YoutubeDL(o) as y:
                i = y.extract_info(url, download=True)
            path = Path(i["requested_downloads"][0]["filepath"])
            item = {"title": i.get("title"), "path": str(path), "size": path.stat().st_size,
                    "kind": mode.upper(), "date": time.strftime("%d/%m/%Y %H:%M")}
            history = [item] + load("history.json", [])[:99]
            save("history.json", history)
            return {"item": item, "history": history}
        except yt_dlp.utils.DownloadCancelled:
            return {"cancelled": True}
        except Exception as e:
            return {"error": friendly(e)}
        finally:
            self._busy.release()

    def _push(self, data):
        if self._window: self._window.evaluate_js(f"progress({json.dumps(data)})")

    def open_folder(self, index=None):
        history = load("history.json", [])
        path = Path(history[index]["path"]) if index is not None else Path(self.state()["folder"])
        if not WIN: return
        if path.is_file(): subprocess.Popen(f'explorer /select,"{path}"')
        elif index is None: os.startfile(path)
        else: return "Ce fichier a été déplacé ou supprimé."

    def clear_history(self):
        save("history.json", [])

def dark_title_bar():
    if not WIN: return
    hwnd = ctypes.windll.user32.FindWindowW(None, NAME)
    for attr, value in ((20, 1), (35, 0x000E0A13)):
        v = ctypes.c_int(value)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(v), 4)

def main():
    test = "--selftest" in sys.argv
    log = Path(tempfile.gettempdir()) / "kcdeli_selftest.log"
    result = []
    api = Api()
    if WIN: ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("KCDELI.VideoDownloader")
    api._window = w = webview.create_window(NAME, str(ROOT / "assets" / "ui.html"), js_api=api,
        width=880, height=760, min_size=(620, 600), background_color="#130a0e", hidden=test)
    def started():
        if not test: return dark_title_bar()
        try:
            for t, flag in (("ffmpeg", "-version"), ("qjs", "--help")):
                r = subprocess.run([tool(t), flag], capture_output=True, creationflags=NOWIN, timeout=30)
                assert r.stdout or r.stderr, t
            assert w.events.loaded.wait(45), "interface non chargée"
            time.sleep(2)
            assert w.evaluate_js("document.body.dataset.ready") == "1", "pont JS/Python inactif"
            log.write_text("OK", "utf-8"); result.append(True)
        except Exception:
            log.write_text(traceback.format_exc(), "utf-8")
        finally:
            w.destroy()
    webview.start(started, gui="edgechromium" if WIN else None)
    if test: sys.exit(0 if result else 1)

if __name__ == "__main__":
    main()
