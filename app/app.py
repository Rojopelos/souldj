# -*- coding: utf-8 -*-
"""
SoulDJ - Descargas Soulseek para DJ (usa sockseek.exe por debajo)
- Busca cada tema de una lista y clasifica las versiones encontradas.
- Descarga automáticamente la versión original (Extended > Original > sin etiqueta > Radio Edit).
- Muestra las demás versiones para descargarlas con un clic.
- Renombra cada archivo como "Artista - Título" de la lista, todo en una carpeta sin subcarpetas.
Solo usa la librería estándar de Python.
"""
import base64, io, urllib.request, urllib.parse, urllib.error
import csv, glob, json, os, queue, re, shutil, subprocess, sys, threading, time, traceback, unicodedata, uuid, webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote

APP_VERSION = "1.6.4"
APP_INFO = {
    "nombre": "SoulDJ",
    "version": APP_VERSION,
    "autor": "Just a DJ",
    "email": "just.a.dj@gmail.com",
    "repo": "https://github.com/Rojopelos/souldj",
    "licencia": "",
    # Donaciones con Buy Me a Coffee (el importe se elige en su página; 10 € es la sugerencia)
    "donar_url": "https://buymeacoffee.com/rojopelos",
    "donar_importe": 10,
}
FROZEN = getattr(sys, "frozen", False)   # True en SoulDJ.exe / SoulDJ.app (PyInstaller)
SOCKSEEK_BIN = "sockseek.exe" if os.name == "nt" else "sockseek"
if FROZEN and os.name != "nt":
    # macOS / Linux: el programa puede estar en una carpeta de solo lectura (/Applications, /opt...);
    # los datos, la cuenta y Sockseek van en ~/SoulDJ con la misma estructura que en Windows.
    BASE_DIR = os.path.join(os.path.expanduser("~"), "SoulDJ")
    APP_DIR = os.path.join(BASE_DIR, "app")
    RES_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(sys.executable)))
elif FROZEN:
    # Instalado: SoulDJ.exe está en la carpeta de instalación; los datos van en <instalación>\app (misma
    # estructura que la versión de código) y la interfaz, iconos y skill vienen dentro del ejecutable.
    BASE_DIR = os.path.dirname(os.path.abspath(sys.executable))
    APP_DIR = os.path.join(BASE_DIR, "app")
    RES_DIR = getattr(sys, "_MEIPASS", BASE_DIR)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
    BASE_DIR = os.path.dirname(APP_DIR)  # C:\SOULSEEK
    RES_DIR = APP_DIR
os.makedirs(APP_DIR, exist_ok=True)
if FROZEN:
    os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(APP_DIR, "tmp", "numba"))
CONFIG_PATH = os.path.join(APP_DIR, "config.json")
LOG_DIR = os.path.join(APP_DIR, "logs")
TMP_DIR = os.path.join(APP_DIR, "tmp")
STATE_DIR = os.path.join(APP_DIR, "estado")
LISTS_DIR = os.path.join(BASE_DIR, "listas")
REQ_DIR = os.path.join(BASE_DIR, "peticiones")
AUDIO_EXT = {".mp3", ".flac", ".wav", ".aiff", ".aif", ".m4a", ".ogg", ".opus", ".alac"}
LOSSLESS = {".flac", ".wav", ".aiff", ".aif", ".alac"}

DEFAULT_CONFIG = {
    "sockseek": os.path.join(BASE_DIR, SOCKSEEK_BIN),
    "carpeta_descargas": os.path.join(os.path.expanduser("~"), "Music", "SoulDJ") if FROZEN else os.path.join(BASE_DIR, "Descargas Auto"),
    "puerto_soulseek": 50001,
    "puerto_web": 8765,
    "bitrate_minimo": 320,
    "formatos": ["mp3", "flac", "wav", "aiff"],
    "formato_preferido": "mp3",
    "tiempo_busqueda_ms": 8000,
    "subcarpetas_por_ano": False,
    "descargas_simultaneas": 3,
    "analizar_bpm_tono": True,
    "formato_tono": "camelot",
    "bpm_min": 85,
    "bpm_max": 175,
    "spotify_id": "",
    "spotify_secret": "",
    "carpeta_por_lista": False,
    "extra_args": [],
    "claude_exe": "",
    "listas_abiertas": [],
    "ventana_app": True,
}

for d in (LOG_DIR, TMP_DIR, STATE_DIR, LISTS_DIR, REQ_DIR):
    os.makedirs(d, exist_ok=True)


def save_config():
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(CFG, f, ensure_ascii=False, indent=2)


def load_config():
    cfg = dict(DEFAULT_CONFIG)
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, encoding="utf-8") as f:
                cfg.update(json.load(f))
        except Exception:
            pass
    else:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    return cfg


CFG = load_config()

# ----------------------------------------------------------------- utilidades de texto

def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def norm(s):
    s = strip_accents(str(s)).lower()
    s = s.replace("$", "s").replace("&", " ")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def tokens(s):
    return [t for t in norm(s).split() if len(t) >= 2 or t.isdigit()]


VERSION_WORDS = r"remix|rmx|rework|re-work|edit|version|relapse|flip|refix|bootleg|vip|mix|dub|cover|live"
GENERIC_WORDS = {"remix", "rmx", "rework", "re", "work", "edit", "version", "relapse", "flip", "refix",
                 "bootleg", "vip", "mix", "extended", "original", "radio", "club", "dub", "the", "and", "feat", "ft"}


def split_title(title):
    """Devuelve (titulo_base, partes_entre_parentesis)."""
    parts = re.findall(r"[\(\[]([^\)\]]*)[\)\]]", title)
    base = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", title).strip()
    return base or title, parts


def requested_version(title):
    """Si el título de la lista pide una versión concreta (remix, rework, edit...), devuelve sus palabras clave."""
    _, parts = split_title(title)
    for p in parts:
        if re.search(VERSION_WORDS, p, re.I) and not re.search(r"^\s*(extended|original)( mix)?\s*$", p, re.I):
            words = [t for t in tokens(p) if t not in GENERIC_WORDS]
            kind = "remix" if re.search(r"remix|rmx", p, re.I) else ("edit" if re.search(r"edit", p, re.I) else "rework")
            return {"texto": p, "palabras": words, "tipo": kind}
    return None


def search_terms(artist, title):
    first_artists = ", ".join([a.strip() for a in re.split(r",|&| x | feat\.? | ft\.? ", artist) if a.strip()][:1])
    base, _ = split_title(title)
    req = requested_version(title)
    t = base
    if req and req["palabras"]:
        t = base + " " + " ".join(req["palabras"])
    clean = lambda s: re.sub(r"[,=]", " ", s).strip()
    return clean(first_artists), clean(t)


def safe_filename(s):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", s)
    s = re.sub(r"\s+", " ", s).strip().rstrip(".")
    return s[:180]


# ----------------------------------------------------------------- clasificación de versiones
CATS = [  # (clave, etiqueta, regex)  el orden importa: primero lo más específico
    ("acapella", "Acapella", r"a\s?cap+el+a|acapela"),
    ("instrumental", "Instrumental", r"instrumental|karaoke"),
    ("sped", "Sped up / Slowed", r"sped up|speed up|slowed|nightcore|reverb"),
    ("mashup", "Mashup", r"mash ?up"),
    ("djpool", "DJ pool (intro/clean...)", r"\b(intro|outro|clean|dirty|quick hit|transition|short|redrum|hype)\b"),
    ("live", "Live", r"\blive\b|en vivo|en directo"),
    ("bootleg", "Bootleg", r"bootleg"),
    ("vip", "VIP", r"\bvip\b"),
    ("remix", "Remix / Rework", r"remix|\brmx\b|rework|re-work|refix|\bflip\b|relapse"),
    ("dub", "Dub", r"\bdub\b"),
    ("radio", "Radio edit", r"radio (edit|mix|version)|single (edit|version)"),
    ("edit", "Edit", r"\bedit\b"),
    ("extended", "Extended mix", r"extended|club mix|12 ?inch|\b12\"|full length"),
    ("original", "Original mix", r"original (mix|version)|\bom\b"),
]
AUTO_RANK = {"extended": 0, "original": 1, "plain": 2, "radio": 3}
CAT_LABEL = {k: l for k, l, _ in CATS}
CAT_LABEL["plain"] = "Sin etiqueta (original)"


VERSION_HINT = r"remix|rmx|rework|refix|flip|relapse|edit|mix|version|extended|bootleg|vip|dub|live|acapella|instrumental|mashup|intro|outro|transition"


def version_text(basename):
    """Texto de versión: lo que va entre paréntesis/corchetes y los tramos ' - xxx Remix' sin paréntesis."""
    stem = os.path.splitext(basename)[0]
    parts = [p.strip() for p in re.findall(r"[\(\[]([^\)\]]*)[\)\]]", stem) if p.strip()]
    for seg in re.split(r"\s+-\s+", re.sub(r"[\(\[][^\)\]]*[\)\]]", "", stem))[1:]:
        seg = seg.strip()
        if re.search(VERSION_HINT, seg, re.I) and seg not in parts:
            parts.append(seg)
    clean = []
    for p in parts:
        if re.search(r"www\.|\.(com|org|net)\b", p, re.I):
            continue
        p = re.sub(r"\b\d{2,3}(\.\d+)?\s*-?\s*\d{0,3}\s*bpm\b|\b\d{2,3}\s*$|\b\d{1,2}[AB]\b", "", p, flags=re.I)
        p = re.sub(r"\s+", " ", p).strip(" -_")
        if p:
            clean.append(p)
    return "; ".join(clean)


VK_GENERIC = {"extended", "mix", "radio", "original", "club", "the", "a", "and", "feat", "ft", "version", "dj", "short", "dirty", "clean", "intro", "outro"}


def version_key(cat, basename, list_title=""):
    """Agrupa copias de la misma versión aunque el nombre cambie (números de pista, sellos, webs, feat...).
    Clave = categoría + nombre del remezclador (la palabra antes de Remix/Rework/Edit...)."""
    stem = norm(os.path.splitext(basename)[0])
    base_words = set(tokens(split_title(list_title)[0])) if list_title else set()
    who = set()
    for m in re.finditer(r"([a-z0-9]+) (remix|rmx|rework|edit|flip|refix|bootleg|vip|dub|relapse)\b", stem):
        w = m.group(1)
        if w not in VK_GENERIC and w not in base_words and not w.isdigit():
            who.add(w)
    extra = []
    if cat not in ("extended",) and re.search(r"\bextended\b", stem):
        extra.append("ext")
    gcat = "original" if cat in ("original", "plain") else cat   # "Original Mix" y "sin etiqueta" son la misma versión
    return gcat + "|" + " ".join(sorted(who) + extra)


def classify(basename, list_title):
    name = strip_accents(basename).lower()
    base, _ = split_title(list_title)
    # quitamos el título de la lista para no confundir "La Plena (W Sound 05)" o "Live" dentro del título
    for t in sorted(set([norm(list_title), norm(base)]), key=len, reverse=True):
        if t:
            name_n = norm(name).replace(t, " ")
            break
    else:
        name_n = norm(name)
    probe = name_n + " " + " ".join(norm(p) for p in re.findall(r"[\(\[]([^\)\]]*)[\)\]]", name))
    title_n = norm(list_title)
    for key, _, rx in CATS:
        if re.search(rx, probe) and not re.search(rx, title_n):
            return key
    return "plain"


def title_matches(path, artist, title):
    fname = os.path.basename(path.replace("\\", "/"))
    fn = norm(fname)
    base, _ = split_title(title)
    tt = tokens(base) or tokens(title)
    if not tt:
        return True, 0
    hit = sum(1 for t in tt if t in fn.split() or t in fn)
    ratio = hit / len(tt)
    full = norm(path)
    art = [t for t in tokens(artist) if len(t) > 2]
    art_hit = any(t in full for t in art)
    return ratio >= 0.7, (1 if art_hit else 0)


# ----------------------------------------------------------------- llamadas a sockseek

def decode(b):
    for enc in ("utf-8", "cp1252", "cp850"):
        try:
            return b.decode(enc)
        except Exception:
            pass
    return b.decode("utf-8", "replace")


def log_write(name, text):
    path = os.path.join(LOG_DIR, time.strftime("%Y%m%d-%H%M%S-") + safe_filename(name)[:60] + ".txt")
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    except Exception:
        pass
    return path


CURRENT_PROC = {"p": None, "s": None, "c": None, "m": None}
SEARCH_RUN = {"tid": None, "proc": None}   # búsqueda automática en curso (la manual puede cortarla)
PREEMPT = {"tid": None}


class SinConexion(Exception):
    """Soulseek no respondió al conectar: el tema vuelve a la cola y se reintenta tras la pausa."""


# Si el servidor de Soulseek deja de responder (caído o limitando conexiones desde tu IP por demasiados inicios de
# sesión), SoulDJ deja de intentarlo un rato en vez de insistir, y cada vez espera más: 2, 4, 8, 16 y 30 min.
PAUSA = {"hasta": 0.0, "nivel": 0}
LANZAR = {"ultimo": 0.0, "lock": threading.Lock(), "hist": []}
SEPARACION_LOGIN = 8.0   # segundos mínimos entre dos conexiones nuevas a Soulseek
# Cada búsqueda o descarga es una sesión nueva (un login). El servidor de Soulseek bloquea la IP si recibe
# demasiados logins seguidos, da igual con cuántas cuentas: se limita el total por minuto entre TODAS las cuentas.
LOGINS_POR_MINUTO = 5


def en_pausa():
    return time.time() < PAUSA["hasta"]


def pausa_texto():
    return "Soulseek no responde: SoulDJ espera y reintenta a las %s" % time.strftime("%H:%M", time.localtime(PAUSA["hasta"]))


def pausar_soulseek():
    # el daemon de búsquedas reintenta entrar cada pocos segundos: durante la pausa se apaga para no insistir
    if DAEMON.get("ok") and not DAEMON.get("externo"):
        parar_daemon()
        DAEMON["dormido"] = True
        daemon_log("Soulseek no responde: apago el daemon durante la pausa para no insistir.")
    PAUSA["nivel"] = min(PAUSA["nivel"] + 1, 6)
    PAUSA["hasta"] = time.time() + min(1800, 120 * 2 ** (PAUSA["nivel"] - 1))
    log_write("pausa soulseek", pausa_texto() + " (nivel %d)" % PAUSA["nivel"])


class Preempted(Exception):
    """Una búsqueda manual cortó esta búsqueda automática: se repite justo después."""
LAST_LOG = {"p": "", "s": "", "c": "", "m": ""}
LAST_CONN = {"p": True, "s": True, "c": True, "m": True}   # False: la última vez Soulseek no respondió al conectar
CONN = threading.local()   # CONN.ok: si la última llamada de este hilo pudo conectar con Soulseek
SIN_CONEXION = "No se pudo conectar con el servidor de Soulseek (no responde ahora mismo). Vuelve a intentarlo en un rato."   # último log de cada sesión, para enlazarlo desde los errores


SESSION = {"dual": True, "cola": True, "manual": True, "aviso": ""}
MANUAL_LOCK = threading.Lock()           # las búsquedas manuales van de una en una por su propia cuenta   # dual: una cuenta busca mientras la otra descarga
SESSION_LOCK = threading.Lock()          # sin segunda cuenta, búsquedas y descargas se turnan


def conf_credentials():
    user = pw = ""
    try:
        with open(conf_path(), encoding="utf-8-sig") as f:
            for ln in f:
                m = re.match(r"\s*(username|password)\s*=\s*(.*)$", ln)
                if m and m.group(1) == "username":
                    user = m.group(2).strip()
                elif m and m.group(1) == "password":
                    pw = m.group(2).strip()
    except FileNotFoundError:
        pass
    return user, pw


ACCOUNT_SUFFIX = {"busqueda": "_busca", "cola": "_cola", "manual": "_manual"}
PORT_OFFSET = {"busqueda": 1, "cola": 2, "manual": 3}
PROC_KEY = {"busqueda": "s", "cola": "c", "manual": "m", "descarga": "p"}


def search_account(rol="busqueda"):
    """Cuentas auxiliares con tu misma contraseña (Soulseek las crea al entrar por primera vez):
    <usuario>_busca para buscar mientras se descarga y <usuario>_cola para esperar turno en colas llenas."""
    user, pw = conf_credentials()
    if not user or not pw:
        return None
    return (user[:24] + ACCOUNT_SUFFIX[rol], pw)


def aux_enabled(rol):
    return (rol == "busqueda" and SESSION["dual"]) or (rol == "cola" and SESSION["cola"]) or (rol == "manual" and SESSION["manual"])


# ----------------------------------------------------------------- motor de búsquedas: Sockseek en modo daemon
# Una sola sesión de Soulseek (cuenta <usuario>_busca) abierta todo el rato para TODAS las búsquedas: cada búsqueda
# ya no es un login nuevo, y el limitador de búsquedas de Sockseek (34 cada 220 s) vale para todas juntas.
# Si el daemon no arranca o se cae, las búsquedas vuelven solas al modo de antes (una sesión por búsqueda).
DAEMON = {"proc": None, "ok": False, "evt": threading.Event(), "fallos": 0, "lock": threading.Lock(), "externo": False}


def daemon_log(msg):
    """Diario del motor de búsquedas en logs/sockseek-daemon.log (además del log suelto de siempre)."""
    try:
        with open(os.path.join(LOG_DIR, "sockseek-daemon.log"), "a", encoding="utf-8") as f:
            f.write("%s [souldj] %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception:
        pass


def daemon_url():
    return "http://127.0.0.1:%d" % int(CFG.get("puerto_daemon", 5030))


def daemon_vivo(timeout=2):
    try:
        with urllib.request.urlopen(daemon_url() + "/api/server/info", timeout=timeout) as r:
            return r.status == 200
    except Exception:
        return False


def daemon_estado():
    """Conexión del daemon con Soulseek: {"state", "flags", "isReady"}, o None si no se sabe."""
    try:
        with urllib.request.urlopen(daemon_url() + "/api/server/status", timeout=2) as r:
            d = json.loads(r.read().decode("utf-8"))
        return d.get("soulseekClient") or d.get("SoulseekClient") or None
    except Exception:
        return None


def arrancar_daemon():
    with DAEMON["lock"]:
        try:
            if not CFG.get("usar_daemon", True) or not os.path.exists(CFG["sockseek"]):
                DAEMON["ok"] = False
                return False
            if DAEMON["proc"] and DAEMON["proc"].poll() is None and daemon_vivo():
                DAEMON["ok"] = True
                return True
            if daemon_vivo():   # quedó uno de una sesión anterior de SoulDJ: se reutiliza
                DAEMON["ok"], DAEMON["externo"] = True, True
                daemon_log("Reutilizo el daemon que ya estaba en marcha en %s" % daemon_url())
                return True
            cuenta = search_account("busqueda")
            if not cuenta:
                DAEMON["ok"] = False
                return False
            port = CFG["puerto_soulseek"] + PORT_OFFSET["busqueda"]
            cmd = [CFG["sockseek"], "daemon", "--server-port", str(int(CFG.get("puerto_daemon", 5030))),
                   "--user", cuenta[0], "--pass", cuenta[1], "--listen-port", str(port)]
            with LANZAR["lock"]:   # es un login más: cuenta para el límite por minuto
                LANZAR["ultimo"] = time.time()
                LANZAR["hist"].append(LANZAR["ultimo"])
            logf = open(os.path.join(LOG_DIR, "sockseek-daemon.log"), "ab")
            logf.write(("\n==== %s arranco el daemon (%s) ====\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), cuenta[0])).encode())
            logf.flush()
            env = dict(os.environ, DOTNET_SYSTEM_CONSOLE_ALLOW_ANSI_COLOR_REDIRECTION="0", NO_COLOR="1")
            DAEMON["proc"] = subprocess.Popen(cmd, cwd=os.path.dirname(CFG["sockseek"]), stdout=logf, stderr=subprocess.STDOUT,
                                              stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == "nt" else 0, env=env)
            for _ in range(60):
                time.sleep(0.5)
                if DAEMON["proc"].poll() is not None:
                    break
                if daemon_vivo():
                    DAEMON["ok"], DAEMON["externo"] = True, False
                    daemon_log("Daemon en marcha en %s con la cuenta %s" % (daemon_url(), cuenta[0]))
                    return True
            daemon_log("El daemon no arrancó (código %s); las búsquedas siguen como antes." % DAEMON["proc"].poll())
            parar_daemon()
            DAEMON["fallos"] += 1
            return False
        except Exception:
            daemon_log(traceback.format_exc())
            DAEMON["ok"] = False
            return False
        finally:
            DAEMON["evt"].set()


def parar_daemon():
    DAEMON["ok"] = False
    p = DAEMON.get("proc")
    if p and p.poll() is None:
        try:
            p.kill()
        except Exception:
            pass
    DAEMON["proc"] = None


def daemon_listo(rol):
    if rol not in ("busqueda", "manual") or not CFG.get("usar_daemon", True):
        return False
    DAEMON["evt"].wait(40)   # al arrancar SoulDJ, las búsquedas esperan a saber si hay daemon (misma cuenta)
    if DAEMON.get("dormido") and not en_pausa():
        DAEMON["dormido"] = False
        daemon_log("Fin de la pausa: vuelvo a arrancar el daemon.")
        arrancar_daemon()
    if DAEMON["ok"] and not DAEMON["externo"] and DAEMON["proc"] and DAEMON["proc"].poll() is not None:
        daemon_log("El daemon se ha cerrado; lo vuelvo a arrancar.")
        DAEMON["ok"] = False
        if DAEMON["fallos"] < 3:
            arrancar_daemon()
    return DAEMON["ok"]


def run_remoto(args, label, timeout, rol):
    """Búsqueda enviada al daemon: el mismo comando de siempre con --remote, sin login propio."""
    key = PROC_KEY.get(rol, "s")
    cmd = [CFG["sockseek"]] + args + ["--remote", daemon_url(), "--no-progress"]
    env = dict(os.environ, DOTNET_SYSTEM_CONSOLE_ALLOW_ANSI_COLOR_REDIRECTION="0", NO_COLOR="1")
    salida = os.path.join(TMP_DIR, "out_%s_%s.txt" % (key, uuid.uuid4().hex[:6]))
    sin_conexion = False
    try:
        with open(salida, "wb") as fw:
            p = subprocess.Popen(cmd, cwd=os.path.dirname(CFG["sockseek"]), stdout=fw, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == "nt" else 0, env=env)
            CURRENT_PROC[key] = p
            if rol == "busqueda":
                SEARCH_RUN["proc"] = p
            try:
                inicio = time.time()
                while p.poll() is None:
                    time.sleep(0.5)
                    if time.time() - inicio > timeout:
                        p.kill()
                        break
                    try:
                        with open(salida, "rb") as fr:
                            fallos = fr.read().count(b"Failed to ensure Soulseek connection")
                    except OSError:
                        fallos = 0
                    if fallos >= 3:
                        sin_conexion = True
                        p.kill()
                        break
                try:
                    p.wait(10)
                except Exception:
                    pass
            finally:
                CURRENT_PROC[key] = None
                if rol == "busqueda":
                    SEARCH_RUN["proc"] = None
        with open(salida, "rb") as fr:
            out = fr.read()
    finally:
        try:
            os.remove(salida)
        except OSError:
            pass
    text = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", decode(out or b""))
    daemon_log("búsqueda «%s» rc=%s · %s" % (label, p.returncode, re.sub(r"\s+", " ", text)[:300]))
    LAST_LOG[key] = log_write(label, "CMD (daemon): " + " ".join('"%s"' % c if " " in c else c for c in cmd) + "\nRC: %s\n\n" % p.returncode + text)
    # el daemon no contesta (se cerró): se marca para arrancarlo otra vez y esta búsqueda se hace como antes
    if re.search(r"connection refused|actively refused|No connection could be made|HttpRequestException|Failed to connect to the remote", text, re.I) and not daemon_vivo():
        daemon_log("El daemon no responde; esta búsqueda va por el modo de antes.")
        DAEMON["ok"] = False
        return None
    # sin resultados y el daemon sin sesión en Soulseek: es un bloqueo o una caída, no «no encontrado»
    if not sin_conexion and not re.search(r"\[\s*(\{|\])", text):
        st = daemon_estado()
        if st is not None and not st.get("isReady", True):
            sin_conexion = True
            daemon_log("Búsqueda sin resultados y el daemon sin sesión en Soulseek: %s" % json.dumps(st)[:200])
    LAST_CONN[key] = not sin_conexion
    CONN.ok = not sin_conexion
    if sin_conexion:
        pausar_soulseek()
    elif re.search(r"\[\s*(\{|\])", text[:20000]):
        PAUSA["nivel"] = 0
    return p.returncode, text


def run_sockseek(args, label, timeout=600, rol="descarga"):
    """rol "descarga" usa tu cuenta; rol "busqueda" usa la cuenta <usuario>_busca para poder buscar mientras se
    descarga. Si esa cuenta no puede entrar, las búsquedas usan tu cuenta y se turnan con las descargas."""
    if label != "prueba cuenta" and daemon_listo(rol):
        if en_pausa():
            CONN.ok = False
            return 1, ""
        r = run_remoto(args, label, timeout, rol)
        if r is not None:
            return r
        parar_daemon()   # libera la cuenta _busca para el modo de antes
    cuenta = search_account(rol) if rol in ACCOUNT_SUFFIX and aux_enabled(rol) else None
    port = CFG["puerto_soulseek"] + (PORT_OFFSET[rol] if cuenta else 0)
    extra = ["--user", cuenta[0], "--pass", cuenta[1]] if cuenta else []
    cmd = [CFG["sockseek"]] + args + extra + ["--listen-port", str(port), "--no-progress"] + list(CFG.get("extra_args", []))
    flags = 0x08000000 if os.name == "nt" else 0  # CREATE_NO_WINDOW
    env = dict(os.environ, DOTNET_SYSTEM_CONSOLE_ALLOW_ANSI_COLOR_REDIRECTION="0", NO_COLOR="1")
    lock = None if cuenta else SESSION_LOCK
    if lock:
        lock.acquire()
    key = PROC_KEY.get(rol, "p") if cuenta else "p"
    sin_conexion = False
    if en_pausa() and label != "prueba cuenta":
        if lock:
            lock.release()
        CONN.ok = False
        return 1, ""
    with LANZAR["lock"]:   # no abrir muchas sesiones seguidas: el servidor lo toma como abuso
        falta = LANZAR["ultimo"] + SEPARACION_LOGIN - time.time()
        if falta > 0:
            time.sleep(falta)
        maxpm = max(1, int(CFG.get("logins_por_minuto", LOGINS_POR_MINUTO)))
        LANZAR["hist"] = [x for x in LANZAR["hist"] if time.time() - x < 60]
        if len(LANZAR["hist"]) >= maxpm:
            time.sleep(max(0.0, 60 - (time.time() - LANZAR["hist"][0])))
        LANZAR["ultimo"] = time.time()
        LANZAR["hist"].append(LANZAR["ultimo"])
    if en_pausa() and label != "prueba cuenta":   # mientras esperaba turno, otra sesión detectó el bloqueo
        if lock:
            lock.release()
        CONN.ok = False
        return 1, ""
    # la salida va a un archivo que se va leyendo: si Soulseek no responde al conectar, una búsqueda se corta en
    # segundos en vez de quedarse reintentando hasta el tiempo máximo
    salida = os.path.join(TMP_DIR, "out_%s_%s.txt" % (key, uuid.uuid4().hex[:6]))
    try:
        with open(salida, "wb") as fw:
            p = subprocess.Popen(cmd, cwd=os.path.dirname(CFG["sockseek"]), stdout=fw, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, creationflags=flags, env=env)
            CURRENT_PROC[key] = p
            if rol == "busqueda":
                SEARCH_RUN["proc"] = p
            try:
                inicio = time.time()
                while p.poll() is None:
                    time.sleep(0.5)
                    if time.time() - inicio > timeout:
                        p.kill()
                        break
                    if True:
                        try:
                            with open(salida, "rb") as fr:
                                fallos = fr.read().count(b"Failed to ensure Soulseek connection")
                        except OSError:
                            fallos = 0
                        if fallos >= 3:
                            sin_conexion = True
                            p.kill()
                            break
                try:
                    p.wait(10)
                except Exception:
                    pass
            finally:
                CURRENT_PROC[key] = None
                if rol == "busqueda":
                    SEARCH_RUN["proc"] = None
        with open(salida, "rb") as fr:
            out = fr.read()
    finally:
        if lock:
            lock.release()
        try:
            os.remove(salida)
        except OSError:
            pass
    LAST_CONN[key] = not sin_conexion
    CONN.ok = not sin_conexion
    if sin_conexion:
        pausar_soulseek()
    elif re.search(r"logged in|search|downloading|succeeded|\[\{", decode(out or b"")[:20000], re.I):
        PAUSA["nivel"] = 0
    text = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", decode(out or b""))
    shown = [c if c != (cuenta[1] if cuenta else None) else "********" for c in cmd]
    LAST_LOG[key] = log_write(label, "CMD: " + " ".join('"%s"' % c if " " in c else c for c in shown) + "\nRC: %s\n\n" % p.returncode + text)
    # solo un fallo de credenciales (nombre ocupado por otra persona, contraseña distinta) retira la cuenta auxiliar;
    # un servidor que no responde no es culpa de la cuenta
    if cuenta and re.search(r"invalidpass|invalid password|invalidusername|invalid username|wrong password", text, re.I):
        # la cuenta auxiliar no sirve (p. ej. el nombre ya es de otra persona): se vuelve a tu cuenta, por turnos
        if rol == "busqueda":
            SESSION["dual"] = False
            SESSION["aviso"] = "La cuenta de búsqueda %s no pudo entrar; se busca con tu cuenta, por turnos." % cuenta[0]
        elif rol == "manual":
            SESSION["manual"] = False
            SESSION["aviso"] = "La cuenta de búsquedas manuales %s no pudo entrar; se usa la de búsquedas." % cuenta[0]
            return run_sockseek(args, label, timeout, "busqueda")
        else:
            SESSION["cola"] = False
            SESSION["aviso"] = "La cuenta de espera %s no pudo entrar; las colas se esperan con tu cuenta." % cuenta[0]
        log_write("cuenta busqueda", SESSION["aviso"])
        return run_sockseek(args, label, timeout, rol)
    return p.returncode, text


def extract_json(text):
    """Busca el primer bloque JSON (lista u objeto) en la salida."""
    dec = json.JSONDecoder()
    found = []
    i = 0
    while i < len(text):
        c = text[i]
        if c in "[{":
            try:
                obj, end = dec.raw_decode(text, i)
                found.append(obj)
                i = end
                continue
            except Exception:
                pass
        i += 1
    for obj in found:
        if isinstance(obj, list) and obj and isinstance(obj[0], dict):
            return obj
        if isinstance(obj, dict):
            for v in obj.values():
                if isinstance(v, list) and v and isinstance(v[0], dict):
                    return v
    if found and isinstance(found[0], dict):
        return [found[0]]
    return []


def flatten(d, out=None, prefix=""):
    if out is None:
        out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            kl = str(k).lower()
            if isinstance(v, (dict, list)):
                flatten(v, out, kl + ".")
            else:
                out.setdefault(kl, v)
                out.setdefault(prefix + kl, v)
    elif isinstance(d, list):
        for v in d:
            flatten(v, out, prefix)
    return out


def pick(flat, *names):
    for n in names:
        for k, v in flat.items():
            if (k == n or k.endswith("." + n)) and v not in (None, ""):
                return v
    return None


def parse_results(text):
    items = extract_json(text)
    res = []
    for it in items:
        flat = flatten(it)
        fname = pick(flat, "filename", "fullpath", "fullname", "path", "file", "name")
        user = pick(flat, "username", "user", "peer")
        link = None
        for v in flat.values():
            if isinstance(v, str) and v.startswith("slsk://"):
                link = v
                break
        if not fname and link:
            fname = link.split("/", 3)[-1]
        if not fname:
            continue
        fname = str(fname)
        if not link and user:
            link = "slsk://%s/%s" % (user, fname.replace("\\", "/"))
        br = pick(flat, "bitrate", "bitRate".lower())
        size = pick(flat, "size", "filesize")
        length = pick(flat, "length", "duration")
        try:
            br = int(br) if br is not None else None
        except Exception:
            br = None
        try:
            size = int(size) if size is not None else None
        except Exception:
            size = None
        res.append({"filename": fname, "user": user, "link": link, "bitrate": br, "size": size, "length": length})
    return res


# ----------------------------------------------------------------- estado

LOCK = threading.RLock()
STATE = {"lista": None, "listas": [], "tracks": [], "libre": [], "busy": False, "current": "", "stop": False, "msg": ""}
FREE_ID = [10000000]
NEXT_ID = [1]   # ids únicos para los temas de todas las listas cargadas
JOBS = queue.Queue()


def state_path(name):
    return os.path.join(STATE_DIR, safe_filename(os.path.splitext(name)[0]) + ".json")


LIBRE_PATH = os.path.join(STATE_DIR, "_busqueda_libre.json")


def save_state():
    with LOCK:
        try:
            for name in STATE.get("listas", []):
                tmp = state_path(name) + ".tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump([t for t in STATE["tracks"] if t.get("lista") == name], f, ensure_ascii=False)
                os.replace(tmp, state_path(name))
                write_report(name)
            with open(LIBRE_PATH, "w", encoding="utf-8") as f:
                json.dump(STATE["libre"][:200], f, ensure_ascii=False)
        except Exception:
            log_write("excepcion guardando", traceback.format_exc())


def restore_session():
    """Al arrancar: recupera la última lista, sus resultados y las búsquedas libres."""
    if os.path.exists(LIBRE_PATH):
        try:
            with open(LIBRE_PATH, encoding="utf-8") as f:
                libre = json.load(f)
            for t in libre:
                if t["status"] in ("buscando", "descargando", "en cola", "esperando cola"):
                    t["status"] = "encontrado" if t.get("results") else "pendiente"
                t.pop("prog", None)
                for r in t.get("results", []):
                    r.pop("state", None)
            STATE["libre"] = libre
            if libre:
                FREE_ID[0] = max(FREE_ID[0], max(t["id"] for t in libre))
        except Exception:
            pass
    abiertas = CFG["listas_abiertas"] if "listas_abiertas" in CFG else ([CFG["ultima_lista"]] if CFG.get("ultima_lista") else [])
    for name in abiertas:
        if os.path.exists(os.path.join(LISTS_DIR, name)):
            try:
                load_list(name)
            except Exception:
                log_write("excepcion restaurando", traceback.format_exc())


def write_report(name):
    path = os.path.join(BASE_DIR, "informe_" + safe_filename(os.path.splitext(name)[0]) + ".csv")
    try:
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["Año", "Artista", "Título", "Estado", "Archivo final", "Versión bajada", "Versiones encontradas"])
            for t in [x for x in STATE["tracks"] if x.get("lista") == name]:
                w.writerow([t.get("year", ""), t["artist"], t["title"], t["status"], t.get("final", ""),
                            CAT_LABEL.get(t.get("final_cat", ""), ""), len(t.get("results", []))])
    except Exception:
        pass


def read_list(path):
    tracks = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        sample = f.read(4096)
        f.seek(0)
        delim = ";" if sample.count(";") > sample.count(",") else ","
        r = csv.DictReader(f, delimiter=delim)
        cols = {c.lower().strip(): c for c in (r.fieldnames or [])}
        def col(*names):
            for n in names:
                if n in cols:
                    return cols[n]
        ca, ct = col("artist", "artista"), col("title", "titulo", "título", "tema", "track")
        cy, cg = col("year", "año", "ano"), col("genre", "genero", "género", "estilo")
        csa, cst = col("searchartist"), col("searchtitle")
        cf = col("folder", "carpeta")
        for i, row in enumerate(r):
            a, t = (row.get(ca) or "").strip(), (row.get(ct) or "").strip()
            if not t:
                continue
            sa, st = search_terms(a, t)
            tracks.append({"id": i, "artist": a, "title": t, "year": (row.get(cy) or "").strip() if cy else "",
                           "genre": (row.get(cg) or "").strip() if cg else "",
                           "s_artist": (row.get(csa) or "").strip() if csa and row.get(csa) else sa,
                           "s_title": (row.get(cst) or "").strip() if cst and row.get(cst) else st,
                           "carpeta": (row.get(cf) or "").strip() if cf else "",
                           "status": "pendiente", "results": [], "final": "", "final_cat": "", "error": ""})
    return tracks


def load_list(name):
    path = os.path.join(LISTS_DIR, name)
    tracks = read_list(path)
    sp = state_path(name)
    if os.path.exists(sp):
        try:
            with open(sp, encoding="utf-8") as f:
                old = {(o["artist"], o["title"]): o for o in json.load(f)}
            for t in tracks:
                o = old.get((t["artist"], t["title"]))
                if o:
                    for k in ("status", "results", "final", "final_cat", "error", "oculto", "final_path",
                              "bpm", "key", "camelot", "kbps", "analisis", "rating", "manual_q"):
                        if k in o:
                            t[k] = o[k]
                    if not t.get("year") and o.get("year"):
                        t["year"], t["year_auto"] = o["year"], o.get("year_auto", True)

                    for r in t.get("results", []):
                        r.pop("state", None)
                        if "base" in r:
                            r["vkey"] = version_key(r.get("cat", "plain"), r["base"], t["title"])
                    if o.get("interrumpido"):
                        t["interrumpido"] = True
                    if t["status"] in ("buscando", "descargando", "en cola", "esperando cola"):
                        t["status"] = "pendiente"
                        t["interrumpido"] = True
                    t.pop("prog", None)
        except Exception:
            pass
    with LOCK:
        for t in tracks:
            t["id"] = NEXT_ID[0]
            NEXT_ID[0] += 1
            t["lista"] = name
        listas = STATE.setdefault("listas", [])
        if name in listas:
            # Ya estaba cargada: se recarga solo si ninguno de sus temas está en marcha
            if any(x.get("lista") == name and x["status"] in ACTIVE_STATES for x in STATE["tracks"]):
                return "ya_cargada"
            pos = next((i for i, x in enumerate(STATE["tracks"]) if x.get("lista") == name), len(STATE["tracks"]))
            rest = [x for x in STATE["tracks"] if x.get("lista") != name]
            STATE["tracks"] = rest[:pos] + tracks + rest[pos:]
        else:
            listas.append(name)
            STATE["tracks"] = STATE["tracks"] + tracks
        STATE["lista"] = name
    for t in tracks:
        if t.get("final") and t.get("analisis") in ("pendiente", "analizando"):
            t["analisis"] = "pendiente"
            ANALYSIS_Q.put(t["id"])
        for r in t.get("results", []):
            # versiones extra ya descargadas que aún no tienen BPM/tono (o se quedaron a medias)
            if r.get("downloaded") and r["downloaded"] != t.get("final") and r.get("analisis") not in ("ok", "error"):
                r["analisis"] = "pendiente"
                ANALYSIS_Q.put((t["id"], r["idx"]))
    threading.Thread(target=arreglar_nombres, args=(list(tracks),), daemon=True).start()
    CFG["ultima_lista"] = name
    CFG["listas_abiertas"] = list(STATE["listas"])
    save_config()
    save_state()
    return "ok"


ACTIVE_STATES = ("buscando", "descargando", "en cola", "esperando cola")


def unload_list(name):
    """Quita una lista de la zona de descargas (sus archivos y su estado guardado se conservan). Si tenía temas en
    cola o esperando turno, se cancelan; lo que ya se esté bajando en ese momento termina, pero la lista no vuelve."""
    with LOCK:
        save_state()
        fuera = {x["id"] for x in STATE["tracks"] if x.get("lista") == name}
        for t in STATE["tracks"]:
            if t["id"] in fuera and t["status"] in ACTIVE_STATES:
                t["status"] = "encontrado" if t.get("results") else "pendiente"
                t.pop("prog", None)
        PENDING[:] = [e for e in PENDING if e[0]["id"] not in fuera]
        WAITING[:] = [t for t in WAITING if t["id"] not in fuera]
        PRIORITY[:] = [j for j in PRIORITY if not (len(j) > 1 and j[1] in fuera)]
        QUITADAS.update(fuera)
        save_state()
        STATE["tracks"] = [x for x in STATE["tracks"] if x.get("lista") != name]
        if name in STATE.get("listas", []):
            STATE["listas"].remove(name)
        STATE["lista"] = STATE["listas"][-1] if STATE["listas"] else ""
    CFG["listas_abiertas"] = list(STATE["listas"])
    CFG["ultima_lista"] = STATE["lista"]
    save_config()
    return True


def borrar_lista(archivo):
    """Saca un CSV de la carpeta de listas: se mueve a «listas/Papelera» (se puede recuperar a mano).
    Si estaba en la zona de descargas, antes se quita de ella. No toca ningún archivo de música."""
    f = os.path.basename(archivo or "")
    src = os.path.join(LISTS_DIR, f)
    if not f.lower().endswith(".csv") or not os.path.isfile(src):
        return {"error": "No existe esa lista"}
    if f in STATE.get("listas", []):
        unload_list(f)
    pap = os.path.join(LISTS_DIR, "Papelera")
    os.makedirs(pap, exist_ok=True)
    dst = os.path.join(pap, f)
    if os.path.exists(dst):
        dst = os.path.join(pap, "%s (%s).csv" % (f[:-4], time.strftime("%Y-%m-%d %H%M%S")))
    try:
        shutil.move(src, dst)
    except OSError as e:
        return {"error": "No se pudo mover: %s (¿la tienes abierta en Excel?)" % e}
    if CFG.get("ultima_lista") == f:
        CFG["ultima_lista"] = STATE.get("lista", "")
        save_config()
    return {"ok": True, "papelera": pap}


QUITADAS = set()   # ids de temas de listas quitadas: si un trabajo pendiente los nombra, se ignora


# ----------------------------------------------------------------- lógica principal

SHORT_TAG = {"extended": "Ext Mix", "radio": "Radio Edit", "edit": "Edit", "dub": "Dub", "vip": "VIP",
             "bootleg": "Bootleg", "live": "Live", "mashup": "Mashup", "acapella": "Acapella",
             "instrumental": "Instrumental", "sped": "Sped Up", "djpool": "DJ Pool"}


def _quitar_artista(title, artist):
    """Si el título empieza (o acaba) por el artista, devuelve el título sin él; si no, None."""
    pal = title.split()
    na = norm(artist)
    if not na:
        return None
    for n in range(1, len(pal)):
        if norm(" ".join(pal[:n])) == na:
            resto = " ".join(pal[n:]).strip(" -–—:·")
            return resto or None
        if norm(" ".join(pal[-n:])) == na:
            resto = " ".join(pal[:-n]).strip(" -–—:·")
            return resto or None
    return None


def adivinar_artista(t, res, src=None):
    """La lista no trae artista (p. ej. «Chayanne Madre Tierra Oye» de un PDF): se deduce de las etiquetas del
    archivo o de su nombre «Artista - Título». Devuelve (artista, título) o ("", título) si no hay pistas."""
    title = t["title"]
    candidatos = []
    if src:
        try:
            import mutagen
            f = mutagen.File(src, easy=True)
            for v in ((f.get("artist") or []) + (f.get("albumartist") or [])) if f and f.tags else []:
                candidatos.append(str(v))
                candidatos += [p for p in re.split(r"\s*(?:,|&|/|;| feat\.? | ft\.? | x | y | and )\s*", str(v), flags=re.I) if p]
        except Exception:
            pass
    base = os.path.splitext(os.path.basename((res or {}).get("filename", "").replace("\\", "/")))[0] if res else ""
    base = re.sub(r"^[\[(]?\d{1,3}[\])]?[\s.\-_]+", "", base)
    partes = [p.strip() for p in re.split(r"\s+[-–—]\s+", base) if p.strip()]
    if len(partes) >= 2:
        candidatos.append(partes[0])
        candidatos += [p for p in re.split(r"\s*(?:,|&| feat\.? | ft\.? )\s*", partes[0], flags=re.I) if p]
    for c in candidatos:
        c = c.strip()
        resto = _quitar_artista(title, c)
        if resto:
            return c, resto
    # el nombre del archivo es «Artista - Título» y su título coincide con el de la lista
    if len(partes) >= 2 and tokens(title) and set(tokens(title)) <= set(tokens(" ".join(partes[1:]))):
        return partes[0], title
    return "", title


_MINUS = {"vs", "vs.", "ft", "ft.", "feat", "feat.", "x", "&", "y", "and"}


def nombre_bonito(stem, consulta=""):
    """Nombre limpio para lo que baja una búsqueda manual: sin números de pista delante ni [etiquetas],
    espacios en vez de _, «Artista - Título (Versión)» y cada palabra con su primera letra en mayúscula
    (lo que ya va en mayúsculas, como DJ o SASH, se respeta)."""
    s = stem.replace("_", " ")
    s = re.sub(r"\[[^\]]*\]", " ", s)                                     # [FALSO 320], [www.web.com]…
    s = re.sub(r"^\s*\(?\d{1,4}(?:\s*-\s*\d{1,3})?\s*[.\-)]\s*", "", s)       # 01- · 02 - · 2-15. · 003. · 141.
    s = re.sub(r"\s+-\s*|\s*-\s+", " - ", s)                                # separadores « - » (Jay-Z se queda igual)
    s = re.sub(r"\s+", " ", s).strip(" -.")
    s = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s))
    s = re.sub(r"\(\s*\)", "", s).strip()
    # la versión al final y sin paréntesis («Ecuador Extended Mix») pasa a ir entre paréntesis
    if not s.endswith(")"):
        s = re.sub(r"\s+((?:Extended|Original|Club|Radio|Dub|Instrumental|Vocal|Single|Long|Album|Short)\s+(?:Mix|Edit|Version|Cut)"
                   r"|[^\s()\-]+\s+(?:Remix|Rmx|Edit|Bootleg|Mashup))$", r" (\1)", s, flags=re.I)
    # sin «Artista - …»: el artista se saca de lo que escribiste en la búsqueda (las palabras que no son del título)
    if " - " not in s and consulta:
        tit = set(re.findall(r"\w+", norm(s)))
        resto = [w for w in consulta.split() if norm(w) and not set(re.findall(r"\w+", norm(w))) <= tit]
        if resto and len(resto) <= 4:
            s = " ".join(resto) + " - " + s

    def cap(m):
        w = m.group(0)
        if w.lower() in _MINUS and m.start() > 0:
            return w.lower()
        return w[0].upper() + w[1:] if w[:1].islower() else w
    s = re.sub(r"[^\s()\-]+", cap, s)
    return safe_filename(s) or safe_filename(stem)


def final_name(t, res=None, cat=None, ext=".mp3"):
    """Original Mix / sin etiqueta -> 'Artista - Título'. Cualquier otra versión lleva la versión al final,
    p. ej. 'Artista - Título (Ext Mix)' o 'Artista - Título (Michael Bibi Remix)'."""
    if t.get("free") and res is not None:
        # Búsqueda libre: el nombre del archivo descargado, limpio (ver nombre_bonito)
        stem = os.path.splitext(os.path.basename(res["filename"].replace("\\", "/")))[0]
        return nombre_bonito(stem, t.get("s_title", "")) + ext.lower()
    name = "%s - %s" % (t["artist"], t["title"]) if t.get("artist", "").strip() else t["title"]
    if res is not None and cat not in ("original", "plain"):
        tag = ""
        vt = version_text(os.path.basename(res["filename"].replace("\\", "/")))
        if cat == "remix" and vt:
            m = [p for p in vt.split("; ") if re.search(r"remix|rmx|rework|refix|flip|relapse", p, re.I)]
            tag = m[0] if m else vt
        else:
            tag = SHORT_TAG.get(cat, vt)
        if tag and norm(tag) not in norm(t["title"]):
            name += " (%s)" % tag
    return safe_filename(name) + ext.lower()


def out_dir(t):
    d = CFG["carpeta_descargas"]
    lista = t.get("lista") or STATE.get("lista")
    if CFG.get("carpeta_por_lista") and not t.get("free") and t.get("carpeta"):
        # la lista trae su propia ruta de carpetas (p. ej. importada de un PDF: «A-OLDies/Reco 2005»)
        d = os.path.join(d, *[safe_filename(p) for p in t["carpeta"].split("/") if p.strip()])
    elif CFG.get("carpeta_por_lista") and not t.get("free") and lista:
        d = os.path.join(d, safe_filename(os.path.splitext(lista)[0]))
    if CFG.get("subcarpetas_por_ano") and t.get("year"):
        d = os.path.join(d, safe_filename(str(t["year"])))
    return d


def existing_final(t):
    out = out_dir(t)
    base = safe_filename("%s - %s" % (t["artist"], t["title"]))
    if os.path.isdir(out):
        for f in os.listdir(out):
            stem, ext = os.path.splitext(f)
            if (stem == base or stem.startswith(base + " (")) and ext.lower() in AUDIO_EXT:
                return f
    return None


def do_search(t, rol="busqueda"):
    t["status"], t["error"] = "buscando", ""
    t.pop("log", None)
    estado_key = "cur_manual" if rol == "manual" else "cur_busq"
    STATE[estado_key] = ("Buscando a mano: %s" % t["title"]) if rol == "manual" else "Buscando: %s - %s" % (t["artist"], t["title"])
    if t.get("free"):
        query = t["s_title"]
    else:
        query = "artist=%s, title=%s" % (t["s_artist"], t["s_title"]) if t["s_artist"] else "title=%s" % t["s_title"]
    args = [query, "-s", "--print", "json-all", "--format", ",".join(CFG["formatos"]),
            "--min-bitrate", str(CFG["bitrate_minimo"]), "--search-timeout", str(CFG["tiempo_busqueda_ms"])]
    if rol == "busqueda":
        SEARCH_RUN["tid"] = t["id"]
    try:
        rc, out = run_sockseek(args, "busqueda %s - %s" % (t["artist"], t["title"]), timeout=90, rol=rol)
    finally:
        if rol == "busqueda":
            SEARCH_RUN["tid"] = None
    if rol == "busqueda" and PREEMPT["tid"] == t["id"]:
        PREEMPT["tid"] = None
        t["status"], t["error"] = "pendiente", ""
        raise Preempted()
    if not getattr(CONN, "ok", True):
        t["status"], t["error"] = "pendiente", pausa_texto() + "."
        t["log"] = os.path.basename(LAST_LOG[("m" if rol == "manual" else "s") if aux_enabled(rol) else "p"])
        raise SinConexion()
    if re.search(r"invalidpass|invalid password|invalidusername", out, re.I):
        t["status"] = "error"
        t["error"] = "No pudo entrar en Soulseek: " + out.strip().splitlines()[-1][:200]
        return
    raw = parse_results(out)
    req = requested_version(t["title"])
    results = []
    for i, r in enumerate(raw):
        ext = os.path.splitext(r["filename"])[1].lower()
        if ext not in AUDIO_EXT:
            continue
        if r["bitrate"] and ext not in LOSSLESS and r["bitrate"] < CFG["bitrate_minimo"]:
            continue
        if t.get("free"):
            ok, art = True, 0
        else:
            ok, art = title_matches(r["filename"], t["artist"], t["title"])
        if not ok:
            continue
        bn = os.path.basename(r["filename"].replace("\\", "/"))
        cat = classify(bn, t["title"])
        is_req = False
        if req:
            fn = norm(r["filename"])
            is_req = all(w in fn for w in req["palabras"]) if req["palabras"] else (cat in ("remix", "edit"))
        r.update({"idx": len(results), "ext": ext, "cat": cat, "label": CAT_LABEL.get(cat, cat), "version": version_text(bn),
                  "vkey": version_key(cat, bn, t["title"]),
                  "base": bn, "order": i, "art": art, "requested": is_req})
        results.append(r)
    t["results"] = results
    if not results:
        t["status"] = "no encontrado"
        t["error"] = "" if raw else ("Sin resultados" if rc == 0 else "Sockseek terminó con código %s (ver logs)" % rc)
        t["log"] = os.path.basename(LAST_LOG["s" if aux_enabled("busqueda") else "p"])
    else:
        t["status"] = "encontrado"


def do_search_manual(t, texto):
    """Búsqueda manual para un tema de una lista: los resultados se añaden a sus versiones, marcados como manual."""
    prev = t.pop("prev_status", None) or t["status"]
    if prev in ("buscando", "en cola"):
        prev = "encontrado" if t["results"] else "no encontrado"
    bajando = t["status"] == "descargando"   # si se está descargando, la búsqueda no toca su estado
    if not bajando:
        t["status"] = "buscando"
    t["manual_q"] = texto
    STATE["cur_manual"] = "Buscando a mano: %s" % texto
    args = [texto, "-s", "--print", "json-all", "--format", ",".join(CFG["formatos"]),
            "--min-bitrate", str(CFG["bitrate_minimo"]), "--search-timeout", str(CFG["tiempo_busqueda_ms"])]
    rc, out = run_sockseek(args, "busqueda manual %s" % texto, timeout=90, rol="manual" if SESSION["manual"] else "busqueda")
    if not getattr(CONN, "ok", True):
        if t["status"] == "buscando":
            t["status"] = prev
        t["manual_res"] = {"n": t.get("manual_res", {}).get("n", 0) + 1, "nuevos": 0, "repetidos": 0,
                           "error": SIN_CONEXION + " " + pausa_texto() + "."}
        return
    raw = parse_results(out)
    known = {(r.get("user"), r.get("filename")) for r in t["results"]}
    base_idx = max([r["idx"] for r in t["results"]] + [-1]) + 1
    added = repetidos = 0
    for i, r in enumerate(raw):
        ext = os.path.splitext(r["filename"])[1].lower()
        if ext not in AUDIO_EXT:
            continue
        if (r.get("username") or r.get("user"), r["filename"]) in known:
            repetidos += 1
            continue
        if r["bitrate"] and ext not in LOSSLESS and r["bitrate"] < CFG["bitrate_minimo"]:
            continue
        bn = os.path.basename(r["filename"].replace("\\", "/"))
        cat = classify(bn, t["title"])
        r.update({"idx": base_idx + added, "ext": ext, "cat": cat, "label": CAT_LABEL.get(cat, cat), "version": version_text(bn),
                  "vkey": "manual|" + version_key(cat, bn, t["title"]), "base": bn, "order": 1000 + i, "art": 0,
                  "requested": False, "manual": True})
        t["results"].append(r)
        added += 1
    if bajando or t["status"] != "buscando":
        # mientras buscábamos, otra parte cambió el estado (p. ej. terminó una descarga): no se pisa
        t["manual_res"] = {"n": t.get("manual_res", {}).get("n", 0) + 1, "nuevos": added, "repetidos": repetidos}
        return
    if added:
        if t in WAITING:
            WAITING.remove(t)   # hay versiones nuevas: deja de esperar la cola y eliges tú
        t["status"] = "descargado" if t.get("final") else "encontrado"
        t["error"] = "" if not t.get("final") else t.get("error", "")
        if not t.get("final"):
            t["error"] = "Búsqueda manual: %d resultados nuevos; elige una versión marcada como manual." % added
    elif repetidos:
        t["status"] = prev
        t["error"] = ("Búsqueda manual: los %d resultados de «%s» ya estaban en las versiones del tema." % (repetidos, texto)
                      if prev != "esperando cola" else t.get("error", ""))
    else:
        t["status"] = prev
        t["error"] = ("Búsqueda manual sin resultados para «%s»." % texto
                      if prev != "esperando cola" else t.get("error", ""))
    t["manual_res"] = {"n": t.get("manual_res", {}).get("n", 0) + 1, "nuevos": added, "repetidos": repetidos}


def best_original(t):
    req = requested_version(t["title"])
    pref = "." + CFG["formato_preferido"].lower()
    def key(r):
        return (AUTO_RANK.get(r["cat"], 9) if not req else (0 if r["cat"] == "extended" else 1),
                0 if r["ext"] == pref else 1, -(r["bitrate"] or 0) if r["ext"] not in LOSSLESS else -320,
                -r["art"], r["order"])
    if req:
        cands = [r for r in t["results"] if r["requested"]]
    else:
        cands = [r for r in t["results"] if r["cat"] in AUTO_RANK]
    return sorted(cands, key=key)[0] if cands else None


BAD_USERS = set()
ERRORS_ES = [
    ("too many files", "el usuario tiene la cola llena (Too many files)"),
    ("file not shared", "el usuario ya no comparte ese archivo"),
    ("failed to establish", "no se pudo conectar con el usuario"),
    ("stale", "la descarga se quedó parada (usuario lento)"),
    ("timed out", "tiempo de espera agotado"),
    ("reported as failed", "el usuario canceló la transferencia"),
]


QUEUE_ERRORS = ("too many files", "too many megabytes", "queue", "stale", "timed out", "cola llena", "quedó parada", "tiempo de espera")
WAITING = []          # temas que solo se pueden conseguir esperando la cola de un usuario
WAIT_RETRY_S = 300    # cada cuánto se reintenta (cuando no hay más descargas pendientes)
WAIT_STALE_MS = 600000  # en esos intentos se espera hasta 10 min sin progreso antes de rendirse


def is_queue_error(text):
    low = (text or "").lower()
    return any(k in low for k in QUEUE_ERRORS)


def start_waiting(t, cands):
    """Último recurso: si solo quedan usuarios con la cola llena, esperamos en la del mejor. Mejor tarde que nunca."""
    if not cands:
        return False
    r = cands[0]
    t["status"] = "esperando cola"
    t["espera"] = {"idx": r["idx"], "user": r.get("user"), "intentos": t.get("espera", {}).get("intentos", 0),
                   "proximo": time.time() + 30}
    if SESSION["cola"]:
        t["error"] = ("Todas las fuentes tienen la cola llena: SoulDJ se queda en la cola de %s con la cuenta de espera "
                      "mientras sigue buscando y descargando lo demás." % (r.get("user") or "?"))
    else:
        t["error"] = ("Todas las fuentes tienen la cola llena: SoulDJ esperará el turno de %s y lo reintentará cada %d min "
                      "cuando no haya otras descargas." % (r.get("user") or "?", WAIT_RETRY_S // 60))
    if t not in WAITING:
        WAITING.append(t)
    return True


def queue_candidates(t, vkey=None):
    """Copias que fallaron solo porque el usuario estaba ocupado, de mejor a peor."""
    c = [x for x in t["results"] if x.get("cola") and (vkey is None or x.get("vkey") == vkey)
         and (vkey is not None or x["cat"] in AUTO_RANK or x.get("requested"))]
    c.sort(key=lambda x: (AUTO_RANK.get(x["cat"], 9), -(x.get("bitrate") or 0), x.get("order", 0)))
    return c


def explain_error(text):
    low = text.lower()
    for k, v in ERRORS_ES:
        if k in low:
            return v
    return "falló la descarga (ver logs)"


def place_file(t, r, src):
    """Mueve el archivo descargado a su carpeta final con el nombre correcto."""
    dest_dir = out_dir(t)
    os.makedirs(dest_dir, exist_ok=True)
    tn = t
    if not t.get("artist", "").strip() and not t.get("free"):
        art, tit = adivinar_artista(t, r, src)
        if art:
            tn = dict(t, artist=art, title=tit)
    name = final_name(tn, r, r["cat"], os.path.splitext(src)[1])
    dst = os.path.join(dest_dir, name)
    n = 2
    while os.path.exists(dst):
        stem, ext = os.path.splitext(name)
        dst = os.path.join(dest_dir, "%s (%d)%s" % (stem, n, ext))
        n += 1
    shutil.move(src, dst)
    r["downloaded"] = os.path.basename(dst)
    r["path"] = dst
    r.pop("failed", None)
    if not t.get("final"):
        t["final"], t["final_cat"] = os.path.basename(dst), r["cat"]
        t["final_path"] = dst
        t["analisis"] = "pendiente"
        ANALYSIS_Q.put(t["id"])
    else:
        r["analisis"] = "pendiente"   # otra versión más del mismo tema: se analiza aparte
        ANALYSIS_Q.put((t["id"], r["idx"]))
    t["status"] = "descargado"
    t["error"] = ""


def error_for(out, r):
    """Busca en la salida el error asociado a este archivo concreto."""
    key = norm(os.path.splitext(r["base"])[0])[:40]
    lines = out.splitlines()
    for i, ln in enumerate(lines):
        if key and key in norm(ln):
            chunk = "\n".join(lines[i:i + 8])
            if re.search(r"exception|rejected|failed|stale|timed out", chunk, re.I):
                return explain_error(chunk)
    return explain_error(out)


PENDING = []   # descargas a lanzar juntas: (track, resultado, es_auto)


def same_file(want_base, got_name):
    got = got_name[:-len(".incomplete")] if got_name.endswith(".incomplete") else got_name
    want = norm(os.path.splitext(want_base)[0])
    got = norm(os.path.splitext(got)[0])
    return got == want or (len(want) > 8 and (got.startswith(want[:30]) or want.startswith(got[:30])))


SPEEDS = {}   # velocidad de cada lote en marcha (descargas y esperas en cola pueden ir a la vez)


def velocidad_total():
    return round(sum(SPEEDS.values()))


def monitor_progress(tmp, batch, done_flag):
    """Mide el progreso mirando cuánto ocupa cada archivo mientras se descarga."""
    last = {}
    while not done_flag["v"]:
        now = time.time()
        sizes = []
        for root, _, fs in os.walk(tmp):
            for f in fs:
                if f.startswith("_lista"):
                    continue
                try:
                    sizes.append((f, os.path.getsize(os.path.join(root, f))))
                except OSError:
                    pass
        total_speed = 0
        for t, r, _ in batch:
            cur = max((sz for f, sz in sizes if same_file(r["base"], f)), default=0)
            prev_t, prev_b, spd = last.get(id(t), (now, 0, 0))
            dt = now - prev_t
            if dt >= 0.9:
                inst = max(0, (cur - prev_b) / dt)
                spd = inst if spd == 0 else spd * 0.6 + inst * 0.4
                last[id(t)] = (now, cur, spd)
            elif id(t) not in last:
                last[id(t)] = (now, cur, 0)
            total = r.get("size") or 0
            pct = min(100, round(cur * 100 / total)) if total else None
            t["prog"] = {"pct": pct, "bytes": cur, "total": total, "speed": round(spd), "file": r["base"]}
            total_speed += spd
        SPEEDS[tmp] = total_speed
        STATE["speed"] = velocidad_total()
        time.sleep(1)
    SPEEDS.pop(tmp, None)
    STATE["speed"] = velocidad_total()


def run_batch(batch=None, extra=None, rol="descarga"):
    """Descarga varias canciones a la vez con una sola sesión de sockseek."""
    if batch is None:
        batch = PENDING[:CFG.get("descargas_simultaneas", 3)]
        del PENDING[:len(batch)]
    if not batch:
        return
    tmp = os.path.join(TMP_DIR, uuid.uuid4().hex[:8])
    os.makedirs(tmp, exist_ok=True)
    lst = os.path.join(tmp, "_lista.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for t, r, _ in batch:
            f.write('"%s"\n' % r["link"].replace('"', ""))
            t["status"] = "descargando"
            r["state"] = "descargando"
    names = ", ".join(t["title"] for t, _, _ in batch)
    if rol != "cola":
        STATE["cur_desc"] = "Descargando %d a la vez: %s" % (len(batch), names[:120])
    out = ""
    done_flag = {"v": False}
    esperando = all(a == "espera" for _, _, a in batch)
    interrumpido = {"si": False}
    if esperando and rol != "cola":
        # Un intento de espera en cola no debe bloquear: si llega trabajo nuevo, se corta y se reprograma
        def vigilar():
            while not done_flag["v"]:
                if PENDING or STATE.get("stop"):
                    interrumpido["si"] = True
                    pr = CURRENT_PROC["p"]
                    if pr:
                        try:
                            pr.kill()
                        except Exception:
                            pass
                    return
                time.sleep(1)
        threading.Thread(target=vigilar, daemon=True).start()
    mon = threading.Thread(target=monitor_progress, args=(tmp, batch, done_flag), daemon=True)
    mon.start()
    try:
        rc, out = run_sockseek([lst, "--input-type", "list", "-o", tmp, "--no-skip-existing", "--no-write-index",
                                "--concurrent-jobs", str(len(batch))] + (extra or []),
                               ("espera x%d %s" if rol == "cola" else "descarga x%d %s") % (len(batch), names[:40]),
                               timeout=3600 + (WAIT_STALE_MS // 1000 if extra else 0), rol=rol)
    except Exception:
        log_write("excepcion", traceback.format_exc())
    done_flag["v"] = True
    mon.join(3)
    log_batch = os.path.basename(LAST_LOG[PROC_KEY.get(rol, "p") if aux_enabled(rol) else "p"])
    for t, r, _ in batch:
        t.pop("prog", None)
        r.pop("state", None)
    if not getattr(CONN, "ok", True):
        # Soulseek no respondió: nada ha fallado de verdad; los temas vuelven a la cola y se reintentan tras la pausa
        vuelta = []
        for t, r, auto in batch:
            if auto == "espera":
                t["status"] = "esperando cola"
                t.setdefault("espera", {})["proximo"] = PAUSA["hasta"] + 5
                if t not in WAITING:
                    WAITING.append(t)
            else:
                t["status"], t["error"] = "en cola", pausa_texto() + "."
                vuelta.append((t, r, auto))
        PENDING[0:0] = vuelta
        shutil.rmtree(tmp, ignore_errors=True)
        save_state()
        return
    files = []
    for root, _, fs in os.walk(tmp):
        for f in fs:
            if os.path.splitext(f)[1].lower() in AUDIO_EXT:
                files.append(os.path.join(root, f))
    used = set()
    for t, r, auto in batch:
        want = norm(os.path.splitext(r["base"])[0])
        match = None
        for fp in files:
            if fp in used:
                continue
            got = norm(os.path.splitext(os.path.basename(fp))[0])
            if got == want or (len(want) > 8 and (got.startswith(want[:30]) or want.startswith(got[:30]))):
                match = fp
                break
        try:
            if match:
                used.add(match)
                place_file(t, r, match)
                t.pop("espera", None)
                if t in WAITING:
                    WAITING.remove(t)
            else:
                why = error_for(out, r)
                if is_queue_error(why):
                    r["cola"] = True
                if auto == "espera" and interrumpido["si"] and not STATE.get("stop"):
                    # se cortó para dejar paso a otro trabajo: vuelve a la espera sin contar el intento
                    t["espera"]["proximo"] = time.time() + 60
                    t["status"] = "esperando cola"
                    if t not in WAITING:
                        WAITING.append(t)
                    continue
                if auto == "espera":
                    # sigue en la cola del usuario: se vuelve a intentar más tarde
                    esp = t.setdefault("espera", {})
                    esp["intentos"] = esp.get("intentos", 0) + 1
                    espera_s = 30 if rol == "cola" else WAIT_RETRY_S   # con cuenta propia de espera se vuelve a la cola enseguida
                    esp["proximo"] = time.time() + espera_s
                    t["status"] = "esperando cola"
                    t["log"] = log_batch
                    if rol == "cola":
                        t["error"] = ("En la cola de %s con la cuenta de espera (intento %d, %s). Sigue esperando."
                                      % (r.get("user") or "?", esp["intentos"], why))
                    else:
                        t["error"] = ("Esperando la cola de %s (intento %d, %s). Próximo intento en %d min."
                                      % (r.get("user") or "?", esp["intentos"], why, WAIT_RETRY_S // 60))
                    if t not in WAITING:
                        WAITING.append(t)
                    continue
                if r.get("user"):
                    BAD_USERS.add(r["user"])
                    # el resto de copias de ese mismo usuario fallarían igual (cola llena, desconectado...)
                    same = [x["idx"] for x in t["results"] if x.get("user") == r["user"]]
                    for key in ("tried", "tried_group"):
                        lst = t.setdefault(key, [])
                        lst.extend(i for i in same if i not in lst)
                r["failed"] = why
                t["status"] = "error"
                t["log"] = log_batch
                t["error"] = "Falló con %s: %s." % (r.get("user") or "?", why)
                if auto and not STATE["stop"]:
                    queue_best(t)   # prueba con la siguiente mejor versión
                elif auto is None and not STATE["stop"]:
                    queue_group(t, r.get("vkey"), front=True)   # misma versión, otra copia, con prioridad
        except Exception as e:
            t["status"], t["error"] = "error", str(e)[:300]
    shutil.rmtree(tmp, ignore_errors=True)
    save_state()


def queue_best(t):
    """Elige la mejor versión original aún no probada y la pone en la cola de descargas."""
    tried = t.setdefault("tried", [])
    if t.get("intentos", 0) >= 6:
        if start_waiting(t, queue_candidates(t)):
            return True
        t["error"] = (t.get("error") or "") + " Probadas 6 fuentes; pulsa Reintentar más tarde o elige otra versión."
        return False
    pool = [x for x in t["results"] if x["idx"] not in tried]
    # Los usuarios que ya han fallado en esta sesión van al final, pero no se descartan:
    # a veces son la única fuente de un tema.
    best = (best_original(dict(t, results=[x for x in pool if x.get("user") not in BAD_USERS]))
            or best_original(dict(t, results=pool)))
    if not best:
        if not tried:
            t["status"] = "solo versiones" if t["results"] else t["status"]
            t["error"] = "No hay versión original; elige una de la lista" if t["results"] else t["error"]
        elif t["status"] == "error":
            if start_waiting(t, queue_candidates(t)):
                return True
            t["error"] = (t.get("error") or "") + " Han fallado todas las fuentes de la versión original; pulsa ↻ para reintentar o elige otra versión."
        return False
    tried.append(best["idx"])
    t["intentos"] = t.get("intentos", 0) + 1
    t["status"] = "en cola"
    best["state"] = "en cola"
    PENDING.append((t, best, True))
    return True


def queue_group(t, vkey, front=False):
    """Descarga la mejor copia de una versión concreta; si falla, prueba la siguiente copia (hasta 6)."""
    tried = t.setdefault("tried_group", [])
    t["intentos_grupo"] = t.get("intentos_grupo", 0)
    if t["intentos_grupo"] >= 6:
        if start_waiting(t, queue_candidates(t, vkey)):
            return True
        t["error"] = (t.get("error") or "") + " Probadas 6 copias de esa versión."
        return False
    pref = "." + CFG["formato_preferido"].lower()
    cands = [x for x in t["results"] if x.get("vkey") == vkey and x["idx"] not in tried]
    if not cands:
        return start_waiting(t, queue_candidates(t, vkey)) if tried else False
    # Primero usuarios que no han fallado, después formato preferido y calidad
    cands.sort(key=lambda r: (1 if r.get("user") in BAD_USERS else 0, 0 if r["ext"] == pref else 1,
                              -(r["bitrate"] or (320 if r["ext"] in LOSSLESS else 0)), r["order"]))
    best = cands[0]
    tried.append(best["idx"])
    t["intentos_grupo"] += 1
    t["status"] = "en cola"
    best["state"] = "en cola"
    if front:
        PENDING.insert(0, (t, best, None))
    else:
        PENDING.append((t, best, None))
    return True


# ----------------------------------------------------------------- año de lanzamiento

YEAR_CACHE = {}
MB_LOCK = threading.Lock()


def _http_json(url, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "SoulDJ/%s ( %s )" % (APP_VERSION, APP_INFO["repo"]),
                                               "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def _matches(artist, title, got_artist, got_title):
    a, ga = norm(artist.split(",")[0].split("&")[0]), norm(got_artist)
    t, gt = norm(re.sub(r"[\(\[].*?[\)\]]", "", title)), norm(re.sub(r"[\(\[].*?[\)\]]", "", got_title))
    if not t or not gt:
        return False
    art_ok = not a or a in ga or ga in a or any(w in ga.split() for w in a.split() if len(w) > 3)
    tw = [w for w in t.split() if len(w) > 1]
    tit_ok = gt == t or (tw and sum(w in gt.split() for w in tw) >= max(1, -(-len(tw) * 3 // 4)))
    return art_ok and tit_ok


def lookup_year(artist, title):
    """Año de lanzamiento original: iTunes Search (sin clave) y, si no, MusicBrainz. Se queda con el más antiguo."""
    key = (norm(artist), norm(title))
    if key in YEAR_CACHE:
        return YEAR_CACHE[key]
    base = re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip() or title
    first = re.split(r",|&| feat\.? | ft\.? | x ", artist, flags=re.I)[0].strip()
    years = []
    try:
        for country in ("US", "ES"):
            q = urllib.parse.urlencode({"term": "%s %s" % (first, base), "media": "music", "entity": "song",
                                        "limit": 15, "country": country})
            d = _http_json("https://itunes.apple.com/search?" + q)
            for r in d.get("results", []):
                if r.get("releaseDate") and _matches(artist, title, r.get("artistName", ""), r.get("trackName", "")):
                    years.append(int(r["releaseDate"][:4]))
            if years:
                break
    except Exception:
        log_write("año itunes", traceback.format_exc())
    if not years:
        try:
            with MB_LOCK:   # MusicBrainz pide como mucho una petición por segundo
                time.sleep(1.1)
                q = urllib.parse.urlencode({"query": 'recording:"%s" AND artist:"%s"' % (base.replace('"', ""), first.replace('"', "")),
                                            "fmt": "json", "limit": 15})
                d = _http_json("https://musicbrainz.org/ws/2/recording?" + q)
            for r in d.get("recordings", []):
                art = " ".join(c.get("name", "") for c in r.get("artist-credit", []) if isinstance(c, dict))
                frd = r.get("first-release-date") or ""
                if re.match(r"^\d{4}", frd) and _matches(artist, title, art, r.get("title", "")):
                    years.append(int(frd[:4]))
        except Exception:
            log_write("año musicbrainz", traceback.format_exc())
    years = [y for y in years if 1900 < y <= int(time.strftime("%Y"))]
    y = str(min(years)) if years else ""
    YEAR_CACHE[key] = y
    return y


def year_from_file(path):
    try:
        import mutagen
        f = mutagen.File(path, easy=True)
        for k in ("date", "year", "originaldate"):
            v = (f.get(k) or [""])[0] if f and f.tags else ""
            m = re.match(r"^(\d{4})", str(v))
            if m:
                return m.group(1)
    except Exception:
        pass
    return ""


def ensure_year(t):
    """Si el tema no trae año, lo busca en Internet (antes de descargar, para que la carpeta por año sea correcta)."""
    if t.get("year") or t.get("free") or t.get("year_buscado"):
        return
    t["year_buscado"] = True
    y = lookup_year(t["artist"], t["title"])
    if y:
        t["year"] = y
        t["year_auto"] = True


def process(t, auto_download):
    try:
        def _anio():
            try:
                ensure_year(t)
            except Exception:
                log_write("año", traceback.format_exc())
        # el año se busca en Internet a la vez que la búsqueda en Soulseek, para no frenar la cola de búsquedas
        hilo_anio = threading.Thread(target=_anio, daemon=True)
        hilo_anio.start()
        if CFG.get("subcarpetas_por_ano"):
            hilo_anio.join(20)   # la carpeta donde mirar si ya está bajado depende del año
        if auto_download and not t.get("final"):
            ex = existing_final(t)
            if ex:
                t["final"], t["status"] = ex, "descargado"
                t["final_path"] = os.path.join(out_dir(t), ex)
                return
        if not t["results"] or t["status"] in ("pendiente", "no encontrado") or (t["status"] == "error" and not t.get("tried")):
            do_search(t)
            save_state()
        hilo_anio.join(20)   # antes de descargar, para que la carpeta por año sea la buena
        if auto_download and t["results"] and not t.get("final"):
            t["tried"] = []
            t["intentos"] = 0
            queue_best(t)
    except (Preempted, SinConexion):
        raise
    except Exception as e:
        t["status"] = "error"
        t["error"] = str(e)[:300]
        log_write("excepcion", traceback.format_exc())
    finally:
        save_state()


def renombrar_archivo(b):
    """Renombra en su carpeta el archivo de una versión descargada (la extensión no cambia)."""
    t = find_track(int(b.get("id", -1)))
    r = next((x for x in (t or {}).get("results", []) if x["idx"] == int(b.get("idx", -1)) and x.get("downloaded")), None)
    if not r:
        return {"error": "No encuentro ese archivo descargado."}
    src = r.get("path")
    if not src or not os.path.isfile(src):
        cand = os.path.join(out_dir(t), r["downloaded"])
        src = cand if os.path.isfile(cand) else None
    if not src:
        return {"error": "El archivo ya no está en su carpeta (¿se movió o se borró?)."}
    ext = os.path.splitext(src)[1]
    nombre = (b.get("nombre") or "").strip()
    if nombre.lower().endswith(ext.lower()):
        nombre = nombre[:-len(ext)]
    nombre = safe_filename(nombre).strip(" .")
    if not nombre:
        return {"error": "Escribe un nombre."}
    dst = os.path.join(os.path.dirname(src), nombre + ext)
    if os.path.normcase(dst) == os.path.normcase(src):
        if dst != src:   # solo cambian mayúsculas/minúsculas (Windows): se pasa por un nombre temporal
            tmp = src + ".ren"
            os.rename(src, tmp)
            os.rename(tmp, dst)
        else:
            return {"ok": True, "nuevo": os.path.basename(dst)}
    elif os.path.exists(dst):
        return {"error": "Ya hay un archivo con ese nombre en la carpeta."}
    else:
        try:
            os.rename(src, dst)
        except OSError as e:
            return {"error": "No se pudo renombrar (¿se está reproduciendo o lo tiene abierto otro programa?): %s" % e.strerror}
    viejo = r["downloaded"]
    r["downloaded"], r["path"] = os.path.basename(dst), dst
    if t.get("final") == viejo:
        t["final"], t["final_path"] = os.path.basename(dst), dst
    save_state()
    return {"ok": True, "nuevo": os.path.basename(dst)}


def arreglar_nombres(tracks):
    """Archivos ya bajados que quedaron como «- Título.mp3» porque la lista no traía artista: se renombran
    con el artista deducido (etiquetas o nombre original) o, si no hay pistas, sin el guion inicial."""
    time.sleep(5)   # al arrancar, deja que termine de cargar todo
    cambios = 0
    for t in tracks:
        if t.get("artist", "").strip() or t.get("free"):
            continue
        for r in t.get("results", []):
            viejo = r.get("downloaded") or ""
            if not viejo.startswith("- "):
                continue
            path = version_path(t, r)
            if not path:
                continue
            art, tit = adivinar_artista(t, r, path)
            tn = dict(t, artist=art, title=tit) if art else t
            nuevo = final_name(tn, r, r.get("cat"), os.path.splitext(path)[1])
            dst = os.path.join(os.path.dirname(path), nuevo)
            if nuevo == viejo or os.path.exists(dst):
                continue
            try:
                os.rename(path, dst)
            except OSError:
                continue
            r["downloaded"], r["path"] = nuevo, dst
            if t.get("final") == viejo:
                t["final"], t["final_path"] = nuevo, dst
            log_write("renombrado", "%s -> %s" % (viejo, nuevo))
            cambios += 1
    if cambios:
        with LOCK:
            save_state()


def find_track(tid):
    if tid in QUITADAS:
        return None
    for x in STATE["tracks"] + STATE["libre"]:
        if x["id"] == tid:
            return x
    return None


PRIORITY = []   # búsquedas manuales: pasan delante de la cola normal


def worker():
    while True:
        prio = False
        if en_pausa() and not STATE["stop"]:
            STATE["cur_busq"] = ""
            time.sleep(1)
            update_busy()
            continue
        if PRIORITY:
            job, prio = PRIORITY.pop(0), True
        else:
            try:
                job = JOBS.get(timeout=0.5)
            except queue.Empty:
                job = None
        try:
            if job is not None:
                SEARCHING["v"] = True
                STATE["busy"] = True
                kind = job[0]
                if STATE["stop"]:
                    pass
                elif kind == "track":
                    _, tid, auto = job
                    t = find_track(tid)
                    if t:
                        try:
                            if t.get("free"):
                                try:
                                    do_search(t)
                                    if t["status"] == "encontrado":
                                        libre_descargar(t)
                                except (Preempted, SinConexion):
                                    raise
                                except Exception as e:
                                    t["status"], t["error"] = "error", str(e)[:300]
                            else:
                                process(t, auto)
                        except Preempted:
                            PRIORITY.append(job)   # se repite en cuanto acabe la búsqueda manual
                        except SinConexion:
                            PRIORITY.insert(0, job)   # Soulseek no responde: se repite al acabar la pausa
                elif kind == "manual":
                    _, tid, texto = job
                    t = find_track(tid)
                    if t:
                        try:
                            do_search_manual(t, texto)
                        except Exception as e:
                            t["status"], t["error"] = "error", str(e)[:300]
                        save_state()
                elif kind == "pick_group":
                    _, tid, vkey = job
                    t = find_track(tid)
                    if t:
                        t["tried_group"] = []
                        t["intentos_grupo"] = 0
                        queue_group(t, vkey)
                elif kind == "pick":
                    _, tid, ridx = job
                    t = find_track(tid)
                    if t:
                        r = next((x for x in t["results"] if x["idx"] == ridx), None)
                        if r:
                            t["status"] = "en cola"
                            PENDING.append((t, r, False))
            if STATE["stop"]:
                PENDING.clear()
                for t in WAITING:
                    t["status"], t["error"] = "error", "Espera en cola cancelada (pulsa ↻ para reintentar)."
                WAITING.clear()
        finally:
            if job is not None and not prio:
                JOBS.task_done()
            SEARCHING["v"] = bool(PRIORITY) or not JOBS.empty()
            if not SEARCHING["v"]:
                STATE["cur_busq"] = ""
            if kind_manual(job):
                STATE["cur_manual"] = ""
            update_busy()


SEARCHING = {"v": False}

# ----------------------------------------------------------------- búsquedas libres (pestaña Búsqueda manual)
# Van por su propio hilo y su propia cuenta (<usuario>_manual), sin esperar a las búsquedas de las listas:
# de una en una; al acabar cada búsqueda se manda a descargar su mejor versión (delante de la cola) y arranca la siguiente.
LIBRE_Q = queue.Queue()


def libre_usa_hilo():
    return bool(SESSION["manual"] and search_account("manual"))


def encolar_libre(t):
    t["status"], t["error"] = "en cola", ""
    STATE["stop"] = False
    if libre_usa_hilo():
        LIBRE_Q.put(t["id"])
    else:
        PRIORITY.append(("track", t["id"], False))   # sin cuenta propia: delante de las búsquedas de las listas
    update_busy()


def libre_descargar(t):
    """Tras buscar: descarga directa de la mejor versión cuyo nombre contiene todas las palabras buscadas."""
    if t.get("final") or not t.get("results"):
        return
    palabras = [w for w in norm(t["s_title"]).split() if len(w) > 1]
    pool = [r for r in t["results"] if all(w in norm(r["filename"]) for w in palabras)]
    if not pool:
        t["status"] = "encontrado"
        t["error"] = "Ningún archivo coincide con todas las palabras: elige una versión de la lista"
        return
    ids = {r["idx"] for r in pool}
    best = (best_original(dict(t, results=[x for x in pool if x.get("user") not in BAD_USERS]))
            or best_original(dict(t, results=pool)))
    if not best:
        t["status"] = "solo versiones"
        t["error"] = "No hay versión original; elige una de la lista"
        return
    # si esta fuente falla, los reintentos solo prueban archivos que coinciden con la búsqueda
    t["tried"] = [r["idx"] for r in t["results"] if r["idx"] not in ids] + [best["idx"]]
    t["intentos"] = 1
    t["status"] = "en cola"
    best["state"] = "en cola"
    PENDING.insert(0, (t, best, True))


def libre_worker():
    while True:
        tid = LIBRE_Q.get()
        try:
            t = find_track(tid)
            if not t or not t.get("free") or t["status"] != "en cola" or STATE["stop"]:
                continue
            while en_pausa() and not STATE["stop"]:
                time.sleep(1)
            MANUAL_RUN["n"] += 1
            update_busy()
            try:
                with MANUAL_LOCK:
                    try:
                        do_search(t, rol="manual")
                        if t["status"] == "encontrado":
                            libre_descargar(t)
                    except SinConexion:
                        LIBRE_Q.put(tid)   # se repite al acabar la pausa
                        t["status"] = "en cola"
                    except Exception as e:
                        t["status"], t["error"] = "error", str(e)[:300]
            finally:
                MANUAL_RUN["n"] -= 1
                STATE["cur_manual"] = ""
                save_state()
                update_busy()
        finally:
            LIBRE_Q.task_done()


threading.Thread(target=libre_worker, daemon=True).start()
MANUAL_RUN = {"n": 0}
BATCH = {"running": False}


def cuentas_info():
    user, _ = conf_credentials()
    if not user:
        return {}
    return {"busca": user[:24] + "_busca" if SESSION["dual"] else "", "cola": user[:24] + "_cola" if SESSION["cola"] else "",
            "manual": user[:24] + "_manual" if SESSION["manual"] else "",
            "aviso": SESSION["aviso"], "esperando": len(WAITING) + (1 if CURRENT_PROC.get("c") else 0)}


def kind_manual(job):
    return bool(job) and job[0] == "manual"


def estado_actual():
    if en_pausa():
        return "⏸ " + pausa_texto()
    partes = [x for x in (STATE.get("cur_desc"), STATE.get("cur_busq"), STATE.get("cur_manual")) if x]
    return " · ".join(partes) or STATE.get("current", "")


def update_busy():
    activo = (en_pausa() and (bool(PRIORITY) or not JOBS.empty() or bool(PENDING))) or MANUAL_RUN["n"] > 0 or SEARCHING["v"] or bool(PENDING) or BATCH["running"] or bool(PRIORITY) or not JOBS.empty()
    if activo:
        STATE["busy"] = True
    elif STATE["busy"]:
        STATE["busy"] = False
        STATE["current"] = STATE["cur_busq"] = STATE["cur_desc"] = STATE["cur_manual"] = ""
        STATE["stop"] = False


def waiter():
    """Con la cuenta <usuario>_cola se espera turno en las colas llenas sin frenar búsquedas ni descargas."""
    while True:
        try:
            due = [t for t in WAITING if t.get("espera", {}).get("proximo", 0) <= time.time()
                   and t["status"] == "esperando cola"][:CFG.get("descargas_simultaneas", 3)] if SESSION["cola"] else []
            if due and not STATE["stop"] and not en_pausa():
                batch = []
                for t in due:
                    WAITING.remove(t)
                    r = next((x for x in t["results"] if x["idx"] == t["espera"]["idx"]), None)
                    if r:
                        batch.append((t, r, "espera"))
                run_batch(batch, ["--max-stale-time", str(WAIT_STALE_MS), "--max-retries", "3"], rol="cola")
            else:
                time.sleep(1)
        except Exception:
            log_write("excepcion espera", traceback.format_exc())
            time.sleep(2)


def downloader():
    """Descargas en paralelo a las búsquedas: en cuanto hay un tema elegido, se pone a bajar (hasta N a la vez).
    Lo que se encuentre mientras tanto entra en el siguiente lote."""
    while True:
        try:
            if STATE["stop"]:
                PENDING.clear()
                time.sleep(0.3)
                continue
            if en_pausa():
                time.sleep(1)
                continue
            if PENDING and (SESSION["dual"] or not SEARCHING["v"] or len(PENDING) >= CFG.get("descargas_simultaneas", 3)
                            or any(a is not True for _, _, a in PENDING)):
                # con una sola cuenta se agrupan como antes (buscar y bajar se turnan); con dos, se lanza ya
                if SESSION["dual"] and SEARCHING["v"] and len(PENDING) < CFG.get("descargas_simultaneas", 3):
                    time.sleep(0.5)   # un instante por si llega otro tema y bajan juntos
                BATCH["running"] = True
                STATE["busy"] = True
                try:
                    run_batch()
                finally:
                    BATCH["running"] = False
                    STATE["cur_desc"] = ""
            elif WAITING and not SESSION["cola"] and not PENDING and not SEARCHING["v"]:
                due = [t for t in WAITING if t.get("espera", {}).get("proximo", 0) <= time.time()
                       and t["status"] == "esperando cola"][:CFG.get("descargas_simultaneas", 3)]
                if due:
                    batch = []
                    for t in due:
                        WAITING.remove(t)
                        r = next((x for x in t["results"] if x["idx"] == t["espera"]["idx"]), None)
                        if r:
                            batch.append((t, r, "espera"))
                    BATCH["running"] = True
                    STATE["busy"] = True
                    try:
                        run_batch(batch, ["--max-stale-time", str(WAIT_STALE_MS), "--max-retries", "3"])
                    finally:
                        BATCH["running"] = False
                        STATE["cur_desc"] = ""
                else:
                    time.sleep(0.5)
            else:
                time.sleep(0.3)
        except Exception:
            log_write("excepcion descargas", traceback.format_exc())
            BATCH["running"] = False
            time.sleep(1)
        update_busy()


threading.Thread(target=worker, daemon=True).start()
threading.Thread(target=downloader, daemon=True).start()
threading.Thread(target=waiter, daemon=True).start()


# ----------------------------------------------------------------- importar listas (Spotify, texto, CSV)

def clean_import_title(title):
    """'Like I Like It - Extended Mix' -> 'Like I Like It (Extended Mix)'; quita 'Remastered 2011' y similares."""
    t = re.sub(r"\s*[\[(]explicit[\])]", "", title.strip(), flags=re.I)
    t = re.sub(r"\s*[-–]\s*(\d{4}\s+)?remaster(ed)?(\s+\d{4})?(\s+version)?\s*$", "", t, flags=re.I)
    t = re.sub(r"\s*\((\d{4}\s+)?remaster(ed)?[^)]*\)", "", t, flags=re.I)
    m = re.match(r"^(.*?)\s+[-–]\s+(.*(mix|remix|edit|rework|version|dub|vip|bootleg|flip|live|acoustic|radio).*)$", t, re.I)
    if m:
        t = "%s (%s)" % (m.group(1).strip(), m.group(2).strip())
    return t


# ----------------------------------------------------------------- importar PDF de playlists


CAMELOT_TAIL = re.compile(r"(\s*-\s*\d{1,2}[ab])?(\s*-\s*\d{2,3}(\.\d)?)?\s*$", re.I)


def smart_title(s):
    """Pone en mayúscula la primera letra de cada palabra si todo viene en minúsculas."""
    if s != s.lower():
        return s
    small = {"feat.", "ft.", "feat", "ft", "vs", "vs.", "x", "y", "de", "la", "el", "del", "and", "of", "the", "a"}
    out = []
    for i, w in enumerate(s.split(" ")):
        if i and w in small:
            out.append(w)
        else:
            out.append(re.sub(r"^([(\[\"'¡¿]*)(\w)", lambda m: m.group(1) + m.group(2).upper(), w, count=1))
    return " ".join(out)


def clean_entry(s):
    """Limpia una entrada de playlist de DJ (nombres de archivo, BPM, tonos, webs...)."""
    s = s.replace(" ", " ").strip()
    if "%" in s:
        for _ in range(3):
            s2 = urllib.parse.unquote(s)
            if s2 == s:
                break
            s = s2
        s = re.sub(r"%\w*", "", s)
    s = re.sub(r"\.(mp3|flac|wav|aiff?|m4a)$", "", s, flags=re.I)
    if s.count("-") >= 3 and " " not in s.strip():             # nombre de archivo con guiones
        s = s.replace("---", " - ").replace("_", " ").replace("-", " ")
    s = s.replace("_", " ")
    s = re.sub(r"\[[^\]]*(\.com|\.net|quality|music|www|found)[^\]]*\]?", "", s, flags=re.I)   # webs / pools
    s = re.sub(r"\[[^\]]*$", "", s)                               # corchete sin cerrar
    s = re.sub(r"\(\s*\d{2,3}(\.\d)?\s*\)", "", s)               # (125) (130.4) → BPM
    s = re.sub(r"\(\s*\d{3}\s*kbps\s*\)", "", s, flags=re.I)
    s = re.sub(r"\([^)]*(www\.|https?:|\.com|\.net|\.es)[^)]*\)", "", s, flags=re.I)
    s = re.sub(r"\b\d{2,3}\s*bpm\b", "", s, flags=re.I)
    s = CAMELOT_TAIL.sub("", s) if re.search(r"-\s*\d{1,2}[ab]\b", s, re.I) else s
    s = re.sub(r"^\d{1,3}\.\s+", "", s)                           # "01. Artista - ..."
    s = re.sub(r"^0\d\s+(?=\D)", "", s)                          # "03 Beyonce - ..."
    s = s.replace("#", " ")
    parts = []
    for p in re.split(r"\s+-\s+", s):
        p = p.strip()
        if "---" in p or (p.count("-") >= 2 and " " not in p):   # «artista---titulo-(remix)» de un nombre de archivo
            parts += [x.replace("-", " ").strip() for x in p.split("---") if x.strip("- ")]
        elif p:
            parts.append(p)
    if len(parts) >= 3 and re.fullmatch(r"\d{1,3}", parts[0]):    # "12 - Artista - Título"
        parts = parts[1:]
    s = " - ".join(parts)
    s = s.replace(";", ", ")
    s = re.sub(r"(?<=\w)/(?=\w)", ", ", s) if " - " not in s else s
    s = re.sub(r"\s+\)", ")", re.sub(r"\(\s+", "(", s))
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"\s{2,}", " ", s).strip(" -")
    return s


def split_entry(s):
    s = clean_entry(s)
    if " - " in s:
        a, t = s.split(" - ", 1)
    else:
        a, t = "", s
    return smart_title(a.strip()), smart_title(t.strip())


def parse_pdf(data):
    """Devuelve [{"nombre": "Carpeta/Playlist", "pistas": [(artista, título)]}].
    Entiende las guías de playlists exportadas de Traktor/Rekordbox (cabecera «PLAYLIST n / N PISTAS» y filas
    numeradas con BPM y duración). Para cualquier otro PDF, toma las líneas «Artista - Título»."""
    try:
        import pypdf
    except ImportError:
        if FROZEN:
            raise
        # Versión de código sin pypdf: se instala sola la primera vez
        subprocess.run([sys.executable, "-m", "pip", "install", "--user", "pypdf"], capture_output=True, timeout=300,
                       creationflags=0x08000000 if os.name == "nt" else 0)
        import site, importlib
        importlib.invalidate_caches()
        if site.getusersitepackages() not in sys.path:
            sys.path.append(site.getusersitepackages())
        import pypdf
    reader = pypdf.PdfReader(io.BytesIO(data))
    items = []   # (texto, negrita, tamaño)
    for page in reader.pages:
        def visit(text, cm, tm, fd, fs):
            t = text.strip()
            if t:
                font = (fd or {}).get("/BaseFont", "") if hasattr(fd, "get") else ""
                size = fs * (tm[0] or 1)
                items.append((t, "Bold" in str(font), round(size, 1)))
        page.extract_text(visitor_text=visit)
        items.append(("\f", False, 0))
    playlists = []
    cur = None
    i = 0
    n = len(items)
    hdr = re.compile(r"^PLAYLIST\s+\d+\s*/\s*(\d+)\s+PISTAS", re.I)
    while i < n:
        t, bold, size = items[i]
        if i + 1 < n and hdr.match(items[i + 1][0]) and bold:
            cur = {"nombre": t.strip(), "pistas": [], "esperadas": int(hdr.match(items[i + 1][0]).group(1))}
            playlists.append(cur)
            i += 2
            continue
        if cur is not None and bold and re.fullmatch(r"\d{1,4}", t):
            # fila: número · textos normales · BPM (negrita) · duración
            j = i + 1
            texts = []
            while j < n and not items[j][1] and items[j][0] != "\f":
                texts.append(items[j])
                j += 1
            if j < n and items[j][1] and re.fullmatch(r"(\d{2,3}(\.\d+)?|—|-)", items[j][0]) and texts:
                k = j + 1
                if k < n and re.fullmatch(r"(\d{1,2}:\d{2}(:\d{2})?|—|-)", items[k][0]):
                    k += 1
                sizes = sorted({s for _, _, s in texts})
                if len(sizes) > 1 and len(texts) >= 2:      # artista (letra pequeña) + título
                    small = sizes[0]
                    artist = " ".join(x for x, _, s in texts if s == small)
                    title = " ".join(x for x, _, s in texts if s != small)
                    a, tt = smart_title(clean_entry(artist)), smart_title(clean_entry(title))
                    # El título trae su propio «Artista - Título» (p. ej. carpeta «Los 90» como artista)
                    if " - " in tt or (" / " in tt and re.search(r"\d|^(va|varios|various)$", a.lower())):
                        a, tt = split_entry(tt.replace(" / ", " - ", 1))
                else:
                    a, tt = split_entry(" ".join(x for x, _, _ in texts))
                if tt:
                    cur["pistas"].append((a, tt))
                i = k
                continue
        i += 1
    if not playlists:      # PDF genérico
        text = "\n".join(p.extract_text() or "" for p in reader.pages)
        pistas = []
        for line in text.splitlines():
            line = re.sub(r"^\s*\d{1,3}[.)]?\s+", "", line).strip()
            if " - " in line and 3 < len(line) < 200:
                a, t = split_entry(line)
                if t:
                    pistas.append((a, t))
        if pistas:
            playlists.append({"nombre": "PDF importado", "pistas": pistas, "esperadas": len(pistas)})
    return playlists


PDF_CACHE = {}


def year_from_name(name):
    m = re.search(r"(19[5-9]\d|20[0-4]\d)", name)
    return m.group(1) if m else ""


def pdf_create_lists(token, indices, anadir):
    """Escribe un CSV por playlist elegida (con su carpeta) y, si se pide, las añade a descargas."""
    data = PDF_CACHE.get(token)
    if not data:
        raise ValueError("El PDF ya no está en memoria; vuelve a cargarlo.")
    hechos = []
    for i in indices:
        pl = data[int(i)]
        carpeta = "/".join(safe_filename(p.strip()) for p in pl["nombre"].split("/") if p.strip()) or "PDF importado"
        fname = safe_filename(carpeta.replace("/", " - "))[:120] + ".csv"
        year = year_from_name(pl["nombre"])
        with open(os.path.join(LISTS_DIR, fname), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["Year", "Artist", "Title", "Folder"])
            for a, t in pl["pistas"]:
                w.writerow([year, a, t, carpeta])
        hechos.append(fname)
    if anadir:
        for fname in hechos:
            load_list(fname)
        if not CFG.get("carpeta_por_lista"):
            CFG["carpeta_por_lista"] = True
            save_config()
    return hechos


def write_list_csv(nombre, rows):
    """rows: lista de dicts con year, artist, title, genre. Devuelve el nombre del archivo creado."""
    base = safe_filename(nombre) or "lista"
    fname = base + ".csv"
    n = 2
    while os.path.exists(os.path.join(LISTS_DIR, fname)):
        fname = "%s (%d).csv" % (base, n)
        n += 1
    with open(os.path.join(LISTS_DIR, fname), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Year", "Artist", "Title", "Genre"])
        for r in rows:
            w.writerow([r.get("year", ""), r.get("artist", ""), r.get("title", ""), r.get("genre", "")])
    return fname


def http_json(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def spotify_import(url, nombre=""):
    cid, sec = CFG.get("spotify_id", "").strip(), CFG.get("spotify_secret", "").strip()
    if not cid or not sec:
        raise ValueError("Falta configurar la clave de Spotify (botón ⚙ Spotify).")
    m = re.search(r"(playlist|album)[/:]([A-Za-z0-9]+)", url)
    if not m:
        raise ValueError("No reconozco el enlace. Usa un enlace de playlist o álbum de open.spotify.com")
    kind, sid = m.group(1), m.group(2)
    auth = base64.b64encode(("%s:%s" % (cid, sec)).encode()).decode()
    try:
        tok = http_json("https://accounts.spotify.com/api/token", data=b"grant_type=client_credentials",
                        headers={"Authorization": "Basic " + auth, "Content-Type": "application/x-www-form-urlencoded"})["access_token"]
    except urllib.error.HTTPError as e:
        raise ValueError("Spotify rechazó la clave (%s). Revisa Client ID y Client Secret." % e.code)
    H = {"Authorization": "Bearer " + tok}
    rows = []
    try:
        if kind == "playlist":
            info = http_json("https://api.spotify.com/v1/playlists/%s?fields=name" % sid, headers=H)
            title = info.get("name") or "Spotify"
            nxt = "https://api.spotify.com/v1/playlists/%s/tracks?limit=100&fields=next,items(track(name,artists(name),album(release_date)))" % sid
            while nxt:
                page = http_json(nxt, headers=H)
                for it in page.get("items", []):
                    tr = it.get("track") or {}
                    if not tr.get("name"):
                        continue
                    rows.append({"artist": ", ".join(a["name"] for a in tr.get("artists", []) if a.get("name")),
                                 "title": clean_import_title(tr["name"]),
                                 "year": ((tr.get("album") or {}).get("release_date") or "")[:4]})
                nxt = page.get("next")
        else:
            info = http_json("https://api.spotify.com/v1/albums/%s" % sid, headers=H)
            title = "%s - %s" % (", ".join(a["name"] for a in info.get("artists", [])), info.get("name"))
            year = (info.get("release_date") or "")[:4]
            nxt = "https://api.spotify.com/v1/albums/%s/tracks?limit=50" % sid
            while nxt:
                page = http_json(nxt, headers=H)
                for tr in page.get("items", []):
                    rows.append({"artist": ", ".join(a["name"] for a in tr.get("artists", [])),
                                 "title": clean_import_title(tr["name"]), "year": year})
                nxt = page.get("next")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise ValueError("Spotify no deja leer esa lista (404). Las listas creadas por Spotify (Top 50, Descubrimiento semanal...) "
                             "no se pueden leer con la API; copia la lista a una playlist tuya y usa ese enlace.")
        raise ValueError("Error de Spotify %s" % e.code)
    if not rows:
        raise ValueError("La lista está vacía o es privada.")
    return write_list_csv(nombre or title, rows), len(rows)


# ----------------------------------------------------------------- importar playlist de YouTube (sin clave)
# Se lee la página pública de la lista (ytInitialData) y el resto en bloques de 100 con la API interna de la web.
_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF\u2190-\u21FF\u2700-\u27BF\uFE0F\u200D\u20E3]+")
_YT_BASURA = re.compile(r"\s*[\(\[][^\)\]]*\b(official|oficial|video|v[ií]deo|videoclip|audio|lyrics?|letra|visuali[sz]er|hd|hq|4k|"
                        r"full version|clip|en directo|live session)\b[^\)\]]*[\)\]]", re.I)
_ANIO = r"(?:19[5-9]\d|20[0-3]\d)"


def yt_tema(raw, canal=""):
    """'Southside Spinners 💛 Luvstruck (Breakbeat Remix) 2001 @canal' -> ('Southside Spinners', 'Luvstruck (Breakbeat Remix)', '2001')"""
    s = re.sub(r"@[\w.\-]+", " ", raw)
    s = _YT_BASURA.sub(" ", s)
    s = re.sub(r"\s*[-|]?\s*\b(official (music )?video|video ?oficial|videoclip oficial|audio oficial|lyric video)\b\s*$", "", s, flags=re.I)
    anio = ""
    m = re.search(r"[\(\[]\s*(" + _ANIO + r")\s*[\)\]]", s)
    if m:
        anio, s = m.group(1), s[:m.start()] + " " + s[m.end():]
    else:
        m = re.search(r"\s(" + _ANIO + r")\s*\)", s)                       # (Breakbeat Remix 2000)
        if m:
            anio, s = m.group(1), s[:m.start()] + ")" + s[m.end():]
        else:
            m = re.search(r"\)\s*(" + _ANIO + r")\b", s) or re.search(r"\s(" + _ANIO + r")\s*$", s)   # (Remix) 2001 · … 2001
            if m:
                anio, s = m.group(1), s[:m.start(1)] + s[m.end(1):]
    artista, titulo = "", s
    m = re.match(r"^(.+?)\s+[-–—]\s+(.+)$", s)
    if m:
        artista, titulo = m.group(1), _EMOJI.split(m.group(2))[0]
    else:
        partes = [p.strip() for p in _EMOJI.split(s) if p.strip()]
        if len(partes) >= 2:
            artista, titulo = partes[0], partes[1]
        elif canal.endswith(" - Topic"):
            artista, titulo = canal[:-8], s
        elif re.search(r"VEVO$", canal):
            artista, titulo = re.sub(r"\s*VEVO$", "", canal), s
    limpia = lambda x: re.sub(r"\s+", " ", _EMOJI.sub(" ", x)).strip(" -–—|·:")
    artista, titulo = limpia(artista), limpia(titulo)
    titulo = re.sub(r"\(\s*\)", "", titulo).strip()
    return artista, clean_import_title(titulo), anio


def _yt_buscar(o, clave, acc):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == clave:
                acc.append(v)
            else:
                _yt_buscar(v, clave, acc)
    elif isinstance(o, list):
        for v in o:
            _yt_buscar(v, clave, acc)
    return acc


def _yt_token(o):
    for c in _yt_buscar(o, "continuationCommand", []):
        if isinstance(c, dict) and isinstance(c.get("token"), str):
            return c["token"]
        t = _yt_token(c)
        if t:
            return t
    return None


def _yt_items(d):
    out = []
    for x in _yt_buscar(d, "lockupViewModel", []):
        try:
            m = x["metadata"]["lockupMetadataViewModel"]
            filas = (m.get("metadata", {}).get("contentMetadataViewModel", {}) or {}).get("metadataRows") or [{}]
            canal = ((filas[0].get("metadataParts") or [{}])[0].get("text") or {}).get("content", "")
            out.append((m["title"]["content"], canal))
        except Exception:
            continue
    for x in _yt_buscar(d, "playlistVideoRenderer", []) + _yt_buscar(d, "playlistPanelVideoRenderer", []):   # formato antiguo y mixes
        try:
            t = x["title"].get("simpleText") or "".join(r["text"] for r in x["title"]["runs"])
            c = "".join(r["text"] for r in (x.get("shortBylineText") or x.get("longBylineText") or {}).get("runs", []))
            out.append((t, c))
        except Exception:
            continue
    return out


def youtube_import(url, nombre=""):
    m = re.search(r"[?&]list=([A-Za-z0-9_\-]+)", url or "")
    if not m:
        raise ValueError("No veo la lista en ese enlace. Pega el enlace de una lista de YouTube (que lleve «list=…»).")
    lid = m.group(1)
    UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
          "Accept-Language": "es-ES,es;q=0.9,en;q=0.8", "Cookie": "SOCS=CAI; CONSENT=YES+1"}
    mix = lid.startswith("RD")   # los mixes automáticos no tienen página de lista: se leen desde el vídeo
    v = re.search(r"[?&]v=([A-Za-z0-9_\-]{6,})", url)
    pagina = ("https://www.youtube.com/watch?v=%s&list=%s&hl=es" % (v.group(1), lid)) if mix and v else \
             "https://www.youtube.com/playlist?list=%s&hl=es" % lid
    with urllib.request.urlopen(urllib.request.Request(pagina, headers=UA), timeout=30) as r:
        html = r.read().decode("utf-8", "replace")
    m = re.search(r"var ytInitialData\s*=\s*(\{.*?\});\s*</script>", html, re.S) or re.search(r"ytInitialData\"\]\s*=\s*(\{.*?\});", html, re.S)
    if not m:
        raise ValueError("YouTube no ha devuelto la lista (¿es privada?). Prueba a abrirla en el navegador.")
    d = json.loads(m.group(1))
    titulo = ""
    for k in ("playlistMetadataRenderer",):
        for x in _yt_buscar(d, k, []):
            titulo = x.get("title") or titulo
    if not titulo:
        mt = re.search(r"<title>(.*?)(?: - YouTube)?</title>", html, re.S)
        titulo = mt.group(1).strip() if mt else "YouTube"
    cver = (re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', html) or [None, "2.20250101.00.00"])[1]
    vistos = _yt_items(d)
    tok, paginas = (None if mix else _yt_token(d)), 0
    while tok and paginas < 60:   # hasta ~6000 vídeos
        paginas += 1
        body = json.dumps({"context": {"client": {"clientName": "WEB", "clientVersion": cver, "hl": "es", "gl": "ES"}}, "continuation": tok}).encode()
        d = http_json("https://www.youtube.com/youtubei/v1/browse?prettyPrint=false", data=body,
                      headers=dict(UA, **{"Content-Type": "application/json", "Origin": "https://www.youtube.com",
                                         "X-YouTube-Client-Name": "1", "X-YouTube-Client-Version": cver}))
        nuevos = _yt_items(d)
        if not nuevos:
            break
        vistos += nuevos
        tok = _yt_token(d)
    rows, repes = [], set()
    for raw, canal in vistos:
        if raw.strip().lower() in ("[vídeo eliminado]", "[deleted video]", "[vídeo privado]", "[private video]"):
            continue
        art, tit, anio = yt_tema(html_unescape(raw), canal)
        k = (norm(art), norm(tit))
        if not tit or k in repes:
            continue
        repes.add(k)
        rows.append({"artist": art, "title": tit, "year": anio})
    if not rows:
        raise ValueError("La lista está vacía o es privada.")
    return write_list_csv(nombre or html_unescape(titulo), rows), len(rows)


def html_unescape(s):
    import html as _h
    return _h.unescape(s or "")


def text_import(texto, nombre):
    """Acepta CSV (Exportify, TuneMyMusic, Soundiiz...) o líneas 'Artista - Título' / 'Título<TAB>Artista'."""
    texto = texto.replace("\r\n", "\n").strip()
    rows = []
    first = texto.split("\n", 1)[0].lower()
    if any(k in first for k in ("artist", "artista")) and any(k in first for k in ("title", "track", "título", "titulo", "tema", "name", "canción", "cancion")):
        delim = ";" if first.count(";") > first.count(",") else ("\t" if "\t" in first else ",")
        import io
        rd = csv.DictReader(io.StringIO(texto), delimiter=delim)
        cols = {c.lower().strip(): c for c in (rd.fieldnames or [])}
        def col(*cands):
            for c in cols:
                if any(c == x or c.startswith(x) for x in cands):
                    return cols[c]
        ca = col("artist name", "artist", "artista", "artists")
        ct = col("track name", "title", "título", "titulo", "tema", "song", "canción", "cancion", "name", "track")
        cy = col("release date", "album release date", "year", "año")
        for r in rd:
            a = (r.get(ca) or "").replace(";", ",").strip()
            t = (r.get(ct) or "").strip()
            if t:
                rows.append({"artist": a, "title": clean_import_title(t), "year": (r.get(cy) or "")[:4] if cy else ""})
    else:
        for ln in texto.split("\n"):
            ln = re.sub(r"^\s*\d+[.)\-\s]+", "", ln).strip()   # quita numeración "1. " "01 - "
            if not ln:
                continue
            if "\t" in ln:
                p = [x.strip() for x in ln.split("\t") if x.strip()]
                if len(p) >= 2:
                    rows.append({"title": clean_import_title(p[0]), "artist": p[1]})
                continue
            m = re.match(r"^(.+?)\s+[-–—]\s+(.+)$", ln)
            if m:
                rows.append({"artist": m.group(1).strip(), "title": clean_import_title(m.group(2).strip())})
            else:
                rows.append({"artist": "", "title": ln})
    if not rows:
        raise ValueError("No he encontrado temas en el texto.")
    return write_list_csv(nombre or ("Lista importada " + time.strftime("%Y-%m-%d %H%M")), rows), len(rows)


# ----------------------------------------------------------------- análisis de BPM / tono y etiquetas

ANALYSIS_Q = queue.Queue()
ANALYSIS = {"ok": None, "error": "", "current": ""}
KS_MAJOR = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
KS_MINOR = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]
NOTES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
CAMELOT_MAJ = {"C": "8B", "G": "9B", "D": "10B", "A": "11B", "E": "12B", "B": "1B", "F#": "2B", "C#": "3B",
               "Ab": "4B", "Eb": "5B", "Bb": "6B", "F": "7B"}
CAMELOT_MIN = {"A": "8A", "E": "9A", "B": "10A", "F#": "11A", "C#": "12A", "Ab": "1A", "Eb": "2A", "Bb": "3A",
               "F": "4A", "C": "5A", "G": "6A", "D": "7A"}


def analysis_libs():
    if ANALYSIS["ok"] is None:
        try:
            import numpy, librosa, mutagen  # noqa
            ANALYSIS["ok"] = True
        except Exception as e:
            ANALYSIS["ok"] = False
            ANALYSIS["error"] = ("No se pudo cargar el análisis de audio: %s" % e) if FROZEN else \
                ("Falta instalar librosa/mutagen: pip install -r requirements.txt (%s)" % e)
    return ANALYSIS["ok"]


def track_path(t):
    path = t.get("final_path")
    if path and os.path.exists(path):
        return path
    if t.get("final"):
        cand = os.path.join(out_dir(t), t["final"])
        if os.path.exists(cand):
            return cand
        for root, _, fs in os.walk(CFG["carpeta_descargas"]):
            if t["final"] in fs:
                return os.path.join(root, t["final"])
    return None


def analyze_audio(path):
    """BPM (pulso) y tonalidad (Krumhansl) a partir de ~90 s del centro del tema."""
    import numpy as np, librosa
    try:
        dur = librosa.get_duration(path=path)
    except Exception:
        dur = 0
    offset = max(0.0, dur / 2 - 45) if dur > 120 else 0.0
    y, sr = librosa.load(path, sr=22050, mono=True, offset=offset, duration=90)
    if y.size < sr * 5:
        raise ValueError("audio demasiado corto")
    # --- BPM
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    tempo = librosa.feature.tempo(onset_envelope=onset, sr=sr, aggregate=None)
    bpm = float(np.median(tempo)) if np.size(tempo) else 0.0
    try:   # afina con la regresión de los tiempos de cada pulso (más preciso que la rejilla de tempo)
        _, beats = librosa.beat.beat_track(onset_envelope=onset, sr=sr, start_bpm=bpm or 120, units="time")
        if len(beats) > 16:
            slope = np.polyfit(np.arange(len(beats)), beats, 1)[0]
            fine = 60.0 / slope if slope > 0 else 0
            if fine and abs(fine - bpm) / bpm < 0.06:
                bpm = fine
    except Exception:
        pass
    lo, hi = CFG.get("bpm_min", 85), CFG.get("bpm_max", 175)
    while bpm and bpm < lo:
        bpm *= 2
    while bpm and bpm > hi:
        bpm /= 2
    # --- tono
    y_h = librosa.effects.harmonic(y)
    chroma = librosa.feature.chroma_cqt(y=y_h, sr=sr).mean(axis=1)
    best = None
    for i in range(12):
        rot = np.roll(chroma, -i)
        for mode, prof in (("maj", KS_MAJOR), ("min", KS_MINOR)):
            c = float(np.corrcoef(rot, prof)[0, 1])
            if best is None or c > best[0]:
                best = (c, NOTES[i], mode)
    _, note, mode = best
    musical = note + ("m" if mode == "min" else "")
    camelot = (CAMELOT_MIN if mode == "min" else CAMELOT_MAJ).get(note, "")
    return {"bpm": round(float(bpm), 1), "key": musical, "camelot": camelot, "duration": int(round(dur))}


def file_bitrate(path):
    try:
        import mutagen
        f = mutagen.File(path)
        br = getattr(f.info, "bitrate", 0) or 0
        if not br and hasattr(f.info, "bits_per_sample") and hasattr(f.info, "sample_rate"):
            br = f.info.bits_per_sample * f.info.sample_rate * getattr(f.info, "channels", 2)
        return int(round(br / 1000)) if br else None
    except Exception:
        return None


def write_tags(path, bpm=None, key=None, rating=None, comment=None, year=None):
    """Escribe BPM, tono, valoración (estrellas) y comentario en las etiquetas del archivo."""
    import mutagen
    ext = os.path.splitext(path)[1].lower()
    if ext == ".mp3":
        from mutagen.id3 import ID3, TBPM, TKEY, POPM, COMM, ID3NoHeaderError
        try:
            tags = ID3(path)
        except ID3NoHeaderError:
            tags = ID3()
        if bpm:
            tags.setall("TBPM", [TBPM(encoding=3, text=str(int(round(bpm))))])
        if key:
            tags.setall("TKEY", [TKEY(encoding=3, text=key)])
        if rating is not None:
            wmp = {0: 0, 1: 1, 2: 64, 3: 128, 4: 196, 5: 255}[int(rating)]
            tags.delall("POPM")
            if rating:
                tags.add(POPM(email="Windows Media Player 9 Series", rating=wmp, count=0))
        if comment:
            tags.setall("COMM", [COMM(encoding=3, lang="spa", desc="", text=comment)])
        if year and not tags.getall("TDRC") and not tags.getall("TYER"):
            from mutagen.id3 import TDRC
            tags.add(TDRC(encoding=3, text=str(year)))
        tags.save(path, v2_version=3)
    elif ext in (".flac", ".ogg", ".opus"):
        f = mutagen.File(path)
        if f.tags is None:
            f.add_tags()
        if bpm:
            f["BPM"] = str(int(round(bpm)))
        if key:
            f["INITIALKEY"] = key
        if rating is not None:
            f["RATING"] = str(int(rating) * 20)
        if comment:
            f["COMMENT"] = comment
        if year and not f.get("DATE"):
            f["DATE"] = str(year)
        f.save()
    elif ext in (".m4a", ".mp4", ".aac"):
        from mutagen.mp4 import MP4
        f = MP4(path)
        if bpm:
            f["tmpo"] = [int(round(bpm))]
        if key:
            f["----:com.apple.iTunes:initialkey"] = [key.encode("utf-8")]
        if rating is not None:
            f["----:com.apple.iTunes:RATING"] = [str(int(rating) * 20).encode()]
        if comment:
            f["\xa9cmt"] = [comment]
        if year and not f.get("\xa9day"):
            f["\xa9day"] = [str(year)]
        f.save()
    elif ext in (".wav", ".aiff", ".aif"):
        f = mutagen.File(path)
        if f is None:
            return
        if f.tags is None:
            f.add_tags()
        from mutagen.id3 import TBPM, TKEY, POPM, COMM
        if bpm:
            f.tags.setall("TBPM", [TBPM(encoding=3, text=str(int(round(bpm))))])
        if key:
            f.tags.setall("TKEY", [TKEY(encoding=3, text=key)])
        if rating is not None:
            f.tags.delall("POPM")
            if rating:
                f.tags.add(POPM(email="Windows Media Player 9 Series", rating={1: 1, 2: 64, 3: 128, 4: 196, 5: 255}[int(rating)], count=0))
        if comment:
            f.tags.setall("COMM", [COMM(encoding=3, lang="spa", desc="", text=comment)])
        if year and not f.tags.getall("TDRC"):
            from mutagen.id3 import TDRC
            f.tags.add(TDRC(encoding=3, text=str(year)))
        f.save()


def version_path(t, r):
    """Ruta en disco de una versión descargada (aunque el estado guarde una ruta antigua)."""
    p = r.get("path")
    if p and os.path.isfile(p):
        return p
    cand = os.path.join(out_dir(t), r.get("downloaded") or "")
    return cand if r.get("downloaded") and os.path.isfile(cand) else None


def analizar_version(tid, idx):
    """BPM y tono de una versión extra (no la principal del tema): se guardan en esa versión y en sus etiquetas."""
    t = find_track(tid)
    r = next((x for x in (t or {}).get("results", []) if x["idx"] == idx and x.get("downloaded")), None)
    if not r or not CFG.get("analizar_bpm_tono", True) or not analysis_libs():
        return
    path = version_path(t, r)
    if not path:
        return
    ANALYSIS["current"] = r["downloaded"]
    r["analisis"] = "analizando"
    try:
        res = analyze_audio(path)
        br = file_bitrate(path)
        keytxt = res["camelot"] if CFG.get("formato_tono", "camelot") == "camelot" and res["camelot"] else res["key"]
        comment = " · ".join(x for x in ["%s BPM" % int(round(res["bpm"])) if res["bpm"] else "",
                                         "%s (%s)" % (res["camelot"], res["key"]), "%s kbps" % br if br else ""] if x)
        write_tags(path, bpm=res["bpm"], key=keytxt, comment=comment, year=t.get("year") or None)
        r.update({"bpm": res["bpm"], "key": res["key"], "camelot": res["camelot"], "kbps": br, "analisis": "ok"})
    except Exception as e:
        r["analisis"] = "error"
        r["analisis_error"] = str(e)[:200]
        log_write("analisis", traceback.format_exc())
    save_state()


def analysis_worker():
    while True:
        item = ANALYSIS_Q.get()
        try:
            if isinstance(item, tuple):
                analizar_version(*item)
                continue
            tid = item
            t = find_track(tid)
            if not t or not CFG.get("analizar_bpm_tono", True) or not analysis_libs():
                continue
            path = track_path(t)
            if not path:
                continue
            ANALYSIS["current"] = t.get("final", "")
            t["analisis"] = "analizando"
            try:
                res = analyze_audio(path)
                br = file_bitrate(path)
                keytxt = res["camelot"] if CFG.get("formato_tono", "camelot") == "camelot" and res["camelot"] else res["key"]
                comment = " · ".join(x for x in ["%s BPM" % int(round(res["bpm"])) if res["bpm"] else "",
                                                 "%s (%s)" % (res["camelot"], res["key"]), "%s kbps" % br if br else ""] if x)
                if not t.get("year") and not t.get("free"):
                    t["year"] = year_from_file(path) or lookup_year(t["artist"], t["title"])
                    t["year_auto"] = bool(t["year"])
                write_tags(path, bpm=res["bpm"], key=keytxt, comment=comment, year=t.get("year") or None)
                t.update({"bpm": res["bpm"], "key": res["key"], "camelot": res["camelot"], "kbps": br, "analisis": "ok"})
            except Exception as e:
                t["analisis"] = "error"
                t["analisis_error"] = str(e)[:200]
                log_write("analisis", traceback.format_exc())
            save_state()
        finally:
            ANALYSIS["current"] = ""
            ANALYSIS_Q.task_done()


threading.Thread(target=analysis_worker, daemon=True).start()


# ----------------------------------------------------------------- IA: Claude Code + skill souldj-listas

SKILL_NAME = "souldj-listas"
SKILL_BUNDLED = os.path.join(RES_DIR, "skill", SKILL_NAME) if FROZEN else os.path.join(BASE_DIR, "skill", SKILL_NAME)
SKILL_INSTALLED = os.path.join(os.path.expanduser("~"), ".claude", "skills", SKILL_NAME)
IA_JOBS = {}   # fichero de petición -> {"estado", "salida", "inicio", "fin", "coste"}


def claude_candidates():
    """Lugares habituales de Claude Code en Windows, macOS y Linux."""
    home = os.path.expanduser("~")
    appdata = os.environ.get("APPDATA", os.path.join(home, "AppData", "Roaming"))
    local = os.environ.get("LOCALAPPDATA", os.path.join(home, "AppData", "Local"))
    c = [os.path.join(home, ".local", "bin", "claude.exe"), os.path.join(home, ".local", "bin", "claude"),
         os.path.join(home, ".claude", "local", "claude.exe"), os.path.join(home, ".claude", "local", "claude"),
         os.path.join(appdata, "npm", "claude.cmd"), os.path.join(local, "Programs", "claude", "claude.exe"),
         os.path.join(local, "Microsoft", "WinGet", "Links", "claude.exe"),
         os.path.join(home, "scoop", "shims", "claude.exe"), "/usr/local/bin/claude", "/opt/homebrew/bin/claude"]
    # Extensión de Claude Code para VS Code / Cursor / Windsurf (trae su propio ejecutable)
    for ed in (".vscode", ".vscode-insiders", ".cursor", ".windsurf"):
        found = glob.glob(os.path.join(home, ed, "extensions", "anthropic.claude-code-*", "resources", "native-binary", "claude*"))
        c += sorted([f for f in found if not f.endswith((".json", ".md"))], key=lambda f: os.path.getmtime(f), reverse=True)
    # Versión integrada en la app de escritorio de Claude (la más reciente primero)
    for base in (os.path.join(appdata, "Claude", "claude-code"), os.path.join(local, "AnthropicClaude", "claude-code"),
                 os.path.join(home, "Library", "Application Support", "Claude", "claude-code")):
        found = glob.glob(os.path.join(base, "*", "claude.exe")) + glob.glob(os.path.join(base, "*", "claude"))
        c += sorted(found, key=lambda f: os.path.getmtime(f), reverse=True)
    return c


def user_path_dirs():
    """PATH del usuario guardado en el registro: incluye lo instalado después de abrir SoulDJ."""
    if os.name != "nt":
        return []
    dirs = []
    try:
        import winreg
        for root, key in ((winreg.HKEY_CURRENT_USER, r"Environment"),
                          (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment")):
            try:
                with winreg.OpenKey(root, key) as k:
                    val = winreg.QueryValueEx(k, "Path")[0]
                    dirs += [os.path.expandvars(d) for d in val.split(";") if d]
            except OSError:
                pass
    except Exception:
        pass
    return dirs


def find_claude():
    manual = CFG.get("claude_exe")
    if manual and os.path.isfile(manual):
        return manual
    p = shutil.which("claude")
    if p:
        return p
    for d in user_path_dirs():
        for n in ("claude.exe", "claude.cmd", "claude"):
            f = os.path.join(d, n)
            if os.path.isfile(f):
                return f
    for f in claude_candidates():
        if f and os.path.isfile(f):
            return f
    return deep_find_claude()


_DEEP = {"hecho": False, "ruta": None}


def deep_find_claude(limit_s=15):
    """Último recurso: busca claude.exe por la carpeta de usuario (una vez por sesión) y guarda la ruta."""
    if _DEEP["hecho"]:
        return _DEEP["ruta"]
    _DEEP["hecho"] = True
    home = os.path.expanduser("~")
    target = "claude.exe" if os.name == "nt" else "claude"
    skip = {"node_modules", ".git", "Music", "Videos", "Pictures", "OneDrive", "Downloads", "Documents", "Documentos",
            "__pycache__", "Cache", "Code Cache", "GPUCache", "Temp", "site-packages", ".cargo", ".rustup", ".nuget",
            ".android", ".platformio", "Packages", "Microsoft", "Google", "Mozilla"}
    t0 = time.time()
    for root, dirs, files in os.walk(home):
        if time.time() - t0 > limit_s:
            break
        if root[len(home):].count(os.sep) >= 8:
            dirs[:] = []
        dirs[:] = [d for d in dirs if d not in skip and not d.startswith("$")]
        if target in files:
            f = os.path.join(root, target)
            try:
                out = subprocess.run([f, "--version"], capture_output=True, timeout=20,
                                     creationflags=0x08000000 if os.name == "nt" else 0)
                if b"Claude Code" in out.stdout:
                    _DEEP["ruta"] = f
                    CFG["claude_exe"] = f
                    save_config()
                    return f
            except Exception:
                pass
    return None


def claude_auth_status(exe):
    """Estado real de la sesión con `claude auth status` (JSON). None si esta versión no lo admite."""
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "auth", "status"], capture_output=True, timeout=30, stdin=subprocess.DEVNULL,
                             creationflags=0x08000000 if os.name == "nt" else 0)
        txt = decode(out.stdout or b"")
        d = json.JSONDecoder().raw_decode(txt, txt.index("{"))[0] if "{" in txt else {}
        if "loggedIn" in d:
            return {"logged": bool(d["loggedIn"]), "cuenta": d.get("email") or d.get("account") or d.get("authMethod")}
    except Exception:
        pass
    return None


def claude_logged_in():
    home = os.path.expanduser("~")
    if os.environ.get("ANTHROPIC_API_KEY") or os.path.exists(os.path.join(home, ".claude", ".credentials.json")):
        return True
    try:  # En Windows la sesión puede guardarse en el almacén de credenciales; ~/.claude.json guarda la cuenta
        with open(os.path.join(home, ".claude.json"), encoding="utf-8") as f:
            return '"oauthAccount"' in f.read()
    except Exception:
        return False


def ia_estado():
    exe = find_claude()
    ver = None
    if exe:
        try:
            out = subprocess.run([exe, "--version"], capture_output=True, timeout=30,
                                 creationflags=0x08000000 if os.name == "nt" else 0)
            ver = decode(out.stdout).strip().splitlines()[0][:60] if out.stdout else None
        except Exception:
            ver = None
    st = claude_auth_status(exe)
    sesion = st["logged"] if st else claude_logged_in()
    cuenta = st.get("cuenta") if st and st["logged"] else None
    home = os.path.expanduser("~")
    buscado = ["PATH"] + [f.replace(home, "~") for f in claude_candidates()[:6]]
    return {"claude": bool(exe), "ruta": exe, "version": ver,
            "skill": os.path.exists(os.path.join(SKILL_INSTALLED, "SKILL.md")),
            "skill_incluida": os.path.exists(os.path.join(SKILL_BUNDLED, "SKILL.md")),
            "sesion": sesion, "cuenta": cuenta, "sesion_real": st is not None,
            "ruta_skill": SKILL_INSTALLED, "buscado": buscado}


def ia_instalar_skill():
    if not os.path.exists(os.path.join(SKILL_BUNDLED, "SKILL.md")):
        raise ValueError("No encuentro la skill en %s (reinstala SoulDJ)." % SKILL_BUNDLED)
    os.makedirs(os.path.dirname(SKILL_INSTALLED), exist_ok=True)
    if os.path.exists(SKILL_INSTALLED):
        shutil.rmtree(SKILL_INSTALLED)
    shutil.copytree(SKILL_BUNDLED, SKILL_INSTALLED)


def ia_login():
    """Abre una ventana de consola con `claude auth login`: Claude abre el navegador para iniciar sesión."""
    exe = find_claude()
    if not exe:
        raise ValueError("No encuentro Claude Code. Instálalo primero.")
    if os.name == "nt":
        title = "Claude Code - iniciar sesion"
        subprocess.Popen('start "%s" cmd /c ""%s" auth login & echo. & echo Ya puedes cerrar esta ventana y volver a SoulDJ. & pause"'
                         % (title, exe), shell=True, cwd=BASE_DIR)
    elif sys.platform == "darwin":
        subprocess.Popen(["osascript", "-e", 'tell application "Terminal" to do script "\"%s\" auth login"' % exe])
    else:
        for term in (["x-terminal-emulator", "-e"], ["gnome-terminal", "--"], ["konsole", "-e"], ["xterm", "-e"]):
            if shutil.which(term[0]):
                subprocess.Popen(term + [exe, "auth", "login"])
                break
        else:
            raise ValueError("Abre una terminal y ejecuta: claude auth login")


LOGIN_ERRORS = ("not logged in", "please run /login", "invalid api key", "oauth token has expired", "authentication_error")


def describe_tool(name, inp):
    """Texto corto para el registro de la interfaz a partir de una herramienta que usa Claude."""
    inp = inp or {}
    if name == "WebSearch":
        return "Buscando en la web: %s" % (inp.get("query") or "")[:90]
    if name == "WebFetch":
        url = inp.get("url") or ""
        return "Leyendo %s" % (urlparse(url).netloc or url)[:90]
    if name in ("Write", "Edit"):
        return "Escribiendo %s" % os.path.basename(inp.get("file_path") or "")
    if name == "Read":
        return "Leyendo %s" % os.path.basename(inp.get("file_path") or "")
    if name in ("Glob", "Grep"):
        return "Revisando archivos"
    if name == "Skill":
        return "Usando la skill %s" % (inp.get("skill") or inp.get("name") or SKILL_NAME)
    return name


def ia_generar(fichero):
    """Lanza Claude Code en segundo plano para que procese una petición con la skill; va guardando los pasos."""
    exe = find_claude()
    archivo = ""
    try:
        with open(os.path.join(REQ_DIR, fichero), encoding="utf-8") as f:
            archivo = json.load(f).get("archivo_lista", "")
    except Exception:
        pass
    job = {"estado": "generando", "salida": "", "inicio": time.time(), "fin": None, "coste": None,
           "pasos": [], "archivo": archivo, "temas": None}
    IA_JOBS[fichero] = job
    rel = "peticiones/" + fichero
    prompt = ("/%s %s\n\nProcesa esta petición de SoulDJ y escribe la lista CSV en la carpeta listas. "
              "Trabaja sin hacer preguntas: si algo no está claro, toma la opción más razonable y dilo en el resumen." % (SKILL_NAME, rel))
    cmd = [exe, "-p", prompt, "--output-format", "stream-json", "--verbose", "--permission-mode", "acceptEdits",
           "--allowedTools", "WebSearch,WebFetch,Read,Write,Edit,Glob,Grep"]
    def run():
        raw = []
        try:
            p = subprocess.Popen(cmd, cwd=BASE_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                 creationflags=0x08000000 if os.name == "nt" else 0)
            killer = threading.Timer(3600, p.kill)
            killer.start()
            final = None
            for line in p.stdout:
                txt = decode(line)
                raw.append(txt)
                try:
                    d = json.loads(txt)
                except Exception:
                    continue
                if d.get("type") == "assistant":
                    for c in (d.get("message") or {}).get("content") or []:
                        if c.get("type") == "tool_use":
                            job["pasos"].append(describe_tool(c.get("name"), c.get("input")))
                            job["pasos"] = job["pasos"][-60:]
                elif d.get("type") == "result":
                    final = d
            p.wait()
            killer.cancel()
            out = "".join(raw)
            log_write("claude %s" % fichero, "CMD: %s\nRC: %s\n\n%s" % (" ".join(cmd[:2]), p.returncode, out[-200000:]))
            ok = p.returncode == 0
            if final:
                job["salida"] = (final.get("result") or "")[-4000:]
                job["coste"] = final.get("total_cost_usd")
                ok = ok and not final.get("is_error")
            else:
                job["salida"] = out[-4000:]
                ok = False
            path = os.path.join(LISTS_DIR, archivo) if archivo else ""
            if path and os.path.exists(path):
                try:
                    job["temas"] = len(read_list(path))
                except Exception:
                    pass
            if not ok and path and os.path.exists(path) and job["temas"]:
                ok = True   # la lista está escrita aunque Claude terminara con aviso
            job["estado"] = "hecha" if ok else "error"
            if not ok and any(k in out.lower() for k in LOGIN_ERRORS):
                job["login"] = True
            if p.returncode and p.returncode < 0 and not final:
                job["salida"] = "Claude tardó más de una hora; se ha cancelado."
        except Exception as e:
            job["estado"], job["salida"] = "error", str(e)
        job["fin"] = time.time()
    threading.Thread(target=run, daemon=True).start()


# ----------------------------------------------------------------- cuenta de Soulseek (sockseek.conf)

def conf_path():
    return os.path.join(os.path.dirname(CFG["sockseek"]), "sockseek.conf")


def cuenta_leer():
    user = ""
    has_pass = False
    try:
        with open(conf_path(), encoding="utf-8-sig") as f:
            for ln in f:
                m = re.match(r"\s*(username|password)\s*=\s*(.*)$", ln)
                if m and m.group(1) == "username":
                    user = m.group(2).strip()
                elif m and m.group(1) == "password":
                    has_pass = bool(m.group(2).strip())
    except FileNotFoundError:
        pass
    return {"configurada": bool(user and has_pass), "usuario": user, "archivo": conf_path()}


def cuenta_guardar(user, password):
    user, password = user.strip(), password.strip()
    if not re.match(r"^[^\s=]{3,30}$", user):
        raise ValueError("Usuario no válido: de 3 a 30 caracteres, sin espacios.")
    if len(password) < 4 or "\n" in password:
        raise ValueError("Contraseña demasiado corta (mínimo 4 caracteres).")
    lines = []
    if os.path.exists(conf_path()):
        with open(conf_path(), encoding="utf-8-sig") as f:
            lines = [ln.rstrip("\r\n") for ln in f if not re.match(r"\s*(username|password)\s*=", ln)]
    with open(conf_path(), "w", encoding="utf-8") as f:
        f.write("username = %s\npassword = %s\n" % (user, password))
        for ln in lines:
            f.write(ln + "\n")
    # el daemon de búsquedas entra con la cuenta <usuario>_busca: con credenciales nuevas, se arranca de nuevo
    if not DAEMON.get("externo"):
        parar_daemon()
        DAEMON["fallos"] = 0
        threading.Thread(target=arrancar_daemon, daemon=True).start()


def cuenta_probar():
    rc, out = run_sockseek(["title=test", "-s", "--print", "json", "--search-timeout", "1500"], "prueba cuenta", timeout=90)
    low = out.lower()
    if "login failed" in low or "invalid password" in low or ("rejected" in low and "login" in low):
        line = next((l for l in out.splitlines() if "login" in l.lower()), out.strip().splitlines()[-1] if out.strip() else "")
        return False, line[:200]
    return True, "Conectado a Soulseek correctamente."

# ----------------------------------------------------------------- servidor web

def validar_peticion(b):
    errs = []
    year_now = int(time.strftime("%Y"))
    estilo = str(b.get("estilo") or "").strip()
    if len(estilo) < 2:
        errs.append("Escribe el estilo de música.")
    try:
        desde, hasta, por = int(b.get("desde")), int(b.get("hasta")), int(b.get("por_ano"))
    except Exception:
        return errs + ["Años y resultados por año deben ser números."]
    if not 1950 <= desde <= year_now:
        errs.append("El año inicial debe estar entre 1950 y %d." % year_now)
    if not 1950 <= hasta <= year_now:
        errs.append("El año final debe estar entre 1950 y %d." % year_now)
    if desde > hasta:
        errs.append("El año inicial no puede ser posterior al final.")
    if not 1 <= por <= 100:
        errs.append("Resultados por año: entre 1 y 100.")
    if not errs and (hasta - desde + 1) * por > 1000:
        errs.append("Son demasiados temas (%d); máximo 1000 por petición." % ((hasta - desde + 1) * por))
    return errs


def json_response(h, obj, code=200):
    data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    h.send_response(code)
    h.send_header("Content-Type", "application/json; charset=utf-8")
    h.send_header("Content-Length", str(len(data)))
    h.end_headers()
    h.wfile.write(data)


def text_response(h, text, code=200):
    data = text.encode("utf-8")
    h.send_response(code)
    h.send_header("Content-Type", "text/plain; charset=utf-8")
    h.send_header("Content-Length", str(len(data)))
    h.end_headers()
    h.wfile.write(data)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}") if n else {}

    def send_audio(self, tid, path=None):
        t = find_track(tid) if tid is not None else None
        if t:
            path = t.get("final_path")
            if not path or not os.path.exists(path):
                cand = os.path.join(out_dir(t), t.get("final") or "")
                path = cand if t.get("final") and os.path.exists(cand) else None
            if not path:   # por si se movió: busca en toda la carpeta de descargas
                for root, _, fs in os.walk(CFG["carpeta_descargas"]):
                    if t.get("final") in fs:
                        path = os.path.join(root, t["final"])
                        break
        if not path or not os.path.isfile(path):
            log_write("audio no encontrado", "Pista %s · ruta %r · URL %s" % (tid, path, self.path))
            return self.send_error(404)
        # se abre antes de enviar nada: si otro proceso lo tiene bloqueado un instante (p. ej. escribiendo las
        # etiquetas tras el análisis), se reintenta en lugar de cortar la reproducción a medias
        fh = None
        for _ in range(20):
            try:
                fh = open(path, "rb")
                break
            except PermissionError:
                time.sleep(0.25)
        if fh is None:
            log_write("audio bloqueado", "No se pudo abrir %r (lo tiene abierto otro programa)" % path)
            return self.send_error(423, "Archivo en uso")
        ctype = {".mp3": "audio/mpeg", ".flac": "audio/flac", ".wav": "audio/wav", ".m4a": "audio/mp4",
                 ".ogg": "audio/ogg", ".opus": "audio/ogg", ".aiff": "audio/aiff", ".aif": "audio/aiff"}.get(os.path.splitext(path)[1].lower(), "application/octet-stream")
        size = os.fstat(fh.fileno()).st_size
        start, end = 0, size - 1
        rng = self.headers.get("Range")
        if rng and rng.startswith("bytes="):
            a, _, b = rng[6:].split(",")[0].partition("-")
            if a.strip():
                start = int(a)
                if b.strip():
                    end = min(int(b), size - 1)
            elif b.strip():
                start = max(0, size - int(b))
            self.send_response(206)
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        try:
            with fh as f:
                f.seek(start)
                left = end - start + 1
                while left > 0:
                    chunk = f.read(min(65536, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
        except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
            pass

    def send_static(self, p):
        name = os.path.basename(p)
        path = os.path.join(RES_DIR, "static", name)
        types = {".png": "image/png", ".js": "text/javascript; charset=utf-8", ".webmanifest": "application/manifest+json",
                 ".html": "text/html; charset=utf-8", ".svg": "image/svg+xml"}
        if not os.path.isfile(path):
            self.send_response(404); self.end_headers(); return
        with open(path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", types.get(os.path.splitext(name)[1], "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        if name == "sw.js":
            self.send_header("Service-Worker-Allowed", "/")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.track(self._do_GET)

    def do_POST(self):
        self.track(self._do_POST)

    def remoto_ok(self):
        """En el servidor de la red local, solo pasa quien trae el código del QR (en la URL o en su cookie)."""
        if not getattr(self.server, "remoto", False):
            return True
        tok = token_movil()
        q = urlparse(self.path).query
        k = dict(x.split("=", 1) for x in q.split("&") if "=" in x).get("k", "")
        cookie = self.headers.get("Cookie", "")
        # el código puede venir en la dirección (QR), en una cabecera (la página del móvil) o en la cookie.
        # Sin redirecciones: algunos lectores de QR abren un navegador interno que pierde la cookie al redirigir.
        if (k and k == tok) or self.headers.get("X-Souldj-K", "") == tok or ("souldj_k=" + tok) in cookie:
            return True
        msg = ("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'>"
               "<body style='background:#0a0d11;color:#e8ecf1;font:17px system-ui;padding:30px'>"
               "<h2>🔒 SoulDJ</h2><p>Para entrar, escanea el código QR que aparece en SoulDJ, en tu ordenador: botón 📱 Móvil.</p>"
               "<p style='color:#8a95a4'>To get in, scan the QR code shown in SoulDJ on your computer: 📱 Mobile button.</p>").encode()
        self.send_response(401)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(msg)))
        self.end_headers()
        self.wfile.write(msg)
        return False

    def track(self, fn):
        if not self.remoto_ok():
            return
        p = self.path.split("?")[0]
        vivo = p not in ("/api/adios",)
        if vivo:
            ACTIVITY["t"] = time.time()
            ACTIVITY["en_curso"] += 1
        try:
            fn()
        finally:
            if vivo:
                ACTIVITY["en_curso"] -= 1
                ACTIVITY["t"] = time.time()

    def _do_GET(self):
        p = urlparse(self.path).path
        ml = re.match(r"^/log/([\w.\- ]+\.txt)$", unquote(p))
        if ml:
            fp = os.path.join(LOG_DIR, os.path.basename(ml.group(1)))
            if not os.path.isfile(fp):
                return text_response(self, "Ese log ya no existe (los logs se van borrando).", 404)
            with open(fp, encoding="utf-8", errors="replace") as f:
                return text_response(self, f.read())
        mv = re.match(r"^/audio/(\d+)v(\d+)$", p)
        if mv:
            # una versión concreta ya descargada (cuando un tema tiene varias en su carpeta)
            t = find_track(int(mv.group(1)))
            r = next((x for x in (t or {}).get("results", []) if x["idx"] == int(mv.group(2)) and x.get("downloaded")), None)
            path = r.get("path") if r else None
            if r and (not path or not os.path.isfile(path)):
                cand = os.path.join(out_dir(t), r["downloaded"])
                path = cand if os.path.isfile(cand) else None
            return self.send_audio(None, path)
        m = re.match(r"^/audio/(x?)(\d+)$", p)
        if m:
            if m.group(1):
                i = int(m.group(2))
                return self.send_audio(None, EXT_FILES[i] if i < len(EXT_FILES) else None)
            return self.send_audio(int(m.group(2)))
        if p in ("/sw.js", "/manifest.webmanifest") or p.startswith("/static/"):
            return self.send_static(p)
        if p == "/m":
            return self.send_static("/static/movil.html")
        if p == "/api/movil":
            return json_response(self, resumen_movil())
        if p == "/api/movil_config":
            if getattr(self.server, "remoto", False):
                return json_response(self, {"error": "solo desde el ordenador"})
            return json_response(self, {"activo": bool(REMOTO["srv"]), "url": url_movil(), "ip": ip_local(),
                                        "puerto": CFG.get("puerto_movil", 8766), "error": REMOTO["error"]})
        if p == "/":
            with open(os.path.join(RES_DIR, "index.html"), "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
        elif p == "/api/listas":
            import unicodedata
            files = sorted((f for f in os.listdir(LISTS_DIR) if f.lower().endswith(".csv")),
                           key=lambda f: unicodedata.normalize("NFKD", f).encode("ascii", "ignore").decode().casefold())
            json_response(self, {"listas": files, "carpeta": LISTS_DIR})
        elif p == "/api/peticiones":
            out = []
            for f in sorted(os.listdir(REQ_DIR), reverse=True):
                if f.endswith(".json"):
                    try:
                        with open(os.path.join(REQ_DIR, f), encoding="utf-8") as fh:
                            d = json.load(fh)
                        d["fichero"] = f
                        j = IA_JOBS.get(f)
                        d["hecha"] = os.path.exists(os.path.join(LISTS_DIR, d.get("archivo_lista", ""))) and \
                            not (j and j.get("estado") == "generando")
                        if j:
                            d["ia"] = {k: j.get(k) for k in ("estado", "salida", "coste", "temas")}
                            d["ia"]["pasos"] = j.get("pasos", [])[-5:]
                            d["ia"]["login"] = bool(j.get("login"))
                            d["ia"]["segundos"] = int((j["fin"] or time.time()) - j["inicio"])
                        out.append(d)
                    except Exception:
                        pass
            json_response(self, {"peticiones": out})
        elif p == "/api/info":
            json_response(self, APP_INFO)
        elif p == "/api/ping":
            cid = (urllib.parse.parse_qs(urlparse(self.path).query).get("id") or ["?"])[0][:40]
            CLIENTS[cid] = time.time()
            LAST_BYE["t"] = None
            json_response(self, {"ok": True})
        elif p == "/api/cuenta":
            json_response(self, cuenta_leer())
        elif p == "/api/chrome":
            json_response(self, {"instalado": bool(find_chrome()), "mac": sys.platform == "darwin",
                                 "url": "http://127.0.0.1:%d/" % CFG.get("puerto_web", 8765)})
        elif p == "/api/ia_estado":
            if "forzar=1" in (urlparse(self.path).query or ""):
                _DEEP["hecho"] = False
            json_response(self, ia_estado())
        elif p == "/api/estado":
            with LOCK:
                json_response(self, {"lista": STATE["lista"], "listas": STATE.get("listas", []), "tracks": STATE["tracks"], "libre": STATE["libre"], "busy": STATE["busy"],
                                     "config": {"carpeta_descargas": CFG["carpeta_descargas"], "subcarpetas_por_ano": CFG.get("subcarpetas_por_ano", False),
                                                "carpeta_por_lista": CFG.get("carpeta_por_lista", False),
                                                "bitrate_minimo": CFG["bitrate_minimo"],
                                                "descargas_simultaneas": CFG.get("descargas_simultaneas", 3),
                                                "spotify_id": CFG.get("spotify_id", ""),
                                                "spotify_ok": bool(CFG.get("spotify_id") and CFG.get("spotify_secret"))},
                                     "current": estado_actual(), "cuentas": cuentas_info(), "pendientes": JOBS.qsize() + len(PENDING),
                                     "analisis": {"cola": ANALYSIS_Q.qsize(), "actual": ANALYSIS["current"], "ok": ANALYSIS["ok"], "error": ANALYSIS["error"]},
                                     "interrumpidos": sum(1 for t in STATE["tracks"] if t.get("interrumpido") and not t.get("final")), "speed": velocidad_total(), "actualizar": hay_actualizacion(), "nueva": (dict({k: v for k, v in UPD["ultima"].items() if k in ("version", "url")},
               estado=UPD["estado"], progreso=UPD["progreso"], error=UPD["error"], auto=bool(CFG.get("actualizar_auto")))
               if UPD["ultima"] else None), "motor": "daemon" if DAEMON["ok"] else "local", "bajando": sum(1 for t in STATE["tracks"] + STATE["libre"] if t.get("status") == "descargando"),
                                     "destino": CFG["carpeta_descargas"], "msg": STATE["msg"]})
        else:
            self.send_error(404)

    def _do_POST(self):
        p = urlparse(self.path).path
        b = self.body()
        if p == "/api/cargar":
            res = load_list(b["lista"])
            ids = [t["id"] for t in STATE["tracks"] if t.get("lista") == b["lista"]]
            json_response(self, {"ok": True, "ids": ids,
                                 "aviso": "Esa lista ya está en descargas y tiene temas en marcha; no se ha recargado." if res == "ya_cargada" else ""})
        elif p == "/api/quitar_lista":
            ok = unload_list(b.get("lista", ""))
            json_response(self, {"ok": ok, "listas": list(STATE.get("listas", []))})
        elif p == "/api/quitar_todas":
            for nombre in list(STATE.get("listas", [])):
                unload_list(nombre)
            json_response(self, {"ok": True, "listas": list(STATE.get("listas", []))})
        elif p == "/api/ejecutar":
            auto = b.get("modo") == "auto"
            ids = b.get("ids")
            STATE["stop"] = False
            for t in STATE["tracks"]:
                if ids is not None and t["id"] not in ids:
                    continue
                if auto and t.get("final"):
                    continue
                if not auto and t["results"]:
                    continue
                if t["status"] in ("pendiente", "error", "no encontrado"):
                    t["status"], t["error"] = "en cola", ""   # búsqueda nueva: fuera el error de la anterior
                    t.pop("log", None)
                t.pop("interrumpido", None)
                JOBS.put(("track", t["id"], auto))
            json_response(self, {"ok": True})
        elif p == "/api/continuar":
            STATE["stop"] = False
            n = 0
            for t in STATE["tracks"]:
                if t.pop("interrumpido", None) and not t.get("final"):
                    t["status"] = "en cola"
                    JOBS.put(("track", t["id"], True))
                    n += 1
            json_response(self, {"ok": True, "n": n})
        elif p == "/api/descartar_continuar":
            for t in STATE["tracks"]:
                t.pop("interrumpido", None)
            save_state()
            json_response(self, {"ok": True})
        elif p == "/api/reintentar_fallidas":
            STATE["stop"] = False
            BAD_USERS.clear()
            n = 0
            for t in STATE["tracks"]:
                if t["status"] in ("error", "no encontrado", "solo versiones") and not t.get("final"):
                    t["status"], t["error"] = "en cola", ""
                    JOBS.put(("track", t["id"], True))
                    n += 1
            json_response(self, {"ok": True, "n": n})
        elif p == "/api/listas_info":
            # para el explorador: cada CSV de la carpeta con su número de temas
            out = []
            for f in os.listdir(LISTS_DIR):
                if not f.lower().endswith(".csv"):
                    continue
                try:
                    n = len(read_list(os.path.join(LISTS_DIR, f)))
                except Exception:
                    n = None
                out.append({"archivo": f, "n": n, "abierta": f in STATE.get("listas", [])})
            json_response(self, {"listas": out, "carpeta": LISTS_DIR})
        elif p == "/api/explorar_listas":
            res = {}
            for f in b.get("archivos", [])[:200]:
                f = os.path.basename(f)
                try:
                    res[f] = [[t["artist"], t["title"], t["year"], t["genre"]] for t in read_list(os.path.join(LISTS_DIR, f))]
                except Exception as e:
                    res[f] = {"error": str(e)}
            json_response(self, {"listas": res})
        elif p == "/api/guardar_seleccion":
            # temas marcados en el explorador: se guardan como lista nueva y se añaden a descargas
            filas = [r for r in b.get("filas", []) if isinstance(r, list) and len(r) >= 2 and str(r[1]).strip()]
            if not filas:
                return json_response(self, {"error": "No hay temas marcados"})
            base = safe_filename(re.sub(r"(?i)\.csv$", "", (b.get("nombre") or "").strip())) or ("Selección " + time.strftime("%Y-%m-%d"))
            fname, n = base + ".csv", 1
            while os.path.exists(os.path.join(LISTS_DIR, fname)):
                fname = "%s.%d.csv" % (base, n)
                n += 1
            with open(os.path.join(LISTS_DIR, fname), "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["Year", "Artist", "Title", "Genre"])
                for r in filas:
                    r = (list(r) + ["", "", "", ""])[:4]
                    w.writerow([r[2], r[0], r[1], r[3]])
            load_list(fname)
            ids = [t["id"] for t in STATE["tracks"] if t.get("lista") == fname]
            json_response(self, {"ok": True, "archivo": fname, "ids": ids})
        elif p == "/api/borrar_lista":
            json_response(self, borrar_lista(b.get("archivo", "")))
        elif p == "/api/ver_lista":
            try:
                path = os.path.join(LISTS_DIR, os.path.basename(b.get("archivo", "")))
                tr = read_list(path)
                json_response(self, {"ok": True, "archivo": os.path.basename(path),
                                     "filas": [{"year": t["year"], "artist": t["artist"], "title": t["title"], "genre": t["genre"],
                                                "s_artist": t["s_artist"], "s_title": t["s_title"]} for t in tr]})
            except Exception as e:
                json_response(self, {"error": str(e)})
        elif p == "/api/valorar":
            t = find_track(b.get("id"))
            if not t:
                return json_response(self, {"error": "no existe"})
            stars = max(0, min(5, int(b.get("estrellas", 0))))
            r = next((x for x in t.get("results", []) if b.get("idx") is not None and x["idx"] == int(b["idx"]) and x.get("downloaded")), None)
            err = None
            if r and r["downloaded"] != t.get("final"):
                # valoración de una versión extra: va en esa versión y en su archivo
                r["rating"] = stars
                path = version_path(t, r)
                if path and analysis_libs():
                    try:
                        write_tags(path, rating=stars)
                    except Exception as e:
                        err = str(e)
                save_state()
                return json_response(self, {"ok": True, "error": err})
            t["rating"] = stars
            path = track_path(t)
            if path and analysis_libs():
                try:
                    write_tags(path, rating=stars)
                except Exception as e:
                    err = str(e)
            save_state()
            json_response(self, {"ok": True, "error": err})
        elif p == "/api/analizar":
            n = 0
            for t in STATE["tracks"] + STATE["libre"]:
                if t.get("final") and (b.get("todos") or t.get("analisis") not in ("ok",)):
                    t["analisis"] = "pendiente"
                    ANALYSIS_Q.put(t["id"])
                    n += 1
                for r in t.get("results", []):
                    if r.get("downloaded") and r["downloaded"] != t.get("final") and (b.get("todos") or r.get("analisis") != "ok"):
                        r["analisis"] = "pendiente"
                        ANALYSIS_Q.put((t["id"], r["idx"]))
                        n += 1
            json_response(self, {"ok": True, "n": n, "libs": analysis_libs(), "error": ANALYSIS["error"]})
        elif p == "/api/importar_youtube":
            try:
                fname, n = youtube_import(b.get("url", ""), b.get("nombre", ""))
                json_response(self, {"ok": True, "archivo": fname, "n": n})
            except Exception as e:
                log_write("youtube", traceback.format_exc())
                json_response(self, {"error": str(e)})
        elif p == "/api/importar_spotify":
            try:
                fname, n = spotify_import(b.get("url", ""), b.get("nombre", ""))
                json_response(self, {"ok": True, "archivo": fname, "n": n})
            except Exception as e:
                json_response(self, {"error": str(e)})
        elif p == "/api/pdf_analizar":
            try:
                raw = base64.b64decode(b.get("datos", "").split(",", 1)[-1])
                pls = parse_pdf(raw)
                if not pls:
                    return json_response(self, {"error": "No he encontrado temas en ese PDF (¿es una imagen escaneada?)."})
                token = uuid.uuid4().hex[:10]
                PDF_CACHE.clear()
                PDF_CACHE[token] = pls
                json_response(self, {"token": token, "playlists": [
                    {"i": i, "nombre": x["nombre"], "n": len(x["pistas"]), "esperadas": x.get("esperadas"),
                     "ejemplo": [" - ".join(filter(None, t)) for t in x["pistas"][:3]]} for i, x in enumerate(pls)]})
            except Exception as e:
                log_write("pdf", traceback.format_exc())
                json_response(self, {"error": "No he podido leer el PDF: %s" % e})
        elif p == "/api/pdf_crear":
            try:
                hechos = pdf_create_lists(b.get("token"), b.get("indices") or [], bool(b.get("anadir")))
                json_response(self, {"ok": True, "archivos": hechos})
            except Exception as e:
                json_response(self, {"error": str(e)})
        elif p == "/api/importar_texto":
            try:
                fname, n = text_import(b.get("texto", ""), b.get("nombre", ""))
                json_response(self, {"ok": True, "archivo": fname, "n": n})
            except Exception as e:
                json_response(self, {"error": str(e)})
        elif p == "/api/cuenta":
            try:
                cuenta_guardar(b.get("usuario", ""), b.get("password", ""))
                json_response(self, {"ok": True, "cuenta": cuenta_leer()})
            except Exception as e:
                json_response(self, {"error": str(e)})
        elif p == "/api/cuenta_probar":
            if STATE["busy"]:
                return json_response(self, {"error": "Espera a que terminen las descargas para probar la conexión."})
            try:
                ok, msg = cuenta_probar()
                json_response(self, {"ok": ok, "msg": msg})
            except Exception as e:
                json_response(self, {"ok": False, "msg": str(e)})
        elif p == "/api/ia_instalar_skill":
            try:
                ia_instalar_skill()
                json_response(self, {"ok": True, "estado": ia_estado()})
            except Exception as e:
                json_response(self, {"error": str(e)})
        elif p == "/api/ia_login":
            try:
                ia_login()
                json_response(self, {"ok": True})
            except Exception as e:
                json_response(self, {"error": str(e)})
        elif p == "/api/ia_generar":
            f = os.path.basename(b.get("fichero", ""))
            st = ia_estado()
            if not st["claude"]:
                return json_response(self, {"error": "No encuentro Claude Code en este PC."})
            if not st["skill"]:
                return json_response(self, {"error": "Falta instalar la skill souldj-listas."})
            if st["sesion_real"] and not st["sesion"]:
                return json_response(self, {"error": "No has iniciado sesión en Claude Code.", "login": True})
            if not os.path.isfile(os.path.join(REQ_DIR, f)):
                return json_response(self, {"error": "No existe la petición."})
            if IA_JOBS.get(f, {}).get("estado") == "generando":
                return json_response(self, {"error": "Ya se está generando."})
            ia_generar(f)
            json_response(self, {"ok": True})
        elif p == "/api/borrar_peticion":
            f = os.path.basename(b.get("fichero", ""))
            path = os.path.join(REQ_DIR, f)
            if f.endswith(".json") and os.path.isfile(path):
                os.remove(path)
            json_response(self, {"ok": True})
        elif p == "/api/peticion":
            errs = validar_peticion(b)
            if errs:
                return json_response(self, {"error": " ".join(errs)})
            b["estilo"] = b["estilo"].strip()
            b["ejemplos"] = [e.strip() for e in (b.get("ejemplos") or []) if str(e).strip()][:3]
            ts = time.strftime("%Y%m%d-%H%M%S")
            nombre = safe_filename(b.get("nombre") or ("%s %s-%s" % (b.get("estilo", "lista"), b.get("desde", ""), b.get("hasta", ""))))
            d = {"creada": time.strftime("%Y-%m-%d %H:%M"), "estilo": b.get("estilo", ""), "desde": b.get("desde"),
                 "hasta": b.get("hasta"), "por_ano": b.get("por_ano"), "ejemplos": b.get("ejemplos", []),
                 "notas": b.get("notas", ""), "archivo_lista": nombre + ".csv",
                 "instrucciones": "Procesar con la skill souldj-listas: crear listas/%s.csv (Year,Artist,Title,Genre)." % nombre}
            fichero = "peticion_%s.json" % ts
            with open(os.path.join(REQ_DIR, fichero), "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=2)
            json_response(self, {"ok": True, "archivo": d["archivo_lista"], "fichero": fichero})
        elif p == "/api/abrir_chrome":
            ok = abrir_en_chrome("http://127.0.0.1:%d/#sub=o_pl" % CFG.get("puerto_web", 8765))
            json_response(self, {"ok": ok} if ok else {"error": "No encuentro Google Chrome en este ordenador."})
        elif p == "/api/movil_config":
            if getattr(self.server, "remoto", False):
                return json_response(self, {"error": "solo desde el ordenador"})
            if b.get("nuevo_codigo"):
                CFG["token_movil"] = ""
                token_movil()
            ok = remoto_activar(bool(b.get("activo")))
            json_response(self, {"ok": ok, "activo": bool(REMOTO["srv"]), "url": url_movil(), "error": REMOTO["error"]})
        elif p == "/api/renombrar":
            json_response(self, renombrar_archivo(b))
        elif p == "/api/buscar_manual":
            texto = (b.get("texto") or "").strip()
            t = find_track(int(b.get("id", -1)))
            if not t or not texto:
                return json_response(self, {"error": "Escribe qué buscar"})
            if t["status"] not in ("en cola", "buscando", "descargando"):
                t["prev_status"] = t["status"]   # se restaura al acabar (p. ej. «esperando cola» sigue esperando)
                t["status"] = "en cola"
            STATE["stop"] = False
            STATE["busy"] = True
            if SESSION["manual"] and search_account("manual"):
                # cuenta propia (<usuario>_manual): empieza ya, sin tocar las búsquedas automáticas
                MANUAL_RUN["n"] += 1

                def _manual(t=t, texto=texto):
                    with MANUAL_LOCK:
                        try:
                            do_search_manual(t, texto)
                        except Exception as e:
                            t["status"], t["error"] = "error", str(e)[:300]
                        finally:
                            MANUAL_RUN["n"] -= 1
                            STATE["cur_manual"] = ""
                            save_state()
                            update_busy()
                threading.Thread(target=_manual, daemon=True).start()
                return json_response(self, {"ok": True})
            PRIORITY.append(("manual", t["id"], texto))
            # sin esa cuenta, prioridad real: si hay una búsqueda automática en marcha se corta y se repite después de esta
            tid, pr = SEARCH_RUN["tid"], SEARCH_RUN["proc"]
            if tid is not None and pr is not None:
                PREEMPT["tid"] = tid
                try:
                    pr.kill()
                except Exception:
                    pass
            json_response(self, {"ok": True})
        elif p == "/api/buscar_libre":
            q = (b.get("texto") or "").strip()
            if not q:
                return json_response(self, {"error": "Escribe algo"}, 400)
            FREE_ID[0] += 1
            t = {"id": FREE_ID[0], "free": True, "artist": "", "title": q, "year": "", "genre": "", "s_artist": "", "s_title": q,
                 "status": "en cola", "results": [], "final": "", "final_cat": "", "error": ""}
            STATE["libre"].insert(0, t)
            encolar_libre(t)
            json_response(self, {"ok": True, "id": t["id"]})
        elif p == "/api/config":
            if "carpeta_descargas" in b and b["carpeta_descargas"]:
                CFG["carpeta_descargas"] = b["carpeta_descargas"]
            if "subcarpetas_por_ano" in b:
                CFG["subcarpetas_por_ano"] = bool(b["subcarpetas_por_ano"])
            if "carpeta_por_lista" in b:
                CFG["carpeta_por_lista"] = bool(b["carpeta_por_lista"])
            if "claude_exe" in b:
                ruta = (b["claude_exe"] or "").strip().strip('"')
                if ruta and not os.path.isfile(ruta):
                    return json_response(self, {"error": "No existe ese archivo: %s" % ruta})
                CFG["claude_exe"] = ruta
            if b.get("spotify_id") is not None:
                CFG["spotify_id"] = b["spotify_id"].strip()
            if b.get("spotify_secret"):
                CFG["spotify_secret"] = b["spotify_secret"].strip()
            if "descargas_simultaneas" in b:
                try:
                    CFG["descargas_simultaneas"] = max(1, min(10, int(b["descargas_simultaneas"])))
                except Exception:
                    pass
            if "bitrate_minimo" in b:
                try:
                    CFG["bitrate_minimo"] = int(b["bitrate_minimo"])
                except Exception:
                    pass
            save_config()
            json_response(self, {"ok": True})
        elif p == "/api/examinar":
            err = None
            try:
                ruta = pick_folder("Carpeta de descargas", CFG["carpeta_descargas"])
            except Exception as ex:
                ruta, err = None, str(ex)
            if ruta:
                CFG["carpeta_descargas"] = os.path.normpath(ruta)
                save_config()
            json_response(self, {"ok": True, "ruta": CFG["carpeta_descargas"], "error": err})
        elif p == "/api/pl_carpeta":
            try:
                ruta = pick_folder("Reproducir carpeta", CFG.get("ultima_carpeta_pl") or CFG["carpeta_descargas"])
            except Exception as ex:
                return json_response(self, {"error": str(ex)})
            if not ruta:
                return json_response(self, {"cancelado": True})
            CFG["ultima_carpeta_pl"] = ruta
            save_config()
            files = []
            for root, dirs, fs in os.walk(ruta):
                dirs.sort(key=str.lower)
                files += [os.path.join(root, f) for f in sorted(fs, key=str.lower) if f.lower().endswith(PLAYABLE)]
                if len(files) > 5000:
                    break
            if not files:
                return json_response(self, {"error": "No hay archivos de audio en esa carpeta."})
            json_response(self, {"carpeta": ruta, "pistas": player_files(files)})
        elif p == "/api/pl_abrir":
            # Un solo selector: eliges un archivo; se reproduce y ⏮/⏭ recorren el resto de su carpeta (y subcarpetas)
            try:
                ruta = pick_file("Elige un tema: se reproducirá con el resto de su carpeta",
                                 CFG.get("ultima_carpeta_pl") or CFG["carpeta_descargas"])
            except Exception as ex:
                return json_response(self, {"error": str(ex)})
            if not ruta:
                return json_response(self, {"cancelado": True})
            carpeta = os.path.dirname(ruta)
            CFG["ultima_carpeta_pl"] = carpeta
            save_config()
            files = []
            for root, dirs, fs in os.walk(carpeta):
                dirs.sort(key=str.lower)
                files += [os.path.join(root, f) for f in sorted(fs, key=str.lower) if f.lower().endswith(PLAYABLE)]
                if len(files) > 5000:
                    break
            if ruta not in files:
                files.insert(0, ruta)
            json_response(self, {"carpeta": carpeta, "pistas": player_files(files), "inicio": files.index(ruta)})
        elif p == "/api/pl_archivo":
            try:
                ruta = pick_file("Reproducir archivo", CFG.get("ultima_carpeta_pl") or CFG["carpeta_descargas"])
            except Exception as ex:
                return json_response(self, {"error": str(ex)})
            if not ruta:
                return json_response(self, {"cancelado": True})
            CFG["ultima_carpeta_pl"] = os.path.dirname(ruta)
            save_config()
            json_response(self, {"pistas": player_files([ruta])})
        elif p == "/api/limpiar_completados":
            with LOCK:
                n = 0
                for t in STATE["tracks"]:
                    if t["status"] == "descargado" and not t.get("oculto"):
                        t["oculto"] = True
                        n += 1
                STATE["libre"] = [x for x in STATE["libre"] if x["status"] != "descargado"]
            save_state()
            json_response(self, {"ok": True, "n": n})
        elif p == "/api/mostrar_ocultos":
            with LOCK:
                for t in STATE["tracks"]:
                    t.pop("oculto", None)
            save_state()
            json_response(self, {"ok": True})
        elif p == "/api/quitar_libre":
            # quita una búsqueda de la lista (el archivo descargado, si lo hay, no se toca)
            tid = b.get("id")
            with LOCK:
                STATE["libre"] = [x for x in STATE["libre"] if x["id"] != tid]
                PENDING[:] = [e for e in PENDING if e[0]["id"] != tid]
                WAITING[:] = [t for t in WAITING if t["id"] != tid]
                PRIORITY[:] = [j for j in PRIORITY if not (len(j) > 1 and j[1] == tid)]
                QUITADAS.add(tid)
            save_state()
            json_response(self, {"ok": True})
        elif p == "/api/ordenar_libres":
            # pone nombres limpios a lo ya descargado desde Búsqueda manual
            n, fallos = 0, []
            for t in list(STATE["libre"]):
                for r in t.get("results", []):
                    if not r.get("downloaded"):
                        continue
                    stem, ext = os.path.splitext(r["downloaded"])
                    nuevo = nombre_bonito(stem, t.get("s_title", ""))
                    if nuevo == stem:
                        continue
                    res = renombrar_archivo({"id": t["id"], "idx": r["idx"], "nombre": nuevo})
                    if res.get("ok"):
                        n += 1
                    else:
                        fallos.append("%s: %s" % (r["downloaded"], res.get("error", "")))
            json_response(self, {"ok": True, "n": n, "fallos": fallos[:20]})
        elif p == "/api/borrar_libre":
            STATE["libre"] = [x for x in STATE["libre"] if x["status"] in ("buscando", "descargando", "en cola")]
            json_response(self, {"ok": True})
        elif p == "/api/elegir_grupo":
            STATE["stop"] = False
            t = find_track(b["id"])
            ok = False
            if t:
                with LOCK:
                    t["tried_group"] = []
                    t["intentos_grupo"] = 0
                    t["error"] = ""
                    ok = queue_group(t, b["vkey"], front=True)   # pasa la primera en la cola de descargas
                    if ok:
                        STATE["busy"] = True
            json_response(self, {"ok": ok} if ok else {"ok": False, "error": "No encuentro copias de esa versión; pulsa ↻ para buscar de nuevo."})
        elif p == "/api/elegir":
            STATE["stop"] = False
            t = find_track(b["id"])
            r = next((x for x in t["results"] if x["idx"] == b["idx"]), None) if t else None
            if r:
                with LOCK:
                    r["state"] = "en cola"
                    t["status"] = "en cola"
                    PENDING.insert(0, (t, r, False))
                    STATE["busy"] = True
            json_response(self, {"ok": bool(r)})
        elif p == "/api/reintentar":
            t = find_track(b["id"])
            if t and t.get("free"):
                t["results"], t["final"], t["tried"] = [], "", []
                encolar_libre(t)
                return json_response(self, {"ok": True})
            if t:
                t["results"], t["status"], t["error"] = [], "en cola", ""
                STATE["stop"] = False   # la ha pedido el usuario: vale aunque antes se pulsara «Parar»
                if b.get("artist"):
                    t["s_artist"] = b["artist"]
                if b.get("title"):
                    t["s_title"] = b["title"]
                JOBS.put(("track", t["id"], bool(b.get("auto", True))))
            json_response(self, {"ok": True})
        elif p == "/api/parar":
            STATE["stop"] = True
            while not JOBS.empty():
                try:
                    JOBS.get_nowait()
                    JOBS.task_done()
                except Exception:
                    break
            while not LIBRE_Q.empty():
                try:
                    LIBRE_Q.get_nowait()
                    LIBRE_Q.task_done()
                except Exception:
                    break
            PENDING.clear()
            for t in STATE["tracks"] + STATE["libre"]:
                if t["status"] in ("en cola", "descargando"):
                    t["status"] = "pendiente"
                for r in t.get("results", []):
                    r.pop("state", None)
            for pr in list(CURRENT_PROC.values()):
                if pr:
                    try:
                        pr.kill()
                    except Exception:
                        pass
            json_response(self, {"ok": True})
        elif p == "/api/actualizar":
            if b.get("auto") is not None:
                CFG["actualizar_auto"] = bool(b["auto"])
                save_config()
            if b.get("comprobar"):
                comprobar_actualizacion()
            if b.get("instalar"):
                threading.Thread(target=instalar_actualizacion, daemon=True).start()
            json_response(self, {"ok": True, "nueva": UPD["ultima"] and UPD["ultima"]["version"], "auto": bool(CFG.get("actualizar_auto"))})
        elif p == "/api/reiniciar":
            json_response(self, {"ok": True})
            reiniciar_app()
        elif p == "/api/adios":
            CLIENTS.pop(str(b.get("id", "?"))[:40], None)
            LAST_BYE["t"] = time.time()
            json_response(self, {"ok": True})
        elif p == "/api/salir":
            json_response(self, {"ok": True})
            threading.Timer(0.5, lambda: shutdown("botón Salir")).start()
        elif p == "/api/revelar":
            t = find_track(int(b.get("id", -1)))
            r = next((x for x in (t or {}).get("results", []) if x.get("downloaded") and (b.get("idx") is None or x["idx"] == b.get("idx"))), None)
            path = version_path(t, r) if r else None
            if not path and t and t.get("final"):
                cand = os.path.join(out_dir(t), t["final"])
                path = cand if os.path.isfile(cand) else None
            if not path:
                return json_response(self, {"error": "El archivo ya no está en su carpeta (¿se movió o se borró?)."})
            revelar_archivo(path)
            json_response(self, {"ok": True})
        elif p == "/api/explorar_carpeta":
            if b.get("clave"):
                c = CARPETAS.get(b["clave"])
                return json_response(self, c and {k: (v if k != "files" else [{"base": x["base"], "bitrate": x.get("bitrate"), "size": x.get("size"), "ext": x["ext"]} for x in v]) for k, v in c.items()} or {"error": "no existe"})
            t = find_track(int(b.get("id", -1)))
            r = next((x for x in (t or {}).get("results", []) if x.get("downloaded")), None) or ((t or {}).get("results") or [None])[0]
            if not r or not r.get("user"):
                return json_response(self, {"error": "No sé de qué usuario vino ese tema."})
            carpeta = os.path.dirname(r["filename"].replace("\\", "/"))
            clave = uuid.uuid4().hex[:10]
            threading.Thread(target=explorar_carpeta, args=(clave, r["user"], carpeta), daemon=True).start()
            json_response(self, {"clave": clave, "user": r["user"], "carpeta": carpeta})
        elif p == "/api/bajar_de_carpeta":
            json_response(self, bajar_de_carpeta(b.get("clave"), b.get("indices") or []))
        elif p == "/api/abrir":
            path = {"descargas": CFG["carpeta_descargas"], "logs": LOG_DIR, "peticiones": REQ_DIR}.get(b.get("que"), LISTS_DIR)
            os.makedirs(path, exist_ok=True)
            open_folder_front(path)
            json_response(self, {"ok": True})
        else:
            self.send_error(404)


def find_app_browser():
    """Chrome o Edge (o Brave) para abrir SoulDJ como aplicación, sin pestañas ni barra de direcciones."""
    if os.name == "nt":
        roots = [os.environ.get(k, "") for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
        rels = [r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe",
                r"BraveSoftware\Brave-Browser\Application\brave.exe"]
        for rel in rels:
            for r in roots:
                f = os.path.join(r, rel)
                if r and os.path.isfile(f):
                    return f
        return None
    for n in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"):
        p = shutil.which(n)
        if p:
            return p
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    return mac if os.path.isfile(mac) else None


def find_chrome():
    """Google Chrome (el marcador de playlists está pensado para él)."""
    if os.name == "nt":
        for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
            f = os.path.join(os.environ.get(k, ""), r"Google\Chrome\Application\chrome.exe")
            if os.environ.get(k) and os.path.isfile(f):
                return f
        return None
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    for f in (mac, os.path.expanduser("~" + mac)):
        if os.path.isfile(f):
            return f
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        p = shutil.which(n)
        if p:
            return p
    return None


def abrir_en_chrome(url):
    """Abre SoulDJ en una ventana NORMAL de Chrome (con barra de marcadores), no en la ventana de aplicación."""
    exe = find_chrome()
    if not exe:
        return False
    if sys.platform == "darwin":
        subprocess.Popen(["open", "-na", "Google Chrome", "--args", "--new-window", url], close_fds=True)
    else:
        subprocess.Popen([exe, "--new-window", url], close_fds=True)
    return True


def find_installed_app():
    """Acceso directo de SoulDJ instalado como aplicación (Chrome/Edge lo crean en el menú Inicio)."""
    if os.name != "nt":
        return None
    dirs = [os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs"),
            os.path.join(os.path.expanduser("~"), "Desktop")]
    for d in dirs:
        for lnk in glob.glob(os.path.join(d, "**", "SoulDJ*.lnk"), recursive=True):
            try:
                with open(lnk, "rb") as f:
                    raw = f.read()
                txt = raw.decode("utf-16-le", "ignore") + raw.decode("latin-1", "ignore")
                if "--app-id=" in txt:
                    return lnk
            except Exception:
                pass
    return None


def open_app_window(url):
    """Abre SoulDJ instalado como aplicación; si no lo está, en una ventana de aplicación maximizada
    (desde ahí Chrome/Edge permiten instalarlo); si no hay Chrome/Edge, en el navegador normal."""
    if CFG.get("ventana_app", True):
        lnk = find_installed_app()
        if lnk:
            try:
                os.startfile(lnk)
                return
            except Exception:
                pass
    exe = find_app_browser() if CFG.get("ventana_app", True) else None
    if exe:
        try:
            subprocess.Popen([exe, "--app=" + url, "--start-maximized"], close_fds=True)
            return
        except Exception:
            pass
    webbrowser.open(url)


def _pick(kind, title, initial):
    """Selector nativo de carpeta o archivo. macOS: AppleScript; Linux: zenity/kdialog si existen; si no, tkinter."""
    initial = initial if initial and os.path.isdir(initial) else os.path.expanduser("~")
    if sys.platform == "darwin":
        what = "choose folder" if kind == "dir" else "choose file"
        script = 'POSIX path of (%s with prompt "%s" default location POSIX file "%s")' % (what, title.replace('"', ""), initial)
        r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=600)
        return r.stdout.strip() or None
    if sys.platform.startswith("linux"):
        if shutil.which("zenity"):
            args = ["zenity", "--file-selection", "--title", title, "--filename", initial.rstrip("/") + "/"]
            if kind == "dir":
                args.append("--directory")
            r = subprocess.run(args, capture_output=True, text=True, timeout=600)
            return r.stdout.strip() or None
        if shutil.which("kdialog"):
            args = ["kdialog", "--getexistingdirectory" if kind == "dir" else "--getopenfilename", initial, "--title", title]
            r = subprocess.run(args, capture_output=True, text=True, timeout=600)
            return r.stdout.strip() or None
    res = {"ruta": None}
    def run():
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk(); root.withdraw(); root.attributes("-topmost", True)
            if kind == "dir":
                res["ruta"] = filedialog.askdirectory(initialdir=initial, title=title) or None
            else:
                res["ruta"] = filedialog.askopenfilename(initialdir=initial, title=title, filetypes=[
                    ("Audio", "*.mp3 *.flac *.wav *.m4a *.aiff *.aif *.ogg *.opus"), ("*", "*.*")]) or None
            root.destroy()
        except Exception as e:
            res["error"] = str(e)
    th = threading.Thread(target=run)
    th.start()
    th.join(600)
    if res.get("error"):
        raise RuntimeError(res["error"])
    return res["ruta"]


def pick_folder(title, initial=None):
    return _pick("dir", title, initial)


def pick_file(title, initial=None):
    return _pick("file", title, initial)


EXT_FILES = []   # archivos que el reproductor puede abrir fuera de las listas (Reproducir carpeta / archivo)
PLAYABLE = (".mp3", ".flac", ".wav", ".m4a", ".aiff", ".aif", ".ogg", ".opus")


def player_files(paths):
    EXT_FILES.clear()
    EXT_FILES.extend(paths)
    return [{"id": "x%d" % i, "nombre": os.path.splitext(os.path.basename(p))[0], "ext": os.path.splitext(p)[1][1:].upper(),
             "carpeta": os.path.basename(os.path.dirname(p))} for i, p in enumerate(paths)]


def revelar_archivo(path):
    """Abre la carpeta del archivo con el archivo seleccionado."""
    if os.name == "nt":
        subprocess.Popen('explorer /select,"%s"' % os.path.normpath(path))
    elif sys.platform == "darwin":
        subprocess.Popen(["open", "-R", path])
    else:
        subprocess.Popen(["xdg-open", os.path.dirname(path)])


# ---- «+» en búsqueda manual: ver la carpeta del usuario de Soulseek de la que bajó el tema
CARPETAS = {}


def explorar_carpeta(clave, user, carpeta):
    CARPETAS[clave] = {"estado": "buscando", "user": user, "carpeta": carpeta, "files": [], "error": ""}
    try:
        while en_pausa():
            time.sleep(2)
        link = "slsk://%s/%s/" % (user, carpeta.replace("\\", "/").strip("/"))
        args = [link, "--print", "json-all", "--search-timeout", "20000"]
        with MANUAL_LOCK:
            rc, out = run_sockseek(args, "carpeta %s" % user, timeout=150, rol="manual")
        files = []
        for r in parse_results(out):
            ext = os.path.splitext(r["filename"])[1].lower()
            if ext not in AUDIO_EXT:
                continue
            r["base"] = os.path.basename(r["filename"].replace("\\", "/"))
            r["ext"] = ext
            files.append(r)
        files.sort(key=lambda r: r["filename"].lower())
        CARPETAS[clave].update(estado="ok" if files else "error", files=files,
                               error="" if files else ("La carpeta no se pudo leer (¿el usuario está desconectado?)" if rc else "No hay audio en esa carpeta"))
    except Exception as e:
        CARPETAS[clave].update(estado="error", error=str(e)[:200])
        log_write("carpeta", traceback.format_exc())


def bajar_de_carpeta(clave, indices):
    c = CARPETAS.get(clave)
    if not c or c["estado"] != "ok":
        return {"error": "Esa carpeta ya no está cargada; vuelve a abrirla."}
    n = 0
    for i in indices:
        if not (0 <= int(i) < len(c["files"])):
            continue
        f = dict(c["files"][int(i)])
        FREE_ID[0] += 1
        stem = os.path.splitext(f["base"])[0]
        f.update({"idx": 0, "cat": "original", "label": CAT_LABEL.get("original", "Original"), "version": version_text(f["base"]),
                  "vkey": "original|", "order": 0, "art": 0, "requested": False, "state": "en cola"})
        t = {"id": FREE_ID[0], "free": True, "artist": "", "title": nombre_bonito(stem), "year": "", "genre": "",
             "s_artist": "", "s_title": "", "status": "en cola", "results": [f], "final": "", "final_cat": "", "error": ""}
        STATE["libre"].insert(0, t)
        PENDING.append((t, f, False))
        n += 1
    STATE["stop"] = False
    save_state()
    update_busy()
    return {"ok": True, "n": n}


def open_folder_front(path):
    """Abre la carpeta en el Explorador y trae su ventana al frente (SoulDJ corre en segundo plano y Windows
    no deja que una ventana nueva le quite el foco a la aplicación activa)."""
    if os.name != "nt":
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", path])
        return
    os.startfile(path)
    def front():
        try:
            import ctypes
            from ctypes import wintypes
            u32 = ctypes.windll.user32
            name = os.path.basename(os.path.normpath(path)).lower()
            found = []
            proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
            def cb(hwnd, _):
                cls = ctypes.create_unicode_buffer(64)
                u32.GetClassNameW(hwnd, cls, 64)
                if cls.value in ("CabinetWClass", "ExploreWClass") and u32.IsWindowVisible(hwnd):
                    n = u32.GetWindowTextLengthW(hwnd)
                    buf = ctypes.create_unicode_buffer(n + 1)
                    u32.GetWindowTextW(hwnd, buf, n + 1)
                    if name in buf.value.lower():
                        found.append(hwnd)
                return True
            for _ in range(20):
                found.clear()
                u32.EnumWindows(proto(cb), 0)
                if found:
                    hwnd = found[0]
                    u32.ShowWindow(hwnd, 9)              # SW_RESTORE
                    u32.keybd_event(0x12, 0, 0, 0)       # pulsar y soltar Alt permite cambiar el foco
                    u32.keybd_event(0x12, 0, 2, 0)
                    u32.SetForegroundWindow(hwnd)
                    u32.BringWindowToTop(hwnd)
                    return
                time.sleep(0.15)
        except Exception:
            log_write("abrir carpeta", traceback.format_exc())
    threading.Thread(target=front, daemon=True).start()


# ----------------------------------------------------------------- arranque, ventana oculta y salida

CLIENTS = {}          # ventanas abiertas de la interfaz: id -> último latido
LAST_BYE = {"t": None}
ACTIVITY = {"t": time.time(), "en_curso": 0}   # cualquier petición de la interfaz mantiene vivo SoulDJ


def fix_std_streams():
    """Con pythonw no hay consola: la salida va a app/logs/souldj.log."""
    if sys.stdout is None or sys.stderr is None:
        os.makedirs(LOG_DIR, exist_ok=True)
        f = open(os.path.join(LOG_DIR, "souldj.log"), "a", encoding="utf-8", buffering=1)
        sys.stdout = sys.stdout or f
        sys.stderr = sys.stderr or f


def hide_console():
    """Si se arrancó con python.exe, oculta la ventana negra y desactiva su botón de cerrar."""
    if os.name != "nt":
        return
    try:
        import ctypes
        k32, u32 = ctypes.windll.kernel32, ctypes.windll.user32
        hwnd = k32.GetConsoleWindow()
        if hwnd:
            menu = u32.GetSystemMenu(hwnd, False)
            if menu:
                u32.DeleteMenu(menu, 0xF060, 0)   # SC_CLOSE: la "X" de la ventana negra deja de funcionar
            u32.ShowWindow(hwnd, 0)               # SW_HIDE
    except Exception:
        pass


def register_protocol():
    """Registra souldj:// para que la aplicación instalada pueda arrancar SoulDJ si está cerrado."""
    if os.name != "nt":
        return
    try:
        import winreg
        if FROZEN:
            cmd = '"%s" "%%1"' % sys.executable
        else:
            exe = sys.executable
            w = os.path.join(os.path.dirname(exe), "pythonw.exe")
            if os.path.isfile(w):
                exe = w
            cmd = '"%s" "%s" "%%1"' % (exe, os.path.abspath(__file__))
        base = r"Software\Classes\souldj"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, base) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "URL:SoulDJ")
            winreg.SetValueEx(k, "URL Protocol", 0, winreg.REG_SZ, "")
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, base + r"\shell\open\command") as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, cmd)
    except Exception:
        log_write("protocolo", traceback.format_exc())


def already_running(port):
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/info" % port, timeout=2) as r:
            return b"SoulDJ" in r.read()
    except Exception:
        return False


# ----------------------------------------------------------------- actualización sin cerrar a mano
# Si app.py cambia en disco mientras SoulDJ está en marcha (una actualización), la interfaz lo avisa y ofrece
# reiniciar con un clic: se lanza un SoulDJ nuevo que espera a que este suelte el puerto, y este se cierra.
def _huella_app():
    try:
        st = os.stat(os.path.abspath(__file__))
        return (st.st_mtime, st.st_size)
    except OSError:
        return None


HUELLA_ARRANQUE = None if FROZEN else _huella_app()


def hay_actualizacion():
    return bool(HUELLA_ARRANQUE) and _huella_app() not in (None, HUELLA_ARRANQUE)


# ----------------------------------------------------------------- actualizaciones desde GitHub
# Al arrancar (y cada 6 h) se mira la última release de GitHub. Si es más nueva, la interfaz avisa y ofrece
# «Actualizar ahora»; con «actualizar_auto» se instala sola en cuanto SoulDJ no está buscando ni descargando.
# Instalado: se baja el instalador de esa plataforma y un pequeño script lo aplica cuando SoulDJ se cierra y lo
# vuelve a abrir. Versión de código (C:\SOULSEEK): se bajan los archivos del programa y se reinicia.
UPD = {"ultima": None, "estado": "", "progreso": 0, "error": "", "comprobado": 0}
REPO_API = "https://api.github.com/repos/Rojopelos/souldj/releases/latest"


def _ver(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "")[:3]) or (0,)


def _asset_plataforma(assets):
    nombres = {x.get("name", ""): x for x in assets}
    if sys.platform == "win32":
        quiero = ["SoulDJ-Setup.exe"]
    elif sys.platform == "darwin":
        import platform
        arm = platform.machine().lower() in ("arm64", "aarch64")
        quiero = ["SoulDJ-macOS-AppleSilicon.dmg" if arm else "SoulDJ-macOS-Intel.dmg"]
    else:
        quiero = ["SoulDJ-Linux-x64.tar.gz"]
    for q in quiero:
        if q in nombres:
            return nombres[q]
    return None


def comprobar_actualizacion():
    try:
        req = urllib.request.Request(REPO_API, headers={"User-Agent": "SoulDJ/%s" % APP_VERSION, "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            d = json.loads(r.read().decode("utf-8"))
        UPD["comprobado"] = time.time()
        tag = d.get("tag_name", "")
        if _ver(tag) > _ver(APP_VERSION):
            UPD["ultima"] = {"version": tag.lstrip("v"), "tag": tag, "url": d.get("html_url", ""),
                             "notas": (d.get("body") or "")[:4000], "asset": _asset_plataforma(d.get("assets", [])),
                             "zip": "https://codeload.github.com/Rojopelos/souldj/zip/refs/tags/%s" % tag}
        else:
            UPD["ultima"] = None
    except Exception as e:
        UPD["error_check"] = str(e)[:200]


def bajar(url, destino):
    req = urllib.request.Request(url, headers={"User-Agent": "SoulDJ/%s" % APP_VERSION})
    with urllib.request.urlopen(req, timeout=60) as r, open(destino + ".part", "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        hecho = 0
        while True:
            b = r.read(1 << 16)
            if not b:
                break
            f.write(b)
            hecho += len(b)
            if total:
                UPD["progreso"] = int(hecho * 100 / total)
    os.replace(destino + ".part", destino)


def _lanzar_ayudante(script, ext):
    path = os.path.join(TMP_DIR, "actualizar_souldj" + ext)
    with open(path, "w", encoding="utf-8", newline="\r\n" if ext == ".cmd" else "\n") as f:
        f.write(script)
    if ext == ".cmd":
        subprocess.Popen(["cmd", "/c", path], cwd=TMP_DIR, creationflags=0x00000008 | 0x00000200, close_fds=True)
    else:
        os.chmod(path, 0o755)
        subprocess.Popen(["/bin/sh", path], cwd=TMP_DIR, start_new_session=True, close_fds=True,
                         stdout=open(os.path.join(LOG_DIR, "actualizacion.log"), "ab"), stderr=subprocess.STDOUT)


def instalar_actualizacion():
    u = UPD["ultima"]
    if not u or UPD["estado"] in ("bajando", "instalando"):
        return
    UPD["estado"], UPD["progreso"], UPD["error"] = "bajando", 0, ""
    pid = os.getpid()
    try:
        os.makedirs(TMP_DIR, exist_ok=True)
        if not FROZEN:
            # versión de código: se reemplazan los archivos del programa (no la configuración, el estado ni los logs)
            z = os.path.join(TMP_DIR, "souldj-%s.zip" % u["version"])
            bajar(u["zip"], z)
            UPD["estado"] = "instalando"
            import zipfile
            with zipfile.ZipFile(z) as zf:
                for n in zf.namelist():
                    partes = n.split("/", 1)
                    if len(partes) < 2 or not partes[1].startswith("app/") or n.endswith("/"):
                        continue
                    rel = partes[1][4:]
                    if rel.split("/")[0] in ("config.json", "estado", "logs", "tmp") or not rel:
                        continue
                    dst = os.path.join(APP_DIR, *rel.split("/"))
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    with zf.open(n) as src, open(dst + ".new", "wb") as out:
                        shutil.copyfileobj(src, out)
                    os.replace(dst + ".new", dst)
            os.remove(z)
            log_write("actualizacion", "Actualizado a %s (archivos del programa)" % u["version"])
            reiniciar_app()
            return
        a = u.get("asset")
        if not a:
            raise RuntimeError("Esta versión no trae instalador para tu sistema")
        dest = os.path.join(TMP_DIR, a["name"])
        bajar(a["browser_download_url"], dest)
        UPD["estado"] = "instalando"
        if sys.platform == "win32":
            exe = sys.executable
            _lanzar_ayudante(
                '@echo off\r\n'
                ':espera\r\n'
                'tasklist /fi "PID eq %d" | find "%d" >nul && (ping -n 2 127.0.0.1 >nul & goto espera)\r\n'
                '"%s" /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CLOSEAPPLICATIONS\r\n'
                'start "" "%s"\r\n' % (pid, pid, dest, exe), ".cmd")
        elif sys.platform == "darwin":
            app_bundle = os.path.abspath(os.path.join(os.path.dirname(sys.executable), "..", ".."))
            if not app_bundle.endswith(".app"):
                raise RuntimeError("No encuentro SoulDJ.app")
            mnt = os.path.join(TMP_DIR, "dmg_montado")
            _lanzar_ayudante(
                'while kill -0 %d 2>/dev/null; do sleep 1; done\n'
                'APP="%s"; DMG="%s"; MNT="%s"\n'
                'mkdir -p "$MNT" && hdiutil attach "$DMG" -nobrowse -quiet -mountpoint "$MNT" || { open "$DMG"; exit 1; }\n'
                'rm -rf "$APP.nuevo" && ditto "$MNT/SoulDJ.app" "$APP.nuevo" && rm -rf "$APP.viejo" && mv "$APP" "$APP.viejo" '
                '&& mv "$APP.nuevo" "$APP" && rm -rf "$APP.viejo" || { hdiutil detach "$MNT" -quiet; open "$DMG"; exit 1; }\n'
                'hdiutil detach "$MNT" -quiet\n'
                'xattr -dr com.apple.quarantine "$APP" 2>/dev/null\n'
                'open "$APP"\n' % (pid, app_bundle, dest, mnt), ".sh")
        else:
            inst = os.path.dirname(os.path.abspath(sys.executable))
            _lanzar_ayudante(
                'while kill -0 %d 2>/dev/null; do sleep 1; done\n'
                'T="%s"; rm -rf "$T" && mkdir -p "$T" && tar -xzf "%s" -C "$T" && cp -a "$T/SoulDJ/." "%s/" && rm -rf "$T"\n'
                'nohup "%s" >/dev/null 2>&1 &\n' % (pid, os.path.join(TMP_DIR, "nueva"), dest, inst, sys.executable), ".sh")
        log_write("actualizacion", "Instalando %s con %s" % (u["version"], a["name"]))
        threading.Timer(1.0, lambda: shutdown("actualización a %s" % u["version"])).start()
    except Exception as e:
        UPD["estado"], UPD["error"] = "error", str(e)[:300]
        log_write("actualizacion", traceback.format_exc())


def vigilante_actualizaciones():
    time.sleep(20)
    while True:
        comprobar_actualizacion()
        if UPD["ultima"] and CFG.get("actualizar_auto") and UPD["estado"] not in ("bajando", "instalando", "error"):
            while STATE["busy"] or BATCH["running"]:
                time.sleep(30)
            instalar_actualizacion()
        time.sleep(6 * 3600)


def reiniciar_app():
    if FROZEN:
        cmd = [sys.executable, "--reinicio"]
    else:
        exe = sys.executable
        if sys.platform == "win32" and exe.lower().endswith("python.exe"):
            w = exe[:-10] + "pythonw.exe"
            exe = w if os.path.exists(w) else exe
        cmd = [exe, os.path.abspath(__file__), "--reinicio"]
    kw = {"cwd": os.path.dirname(os.path.abspath(__file__)), "close_fds": True}
    if sys.platform == "win32":
        kw["creationflags"] = 0x00000008 | 0x00000200   # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    subprocess.Popen(cmd, **kw)
    threading.Timer(0.8, lambda: shutdown("reinicio por actualización")).start()


def shutdown(reason=""):
    """Guarda el estado, para Sockseek y cierra SoulDJ."""
    log_write("salida", "Cierre: %s" % reason)
    STATE["stop"] = True
    try:
        with LOCK:
            save_state()
    except Exception:
        pass
    for pr in list(CURRENT_PROC.values()):
        if pr:
            try:
                pr.kill()
            except Exception:
                pass
    parar_daemon()
    os._exit(0)


# ----------------------------------------------------------------- acceso desde el móvil
# Un segundo servidor, solo si lo activas, escucha en tu red local (0.0.0.0, puerto 8766) para controlar SoulDJ
# desde el móvil en la misma Wi-Fi. Toda petición necesita el código secreto que va en el QR; sin él, nada.

class ServidorRemoto(ThreadingHTTPServer):
    remoto = True
    daemon_threads = True


REMOTO = {"srv": None, "error": ""}


def ip_local():
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))   # no envía nada: solo averigua por qué tarjeta de red saldría
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def token_movil():
    if not CFG.get("token_movil"):
        import secrets
        CFG["token_movil"] = secrets.token_urlsafe(9)
        save_config()
    return CFG["token_movil"]


def url_movil():
    return "http://%s:%d/m?k=%s" % (ip_local(), CFG.get("puerto_movil", 8766), token_movil())


def remoto_activar(on):
    if on and not REMOTO["srv"]:
        try:
            srv = ServidorRemoto(("0.0.0.0", CFG.get("puerto_movil", 8766)), Handler)
        except OSError as e:
            REMOTO["error"] = "No se pudo abrir el puerto %s: %s" % (CFG.get("puerto_movil", 8766), e.strerror or e)
            return False
        REMOTO["srv"], REMOTO["error"] = srv, ""
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    elif not on and REMOTO["srv"]:
        srv, REMOTO["srv"] = REMOTO["srv"], None
        threading.Thread(target=srv.shutdown, daemon=True).start()
    CFG["acceso_movil"] = bool(on)
    save_config()
    return True


def resumen_movil():
    """Lo justo para el móvil (el estado completo pesa varios MB)."""
    ts = STATE["tracks"]
    err = [t for t in ts if t["status"] in ("error", "no encontrado") and not t.get("final")]
    bajando = [{"id": t["id"], "t": "%s - %s" % (t.get("artist"), t.get("title")) if t.get("artist") else t.get("title"),
                "p": (t.get("prog") or {}).get("pct") if isinstance(t.get("prog"), dict) else None,
                "v": (t.get("prog") or {}).get("speed", 0) if isinstance(t.get("prog"), dict) else 0,
                "l": (t.get("lista") or "")[:-4]} for t in ts if t["status"] == "descargando"]
    listas = []
    for l in STATE.get("listas", []):
        lt = [t for t in ts if t.get("lista") == l]
        listas.append({"n": l[:-4] if l.lower().endswith(".csv") else l, "total": len(lt), "ok": sum(1 for t in lt if t.get("final"))})
    return {"version": APP_VERSION, "busy": STATE["busy"], "estado": estado_actual(), "pausa": en_pausa(),
            "speed": velocidad_total(), "total": len(ts), "ok": sum(1 for t in ts if t.get("final")),
            "marcha": sum(1 for t in ts if t["status"] in ACTIVE_STATES),
            "pendientes": [t["id"] for t in ts if not t.get("final") and t["status"] in ("pendiente", "encontrado")],
            "errores": [{"id": t["id"], "t": "%s - %s" % (t.get("artist"), t.get("title")) if t.get("artist") else t.get("title"),
                         "e": (t.get("error") or "")[:160]} for t in err[:30]], "n_errores": len(err),
            "interrumpidos": sum(1 for t in ts if t.get("interrumpido")),
            "bajando": bajando, "listas": listas,
            # búsquedas manuales (las 15 últimas)
            "libre": [{"id": t["id"], "t": t.get("title", ""), "s": t["status"], "f": t.get("final", ""),
                       "p": (t.get("prog") or {}).get("pct") if isinstance(t.get("prog"), dict) else None,
                       "e": (t.get("error") or "")[:140] if t["status"] not in ("en cola", "buscando", "descargando") else ""}
                      for t in STATE["libre"][:15]]}


def watchdog():
    """Cierra SoulDJ cuando se cierra la última ventana: tras el aviso de salida, si en 10 s no queda ninguna
    ventana dando señales ni llega ninguna petición (y no hay ninguna en curso, como leer un PDF grande);
    o si en 3 minutos no llega nada (Chrome ralentiza las ventanas minimizadas)."""
    while True:
        time.sleep(2)
        now = time.time()
        for cid, ts in list(CLIENTS.items()):
            if now - ts > 180:
                CLIENTS.pop(cid, None)
        quiet = now - ACTIVITY["t"]
        if ACTIVITY["en_curso"] > 0 or REMOTO["srv"]:
            continue   # con el acceso móvil activo SoulDJ sigue en marcha aunque cierres la ventana
        if not CLIENTS and LAST_BYE["t"] and now - LAST_BYE["t"] > 10 and quiet > 10:
            shutdown("ventana cerrada")
        if getattr(watchdog, "visto", False) and quiet > 180:
            shutdown("sin señal de la interfaz")
        if CLIENTS:
            watchdog.visto = True


def selftest():
    """Comprobación del ejecutable (la usa la compilación automática): carga todo y analiza un audio de prueba."""
    ensure_sockseek()
    out = {"version": APP_VERSION, "frozen": FROZEN, "platform": sys.platform, "index": os.path.isfile(os.path.join(RES_DIR, "index.html")),
           "sockseek": os.path.isfile(CFG["sockseek"]),
           "skill": os.path.isfile(os.path.join(SKILL_BUNDLED, "SKILL.md"))}
    try:
        import numpy as np, soundfile as sf
        sr = 22050
        y = np.zeros(sr * 12, dtype="float32")
        for i in range(0, len(y), int(sr * 60 / 124)):      # clics a 124 BPM
            y[i:i + 400] = np.hanning(400) * 0.9
        tone = 0.2 * np.sin(2 * np.pi * 220 * np.arange(len(y)) / sr).astype("float32")   # La
        path = os.path.join(TMP_DIR, "selftest.wav")
        sf.write(path, y + tone, sr)
        out["analisis"] = analyze_audio(path)
        import mutagen, pypdf  # noqa
        out["ok"] = bool(out["index"] and out["skill"] and out["analisis"].get("bpm"))
    except Exception as e:
        out["error"] = repr(e)
        out["ok"] = False
    with open(os.path.join(os.path.dirname(os.path.abspath(sys.executable)) if FROZEN else BASE_DIR, "selftest.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    os._exit(0 if out["ok"] else 1)


def ensure_sockseek():
    """macOS/Linux empaquetado: copia el Sockseek incluido a ~/SoulDJ (ahí se guarda también sockseek.conf)."""
    if not FROZEN or os.name == "nt":
        return
    src = os.path.join(RES_DIR, SOCKSEEK_BIN)
    dst = os.path.join(BASE_DIR, SOCKSEEK_BIN)
    try:
        if os.path.isfile(src) and (not os.path.isfile(dst) or os.path.getsize(src) != os.path.getsize(dst)):
            os.makedirs(BASE_DIR, exist_ok=True)
            shutil.copy2(src, dst)
        if os.path.isfile(dst):
            os.chmod(dst, 0o755)
            if sys.platform == "darwin":
                subprocess.run(["xattr", "-d", "com.apple.quarantine", dst], capture_output=True)
        if not os.path.isfile(CFG["sockseek"]) and os.path.isfile(dst):
            CFG["sockseek"] = dst
            save_config()
    except Exception:
        log_write("sockseek", traceback.format_exc())


def main():
    fix_std_streams()
    ensure_sockseek()
    if "--selftest" in sys.argv:
        selftest()
    from_protocol = any(str(x).lower().startswith("souldj:") for x in sys.argv[1:])
    port = CFG["puerto_web"]
    url = "http://127.0.0.1:%d/" % port
    if "--reinicio" in sys.argv:
        # reinicio pedido desde la interfaz: espera a que el SoulDJ anterior suelte el puerto; la ventana se recarga sola
        for _ in range(60):
            if not already_running(port):
                break
            time.sleep(0.5)
        from_protocol = True
    if already_running(port):
        if not from_protocol:
            open_app_window(url)
        return
    hide_console()
    register_protocol()
    if not os.path.exists(CFG["sockseek"]):
        print("No encuentro Sockseek en", CFG["sockseek"], "- edita app/config.json")
    restore_session()
    threading.Thread(target=arrancar_daemon, daemon=True).start()
    threading.Thread(target=vigilante_actualizaciones, daemon=True).start()
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    if CFG.get("acceso_movil"):
        remoto_activar(True)
    print("SoulDJ funcionando en", url)
    threading.Thread(target=watchdog, daemon=True).start()
    if not from_protocol:   # desde souldj:// la ventana ya está abierta y se recarga sola
        threading.Timer(1.0, lambda: open_app_window(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
