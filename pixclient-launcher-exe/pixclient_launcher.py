import base64
import ctypes
import io
import json
import math
import os
import random
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageTk
    HAS_PIL = True
except Exception:
    HAS_PIL = False

APP_TITLE = "PIX CLIENT LAUNCHER"
APP_VERSION = "v1"

BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

VERSIONS = [
    {
        "id": "v1.8-1.21.11",
        "brand": "PixHack",
        "label": "PixHack v1.8",
        "mc": "1.21.11",
        "mod_ver": "1.8",
        "fallback_loader": "0.19.5",
        "desc": "Klassiker fuer Minecraft 1.21.11: Visual X-Ray, OP-Sucht Radar, Smart-KillAura, 50ms ShieldBreak, Fly, PixVault-1.8 & Minigames.",
        "highlights": ["Visual X-Ray", "OP-Sucht Radar", "50ms ShieldBreak"],
        "license_files": ["pixhack_license_v1_8.dat"],
        "accent": "#b84dff",
    },
    {
        "id": "v2.0-1.21.11",
        "brand": "PixHack",
        "label": "PixHack v2.0 (1.21.11)",
        "mc": "1.21.11",
        "mod_ver": "2.0",
        "fallback_loader": "0.19.5",
        "desc": "Ultra Pass Update fuer 1.21.11: Full Self Fighting, Auto-Lava, Auto-Heal, Freecam, Visual X-Ray, 48m Radar & PixVault-2.0.",
        "highlights": ["Full Self Fighting", "Auto-Lava & Heal", "Freecam & X-Ray"],
        "license_files": ["pixhack_license_v2_0.dat"],
        "accent": "#d946ef",
    },
    {
        "id": "v2.0-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.0 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.0",
        "fallback_loader": "0.19.5",
        "desc": "26.2 Port (Java 25): Full Self Fighting Normal & Unauffaellig, Auto-Lava, Auto-Cobweb, /pix Tarnmodus & 2. Owner-Zugang.",
        "highlights": ["Self-Fight Unauff.", "Auto-Cobweb", "/pix Tarnmodus"],
        "license_files": ["pixhack_license_v2_0.dat"],
        "accent": "#e040fb",
    },
    {
        "id": "v2.1-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.1 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.1",
        "fallback_loader": "0.19.5",
        "desc": "Team-Update fuer 26.2 (Anti-Timer-Kick gefixt): /hunt, /team create|join|hunt, Lava-Merker, Auto-Cobweb & PixVault-2.1.",
        "highlights": ["/hunt & /team", "Anti-Timer-Fix", "PixVault-2.1"],
        "license_files": ["pixhack_license_v2_1.dat"],
        "accent": "#ffbe3b",
    },
    {
        "id": "v2.2-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.2 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.2",
        "fallback_loader": "0.19.5",
        "desc": "Profi-Update fuer 26.2 (Anti-Timer-Kick gefixt): Self-Fight Normal / Unauffaellig / Profi, Squad-Hunt (2-5+), Soft-Block-Abbau.",
        "highlights": ["Profi Self-Fight", "Anti-Timer-Fix", "Squad-Hunt 2-5+"],
        "license_files": ["pixhack_license_v2_2.dat"],
        "accent": "#22d3ee",
    },
    {
        "id": "v2.2-26.3",
        "brand": "Pix Client",
        "label": "Pix Client v2.2 (26.3)",
        "mc": "26.3",
        "mod_ver": "2.2",
        "fallback_loader": "0.20.1",
        "desc": "Neuester Pix Client fuer MC 26.3 (SDL3 + Anti-Timer-Fix): Profi-Modus, 1v1-Fix, Squad-Hunt 360°, Soft-Block-Abbau & /pix Tarnmodus.",
        "highlights": ["Profi + 1v1-Fix", "Anti-Timer-Fix", "MC 26.3 SDL3"],
        "license_files": ["pixclient_license_v2_2.dat", "pixhack_license_v2_2.dat"],
        "accent": "#38e58d",
    },
]

SKIN_POSES = [
    ("default", "Stehend"),
    ("marching", "Laufen"),
    ("lunging", "Kampf"),
    ("crouching", "Sneak"),
    ("head", "Kopf"),
]

FPS_BOOST_FLAGS = (
    "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=50 "
    "-XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC "
    "-XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 "
    "-XX:G1HeapRegionSize=8M -XX:G1ReservePercent=15"
)

BG = "#080412"
PANEL = "#110820"
CARD = "#1d0f36"
CARD_HOVER = "#2a164d"
BORDER = "#6f2dc2"
BORDER_DIM = "#2e1754"
TEXT = "#f7f2ff"
MUTED = "#a896cc"
ACCENT = "#b84dff"
MAGENTA = "#f04dff"
CYAN = "#22d3ee"
GOLD = "#ffbe3b"
GREEN = "#38e58d"
RED = "#ff5c77"


def init_windows_hidpi_and_appid():
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PixClient.Launcher.NextGen.6")
    except Exception:
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def resource_path(rel_path: str) -> Path:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base) / rel_path
    return Path(__file__).resolve().parent / rel_path


def get_default_mc_dir() -> Path:
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA", "")
        if appdata:
            return Path(appdata) / ".minecraft"
    elif sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "minecraft"
    return Path.home() / ".minecraft"


def get_launcher_data_dir() -> Path:
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or str(Path.home())
        base = Path(local) / "PixClientLauncher"
    else:
        base = Path.home() / ".pixclient_launcher"
    base.mkdir(parents=True, exist_ok=True)
    return base


def detect_mc_username(mc_dir: Path) -> str:
    acc_file = mc_dir / "launcher_accounts.json"
    if not acc_file.exists():
        return ""
    try:
        data = json.loads(acc_file.read_text(encoding="utf-8"))
        accounts = data.get("accounts", {})
        active_id = data.get("activeAccountLocalId", "")
        if active_id and active_id in accounts:
            prof = accounts[active_id].get("minecraftProfile") or {}
            if prof.get("name"):
                return str(prof["name"])
        for acc in accounts.values():
            prof = acc.get("minecraftProfile") or {}
            if prof.get("name"):
                return str(prof["name"])
    except Exception:
        pass
    return ""


def http_get_bytes(url: str, timeout: int = 12) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def http_get_json(url: str, timeout: int = 12):
    return json.loads(http_get_bytes(url, timeout=timeout).decode("utf-8"))


def hex_lerp(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return f"#{int(r1 + (r2 - r1) * t):02x}{int(g1 + (g2 - g1) * t):02x}{int(b1 + (b2 - b1) * t):02x}"


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def inspect_pix_jar_bytes(jar_bytes: bytes, fallback_name: str = ""):
    """Liest fabric.mod.json direkt aus einer .jar, um exakt Version (1.8/2.0/2.1/2.2) & MC (1.21.11/26.2/26.3) zu bestimmen."""
    try:
        with zipfile.ZipFile(io.BytesIO(jar_bytes), "r") as zf:
            if "fabric.mod.json" not in zf.namelist():
                return None
            meta = json.loads(zf.read("fabric.mod.json").decode("utf-8", errors="ignore"))
            mod_id = str(meta.get("id", "")).lower()
            if mod_id not in ("pixhack", "pixclient"):
                return None
            ver = str(meta.get("version", "")).strip()
            mc_dep = str((meta.get("depends") or {}).get("minecraft", ""))
            name_str = str(meta.get("name", "")) + " " + fallback_name

            mc = ""
            for cand in ("26.3", "26.2", "1.21.11"):
                if cand in mc_dep or cand in name_str:
                    mc = cand
                    break
            if not mc:
                mc = "26.3" if mod_id == "pixclient" else "26.2"

            if ver.startswith("1.8"):
                return "v1.8-1.21.11"
            if ver.startswith("2.0"):
                return "v2.0-1.21.11" if mc == "1.21.11" else "v2.0-26.2"
            if ver.startswith("2.1"):
                return "v2.1-26.2"
            if ver.startswith("2.2"):
                return "v2.2-26.3" if (mc == "26.3" or mod_id == "pixclient") else "v2.2-26.2"
    except Exception:
        return None
    return None


# ==============================================================================
# ECHTE 3D SOFTWARE-RENDER-ENGINE FUER MINECRAFT SKINS
# ==============================================================================
def make_default_neon_skin():
    skin = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(skin)
    d.rectangle((0, 0, 31, 15), fill=(26, 13, 48, 255))
    d.rectangle((8, 0, 23, 7), fill=(36, 16, 66, 255))
    d.rectangle((9, 11, 10, 12), fill=(240, 80, 255, 255))
    d.rectangle((13, 11, 14, 12), fill=(240, 80, 255, 255))
    d.rectangle((40, 8, 47, 8), fill=(184, 77, 255, 255))
    d.rectangle((40, 15, 47, 15), fill=(184, 77, 255, 255))
    d.rectangle((40, 8, 40, 15), fill=(184, 77, 255, 255))
    d.rectangle((47, 8, 47, 15), fill=(184, 77, 255, 255))
    d.rectangle((16, 16, 39, 31), fill=(30, 14, 56, 255))
    d.rectangle((22, 22, 25, 27), fill=(184, 77, 255, 255))
    d.rectangle((23, 23, 24, 26), fill=(34, 211, 238, 255))
    d.rectangle((40, 16, 55, 31), fill=(24, 11, 46, 255))
    d.rectangle((44, 28, 47, 29), fill=(184, 77, 255, 255))
    d.rectangle((32, 48, 47, 63), fill=(24, 11, 46, 255))
    d.rectangle((36, 60, 39, 61), fill=(184, 77, 255, 255))
    d.rectangle((0, 16, 15, 31), fill=(20, 9, 38, 255))
    d.rectangle((4, 29, 7, 30), fill=(140, 55, 220, 255))
    d.rectangle((16, 48, 31, 63), fill=(20, 9, 38, 255))
    d.rectangle((20, 61, 23, 62), fill=(140, 55, 220, 255))
    return skin


def _find_perspective_coeffs(dst_quad, src_quad):
    A = []
    B = []
    for (x, y), (u, v) in zip(dst_quad, src_quad):
        A.append([x, y, 1.0, 0.0, 0.0, 0.0, -u * x, -u * y])
        B.append(u)
        A.append([0.0, 0.0, 0.0, x, y, 1.0, -v * x, -v * y])
        B.append(v)
    n = 8
    for i in range(n):
        max_row = max(range(i, n), key=lambda r: abs(A[r][i]))
        if abs(A[max_row][i]) < 1e-10:
            return None
        A[i], A[max_row] = A[max_row], A[i]
        B[i], B[max_row] = B[max_row], B[i]
        piv = A[i][i]
        for j in range(i, n):
            A[i][j] /= piv
        B[i] /= piv
        for r in range(n):
            if r != i:
                f = A[r][i]
                if f != 0.0:
                    for j in range(i, n):
                        A[r][j] -= f * A[i][j]
                    B[r] -= f * B[i]
    return tuple(B)


def _rot_x(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c)


def _rot_y(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c)


def _rot_z(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])


def _v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _v_norm(a):
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-9 else (0.0, 0.0, 1.0)


def _extract_box_uvs(skin, u: int, v: int, w: int, h: int, d: int, flip_x: bool = False):
    def crop_face(x0, y0, fw, fh, fx=False):
        im = skin.crop((x0, y0, x0 + fw, y0 + fh)).convert("RGBA")
        if fx:
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        return im

    faces = {
        "front":  crop_face(u + d,         v + d, w, h, flip_x),
        "back":   crop_face(u + d + w + d, v + d, w, h, flip_x),
        "right":  crop_face(u,             v + d, d, h, flip_x),
        "left":   crop_face(u + d + w,     v + d, d, h, flip_x),
        "top":    crop_face(u + d,         v,     w, d, flip_x),
        "bottom": crop_face(u + d + w,     v,     w, d, flip_x),
    }
    if flip_x:
        faces["left"], faces["right"] = faces["right"], faces["left"]
    return faces


def _make_cuboid_mesh(size, offset, face_textures, inflate: float = 0.0):
    hw = size[0] * 0.5 + inflate
    hh = size[1] * 0.5 + inflate
    hd = size[2] * 0.5 + inflate
    ox, oy, oz = offset

    v000 = (ox - hw, oy - hh, oz - hd)
    v100 = (ox + hw, oy - hh, oz - hd)
    v110 = (ox + hw, oy + hh, oz - hd)
    v010 = (ox - hw, oy + hh, oz - hd)
    v001 = (ox - hw, oy - hh, oz + hd)
    v101 = (ox + hw, oy - hh, oz + hd)
    v111 = (ox + hw, oy + hh, oz + hd)
    v011 = (ox - hw, oy + hh, oz + hd)

    quads = [
        ("front",  [v011, v111, v101, v001]),
        ("back",   [v110, v010, v000, v100]),
        ("right",  [v010, v011, v001, v000]),
        ("left",   [v111, v110, v100, v101]),
        ("top",    [v010, v110, v111, v011]),
        ("bottom", [v001, v101, v100, v000]),
    ]
    out = []
    for fname, verts in quads:
        tex = face_textures.get(fname)
        if tex is None or tex.getbbox() is None:
            continue
        out.append((verts, tex, inflate > 0.0))
    return out


def _make_3d_sword_mesh():
    def solid_tex(w, h, color, hi=None):
        im = Image.new("RGBA", (w, h), color)
        if hi:
            px = im.load()
            for y in range(h):
                for x in range(w):
                    if (x + y) % 2 == 0:
                        px[x, y] = hi
        return im

    blade_main = solid_tex(2, 11, (182, 82, 255, 255), (232, 156, 255, 255))
    blade_edge = solid_tex(1, 11, (132, 46, 222, 255), (206, 110, 255, 255))
    guard_tex = solid_tex(5, 2, (42, 224, 140, 255), (105, 255, 185, 255))
    handle_tex = solid_tex(2, 4, (86, 54, 38, 255), (112, 72, 52, 255))
    pommel_tex = solid_tex(2, 2, (34, 211, 238, 255), (130, 245, 255, 255))

    def all_faces(f_tex, s_tex=None):
        s = s_tex or f_tex
        return {"front": f_tex, "back": f_tex, "left": s, "right": s, "top": s, "bottom": s}

    meshes = []
    meshes.extend(_make_cuboid_mesh((1.3, 1.3, 4.2), (0.0, -9.6, 0.2), all_faces(handle_tex)))
    meshes.extend(_make_cuboid_mesh((1.8, 1.8, 1.4), (0.0, -9.6, -2.2), all_faces(pommel_tex)))
    meshes.extend(_make_cuboid_mesh((1.6, 5.2, 1.5), (0.0, -9.4, 2.8), all_faces(guard_tex)))
    meshes.extend(_make_cuboid_mesh((1.0, 2.2, 11.2), (0.0, -9.0, 9.0), all_faces(blade_main, blade_edge)))
    meshes.extend(_make_cuboid_mesh((0.8, 1.4, 2.2), (0.0, -8.9, 15.2), all_faces(blade_edge)))
    return meshes


class MinecraftSkin3DRenderer:
    def __init__(self, skin_img):
        self.skin = skin_img.convert("RGBA")
        if self.skin.width != 64 or self.skin.height not in (32, 64):
            self.skin = self.skin.resize((64, 64 if self.skin.height >= 48 else 32), Image.Resampling.NEAREST)
        self.is_modern = self.skin.height >= 64
        self.is_slim = False
        if self.is_modern:
            try:
                if self.skin.getpixel((54, 20))[3] == 0:
                    self.is_slim = True
            except Exception:
                pass
        self.arm_w = 3 if self.is_slim else 4
        self._build_parts()

    def _build_parts(self):
        s = self.skin
        aw = self.arm_w

        self.head_mesh = _make_cuboid_mesh((8, 8, 8), (0, 4, 0), _extract_box_uvs(s, 0, 0, 8, 8, 8), 0.0)
        if self.is_modern:
            self.head_mesh += _make_cuboid_mesh((8, 8, 8), (0, 4, 0), _extract_box_uvs(s, 32, 0, 8, 8, 8), 0.52)

        self.body_mesh = _make_cuboid_mesh((8, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 16, 8, 12, 4), 0.0)
        if self.is_modern:
            self.body_mesh += _make_cuboid_mesh((8, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 32, 8, 12, 4), 0.32)

        self.rarm_mesh = _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 16, aw, 12, 4), 0.0)
        if self.is_modern:
            self.rarm_mesh += _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 32, aw, 12, 4), 0.30)

        if self.is_modern:
            self.larm_mesh = _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 32, 48, aw, 12, 4), 0.0)
            self.larm_mesh += _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 48, 48, aw, 12, 4), 0.30)
        else:
            self.larm_mesh = _make_cuboid_mesh((4, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 16, 4, 12, 4, flip_x=True), 0.0)

        self.rleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 16, 4, 12, 4), 0.0)
        if self.is_modern:
            self.rleg_mesh += _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 32, 4, 12, 4), 0.28)

        if self.is_modern:
            self.lleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 48, 4, 12, 4), 0.0)
            self.lleg_mesh += _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 48, 4, 12, 4), 0.28)
        else:
            self.lleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 16, 4, 12, 4, flip_x=True), 0.0)

        self.sword_mesh = _make_3d_sword_mesh()

    def render_frame(self, pose: str, t: float, width: int, height: int, cam_yaw_deg: float, cam_pitch_deg: float):
        s = math.sin(t)
        c_val = math.cos(t)

        head_rot = (s * 4.0, math.sin(t * 0.5) * 14.0, 0.0)
        body_rot = (0.0, 0.0, 0.0)
        rarm_rot = (s * 7.0, 0.0, -4.0 - s * 2.0)
        larm_rot = (-s * 7.0, 0.0, 4.0 + s * 2.0)
        rleg_rot = (0.0, 0.0, 0.0)
        lleg_rot = (0.0, 0.0, 0.0)
        hip_offset = (0.0, 0.0, 0.0)
        show_sword = False

        if pose == "marching":
            head_rot = (3.0 + s * 3.0, c_val * 7.0, 0.0)
            body_rot = (5.0, s * 4.5, 0.0)
            rarm_rot = (-s * 48.0, 0.0, -5.0)
            larm_rot = (s * 48.0, 0.0, 5.0)
            rleg_rot = (s * 44.0, 0.0, 0.0)
            lleg_rot = (-s * 44.0, 0.0, 0.0)
            hip_offset = (0.0, abs(s) * 1.4, 0.0)
        elif pose == "lunging":
            swing = s + 0.35 * math.sin(2.0 * t)
            head_rot = (-5.0, -14.0 + s * 6.0, 0.0)
            body_rot = (10.0, -16.0 + swing * 10.0, 0.0)
            rarm_rot = (58.0 + swing * 48.0, -12.0 + swing * 18.0, -10.0)
            larm_rot = (-28.0 - s * 10.0, 12.0, 16.0)
            rleg_rot = (26.0, 0.0, -3.0)
            lleg_rot = (-26.0, 0.0, 3.0)
            hip_offset = (0.0, -0.7 + abs(s) * 0.9, 1.0)
            show_sword = True
        elif pose == "crouching":
            head_rot = (-8.0 + s * 2.5, math.sin(t * 0.5) * 12.0, 0.0)
            body_rot = (28.0, 0.0, 0.0)
            rarm_rot = (24.0 + s * 5.0, 0.0, -6.0)
            larm_rot = (24.0 - s * 5.0, 0.0, 6.0)
            rleg_rot = (-12.0, 0.0, 0.0)
            lleg_rot = (-12.0, 0.0, 0.0)
            hip_offset = (0.0, -2.5, -2.5)
        elif pose == "head":
            head_rot = (s * 9.0, 0.0, 0.0)

        arm_x = 4.0 + self.arm_w * 0.5
        sh_world = (0.0, 9.8, 3.2) if pose == "crouching" else (hip_offset[0], 12.0 + hip_offset[1], hip_offset[2])

        parts_to_draw = []
        if pose == "head":
            parts_to_draw.append((self.head_mesh, (0.0, -4.0, 0.0), head_rot))
        else:
            parts_to_draw.append((self.head_mesh, sh_world, head_rot))
            parts_to_draw.append((self.body_mesh, sh_world, body_rot))
            rarm_pos = (sh_world[0] - arm_x, sh_world[1] - 2.0, sh_world[2])
            larm_pos = (sh_world[0] + arm_x, sh_world[1] - 2.0, sh_world[2])
            parts_to_draw.append((self.rarm_mesh, rarm_pos, rarm_rot))
            if show_sword:
                parts_to_draw.append((self.sword_mesh, rarm_pos, rarm_rot))
            parts_to_draw.append((self.larm_mesh, larm_pos, larm_rot))
            parts_to_draw.append((self.rleg_mesh, (hip_offset[0] - 2.0, hip_offset[1], hip_offset[2]), rleg_rot))
            parts_to_draw.append((self.lleg_mesh, (hip_offset[0] + 2.0, hip_offset[1], hip_offset[2]), lleg_rot))

        yaw_r = math.radians(cam_yaw_deg)
        pitch_r = math.radians(cam_pitch_deg)
        cam_dist = 30.0 if pose == "head" else 54.0
        focal = (width / 260.0) * (280.0 if pose == "head" else 315.0)
        center_y_world = 0.0 if pose == "head" else 3.2
        light_dir = _v_norm((0.35, 0.65, 0.75))

        render_list = []
        for mesh, pos, rot_deg in parts_to_draw:
            rx, ry, rz = math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])
            for verts, tex, is_overlay in mesh:
                cam_verts = []
                for p in verts:
                    q = _rot_z(p, rz)
                    q = _rot_x(q, rx)
                    q = _rot_y(q, ry)
                    q = (q[0] + pos[0], q[1] + pos[1] - center_y_world, q[2] + pos[2])
                    q = _rot_y(q, yaw_r)
                    q = _rot_x(q, pitch_r)
                    cam_verts.append(q)

                e1 = _v_sub(cam_verts[1], cam_verts[0])
                e2 = _v_sub(cam_verts[3], cam_verts[0])
                normal = _v_cross(e2, e1)

                proj = []
                z_sum = 0.0
                behind = False
                for cv in cam_verts:
                    zc = cam_dist - cv[2]
                    if zc < 2.0:
                        behind = True
                        break
                    sx = width * 0.5 + (cv[0] * focal) / zc
                    sy = height * 0.51 - (cv[1] * focal) / zc
                    proj.append((sx, sy))
                    z_sum += cv[2]
                if behind:
                    continue

                s_cross = (proj[1][0] - proj[0][0]) * (proj[3][1] - proj[0][1]) - (proj[1][1] - proj[0][1]) * (proj[3][0] - proj[0][0])
                if s_cross <= 0.5:
                    continue

                ndotl = max(0.0, _v_dot(_v_norm(normal), light_dir))
                shade = 0.60 + 0.44 * ndotl
                avg_z = z_sum * 0.25 + (0.20 if is_overlay else 0.0)
                render_list.append((avg_z, proj, tex, shade))

        render_list.sort(key=lambda item: item[0])
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))

        for _z, proj, tex, shade in render_list:
            xs = [p[0] for p in proj]
            ys = [p[1] for p in proj]
            min_x = max(0, int(math.floor(min(xs))) - 1)
            max_x = min(width, int(math.ceil(max(xs))) + 1)
            min_y = max(0, int(math.floor(min(ys))) - 1)
            max_y = min(height, int(math.ceil(max(ys))) + 1)
            bw, bh = max_x - min_x, max_y - min_y
            if bw <= 1 or bh <= 1:
                continue

            local_dst = [(p[0] - min_x, p[1] - min_y) for p in proj]
            tw, th = tex.size
            src_quad = [(0.0, 0.0), (float(tw), 0.0), (float(tw), float(th)), (0.0, float(th))]
            coeffs = _find_perspective_coeffs(local_dst, src_quad)
            if coeffs is None:
                continue

            shaded_tex = ImageEnhance.Brightness(tex).enhance(shade) if abs(shade - 1.0) > 0.04 else tex
            warped = shaded_tex.transform((bw, bh), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.NEAREST)
            mask = Image.new("L", (bw, bh), 0)
            ImageDraw.Draw(mask).polygon(local_dst, fill=255)
            r, g, b, a = warped.split()
            final_a = ImageChops.multiply(a, mask)
            warped = Image.merge("RGBA", (r, g, b, final_a))
            canvas.alpha_composite(warped, (min_x, min_y))

        return canvas


# ==============================================================================
# 6-SEKUNDEN CINEMATIC STARTANIMATION (FULL-WINDOW NEON CYBER-INTRO)
# ==============================================================================
class CinematicIntroOverlay:
    """
    6.0-Sekunden Startanimation direkt beim Oeffnen von Pix Client Launcher:
      0.0s - 1.4s : Cyber-Warp Starfield + Synthwave 3D-Gitter + konvergierende Energie-Cubes
      1.4s - 3.2s : Plasma-Blitz + Neon PIX CLIENT Logo-Impact + Laser-Scan + Kinetic Title
      3.2s - 5.2s : Logo gleitet nach links, echter 3D-Skin dreht sich rechts im Portal + System-Checks + Neon Ladebalken
      5.2s - 6.0s : "WILLKOMMEN, <Name>!" + Cyber-Shutter Reveal direkt in den Launcher
    """
    DURATION = 6.0

    def __init__(self, app):
        self.app = app
        self.root = app.root
        self.active = False
        self.start_t = 0.0
        self.overlay_frame = None
        self.canvas = None
        self.stars = []
        self.orbs = []
        self.logo_frames = []
        self.skin_photo_ref = None
        self._prepare_logo_zoom_frames()

    def _prepare_logo_zoom_frames(self):
        if not HAS_PIL:
            return
        p = resource_path("assets/intro_art.png")
        if not p.exists():
            return
        try:
            base = Image.open(p).convert("RGBA")
            # 12 vorgerenderte Groessen (64px -> 236px) fuer butterweiches Elastic-Pop-In
            self.logo_frames = []
            for i in range(12):
                sc = 0.28 + (i / 11.0) * 0.72
                sz = max(32, int(236 * sc))
                im = base.resize((sz, sz), Image.Resampling.LANCZOS)
                self.logo_frames.append(ImageTk.PhotoImage(im))
        except Exception:
            self.logo_frames = []

    def start(self):
        if self.active:
            return
        self.active = True
        self.start_t = time.perf_counter()

        self.stars = []
        for _ in range(52):
            ang = random.uniform(0.0, math.pi * 2.0)
            self.stars.append({
                "ang": ang,
                "dist": random.uniform(0.04, 1.0),
                "speed": random.uniform(0.45, 1.35),
                "col": random.choice(["#ffffff", MAGENTA, CYAN, ACCENT, "#d8a8ff"]),
                "w": random.choice([1, 2]),
            })

        self.orbs = []
        for i in range(10):
            self.orbs.append({
                "ang": (i / 10.0) * math.pi * 2.0,
                "col": CYAN if i % 2 == 0 else MAGENTA,
                "size": random.choice([6, 8, 10]),
            })

        # WICHTIG: tk.Canvas ueberschreibt .lift() mit tag_raise()!
        # Daher verpacken wir das Canvas in einen tk.Frame und heben den Frame sauber nach vorne.
        self.overlay_frame = tk.Frame(self.root, bg="#060210")
        self.overlay_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.overlay_frame.lift()

        self.canvas = tk.Canvas(self.overlay_frame, bg="#060210", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Button-1>", self._on_skip_click)
        self.root.bind("<Escape>", self._on_esc)
        try:
            self.root.update_idletasks()
        except Exception:
            pass
        self._tick()

    def _on_skip_click(self, _e):
        if time.perf_counter() - self.start_t >= 0.8:
            self.finish()

    def _on_esc(self, _e):
        if self.active:
            self.finish()

    def finish(self):
        if not self.active:
            return
        self.active = False
        try:
            self.root.unbind("<Escape>")
        except Exception:
            pass
        if self.canvas is not None:
            try:
                self.canvas.destroy()
            except Exception:
                pass
            self.canvas = None
        if self.overlay_frame is not None:
            try:
                self.overlay_frame.destroy()
            except Exception:
                pass
            self.overlay_frame = None
        self.app.on_intro_finished()

    def _tick(self):
        if not self.active or self.canvas is None:
            return
        elapsed = time.perf_counter() - self.start_t
        if elapsed >= self.DURATION:
            self.finish()
            return

        try:
            self._render(elapsed)
        except Exception:
            self.finish()
            return

        if self.active and self.canvas is not None:
            self.root.after(28, self._tick)  # ~35 FPS butterweich!

    def _render(self, t: float):
        c = self.canvas
        w = max(600, c.winfo_width())
        h = max(400, c.winfo_height())
        cx, cy = w // 2, h // 2
        c.delete("all")

        # Phase 4 (5.25s -> 6.0s): Cyber-Shutter Reveal (obere & untere Tuer fahren auseinander!)
        if t >= 5.25:
            open_p = ease_in_out_cubic((t - 5.25) / 0.75)
            # Da Tkinter Canvas keinen echten Alpha-Hintergrund ueber Widgets hat,
            # nutzen wir einen epischen Iris-Glow-Flash + direktes Ausblenden ab 90%
            if open_p >= 0.92:
                self.finish()
                return
            shutter_h = int((h * 0.52) * (1.0 - open_p))
            bg_col = hex_lerp("#070312", "#14082b", open_p)
            c.configure(bg=bg_col)
            # Strahlendes Portal-Licht in der Mitte beim Aufgehen
            r_glow = int(60 + open_p * max(w, h) * 0.75)
            c.create_oval(cx - r_glow, cy - r_glow // 2, cx + r_glow, cy + r_glow // 2, outline=hex_lerp(MAGENTA, CYAN, open_p), width=4)
            c.create_oval(cx - int(r_glow * 0.6), cy - int(r_glow * 0.3), cx + int(r_glow * 0.6), cy + int(r_glow * 0.3), outline="#ffffff", width=2)
            # Obere und untere Cyber-Klappen
            c.create_rectangle(0, 0, w, shutter_h, fill="#090416", outline="")
            c.create_line(0, shutter_h, w, shutter_h, fill=MAGENTA, width=3)
            c.create_rectangle(0, h - shutter_h, w, h, fill="#090416", outline="")
            c.create_line(0, h - shutter_h, w, h - shutter_h, fill=CYAN, width=3)
            pname = self.app.player_name_var.get().strip() or "Spieler"
            c.create_text(cx, cy, text=f"WILLKOMMEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 24, "bold"))
            return

        # 1. Deep-Space Synthwave Hintergrund & animiertes 3D-Bodengitter
        c.configure(bg="#060210")
        horizon_y = int(h * 0.66)
        # Glow hinter dem Horizont
        pulse = 0.5 + 0.5 * math.sin(t * 4.0)
        c.create_oval(cx - 420, horizon_y - 160, cx + 420, horizon_y + 180, fill=hex_lerp("#130628", "#230a4a", pulse), outline="")
        c.create_oval(cx - 260, horizon_y - 110, cx + 260, horizon_y + 120, fill=hex_lerp("#1f0942", "#380f73", pulse), outline="")

        # Perspektivisches Neon-Gitter am Boden (scrollt nach vorne!)
        grid_col = "#361466"
        c.create_line(0, horizon_y, w, horizon_y, fill=ACCENT, width=2)
        for i in range(-10, 11):
            bx = cx + i * int(w * 0.12)
            tx = cx + i * 26
            c.create_line(tx, horizon_y, bx, h, fill=grid_col, width=1)
        scroll = (t * 0.9) % 1.0
        for row in range(1, 10):
            depth = ((row - scroll) / 9.0) ** 1.85
            gy = int(horizon_y + depth * (h - horizon_y))
            if horizon_y < gy < h:
                c.create_line(0, gy, w, gy, fill=hex_lerp("#240c47", "#6f2dc2", depth), width=1)

        # 2. Hyperspace Starfield Warp (schnell in Phase 1, ruhig danach)
        warp_mul = 1.9 if t < 1.45 else 0.45
        for st in self.stars:
            st["dist"] += st["speed"] * warp_mul * 0.028
            if st["dist"] > 1.25:
                st["dist"] = 0.03
                st["ang"] = random.uniform(0.0, math.pi * 2.0)
            d1 = st["dist"]
            d0 = max(0.01, d1 - (0.11 if t < 1.45 else 0.025))
            rad_max = max(w, h) * 0.65
            x0 = cx + math.cos(st["ang"]) * d0 * rad_max
            y0 = (cy - 30) + math.sin(st["ang"]) * d0 * rad_max * 0.72
            x1 = cx + math.cos(st["ang"]) * d1 * rad_max
            y1 = (cy - 30) + math.sin(st["ang"]) * d1 * rad_max * 0.72
            c.create_line(x0, y0, x1, y1, fill=st["col"], width=st["w"])

        # 3. Phase 1 (0.0s -> 1.4s): Konvergierende Energie-Wuerfel + aufladender Kern
        if t < 1.4:
            p1 = t / 1.4
            core_r = int(14 + p1 * 58 + math.sin(t * 22.0) * 5)
            c.create_oval(cx - core_r * 2, cy - core_r * 2, cx + core_r * 2, cy + core_r * 2, outline=ACCENT, width=2)
            c.create_oval(cx - core_r, cy - core_r, cx + core_r, cy + core_r, fill=hex_lerp("#3d1280", MAGENTA, p1), outline="#ffffff", width=2)

            orbit_r = (1.0 - ease_in_out_cubic(p1)) * 310.0 + 20.0
            for orb in self.orbs:
                ang = orb["ang"] + t * (3.2 + p1 * 4.0)
                ox = cx + math.cos(ang) * orbit_r
                oy = cy + math.sin(ang) * orbit_r * 0.65
                s = orb["size"]
                c.create_rectangle(ox - s, oy - s, ox + s, oy + s, fill=orb["col"], outline="#ffffff", width=1)
                c.create_line(cx, cy, ox, oy, fill="#4c1b8f", width=1)

            c.create_text(cx, cy + 165, text="INITIALISIERE PIX ENGINE...", fill=CYAN, font=("Segoe UI", 12, "bold"))
        else:
            # Phase 2 & 3 (1.4s -> 5.25s): Logo Impact, Kinetic Title & Live 3D Skin Showcase!
            since_hit = t - 1.4

            # Kurzer Energie-Blitz-Ring direkt beim Impact (1.4s -> 2.1s)
            if since_hit < 0.7:
                fp = since_hit / 0.7
                fr = int(40 + fp * max(w, h) * 0.75)
                c.create_oval(cx - fr, cy - fr, cx + fr, cy + fr, outline=hex_lerp("#ffffff", MAGENTA, fp), width=max(1, int(8 * (1.0 - fp))))
                fr2 = int(20 + fp * max(w, h) * 0.55)
                c.create_oval(cx - fr2, cy - fr2, cx + fr2, cy + fr2, outline=hex_lerp(CYAN, "#220a44", fp), width=max(1, int(5 * (1.0 - fp))))

            # Ab 3.2s gleitet der Logo-Block sanft nach links, damit rechts der echte 3D-Skin erscheint!
            split_p = ease_in_out_cubic((t - 3.15) / 0.75) if t >= 3.15 else 0.0
            logo_cx = int(cx - split_p * 185)
            logo_cy = int(cy - 68)

            # Dual rotierende Neon-Ringe hinter dem Logo
            for r_rad, spd, col in ((146, 1.8, MAGENTA), (164, -1.3, CYAN)):
                ang_deg = (t * spd * 60.0) % 360.0
                c.create_arc(
                    logo_cx - r_rad, logo_cy - r_rad, logo_cx + r_rad, logo_cy + r_rad,
                    start=ang_deg, extent=110, style="arc", outline=col, width=3
                )
                c.create_arc(
                    logo_cx - r_rad, logo_cy - r_rad, logo_cx + r_rad, logo_cy + r_rad,
                    start=ang_deg + 180, extent=90, style="arc", outline=ACCENT, width=2
                )

            # Neon-Artwork Pop-In (Elastic Bounce)
            if self.logo_frames:
                pop_p = min(1.0, since_hit / 0.45)
                idx = min(len(self.logo_frames) - 1, int(pop_p * (len(self.logo_frames) - 1)))
                c.create_image(logo_cx, logo_cy, image=self.logo_frames[idx])

            # Laser-Scanline ueber das Logo (1.8s -> 2.7s)
            if 0.4 <= since_hit <= 1.35:
                sp = (since_hit - 0.4) / 0.95
                ly = int((logo_cy - 118) + sp * 236)
                c.create_line(logo_cx - 122, ly, logo_cx + 122, ly, fill=CYAN, width=3)
                c.create_line(logo_cx - 118, ly, logo_cx + 118, ly, fill="#ffffff", width=1)

            # Kinetic Typography: PIX CLIENT + Untertitel
            title_y = logo_cy + 148
            c.create_text(logo_cx + 2, title_y + 2, text="PIX CLIENT", fill="#541299", font=("Segoe UI", 34, "bold"))
            c.create_text(logo_cx, title_y, text="PIX CLIENT", fill="#ffffff", font=("Segoe UI", 34, "bold"))
            if since_hit >= 0.35:
                c.create_text(logo_cx, title_y + 34, text=f"LAUNCHER {APP_VERSION.upper()}  •  THE NEXT GENERATION  •  v1.8 – v2.2", fill=CYAN, font=("Segoe UI", 11, "bold"))

            # Phase 3 (ab 3.3s): Rechts erscheint der echte 3D-Minecraft-Skin im Holo-Portal + System-Boot-Checks!
            if split_p > 0.08:
                skin_cx = int(cx + 225)
                skin_cy = int(cy - 30)
                # Holo-Portal Podest
                prx = int(95 * split_p)
                pry = int(22 * split_p)
                c.create_oval(skin_cx - prx, skin_cy + 110 - pry, skin_cx + prx, skin_cy + 110 + pry, outline=CYAN, width=2)
                c.create_oval(skin_cx - int(prx * 0.65), skin_cy + 110 - int(pry * 0.65), skin_cx + int(prx * 0.65), skin_cy + 110 + int(pry * 0.65), fill="#170933", outline=MAGENTA, width=2)

                if HAS_PIL and self.app.renderer_3d is not None:
                    spin_yaw = -160.0 + split_p * 135.0 + (t - 3.15) * 42.0
                    fr = self.app.renderer_3d.render_frame(
                        pose="lunging",
                        t=t * 5.2,
                        width=250,
                        height=260,
                        cam_yaw_deg=spin_yaw,
                        cam_pitch_deg=11.0,
                    )
                    self.skin_photo_ref = ImageTk.PhotoImage(fr)
                    c.create_image(skin_cx, skin_cy, image=self.skin_photo_ref)

                pname = self.app.player_name_var.get().strip() or "Spieler"
                c.create_rectangle(skin_cx - 88, skin_cy - 146, skin_cx + 88, skin_cy - 122, fill="#15082b", outline=MAGENTA, width=1)
                c.create_text(skin_cx, skin_cy - 134, text=pname, fill="#ffffff", font=("Segoe UI", 10, "bold"))

                # Sequentielle System-Check-Badges links unter dem Titel
                checks = [
                    (3.40, "✔  TRUE 3D SKIN ENGINE", GREEN),
                    (3.90, "✔  FABRIC LOADER & API", CYAN),
                    (4.40, "✔  ANTI-TIMER-KICK & PROFI PVP", MAGENTA),
                ]
                by = title_y + 68
                for threshold, label, col in checks:
                    if t >= threshold:
                        c.create_rectangle(logo_cx - 155, by - 12, logo_cx + 155, by + 12, fill="#160a2c", outline=col, width=1)
                        c.create_text(logo_cx, by, text=label, fill=col, font=("Segoe UI", 9, "bold"))
                    by += 30

        # 4. Durchgehender Neon-Ladebalken ganz unten (0% -> 100% ueber 5.25s)
        prog = min(1.0, t / 5.20)
        bar_w = min(560, w - 120)
        bx1 = cx - bar_w // 2
        by1 = h - 54
        bx2 = cx + bar_w // 2
        by2 = h - 42
        c.create_rectangle(bx1, by1, bx2, by2, fill="#140826", outline="#5a26a3", width=1)
        fill_w = int((bar_w - 4) * prog)
        if fill_w > 2:
            c.create_rectangle(bx1 + 2, by1 + 2, bx1 + 2 + fill_w, by2 - 2, fill=hex_lerp(ACCENT, GREEN, prog), outline="")
            # Gluehende Spitze am Ladebalken
            c.create_oval(bx1 + fill_w - 4, by1 - 2, bx1 + fill_w + 8, by2 + 2, fill="#ffffff", outline=CYAN, width=1)

        pct = int(prog * 100)
        step_msg = (
            "LADE NEON ENGINE..." if t < 1.4 else
            ("AKTIVIERE 3D RENDERER..." if t < 3.2 else
             ("SYNCHRONISIERE FABRIC & MODS..." if t < 4.7 else "BEREIT ZUM SPIELEN!"))
        )
        c.create_text(bx1, by1 - 12, text=step_msg, fill=MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(bx2, by1 - 12, text=f"{pct}%", fill=GREEN if pct >= 95 else CYAN, font=("Segoe UI", 9, "bold"), anchor="e")

        if t >= 0.9:
            c.create_text(w - 18, h - 16, text="Klick / ESC zum Ueberspringen", fill="#6f5a96", font=("Segoe UI", 8), anchor="e")


class NeonPlayButton(tk.Canvas):
    def __init__(self, parent, text: str, command, height: int = 58):
        super().__init__(parent, height=height, bg=PANEL, highlightthickness=0, cursor="hand2")
        self.command = command
        self.btn_text = text
        self.hover = False
        self.pressed = False
        self.busy = False
        self.phase = 0.0
        self.progress = 0.0

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_text(self, text: str):
        self.btn_text = text
        self.redraw()

    def set_busy(self, busy: bool, text: str = None, progress: float = 0.0):
        self.busy = busy
        if text is not None:
            self.btn_text = text
        self.progress = max(0.0, min(1.0, progress))
        self.configure(cursor="watch" if busy else "hand2")
        self.redraw()

    def _on_enter(self, _e):
        self.hover = True
        self.redraw()

    def _on_leave(self, _e):
        self.hover = False
        self.pressed = False
        self.redraw()

    def _on_press(self, _e):
        if not self.busy:
            self.pressed = True
            self.redraw()

    def _on_release(self, _e):
        was_pressed = self.pressed
        self.pressed = False
        self.redraw()
        if was_pressed and not self.busy and self.command:
            self.command()

    def tick(self, dt: float):
        self.phase = (self.phase + dt * 2.5) % (math.pi * 2.0)
        self.redraw()

    def redraw(self):
        w = max(20, self.winfo_width())
        h = max(20, self.winfo_height())
        self.delete("all")

        pulse = 0.5 + 0.5 * math.sin(self.phase)
        if self.busy:
            fill = hex_lerp("#5e24b8", "#9c3dff", pulse)
            outline = "#e0b3ff"
            txt_col = "#ffffff"
        elif self.pressed:
            fill = "#1ea866"
            outline = "#ffffff"
            txt_col = "#06190f"
        elif self.hover:
            fill = hex_lerp("#2ae386", "#64ffb5", 0.35 + 0.45 * pulse)
            outline = "#d8ffee"
            txt_col = "#06190f"
        else:
            fill = hex_lerp("#20c472", "#38e58d", pulse)
            outline = hex_lerp("#7333cc", "#85ffc4", 0.45 + 0.4 * pulse)
            txt_col = "#06190f"

        self._round_rect(2, 2, w - 2, h - 2, 14, fill=fill, outline=outline, width=2)

        sweep_x = int(((self.phase / (math.pi * 2.0)) * (w + 150)) - 75)
        self.create_polygon(
            sweep_x, 4,
            sweep_x + 42, 4,
            sweep_x + 14, h - 4,
            sweep_x - 28, h - 4,
            fill=hex_lerp(fill, "#ffffff", 0.28 if self.hover else 0.14),
            outline="",
        )

        if self.busy and self.progress > 0.0:
            pw = int((w - 16) * self.progress)
            self.create_rectangle(8, h - 8, 8 + pw, h - 4, fill="#38e58d", outline="")

        self.create_text(w // 2, h // 2, text=self.btn_text, fill=txt_col, font=("Segoe UI", 12, "bold"))

    def _round_rect(self, x1, y1, x2, y2, r, **kwargs):
        pts = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.create_polygon(pts, smooth=True, **kwargs)


class PixClientLauncherApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"{APP_TITLE} {APP_VERSION} — The Next Generation")
        self.root.geometry("1200x710")
        self.root.minsize(1040, 640)
        self.root.configure(bg=BG)

        self._icon_refs = []
        self._set_crisp_window_icons()

        self.data_dir = get_launcher_data_dir()
        self.vault_dir = self.data_dir / "jars"
        self.fabric_cache_dir = self.data_dir / "fabric_cache"
        self.skin_cache_dir = self.data_dir / "raw_skins"
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.fabric_cache_dir.mkdir(parents=True, exist_ok=True)
        self.skin_cache_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = self.data_dir / "config.json"

        self.config = self.load_config()
        self.selected_id = self.config.get("selected_version", VERSIONS[-1]["id"])
        if not any(v["id"] == self.selected_id for v in VERSIONS):
            self.selected_id = VERSIONS[-1]["id"]

        self.version_buttons = {}
        self.pose_buttons = {}
        self.highlight_labels = []

        self.ram_var = tk.IntVar(value=int(self.config.get("ram_gb", 4)))
        self.mc_dir_var = tk.StringVar(value=self.config.get("mc_dir", str(get_default_mc_dir())))
        self.custom_launcher_var = tk.StringVar(value=self.config.get("custom_launcher", ""))
        self.anim_enabled_var = tk.BooleanVar(value=bool(self.config.get("animations", True)))

        default_player = self.config.get("player_name", "").strip()
        if not default_player:
            default_player = detect_mc_username(Path(self.mc_dir_var.get())) or "Steve"
        self.player_name_var = tk.StringVar(value=default_player)

        saved_pose = self.config.get("skin_pose", "default")
        if saved_pose not in {p[0] for p in SKIN_POSES}:
            saved_pose = "default"
        self.skin_pose_var = tk.StringVar(value=saved_pose)

        self.status_var = tk.StringVar(value="Bereit — waehle links deine Version und klicke auf START!")

        self.logo_small_photo = self._load_tk_image(resource_path("assets/logo_small.png"))
        self.logo_card_photo = self._load_tk_image(resource_path("assets/logo_card.png"))

        self.skin_pil_image = make_default_neon_skin() if HAS_PIL else None
        self.renderer_3d = MinecraftSkin3DRenderer(self.skin_pil_image) if HAS_PIL else None
        self.current_3d_photo = None

        self.skin_is_live = False
        self.skin_loading = False
        self.skin_status_note = ""
        self._skin_req_id = 0
        self._launching = False

        self.cam_yaw = -26.0
        self.cam_pitch = 10.0
        self.dragging_3d = False
        self.drag_last_x = 0
        self.drag_last_y = 0
        self.user_orbited = False

        self.window_focused = True
        self.anim_phase = 0.0
        self.pose_phase = 0.0
        self.last_anim_time = time.perf_counter()
        self.particles = self._init_particles(24)
        self.mouse_in_stage = False

        # Tiefen-Scan (liest fabric.mod.json auch in Unterordnern & ZIP-Artefakten!)
        self._import_local_jars(silent=True)

        self.build_ui()
        self.root.bind("<FocusIn>", lambda _e: setattr(self, "window_focused", True))
        self.root.bind("<FocusOut>", lambda _e: setattr(self, "window_focused", False))
        self.root.after(120, self._apply_win32_taskbar_icon)

        self.select_version(self.selected_id)
        self.load_player_skin(force_refresh=False)

        # 6-Sekunden Cinematic Startanimation starten!
        self.intro = CinematicIntroOverlay(self)
        if self.anim_enabled_var.get():
            self.root.after(40, self.intro.start)

        self._animation_loop()

    def on_intro_finished(self):
        self.draw_skin_stage()
        self.play_btn.redraw()

    def replay_intro(self):
        if hasattr(self, "intro") and not self.intro.active:
            self.intro.start()

    # ------------------------------------------------------------------
    # SCHARFES WINDOWS TASKBAR & WINDOW ICON
    # ------------------------------------------------------------------
    def _set_crisp_window_icons(self):
        photos = []
        for sz in (256, 64, 48, 32, 16):
            p = resource_path(f"assets/icons/icon_{sz}.png")
            if p.exists():
                try:
                    photos.append(tk.PhotoImage(file=str(p)))
                except Exception:
                    pass
        if photos:
            self._icon_refs = photos
            try:
                self.root.iconphoto(True, *photos)
            except Exception:
                pass
        ico = resource_path("assets/pixclient.ico")
        if sys.platform == "win32" and ico.exists():
            try:
                self.root.iconbitmap(default=str(ico))
            except Exception:
                pass

    def _apply_win32_taskbar_icon(self):
        if sys.platform != "win32":
            return
        ico = resource_path("assets/pixclient.ico")
        if not ico.exists():
            return
        try:
            self.root.update_idletasks()
            user32 = ctypes.windll.user32
            hwnd = user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x0010
            WM_SETICON = 0x0080
            hicon_big = user32.LoadImageW(0, str(ico), IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
            hicon_small = user32.LoadImageW(0, str(ico), IMAGE_ICON, 24, 24, LR_LOADFROMFILE)
            if hicon_big:
                user32.SendMessageW(hwnd, WM_SETICON, 1, hicon_big)
            if hicon_small:
                user32.SendMessageW(hwnd, WM_SETICON, 0, hicon_small)
        except Exception:
            pass

    def _load_tk_image(self, path: Path):
        if not path.exists():
            return None
        try:
            if HAS_PIL:
                return ImageTk.PhotoImage(Image.open(path))
            return tk.PhotoImage(file=str(path))
        except Exception:
            return None

    # ------------------------------------------------------------------
    # CONFIG
    # ------------------------------------------------------------------
    def load_config(self) -> dict:
        if self.config_path.exists():
            try:
                return json.loads(self.config_path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {
            "selected_version": VERSIONS[-1]["id"],
            "mc_dir": str(get_default_mc_dir()),
            "ram_gb": 4,
            "custom_launcher": "",
            "player_name": "",
            "skin_pose": "default",
            "animations": True,
            "jars": {},
        }

    def save_config(self):
        self.config["selected_version"] = self.selected_id
        self.config["mc_dir"] = self.mc_dir_var.get().strip()
        self.config["ram_gb"] = int(self.ram_var.get())
        self.config["custom_launcher"] = self.custom_launcher_var.get().strip()
        self.config["player_name"] = self.player_name_var.get().strip()
        self.config["skin_pose"] = self.skin_pose_var.get()
        self.config["animations"] = bool(self.anim_enabled_var.get())
        try:
            self.config_path.write_text(json.dumps(self.config, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def get_mc_dir(self) -> Path:
        return Path(self.mc_dir_var.get().strip() or str(get_default_mc_dir()))

    def get_version_info(self, vid: str) -> dict:
        for v in VERSIONS:
            if v["id"] == vid:
                return v
        return VERSIONS[-1]

    def set_status(self, msg: str, error: bool = False, ok: bool = False):
        self.status_var.set(msg)
        if hasattr(self, "status_lbl"):
            color = RED if error else (GREEN if ok else MUTED)
            self.status_lbl.configure(fg=color)

    # ------------------------------------------------------------------
    # UI AUFBAU (CLIPPING-FREI BEI JEDER WINDOWS-SKALIERUNG)
    # ------------------------------------------------------------------
    def build_ui(self):
        # 1. Header Bar (genug Hoehe fuer 125%/150% DPI!)
        header = tk.Frame(self.root, bg=PANEL, height=76)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        top_btns = tk.Frame(header, bg=PANEL)
        top_btns.pack(side="right", padx=14, pady=18)
        self.make_btn(top_btns, "▶ Intro", self.replay_intro, bg="#28124d", fg=CYAN).pack(side="left", padx=4)
        self.anim_btn = self.make_btn(top_btns, "Animationen: AN", self.toggle_animations, bg=CARD, fg=MAGENTA)
        self.anim_btn.pack(side="left", padx=4)
        self.make_btn(top_btns, "JARs suchen", lambda: self._import_local_jars(silent=False), bg=CARD, fg=GOLD).pack(side="left", padx=4)
        self.make_btn(top_btns, "Einstellungen", self.open_settings_dialog, bg=CARD, fg=TEXT).pack(side="left", padx=4)

        brand_wrap = tk.Frame(header, bg=PANEL)
        brand_wrap.pack(side="left", padx=16, pady=10)
        if self.logo_small_photo:
            tk.Label(brand_wrap, image=self.logo_small_photo, bg=PANEL).pack(side="left", padx=(0, 12))

        title_col = tk.Frame(brand_wrap, bg=PANEL)
        title_col.pack(side="left")
        t_row = tk.Frame(title_col, bg=PANEL)
        t_row.pack(anchor="w")
        tk.Label(t_row, text="PIX", bg=PANEL, fg="#ffffff", font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(t_row, text=" CLIENT", bg=PANEL, fg=MAGENTA, font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(t_row, text=f"  {APP_VERSION}  •  Mods v1.8 – v2.2", bg=PANEL, fg=CYAN, font=("Segoe UI", 9, "bold")).pack(side="left", pady=(3, 0))
        tk.Label(title_col, text="THE NEXT GENERATION  •  TRUE 3D ENGINE", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(1, 0))

        tk.Frame(self.root, bg=BORDER, height=2).pack(fill="x", side="top")

        # 2. Main 3-Column Grid
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=12, pady=10)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=0, minsize=250)
        body.grid_columnconfigure(1, weight=1, minsize=430)
        body.grid_columnconfigure(2, weight=0, minsize=320)

        # --- COLUMN 0: Version Switcher ---
        sidebar = tk.Frame(body, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(sidebar, text="VERSIONEN", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(10, 4))

        for v in VERSIONS:
            card_wrap = tk.Frame(sidebar, bg=CARD, cursor="hand2", highlightbackground=BORDER_DIM, highlightthickness=1)
            card_wrap.pack(fill="x", padx=9, pady=3)

            accent_bar = tk.Frame(card_wrap, bg=BORDER_DIM, width=4)
            accent_bar.pack(side="left", fill="y")

            inner = tk.Frame(card_wrap, bg=CARD)
            inner.pack(side="left", fill="both", expand=True)

            top_row = tk.Frame(inner, bg=CARD)
            top_row.pack(fill="x", padx=9, pady=(6, 1))
            lbl_name = tk.Label(top_row, text=v["label"], bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"))
            lbl_name.pack(side="left")
            lbl_mc = tk.Label(top_row, text=v["mc"], bg="#130824", fg=v["accent"], font=("Segoe UI", 7, "bold"), padx=6, pady=1)
            lbl_mc.pack(side="right")

            lbl_sub = tk.Label(inner, text="Bereit", bg=CARD, fg=MUTED, font=("Segoe UI", 8))
            lbl_sub.pack(anchor="w", padx=9, pady=(0, 5))

            for w in (card_wrap, accent_bar, inner, top_row, lbl_name, lbl_mc, lbl_sub):
                w.bind("<Button-1>", lambda _e, vid=v["id"]: self.select_version(vid))
                w.bind("<Enter>", lambda _e, vid=v["id"]: self._hover_version(vid, True))
                w.bind("<Leave>", lambda _e, vid=v["id"]: self._hover_version(vid, False))

            self.version_buttons[v["id"]] = (card_wrap, accent_bar, inner, top_row, lbl_name, lbl_mc, lbl_sub)

        badge_box = tk.Frame(sidebar, bg="#160a2c", highlightbackground="#4a1e85", highlightthickness=1)
        badge_box.pack(side="bottom", fill="x", padx=9, pady=8)
        for feat in ("✔ Fabric + Client eingebaut", "✔ Echte 3D Skin-Engine", "✔ Anti-Timer-Kick gefixt"):
            tk.Label(badge_box, text=feat, bg="#160a2c", fg="#dfd0ff", font=("Segoe UI", 8, "bold"), anchor="w").pack(fill="x", padx=10, pady=2)

        # --- COLUMN 1: Hero Card + Status + 1-Click START ---
        center = tk.Frame(body, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        center.grid(row=0, column=1, sticky="nsew", padx=(0, 10))

        hero = tk.Frame(center, bg=CARD, highlightbackground="#4b218c", highlightthickness=1)
        hero.pack(fill="x", padx=16, pady=(16, 10))

        if self.logo_card_photo:
            tk.Label(hero, image=self.logo_card_photo, bg=CARD).pack(side="left", padx=14, pady=12)

        hero_txt = tk.Frame(hero, bg=CARD)
        hero_txt.pack(side="left", fill="both", expand=True, padx=(4, 14), pady=10)

        self.det_mc_badge = tk.Label(hero_txt, text="", bg="#2a134f", fg=CYAN, font=("Segoe UI", 8, "bold"), padx=9, pady=2)
        self.det_mc_badge.pack(anchor="w")

        self.det_title = tk.Label(hero_txt, text="", bg=CARD, fg=TEXT, font=("Segoe UI", 15, "bold"), anchor="w")
        self.det_title.pack(anchor="w", pady=(4, 0))

        self.det_desc = tk.Label(hero_txt, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 9), justify="left", anchor="w")
        self.det_desc.pack(fill="x", pady=(4, 0))
        hero_txt.bind("<Configure>", lambda e: self.det_desc.configure(wraplength=max(180, e.width - 12)))

        chips_row = tk.Frame(center, bg=PANEL)
        chips_row.pack(fill="x", padx=16, pady=(2, 10))
        for _ in range(3):
            chip = tk.Label(
                chips_row, text="", bg="#1c0d36", fg="#eadcff",
                font=("Segoe UI", 8, "bold"), padx=8, pady=6,
                highlightbackground="#4d228f", highlightthickness=1
            )
            chip.pack(side="left", expand=True, fill="x", padx=3)
            self.highlight_labels.append(chip)

        info_card = tk.Frame(center, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        info_card.pack(fill="x", padx=16, pady=4)

        r_fab = tk.Frame(info_card, bg=CARD)
        r_fab.pack(fill="x", padx=12, pady=(11, 6))
        tk.Label(r_fab, text="Fabric Paket:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), width=12, anchor="w").pack(side="left")
        self.fabric_auto_lbl = tk.Label(r_fab, text="", bg=CARD, fg=GREEN, font=("Segoe UI", 9, "bold"), anchor="w")
        self.fabric_auto_lbl.pack(side="left", fill="x", expand=True)

        tk.Frame(info_card, bg="#2b1550", height=1).pack(fill="x", padx=12)

        r_jar = tk.Frame(info_card, bg=CARD)
        r_jar.pack(fill="x", padx=12, pady=6)
        tk.Label(r_jar, text="Client-Datei:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), width=12, anchor="w").pack(side="left")
        self.make_btn(r_jar, "JAR / ZIP waehlen...", self.import_mod_jar, bg="#2e1757", fg="#ffffff").pack(side="right")
        self.jar_status_lbl = tk.Label(r_jar, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 9, "bold"), anchor="w")
        self.jar_status_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        tk.Frame(info_card, bg="#2b1550", height=1).pack(fill="x", padx=12)

        r_lic = tk.Frame(info_card, bg=CARD)
        r_lic.pack(fill="x", padx=12, pady=(6, 11))
        tk.Label(r_lic, text="Lizenz:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), width=12, anchor="w").pack(side="left")
        self.make_btn(r_lic, "Ordner", self.open_current_instance_dir, bg="#261347", fg=CYAN).pack(side="right")
        self.lic_status_lbl = tk.Label(r_lic, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8), anchor="w")
        self.lic_status_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        action_bar = tk.Frame(center, bg=PANEL)
        action_bar.pack(fill="x", side="bottom", padx=16, pady=16)

        self.play_btn = NeonPlayButton(action_bar, "▶  START", self.launch_selected, height=58)
        self.play_btn.pack(fill="x")

        self.hint_lbl = tk.Label(
            action_bar,
            text="Klicke auf START — Fabric Loader, Fabric API & Pix Client werden automatisch eingerichtet und der Minecraft Launcher oeffnet sich.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 8), justify="center"
        )
        self.hint_lbl.pack(fill="x", pady=(8, 0))
        action_bar.bind("<Configure>", lambda e: self.hint_lbl.configure(wraplength=max(220, e.width - 10)))

        # --- COLUMN 2: TRUE 3D Skin Viewport ---
        right_panel = tk.Frame(body, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        right_panel.grid(row=0, column=2, sticky="nsew")

        stage_head = tk.Frame(right_panel, bg=PANEL)
        stage_head.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(stage_head, text="ECHTER 3D SKIN", bg=PANEL, fg=MAGENTA, font=("Segoe UI", 9, "bold")).pack(side="left")
        self.skin_state_lbl = tk.Label(stage_head, text="LIVE 3D", bg="#261247", fg=GREEN, font=("Segoe UI", 7, "bold"), padx=7, pady=2)
        self.skin_state_lbl.pack(side="right")

        self.stage_w = 294
        self.stage_h = 370
        self.stage_canvas = tk.Canvas(
            right_panel, width=self.stage_w, height=self.stage_h,
            bg="#080312", highlightthickness=1, highlightbackground="#56229c", cursor="fleur"
        )
        self.stage_canvas.pack(padx=12, pady=4)
        self.stage_canvas.bind("<Enter>", lambda _e: setattr(self, "mouse_in_stage", True))
        self.stage_canvas.bind("<Leave>", self._on_stage_leave)
        self.stage_canvas.bind("<ButtonPress-1>", self._on_drag_start)
        self.stage_canvas.bind("<B1-Motion>", self._on_drag_move)
        self.stage_canvas.bind("<ButtonRelease-1>", self._on_drag_end)
        self.stage_canvas.bind("<Double-Button-1>", self._reset_3d_camera)

        pose_row = tk.Frame(right_panel, bg=PANEL)
        pose_row.pack(fill="x", padx=12, pady=(4, 6))
        for idx, (pose_key, pose_label) in enumerate(SKIN_POSES):
            pose_row.grid_columnconfigure(idx, weight=1, uniform="pose")
            pb = tk.Button(
                pose_row, text=pose_label, command=lambda p=pose_key: self.set_skin_pose(p),
                bg=CARD, fg=MUTED, font=("Segoe UI", 7, "bold"),
                relief="flat", cursor="hand2", padx=2, pady=5
            )
            pb.grid(row=0, column=idx, sticky="ew", padx=2)
            self.pose_buttons[pose_key] = pb

        name_box = tk.Frame(right_panel, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        name_box.pack(fill="x", padx=12, pady=(2, 10))
        tk.Label(name_box, text="Minecraft-Name (Ziehen = 360° Drehen):", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=9, pady=(6, 2))
        n_row = tk.Frame(name_box, bg=CARD)
        n_row.pack(fill="x", padx=8, pady=(0, 8))
        self.make_btn(n_row, "Laden", self.apply_player_name, bg=ACCENT, fg="#ffffff").pack(side="right", padx=(6, 0))
        name_entry = tk.Entry(
            n_row, textvariable=self.player_name_var, bg="#100620", fg="#ffffff",
            insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold")
        )
        name_entry.pack(side="left", fill="x", expand=True, ipady=5)
        name_entry.bind("<Return>", lambda _e: self.apply_player_name())

        status_bar = tk.Frame(self.root, bg="#0c051a", height=28, highlightbackground=BORDER_DIM, highlightthickness=1)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)
        self.status_lbl = tk.Label(status_bar, textvariable=self.status_var, bg="#0c051a", fg=MUTED, font=("Segoe UI", 8))
        self.status_lbl.pack(side="left", padx=12)

    def make_btn(self, parent, text, cmd, bg=CARD, fg=TEXT):
        return tk.Button(
            parent, text=text, command=cmd, bg=bg, fg=fg,
            activebackground=CARD_HOVER, activeforeground=fg,
            font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=9, pady=4
        )

    # ------------------------------------------------------------------
    # INTERAKTIVE 3D-KAMERA & HAUPT-ANIMATION
    # ------------------------------------------------------------------
    def _init_particles(self, count: int):
        pts = []
        colors = [ACCENT, MAGENTA, CYAN, "#8c38ff", "#ff80ff"]
        for _ in range(count):
            pts.append({
                "x": random.uniform(14, 280),
                "y": random.uniform(36, 320),
                "vy": random.uniform(15.0, 38.0),
                "vx": random.uniform(-7.0, 7.0),
                "size": random.choice([2, 3, 4, 5]),
                "color": random.choice(colors),
                "is_cube": random.random() < 0.35,
                "phase": random.uniform(0, math.pi * 2),
            })
        return pts

    def _on_drag_start(self, event):
        self.dragging_3d = True
        self.drag_last_x = event.x
        self.drag_last_y = event.y

    def _on_drag_move(self, event):
        if not self.dragging_3d:
            return
        dx = event.x - self.drag_last_x
        dy = event.y - self.drag_last_y
        self.drag_last_x = event.x
        self.drag_last_y = event.y
        self.cam_yaw = (self.cam_yaw + dx * 0.9) % 360.0
        self.cam_pitch = max(-35.0, min(40.0, self.cam_pitch + dy * 0.55))
        self.user_orbited = True
        self.draw_skin_stage()

    def _on_drag_end(self, _event):
        self.dragging_3d = False

    def _on_stage_leave(self, _event):
        self.mouse_in_stage = False
        self.dragging_3d = False

    def _reset_3d_camera(self, _event=None):
        self.cam_yaw = -26.0
        self.cam_pitch = 10.0
        self.user_orbited = False
        self.draw_skin_stage()

    def toggle_animations(self):
        self.anim_enabled_var.set(not self.anim_enabled_var.get())
        self.save_config()
        self.refresh_ui()
        if not self.anim_enabled_var.get():
            self.draw_skin_stage()

    def _animation_loop(self):
        now = time.perf_counter()
        dt = min(0.08, max(0.005, now - self.last_anim_time))
        self.last_anim_time = now

        # Waehrend das 6s Intro laeuft oder Fenster keinen Fokus hat -> Hauptbuehne pausieren
        if (hasattr(self, "intro") and self.intro.active) or not self.anim_enabled_var.get() or not self.window_focused:
            self.root.after(200 if (hasattr(self, "intro") and self.intro.active) else 450, self._animation_loop)
            return

        self.anim_phase = (self.anim_phase + dt * 2.3) % (math.pi * 200.0)
        pose = self.skin_pose_var.get()
        speed = 5.4 if pose == "lunging" else (5.0 if pose == "marching" else 2.2)
        self.pose_phase = (self.pose_phase + dt * speed) % (math.pi * 200.0)

        if not self.dragging_3d and not self.user_orbited:
            if pose == "head":
                self.cam_yaw = -22.0 + math.sin(self.anim_phase * 0.55) * 32.0
                self.cam_pitch = 10.0 + math.sin(self.anim_phase * 0.7) * 6.0
            else:
                self.cam_yaw = -24.0 + math.sin(self.anim_phase * 0.45) * 18.0
                self.cam_pitch = 9.0 + math.cos(self.anim_phase * 0.35) * 3.0

        for p in self.particles:
            p["y"] -= p["vy"] * dt
            p["x"] += (p["vx"] + math.sin(self.anim_phase + p["phase"]) * 7.0) * dt
            if p["y"] < 24 or p["x"] < 8 or p["x"] > self.stage_w - 8:
                p["y"] = float(self.stage_h - 32)
                p["x"] = random.uniform(14, self.stage_w - 14)

        self.draw_skin_stage()
        self.play_btn.tick(dt)
        self.root.after(38, self._animation_loop)

    def draw_skin_stage(self):
        c = self.stage_canvas
        w, h = self.stage_w, self.stage_h
        cx = w // 2
        c.delete("all")

        pulse = 0.5 + 0.5 * math.sin(self.anim_phase * 1.1)
        aura_outer = hex_lerp("#190734", "#320e68", pulse)
        aura_inner = hex_lerp("#290c54", "#571aa0", pulse)

        c.create_oval(cx - 132, 36, cx + 132, 304, fill="#0e051f", outline="")
        c.create_oval(cx - 98, 64, cx + 98, 270, fill=aura_outer, outline="")
        c.create_oval(cx - 64, 96, cx + 64, 232, fill=aura_inner, outline="")

        for p in self.particles:
            px, py, s = int(p["x"]), int(p["y"]), p["size"]
            if p["is_cube"]:
                c.create_rectangle(px - s, py - s, px + s, py + s, fill=p["color"], outline="#f6dcff", width=1)
            else:
                c.create_oval(px - s // 2, py - s // 2, px + s // 2, py + s // 2, fill=p["color"], outline="")

        ped_y = 300
        ring_col1 = hex_lerp(ACCENT, MAGENTA, pulse)
        ring_col2 = hex_lerp(CYAN, ACCENT, 1.0 - pulse)

        rx1 = 94 + int(3 * math.sin(self.anim_phase * 1.4))
        ry1 = 23 + int(1.5 * math.cos(self.anim_phase * 1.4))
        c.create_oval(cx - rx1, ped_y - ry1, cx + rx1, ped_y + ry1, outline=ring_col1, width=2)

        rx2 = 64 + int(2 * math.cos(self.anim_phase * 1.8))
        c.create_oval(cx - rx2, ped_y - 15, cx + rx2, ped_y + 15, fill="#160830", outline=ring_col2, width=2)

        for offset in (0.0, math.pi):
            ang = self.anim_phase * 1.6 + offset
            ox = cx + math.cos(ang) * rx1
            oy = ped_y + math.sin(ang) * ry1
            c.create_oval(ox - 4, oy - 4, ox + 4, oy + 4, fill="#ffffff", outline=MAGENTA, width=1)

        bob = math.sin(self.anim_phase * 1.3) * 3.0
        shadow_r = int(38 - bob * 0.7)
        c.create_oval(cx - shadow_r, ped_y - 8, cx + shadow_r, ped_y + 8, fill="#070210", outline="")

        pose = self.skin_pose_var.get()
        if HAS_PIL and self.renderer_3d is not None:
            pil_frame = self.renderer_3d.render_frame(
                pose=pose,
                t=self.pose_phase,
                width=264,
                height=274,
                cam_yaw_deg=self.cam_yaw,
                cam_pitch_deg=self.cam_pitch,
            )
            self.current_3d_photo = ImageTk.PhotoImage(pil_frame)
            c.create_image(cx, int(172 + bob), image=self.current_3d_photo)

        pname = self.player_name_var.get().strip() or "Spieler"
        tag_y = 20
        tag_w = max(84, min(244, len(pname) * 8 + 28))
        c.create_rectangle(cx - tag_w // 2, tag_y - 11, cx + tag_w // 2, tag_y + 11, fill="#130726", outline=ACCENT, width=1)
        c.create_text(cx, tag_y, text=pname, fill="#ffffff", font=("Segoe UI", 9, "bold"))

        pose_name = dict(SKIN_POSES).get(pose, "Stehend")
        if self.skin_loading:
            bottom_txt = f"Lade 3D Skin '{pname}'..."
            col = CYAN
        elif self.skin_status_note:
            bottom_txt = f"{self.skin_status_note}  •  3D {pose_name}"
            col = GOLD
        else:
            bottom_txt = f"3D Live: {pose_name}  •  Ziehen = 360°"
            col = GREEN
        c.create_rectangle(8, h - 26, w - 8, h - 5, fill="#110622", outline="#3c1b6e", width=1)
        c.create_text(cx, h - 15, text=bottom_txt, fill=col, font=("Segoe UI", 8, "bold"))

    # ------------------------------------------------------------------
    # RAW 64x64 SKIN LOADER
    # ------------------------------------------------------------------
    def apply_player_name(self):
        name = self.player_name_var.get().strip()
        if not name:
            return
        self.save_config()
        self.load_player_skin(force_refresh=True)

    def set_skin_pose(self, pose: str):
        self.skin_pose_var.set(pose)
        self.pose_phase = 0.0
        self.user_orbited = False
        self.cam_yaw = -32.0 if pose in ("lunging", "crouching") else -26.0
        self.cam_pitch = 11.0
        self.save_config()
        self.refresh_ui()
        self.draw_skin_stage()

    def load_player_skin(self, force_refresh: bool = False):
        if not HAS_PIL:
            return
        name = self.player_name_var.get().strip()
        if not name:
            return
        safe_key = "".join(ch for ch in name.lower() if ch.isalnum() or ch == "_") or "steve"
        cache_file = self.skin_cache_dir / f"{safe_key}.png"

        self._skin_req_id += 1
        req_id = self._skin_req_id

        if cache_file.exists() and not force_refresh:
            if self._apply_raw_skin_bytes(cache_file.read_bytes()):
                self.skin_loading = False
                self.skin_is_live = True
                self.skin_status_note = ""
                self.skin_state_lbl.configure(text="LIVE 3D", fg=GREEN)
                self.draw_skin_stage()
                return

        self.skin_loading = True
        self.skin_status_note = ""
        self.skin_state_lbl.configure(text="LADE...", fg=GOLD)
        self.draw_skin_stage()

        def worker():
            raw_bytes = self._download_raw_skin_png(name)
            if raw_bytes:
                try:
                    cache_file.write_bytes(raw_bytes)
                except Exception:
                    pass
                self.root.after(0, lambda: self._finish_skin_load(req_id, raw_bytes, name))
            else:
                self.root.after(0, lambda: self._fail_skin_load(req_id, name))

        threading.Thread(target=worker, daemon=True).start()

    def _download_raw_skin_png(self, name: str):
        q_name = urllib.parse.quote(name)
        for url in (f"https://mc-heads.net/skin/{q_name}", f"https://minotar.net/skin/{q_name}"):
            try:
                data = http_get_bytes(url, timeout=10)
                if data and len(data) > 120:
                    im = Image.open(io.BytesIO(data))
                    if im.width == 64 and im.height in (32, 64):
                        return data
            except Exception:
                continue

        try:
            prof = http_get_json(f"https://api.mojang.com/users/profiles/minecraft/{q_name}", timeout=10)
            uuid = prof.get("id")
            if uuid:
                sess = http_get_json(f"https://sessionserver.mojang.com/session/minecraft/profile/{uuid}", timeout=10)
                for prop in sess.get("properties", []):
                    if prop.get("name") == "textures" and prop.get("value"):
                        decoded = json.loads(base64.b64decode(prop["value"]).decode("utf-8"))
                        skin_url = decoded.get("textures", {}).get("SKIN", {}).get("url")
                        if skin_url:
                            data = http_get_bytes(skin_url, timeout=12)
                            if data and len(data) > 120:
                                return data
        except Exception:
            pass
        return None

    def _apply_raw_skin_bytes(self, raw_bytes: bytes) -> bool:
        try:
            img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
            if img.width < 32 or img.height < 32:
                return False
            self.skin_pil_image = img
            self.renderer_3d = MinecraftSkin3DRenderer(img)
            return True
        except Exception:
            return False

    def _finish_skin_load(self, req_id: int, raw_bytes: bytes, name: str):
        if req_id != self._skin_req_id:
            return
        self.skin_loading = False
        if self._apply_raw_skin_bytes(raw_bytes):
            self.skin_is_live = True
            self.skin_status_note = ""
            self.skin_state_lbl.configure(text="LIVE 3D", fg=GREEN)
            self.set_status(f"Echter 3D-Skin fuer '{name}' geladen! Ziehe mit der Maus zum 360°-Drehen.", ok=True)
        else:
            self.skin_status_note = "Neon-Skin"
            self.skin_state_lbl.configure(text="3D NEON", fg=GOLD)
        self.draw_skin_stage()

    def _fail_skin_load(self, req_id: int, name: str):
        if req_id != self._skin_req_id:
            return
        self.skin_loading = False
        self.skin_is_live = False
        self.skin_pil_image = make_default_neon_skin()
        self.renderer_3d = MinecraftSkin3DRenderer(self.skin_pil_image)
        self.skin_status_note = "Offline"
        self.skin_state_lbl.configure(text="3D NEON", fg=MAGENTA)
        self.draw_skin_stage()

    # ------------------------------------------------------------------
    # FABRIC LOADER + FABRIC API AUTO-INSTALLER (MODRINTH + MAVEN FALLBACK)
    # ------------------------------------------------------------------
    def _load_fabric_manifest(self) -> dict:
        mf = resource_path("assets/fabric/manifest.json")
        if mf.exists():
            try:
                return json.loads(mf.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {}

    def has_bundled_fabric_for(self, mc_ver: str) -> bool:
        return (
            resource_path(f"assets/fabric/profile-{mc_ver}.json").exists()
            and resource_path(f"assets/fabric/fabric-api-{mc_ver}.jar").exists()
        )

    def find_installed_fabric_version(self, mc_ver: str):
        versions_dir = self.get_mc_dir() / "versions"
        if not versions_dir.exists():
            return None
        matches = []
        suffix = f"-{mc_ver}"
        for entry in versions_dir.iterdir():
            if entry.is_dir() and entry.name.startswith("fabric-loader-") and entry.name.endswith(suffix):
                if (entry / f"{entry.name}.json").exists():
                    matches.append(entry.name)
        if not matches:
            return None
        matches.sort(reverse=True)
        return matches[0]

    def ensure_fabric_loader_installed(self, vinfo: dict) -> str:
        mc_ver = vinfo["mc"]
        existing = self.find_installed_fabric_version(mc_ver)
        if existing:
            return existing

        mc_dir = self.get_mc_dir()
        versions_dir = mc_dir / "versions"
        versions_dir.mkdir(parents=True, exist_ok=True)
        profile_data = None

        bundled_json = resource_path(f"assets/fabric/profile-{mc_ver}.json")
        if bundled_json.exists():
            try:
                profile_data = json.loads(bundled_json.read_text(encoding="utf-8"))
            except Exception:
                profile_data = None

        cached_json = self.fabric_cache_dir / f"profile-{mc_ver}.json"
        if profile_data is None and cached_json.exists():
            try:
                profile_data = json.loads(cached_json.read_text(encoding="utf-8"))
            except Exception:
                profile_data = None

        if profile_data is None:
            loader_ver = vinfo.get("fallback_loader", "0.19.5")
            try:
                meta_list = http_get_json(f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(mc_ver)}?limit=1", timeout=12)
                if isinstance(meta_list, list) and meta_list and meta_list[0].get("loader", {}).get("version"):
                    loader_ver = meta_list[0]["loader"]["version"]
            except Exception:
                pass
            prof_url = f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(mc_ver)}/{urllib.parse.quote(loader_ver)}/profile/json"
            raw_json = http_get_bytes(prof_url, timeout=15)
            profile_data = json.loads(raw_json.decode("utf-8"))
            try:
                cached_json.write_bytes(raw_json)
            except Exception:
                pass

        version_id = profile_data.get("id") or f"fabric-loader-{vinfo.get('fallback_loader', '0.19.5')}-{mc_ver}"
        target_dir = versions_dir / version_id
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / f"{version_id}.json").write_text(json.dumps(profile_data, indent=2), encoding="utf-8")
        return version_id

    def ensure_fabric_api_jar(self, mc_ver: str):
        manifest = self._load_fabric_manifest()
        nice_name = manifest.get(mc_ver, {}).get("api_filename", f"fabric-api-{mc_ver}.jar")

        bundled_api = resource_path(f"assets/fabric/fabric-api-{mc_ver}.jar")
        if bundled_api.exists():
            return bundled_api, nice_name

        cached_api = self.fabric_cache_dir / f"fabric-api-{mc_ver}.jar"
        if cached_api.exists() and cached_api.stat().st_size > 10_000:
            return cached_api, nice_name

        # 1. Modrinth API
        try:
            q = urllib.parse.urlencode({"loaders": '["fabric"]', "game_versions": json.dumps([mc_ver])})
            versions = http_get_json(f"https://api.modrinth.com/v2/project/P7dR8mSH/version?{q}", timeout=15)
            if isinstance(versions, list) and versions:
                files = versions[0].get("files") or []
                chosen = next((f for f in files if f.get("primary")), files[0] if files else None)
                if chosen and chosen.get("url"):
                    data = http_get_bytes(chosen["url"], timeout=35)
                    if data and len(data) > 10_000:
                        cached_api.write_bytes(data)
                        return cached_api, chosen.get("filename", f"fabric-api-{mc_ver}.jar")
        except Exception:
            pass

        # 2. Offizielles Fabric Maven Fallback (100% stabil fuer 1.21.11, 26.2 & 26.3!)
        try:
            xml = http_get_bytes("https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml", timeout=15).decode("utf-8", errors="ignore")
            suffix = f"+{mc_ver}</version>"
            matches = []
            for part in xml.split("<version>")[1:]:
                if suffix in part:
                    ver = part.split("</version>", 1)[0].strip()
                    if ver.endswith(f"+{mc_ver}"):
                        matches.append(ver)
            if matches:
                best = matches[-1]
                jar_url = f"https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/{best}/fabric-api-{best}.jar"
                data = http_get_bytes(jar_url, timeout=40)
                if data and len(data) > 10_000:
                    cached_api.write_bytes(data)
                    return cached_api, f"fabric-api-{best}.jar"
        except Exception:
            pass

        return None, nice_name

    # ------------------------------------------------------------------
    # CLIENT-JARS (BUNDLED + DEEP AUTO-SCANNER FUER JARS & GITHUB-ZIPS)
    # ------------------------------------------------------------------
    def get_bundled_mod_jar(self, vid: str):
        p = resource_path(f"assets/bundled_mods/{vid}.jar")
        if p.exists() and p.stat().st_size > 5_000:
            return p
        return None

    def get_stored_mod_jar(self, vid: str):
        p = self.config.get("jars", {}).get(vid)
        if p and Path(p).exists():
            return Path(p)
        return self.get_bundled_mod_jar(vid)

    def _store_jar_bytes_for(self, vid: str, filename: str, raw_bytes: bytes):
        dest_dir = self.vault_dir / vid
        dest_dir.mkdir(parents=True, exist_ok=True)
        for old in dest_dir.glob("*.jar"):
            old.unlink(missing_ok=True)
        dest = dest_dir / filename
        dest.write_bytes(raw_bytes)
        self.config.setdefault("jars", {})[vid] = str(dest)

    def _store_jar_for(self, vid: str, src: Path):
        self._store_jar_bytes_for(vid, src.name, src.read_bytes())

    def _import_local_jars(self, silent: bool = True) -> int:
        """
        Tiefen-Scanner: durchsucht .minecraft/mods, .minecraft/pixclient_instances,
        Downloads (inkl. Unterordner & GitHub-Artefakt-.zip Dateien!) und Desktop.
        Liest fabric.mod.json direkt aus jeder .jar fuer 100% exakte Zuordnung!
        """
        found = 0
        mc_dir = self.get_mc_dir()
        scan_roots = [
            (mc_dir / "mods", 1),
            (mc_dir / "pixclient_instances", 2),
            (Path.home() / "Downloads", 2),
            (Path.home() / "Desktop", 1),
        ]

        jar_candidates = []
        zip_candidates = []

        for base_dir, max_depth in scan_roots:
            if not base_dir.exists():
                continue
            for root_str, dirs, files in os.walk(base_dir):
                rel_depth = len(Path(root_str).relative_to(base_dir).parts)
                if rel_depth >= max_depth:
                    dirs[:] = []
                for fn in files:
                    low = fn.lower()
                    if "sources" in low or "fabric-api" in low:
                        continue
                    fp = Path(root_str) / fn
                    if low.endswith(".jar") and ("pix" in low):
                        jar_candidates.append(fp)
                    elif low.endswith(".zip") and ("pix" in low) and ("jar" in low or "1.21" in low or "v1.8" in low or "v2." in low):
                        if fp.stat().st_size < 15_000_000:
                            zip_candidates.append(fp)

        # 1. Direkte .jar Dateien pruefen (via fabric.mod.json!)
        for jar in jar_candidates:
            try:
                raw = jar.read_bytes()
                vid = inspect_pix_jar_bytes(raw, jar.name)
                if vid and not self.get_stored_mod_jar(vid):
                    self._store_jar_bytes_for(vid, jar.name, raw)
                    found += 1
            except Exception:
                continue

        # 2. GitHub-Artefakt-.zip Dateien in Downloads durchsuchen & .jar automatisch extrahieren!
        for zpath in zip_candidates:
            try:
                with zipfile.ZipFile(zpath, "r") as zf:
                    for name in zf.namelist():
                        low = name.lower()
                        if low.endswith(".jar") and "sources" not in low and "fabric-api" not in low:
                            raw = zf.read(name)
                            inner_name = Path(name).name
                            vid = inspect_pix_jar_bytes(raw, zpath.name + " " + inner_name)
                            if vid and not self.get_stored_mod_jar(vid):
                                self._store_jar_bytes_for(vid, inner_name, raw)
                                found += 1
            except Exception:
                continue

        if found > 0:
            self.save_config()
        if not silent:
            self.refresh_ui()
            if found > 0:
                self.set_status(f"{found} Client-JAR(s) automatisch gefunden & eingebunden!", ok=True)
            else:
                self.set_status("Keine weiteren PixHack/PixClient JARs oder Artefakt-ZIPs gefunden.")
        return found

    def import_mod_jar(self) -> bool:
        vinfo = self.get_version_info(self.selected_id)
        path = filedialog.askopenfilename(
            title=f"Waehle eine .jar (oder GitHub Artefakt-.zip) fuer {vinfo['label']}",
            filetypes=[("Minecraft Mod JAR / ZIP", "*.jar *.zip"), ("Alle Dateien", "*.*")]
        )
        if not path:
            return False
        src = Path(path)
        if src.suffix.lower() == ".zip":
            try:
                with zipfile.ZipFile(src, "r") as zf:
                    jars = [n for n in zf.namelist() if n.lower().endswith(".jar") and "sources" not in n.lower()]
                    if not jars:
                        messagebox.showwarning("Keine JAR im ZIP", "In dieser ZIP-Datei wurde keine kompilierte .jar gefunden.")
                        return False
                    inner = jars[0]
                    self._store_jar_bytes_for(self.selected_id, Path(inner).name, zf.read(inner))
                    self.save_config()
                    self.refresh_ui()
                    self.set_status(f"{Path(inner).name} aus ZIP extrahiert & fuer {vinfo['label']} verknuepft!", ok=True)
                    return True
            except Exception as exc:
                messagebox.showerror("ZIP-Fehler", f"Konnte ZIP nicht oeffnen: {exc}")
                return False

        self._store_jar_for(self.selected_id, src)
        self.save_config()
        self.refresh_ui()
        self.set_status(f"{src.name} fuer {vinfo['label']} verknuepft!", ok=True)
        return True

    # ------------------------------------------------------------------
    # UI REFRESH
    # ------------------------------------------------------------------
    def _hover_version(self, vid: str, entering: bool):
        if vid == self.selected_id:
            return
        card_wrap, accent_bar, inner, top_row, lbl_name, _lbl_mc, lbl_sub = self.version_buttons[vid]
        bg_col = "#221140" if entering else CARD
        for w in (card_wrap, inner, top_row, lbl_name, lbl_sub):
            w.configure(bg=bg_col)

    def select_version(self, vid: str):
        self.selected_id = vid
        self.save_config()
        self.refresh_ui()
        self.draw_skin_stage()

    def get_instance_dir(self, vid: str) -> Path:
        return self.get_mc_dir() / "pixclient_instances" / vid

    def check_license_exists(self, vinfo: dict) -> str:
        dirs_to_check = [
            self.get_instance_dir(vinfo["id"]) / "config",
            self.get_mc_dir() / "config",
        ]
        for d in dirs_to_check:
            for fname in vinfo["license_files"]:
                if (d / fname).exists():
                    return f"Aktiv ({fname})"
        return "Im Spiel per /code freischalten"

    def refresh_ui(self):
        if self.anim_enabled_var.get():
            self.anim_btn.configure(text="Animationen: AN", fg=MAGENTA)
        else:
            self.anim_btn.configure(text="Animationen: AUS", fg=MUTED)

        for v in VERSIONS:
            vid = v["id"]
            card_wrap, accent_bar, inner, top_row, lbl_name, _lbl_mc, lbl_sub = self.version_buttons[vid]
            bundled = self.get_bundled_mod_jar(vid)
            jar = self.get_stored_mod_jar(vid)
            is_sel = (vid == self.selected_id)
            bg_col = CARD_HOVER if is_sel else CARD
            border_col = v["accent"] if is_sel else BORDER_DIM
            card_wrap.configure(bg=bg_col, highlightbackground=border_col, highlightthickness=2 if is_sel else 1)
            accent_bar.configure(bg=v["accent"] if is_sel else BORDER_DIM)
            inner.configure(bg=bg_col)
            top_row.configure(bg=bg_col)
            lbl_name.configure(bg=bg_col, fg="#ffffff" if is_sel else TEXT)
            if bundled and jar == bundled:
                lbl_sub.configure(bg=bg_col, text="✔ Direkt integriert", fg=GREEN)
            elif jar:
                lbl_sub.configure(bg=bg_col, text=f"✔ Bereit ({jar.name})", fg=GREEN)
            else:
                lbl_sub.configure(bg=bg_col, text="• JAR / ZIP waehlen", fg=MUTED)

        cur_pose = self.skin_pose_var.get()
        for pk, b in self.pose_buttons.items():
            if pk == cur_pose:
                b.configure(bg=MAGENTA, fg="#ffffff")
            else:
                b.configure(bg=CARD, fg=MUTED)

        vinfo = self.get_version_info(self.selected_id)
        self.det_mc_badge.configure(text=f"MINECRAFT {vinfo['mc']}  •  FABRIC ALL-IN-ONE")
        self.det_title.configure(text=vinfo["label"], fg=vinfo["accent"])
        self.det_desc.configure(text=vinfo["desc"])

        for idx, chip in enumerate(self.highlight_labels):
            txt = vinfo["highlights"][idx] if idx < len(vinfo["highlights"]) else ""
            chip.configure(text=f"✦ {txt}")

        if self.has_bundled_fabric_for(vinfo["mc"]):
            self.fabric_auto_lbl.configure(text=f"✔ Fabric Loader & API fuer MC {vinfo['mc']} fest integriert", fg=GREEN)
        else:
            self.fabric_auto_lbl.configure(text=f"✔ Auto-Setup fuer MC {vinfo['mc']} beim Start", fg=CYAN)

        bundled = self.get_bundled_mod_jar(self.selected_id)
        mod_jar = self.get_stored_mod_jar(self.selected_id)
        if bundled and mod_jar == bundled:
            self.jar_status_lbl.configure(text=f"✔ Fest in der .exe integriert ({mod_jar.name})", fg=GREEN)
        elif mod_jar:
            self.jar_status_lbl.configure(text=f"✔ Bereit ({mod_jar.name})", fg=GREEN)
        else:
            self.jar_status_lbl.configure(text="Fehlt noch — klicke 'JAR / ZIP waehlen...'", fg=GOLD)

        lic_text = self.check_license_exists(vinfo)
        self.lic_status_lbl.configure(text=lic_text, fg=GREEN if lic_text.startswith("Aktiv") else MUTED)

        if not self._launching:
            self.play_btn.set_text(f"▶  START  —  {vinfo['label'].upper()}")

    # ------------------------------------------------------------------
    # 1-KLICK START
    # ------------------------------------------------------------------
    def launch_selected(self):
        if self._launching:
            return
        vinfo = self.get_version_info(self.selected_id)

        if not self.get_stored_mod_jar(self.selected_id):
            self._import_local_jars(silent=True)
        if not self.get_stored_mod_jar(self.selected_id):
            if not self.import_mod_jar():
                self.set_status("Start abgebrochen: Bitte zuerst deine Client-.jar oder Artefakt-.zip waehlen.", error=True)
                return

        mc_dir = self.get_mc_dir()
        if not mc_dir.exists():
            messagebox.showerror(
                ".minecraft nicht gefunden",
                f"Der Ordner existiert nicht:\n{mc_dir}\n\nDu kannst den Pfad oben unter 'Einstellungen' anpassen."
            )
            return

        self._launching = True
        self.play_btn.set_busy(True, "RICHTE FABRIC LOADER EIN...", 0.25)
        self.set_status(f"Richte Fabric Loader fuer Minecraft {vinfo['mc']} ein...")

        def worker():
            try:
                fabric_id = self.ensure_fabric_loader_installed(vinfo)
                self.root.after(0, lambda: (
                    self.play_btn.set_busy(True, "KOPIERE FABRIC API & PIX CLIENT...", 0.60),
                    self.set_status(f"Fabric Loader '{fabric_id}' bereit — kopiere Client & Fabric API...")
                ))

                api_path, api_filename = self.ensure_fabric_api_jar(vinfo["mc"])

                inst_dir = self.get_instance_dir(vinfo["id"])
                mods_dir = inst_dir / "mods"
                cfg_dir = inst_dir / "config"
                mods_dir.mkdir(parents=True, exist_ok=True)
                cfg_dir.mkdir(parents=True, exist_ok=True)
                try:
                    (cfg_dir / "pixclient_launcher.dat").write_text(APP_VERSION, encoding="utf-8")
                except Exception:
                    pass

                mod_jar = self.get_stored_mod_jar(vinfo["id"])
                for old in mods_dir.glob("*.jar"):
                    low = old.name.lower()
                    if "pixhack" in low or "pixclient" in low or "fabric-api" in low or low.startswith("v1.") or low.startswith("v2."):
                        old.unlink(missing_ok=True)
                if mod_jar and mod_jar.exists():
                    out_mod_name = f"{vinfo['brand'].lower().replace(' ', '')}-{vinfo['id']}.jar"
                    shutil.copy2(mod_jar, mods_dir / out_mod_name)
                if api_path and api_path.exists():
                    shutil.copy2(api_path, mods_dir / api_filename)

                global_cfg = mc_dir / "config"
                if global_cfg.exists():
                    for lf in vinfo["license_files"]:
                        src_lic = global_cfg / lf
                        dst_lic = cfg_dir / lf
                        if src_lic.exists() and not dst_lic.exists():
                            shutil.copy2(src_lic, dst_lic)
                for shared_file in ("servers.dat", "options.txt"):
                    src_f = mc_dir / shared_file
                    dst_f = inst_dir / shared_file
                    if src_f.exists() and not dst_f.exists():
                        try:
                            shutil.copy2(src_f, dst_f)
                        except Exception:
                            pass

                self.root.after(0, lambda: (
                    self.play_btn.set_busy(True, "OEFFNE MINECRAFT LAUNCHER...", 0.88),
                    self.set_status("Trage Pix Client Profil im Minecraft Launcher ein...")
                ))
                self.update_all_launcher_profiles(mc_dir, vinfo, fabric_id, inst_dir)

                launched = self.start_minecraft_launcher()
                self.root.after(0, lambda: self._finish_launch(vinfo, fabric_id, api_path is not None, launched))
            except Exception as exc:
                self.root.after(0, lambda: self._fail_launch(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_launch(self, vinfo: dict, fabric_id: str, has_api: bool, launched: bool):
        self._launching = False
        self.play_btn.set_busy(False, f"▶  START  —  {vinfo['label'].upper()}", 0.0)
        self.refresh_ui()
        api_note = "inkl. Fabric API" if has_api else "ohne Fabric API (offline)"
        if launched:
            self.set_status(
                f"Minecraft Launcher gestartet! Waehle '{vinfo['label']} [MC {vinfo['mc']}]' ({api_note}) und klicke auf Spielen.",
                ok=True
            )
        else:
            self.set_status(f"Profil '{vinfo['label']}' fertig ({fabric_id}) — bitte Minecraft Launcher starten.", ok=True)
            messagebox.showinfo(
                "Bereit zum Spielen",
                f"{vinfo['label']} ({fabric_id}) wurde vollstaendig eingerichtet!\n\n"
                f"Oeffne jetzt den Minecraft Launcher und waehle '{vinfo['label']} [MC {vinfo['mc']}]'."
            )

    def _fail_launch(self, err_msg: str):
        self._launching = False
        vinfo = self.get_version_info(self.selected_id)
        self.play_btn.set_busy(False, f"▶  START  —  {vinfo['label'].upper()}", 0.0)
        self.set_status(f"Fehler beim Einrichten: {err_msg}", error=True)
        messagebox.showerror("Start-Fehler", f"Konnte Fabric / Profil nicht einrichten:\n\n{err_msg}")

    def update_all_launcher_profiles(self, mc_dir: Path, vinfo: dict, fabric_id: str, inst_dir: Path):
        candidates = [
            mc_dir / "launcher_profiles.json",
            mc_dir / "launcher_profiles_microsoft_store.json",
        ]
        ram_gb = int(self.ram_var.get())
        profile_key = f"pixclient_{vinfo['id'].replace('.', '_')}"
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")

        for pf in candidates:
            if not pf.exists():
                continue
            backup = pf.with_suffix(".pixclient.bak")
            if not backup.exists():
                try:
                    shutil.copy2(pf, backup)
                except Exception:
                    pass
            try:
                data = json.loads(pf.read_text(encoding="utf-8"))
            except Exception:
                continue

            profiles = data.setdefault("profiles", {})
            profiles[profile_key] = {
                "name": f"{vinfo['label']} [MC {vinfo['mc']}]",
                "type": "custom",
                "created": profiles.get(profile_key, {}).get("created", now_iso),
                "lastUsed": now_iso,
                "icon": "Amethyst_Block",
                "lastVersionId": fabric_id,
                "gameDir": str(inst_dir),
                "javaArgs": f"-Xmx{ram_gb}G -Xms{min(ram_gb, 2)}G -Dpixclient.launcher.version={APP_VERSION} {FPS_BOOST_FLAGS}",
            }
            if "selectedProfile" in data:
                data["selectedProfile"] = profile_key
            pf.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def start_minecraft_launcher(self) -> bool:
        custom = self.custom_launcher_var.get().strip()
        if custom and Path(custom).exists():
            try:
                subprocess.Popen([custom], close_fds=True)
                return True
            except Exception:
                pass

        if sys.platform == "win32":
            candidates = [
                Path(r"C:\XboxGames\Minecraft Launcher\Content\Minecraft.exe"),
                Path(r"C:\Program Files (x86)\Minecraft Launcher\MinecraftLauncher.exe"),
                Path(r"C:\Program Files\Minecraft Launcher\MinecraftLauncher.exe"),
            ]
            for c in candidates:
                if c.exists():
                    try:
                        subprocess.Popen([str(c)], close_fds=True)
                        return True
                    except Exception:
                        pass
            try:
                subprocess.Popen(
                    ["explorer.exe", r"shell:AppsFolder\Microsoft.4297127D64EC6_8wekyb3d8bbwe!Minecraft"],
                    close_fds=True
                )
                return True
            except Exception:
                return False
        return False

    # ------------------------------------------------------------------
    # ORDNER & EINSTELLUNGEN
    # ------------------------------------------------------------------
    def open_current_instance_dir(self):
        d = self.get_instance_dir(self.selected_id)
        d.mkdir(parents=True, exist_ok=True)
        self.open_folder(d)

    def open_folder(self, path: Path):
        path.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(str(path))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except Exception as e:
            self.set_status(f"Ordner konnte nicht geoeffnet werden: {e}", error=True)

    def open_settings_dialog(self):
        win = tk.Toplevel(self.root)
        win.title("Pix Client Launcher — Einstellungen")
        win.geometry("550x240")
        win.configure(bg=PANEL)
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text=".minecraft Ordner:", bg=PANEL, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        r1 = tk.Frame(win, bg=PANEL)
        r1.pack(fill="x", padx=16)
        tk.Entry(r1, textvariable=self.mc_dir_var, bg=CARD, fg=TEXT, insertbackground=CYAN, relief="flat").pack(side="left", fill="x", expand=True, ipady=5)
        self.make_btn(r1, "Waehlen...", lambda: self.pick_dir(self.mc_dir_var)).pack(side="left", padx=(6, 0))

        tk.Label(win, text="Eigener Launcher .exe (optional, leer = Offizieller Minecraft Launcher):", bg=PANEL, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        r2 = tk.Frame(win, bg=PANEL)
        r2.pack(fill="x", padx=16)
        tk.Entry(r2, textvariable=self.custom_launcher_var, bg=CARD, fg=TEXT, insertbackground=CYAN, relief="flat").pack(side="left", fill="x", expand=True, ipady=5)
        self.make_btn(r2, "Waehlen...", lambda: self.pick_exe(self.custom_launcher_var)).pack(side="left", padx=(6, 0))

        def save_and_close():
            self.save_config()
            self.refresh_ui()
            win.destroy()
            self.set_status("Einstellungen gespeichert.", ok=True)

        r3 = tk.Frame(win, bg=PANEL)
        r3.pack(fill="x", padx=16, pady=20)
        self.make_btn(r3, "Mod-Tresor oeffnen", lambda: self.open_folder(self.vault_dir), bg=CARD, fg=CYAN).pack(side="left")
        self.make_btn(r3, "Speichern", save_and_close, bg=GREEN, fg="#071a10").pack(side="right")
        self.make_btn(r3, "Abbrechen", win.destroy, bg=CARD, fg=MUTED).pack(side="right", padx=8)

    def pick_dir(self, var: tk.StringVar):
        d = filedialog.askdirectory(initialdir=var.get() or str(Path.home()))
        if d:
            var.set(d)

    def pick_exe(self, var: tk.StringVar):
        f = filedialog.askopenfilename(filetypes=[("Windows Programm", "*.exe"), ("Alle Dateien", "*.*")])
        if f:
            var.set(f)


def main():
    init_windows_hidpi_and_appid()
    root = tk.Tk()
    PixClientLauncherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
