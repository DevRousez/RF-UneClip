#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
AUTOMATIZADOR DE EDICIÓN DE VIDEOS INFANTILES (YouTube Shorts & TikTok)
=============================================================================
Une escenas 3D (720x1280, 24 fps), genera narración por voz TTS con edge-tts,
mezcla audio ambiente atenuado (0.25) con la voz, estampa texto llamativo
con borde/sombra en pantalla y exporta video final listo para publicar.

Soporta espacios de trabajo (canales) separados y modo de compilación para unir
múltiples videos terminados en un video largo.
=============================================================================
"""

import os
import sys
import re
import json
import random
import shutil
import asyncio
import argparse
import datetime
import subprocess
import unicodedata
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

MESES_ES = {
    1: "ene", 2: "feb", 3: "mar", 4: "abr", 5: "may", 6: "jun",
    7: "jul", 8: "ago", 9: "sep", 10: "oct", 11: "nov", 12: "dic"
}

def obtener_fecha_sugerida(dias_adelanto: int = 3) -> str:
    """Retorna una fecha sugerida en formato '22 nov 26'."""
    ahora = datetime.datetime.now() + datetime.timedelta(days=dias_adelanto)
    dia = ahora.day
    mes = MESES_ES.get(ahora.month, "nov")
    anio_corto = str(ahora.year)[-2:]
    return f"{dia} {mes} {anio_corto}"

def detectar_siguiente_numero_video(carpeta_canal: Path) -> int:
    """
    Escanea las carpetas de un canal buscando nombres que inicien con 'v' o 'V' seguido de dígitos
    (por ejemplo: 'v12', 'v18 pequi formas 22 nov 26', etc.).
    Devuelve el número siguiente más alto (ej. 19 si el último fue 18).
    """
    if not carpeta_canal.is_dir():
        return 1
    
    numeros = []
    patron = re.compile(r"^[vV](\d+)", re.IGNORECASE)
    for elem in carpeta_canal.iterdir():
        if elem.is_dir():
            match = patron.match(elem.name)
            if match:
                try:
                    numeros.append(int(match.group(1)))
                except ValueError:
                    pass
    if numeros:
        return max(numeros) + 1
    return 1

# Constantes de configuración por defecto
VOZ_DEFECTO = "es-MX-DaliaNeural"
FPS_DEFECTO = 24
ANCHO_DEFECTO = 720
ALTO_DEFECTO = 1280
VOLUMEN_AMBIENTE = 0.25
BITRATE_AUDIO = "128k"

FORMATOS_VIDEO = {
    "9:16": {"ancho": 720, "alto": 1280, "nombre": "9:16 Vertical (Shorts & TikTok)"},
    "16:9": {"ancho": 1280, "alto": 720, "nombre": "16:9 Horizontal (YouTube Normal 720p)"},
    "16:9-fhd": {"ancho": 1920, "alto": 1080, "nombre": "16:9 Full HD (YouTube Normal 1080p)"},
    "1:1": {"ancho": 1080, "alto": 1080, "nombre": "1:1 Cuadrado (Instagram)"}
}

def obtener_dimensiones_formato(formato: Optional[str] = "9:16") -> Tuple[int, int]:
    """
    Retorna la resolución (ancho, alto) según el formato deseado:
    - '9:16' (Shorts / TikTok): 720x1280
    - '16:9' (YouTube normal / horizontal): 1280x720
    - '16:9-fhd' (YouTube Full HD): 1920x1080
    - '1:1' (Cuadrado): 1080x1080
    """
    f = (formato or "9:16").lower().strip()
    if "1080" in f or "fhd" in f:
        return (1920, 1080)
    elif "16:9" in f or "horizontal" in f or "youtube" in f:
        return (1280, 720)
    elif "1:1" in f or "cuadrado" in f:
        return (1080, 1080)
    else:
        return (ANCHO_DEFECTO, ALTO_DEFECTO)

RUTA_CONFIG = Path(__file__).parent / "config.json"

def cargar_config() -> Dict[str, Any]:
    """Carga la configuración de rutas de canales desde config.json."""
    if RUTA_CONFIG.exists():
        try:
            with open(RUTA_CONFIG, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"canales": {}}

def guardar_config(datos: Dict[str, Any]):
    """Guarda la configuración de rutas de canales en config.json."""
    try:
        with open(RUTA_CONFIG, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)
    except Exception:
        pass

def obtener_ruta_canal(nombre_canal: str) -> Path:
    """
    Retorna la ruta de la carpeta donde se almacenan los videos de un canal.
    Si el usuario configuró una ruta en su PC (por ejemplo fuera del proyecto),
    usa esa ruta; de lo contrario usa la carpeta local 'canales/{nombre_canal}'.
    """
    cfg = cargar_config()
    ruta_cfg = cfg.get("canales", {}).get(nombre_canal)
    if ruta_cfg and str(ruta_cfg).strip():
        p = Path(ruta_cfg).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p
    p = (Path(__file__).parent / "canales" / nombre_canal).resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p

def vincular_ruta_canal(nombre_canal: str, ruta_carpeta: str) -> Path:
    """Asocia una ruta del disco de la PC a un canal en config.json."""
    cfg = cargar_config()
    if "canales" not in cfg:
        cfg["canales"] = {}
    p = Path(ruta_carpeta).resolve()
    p.mkdir(parents=True, exist_ok=True)
    cfg["canales"][nombre_canal] = str(p)
    guardar_config(cfg)
    return p


EXTENSIONES_AUDIO_MUSICA = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}


def obtener_carpeta_musica_canal(canal_o_ruta: Any, crear: bool = False) -> Path:
    """
    Localiza (o crea si crear=True) la carpeta compartida de música de un canal:
    - Detecta automáticamente carpetas existentes como 'Canciones del canal',
      'musica de fondo', 'música de fondo', 'musica', 'canciones', etc.
    - Si aún no existe ninguna en ese canal, usa '<carpeta_canal>/musica de fondo'.
    """
    if isinstance(canal_o_ruta, Path):
        carpeta_canal = canal_o_ruta.resolve()
    else:
        carpeta_canal = obtener_ruta_canal(str(canal_o_ruta or "").strip())

    pat_proyecto = re.compile(r"^[vV]\d+(?:[\s_-]|$)")
    palabras_clave = ("cancion", "musica", "música", "bgm", "soundtrack", "pistas")
    mejor_carpeta: Optional[Path] = None
    mejor_puntaje = -1

    if carpeta_canal.is_dir():
        try:
            for d in sorted(carpeta_canal.iterdir(), key=lambda p: p.name.lower()):
                if not d.is_dir() or d.name.startswith(".") or pat_proyecto.match(d.name):
                    continue
                nombre_low = d.name.lower()
                es_nombre_musical = any(k in nombre_low for k in palabras_clave)
                if not es_nombre_musical:
                    continue
                try:
                    num_audios = sum(
                        1 for f in d.iterdir()
                        if f.is_file() and f.suffix.lower() in EXTENSIONES_AUDIO_MUSICA and f.stat().st_size > 0
                    )
                except Exception:
                    num_audios = 0
                puntaje = num_audios * 10 + (5 if ("fondo" in nombre_low or "canal" in nombre_low) else 1)
                if puntaje > mejor_puntaje:
                    mejor_puntaje = puntaje
                    mejor_carpeta = d
        except Exception:
            pass

    destino = mejor_carpeta if mejor_carpeta is not None else (carpeta_canal / "musica de fondo")
    if crear:
        destino.mkdir(parents=True, exist_ok=True)
    return destino


def es_carpeta_biblioteca_musica(carpeta: Path, carpeta_canal: Path) -> bool:
    """Devuelve True si 'carpeta' es la biblioteca de música compartida del canal (no un proyecto de video)."""
    try:
        if carpeta.resolve() == obtener_carpeta_musica_canal(carpeta_canal, crear=False).resolve():
            return True
    except Exception:
        pass
    n = carpeta.name.lower().strip()
    return n in ("musica de fondo", "música de fondo", "canciones del canal", "musica", "música", "canciones")


def obtener_marca_agua_canal(nombre_canal: str) -> Dict[str, Any]:
    """
    Retorna la configuración de marca de agua (logo) predeterminada del canal.
    El archivo se guarda en '<carpeta_canal>/.marca_agua/<archivo>' para mantenerse
    aislado de las carpetas de proyectos.
    """
    defecto = {
        "archivo": "",
        "ruta": None,
        "existe": False,
        "activa": False,
        "posicion": "abajo_der",
        "tamano": 14,
        "opacidad": 0.80
    }
    if not nombre_canal:
        return defecto

    cfg = cargar_config()
    wm_cfg = cfg.get("marcas_agua", {}).get(nombre_canal, {})
    resultado = dict(defecto)
    if isinstance(wm_cfg, dict):
        resultado["archivo"] = str(wm_cfg.get("archivo", "") or "").strip()
        resultado["activa"] = bool(wm_cfg.get("activa", False))
        resultado["posicion"] = str(wm_cfg.get("posicion", "abajo_der") or "abajo_der")
        try:
            resultado["tamano"] = max(6, min(35, int(wm_cfg.get("tamano", 14))))
        except Exception:
            resultado["tamano"] = 14
        try:
            resultado["opacidad"] = max(0.1, min(1.0, float(wm_cfg.get("opacidad", 0.80))))
        except Exception:
            resultado["opacidad"] = 0.80

    carpeta_canal = obtener_ruta_canal(nombre_canal)
    carpeta_wm = carpeta_canal / ".marca_agua"

    ruta_hallada = None
    if resultado["archivo"]:
        cand = carpeta_wm / resultado["archivo"]
        if cand.is_file() and cand.stat().st_size > 0:
            ruta_hallada = cand
    elif carpeta_wm.is_dir():
        # Autodetectar si existe un archivo de logo en .marca_agua
        for f in sorted(carpeta_wm.iterdir()):
            if f.is_file() and f.suffix.lower() in EXTENSIONES_IMAGEN and f.stat().st_size > 0:
                ruta_hallada = f
                resultado["archivo"] = f.name
                break

    if ruta_hallada:
        resultado["ruta"] = str(ruta_hallada.resolve())
        resultado["existe"] = True
    else:
        resultado["archivo"] = ""
        resultado["ruta"] = None
        resultado["existe"] = False

    return resultado


def guardar_marca_agua_canal(nombre_canal: str, datos: Dict[str, Any]) -> Dict[str, Any]:
    """Guarda en config.json la configuración de marca de agua de un canal."""
    cfg = cargar_config()
    if "marcas_agua" not in cfg or not isinstance(cfg["marcas_agua"], dict):
        cfg["marcas_agua"] = {}
    actual = cfg["marcas_agua"].get(nombre_canal, {})
    if not isinstance(actual, dict):
        actual = {}

    for k in ("archivo", "activa", "posicion", "tamano", "opacidad"):
        if k in datos and datos[k] is not None:
            actual[k] = datos[k]

    cfg["marcas_agua"][nombre_canal] = actual
    guardar_config(cfg)
    return obtener_marca_agua_canal(nombre_canal)

# Carpeta base por defecto para workspaces / canales:
def obtener_directorio_canales_defecto() -> Path:
    return (Path(__file__).parent / "canales").resolve()

EXTENSIONES_VIDEO = {".mp4", ".mov", ".mkv", ".webm"}
EXTENSIONES_IMAGEN = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
EXTENSIONES_MEDIA_ESCENA = EXTENSIONES_VIDEO | EXTENSIONES_IMAGEN

EFECTOS_CAMARA_VALIDOS = (
    "zoom_in",
    "zoom_out",
    "zoom_in_fast",
    "pan_right",
    "pan_left",
    "pan_up",
    "pan_down",
    "zoom_in_left",
    "zoom_in_right",
    "zoom_in_up",
    "zoom_in_down",
    "diag_right",
    "diag_left",
)


def asignar_efectos_aleatorios_imagenes(escenas: List[Dict[str, Any]], solo_sin_efecto: bool = False) -> bool:
    """
    Asigna efectos de cámara aleatorios sin repetirse a todas las escenas de imagen.
    - Si hay más escenas de imagen que efectos disponibles, reinicia nuevamente con el mismo orden.
    - La última escena de imagen SIEMPRE lleva 'zoom_in' (Zoom hacia adentro).
    Retorna True si se modificó alguna escena.
    """
    indices_img = [i for i, e in enumerate(escenas) if isinstance(e, dict) and es_imagen(e.get("video", ""))]
    if not indices_img:
        return False

    modificado = False
    ultimo_idx = indices_img[-1]
    anteriores = indices_img[:-1]

    # Construir un orden aleatorio sin repeticiones para este ciclo
    orden_ciclo = list(EFECTOS_CAMARA_VALIDOS)
    random.shuffle(orden_ciclo)

    # Si solo rellenamos escenas sin efecto, priorizar los efectos aún no usados por otras escenas
    if solo_sin_efecto:
        usados = [
            str(escenas[i].get("efecto", "")).strip()
            for i in anteriores
            if str(escenas[i].get("efecto", "")).strip() in EFECTOS_CAMARA_VALIDOS
        ]
        no_usados = [fx for fx in orden_ciclo if fx not in usados]
        orden_ciclo = no_usados + [fx for fx in orden_ciclo if fx in usados]

    pos_ciclo = 0
    for pos, idx_e in enumerate(anteriores):
        esc = escenas[idx_e]
        efecto_actual = str(esc.get("efecto", "") or "").strip()
        if solo_sin_efecto and efecto_actual in EFECTOS_CAMARA_VALIDOS:
            continue
        fx = orden_ciclo[pos_ciclo % len(orden_ciclo)]
        pos_ciclo += 1
        # Evitar que la penúltima escena repita 'zoom_in' justo antes de la última escena
        if pos == len(anteriores) - 1 and fx == "zoom_in" and len(orden_ciclo) > 1:
            fx = next((c for c in orden_ciclo if c != "zoom_in"), "zoom_out")
        if esc.get("efecto") != fx:
            esc["efecto"] = fx
            modificado = True

    # Regla fija: la última escena de imagen SIEMPRE tiene Zoom hacia adentro
    esc_final = escenas[ultimo_idx]
    if (not solo_sin_efecto) or (str(esc_final.get("efecto", "") or "").strip() not in EFECTOS_CAMARA_VALIDOS):
        if esc_final.get("efecto") != "zoom_in":
            esc_final["efecto"] = "zoom_in"
            modificado = True

    return modificado


def es_imagen(ruta_o_nombre: Any) -> bool:
    """Devuelve True si el archivo corresponde a una imagen soportada."""
    if not ruta_o_nombre:
        return False
    return Path(str(ruta_o_nombre)).suffix.lower() in EXTENSIONES_IMAGEN


def es_media_escena(ruta_o_nombre: Any) -> bool:
    """Devuelve True si el archivo es un video o imagen soportada como escena."""
    if not ruta_o_nombre:
        return False
    return Path(str(ruta_o_nombre)).suffix.lower() in EXTENSIONES_MEDIA_ESCENA


def obtener_fuente_por_estilo(estilo: str = "infantil", negrita: bool = True) -> str:
    """
    Devuelve la ruta de la fuente TTF en el sistema según el estilo visual y si es negrita.
    Estilos soportados: 'infantil', 'moderna', 'impacto', 'clasica', 'elegante'.
    """
    if sys.platform.startswith("win"):
        fonts_dir = Path(r"C:\Windows\Fonts")
        mapa = {
            "infantil": (
                ["comicbd.ttf", "arialbd.ttf"],
                ["comic.ttf", "arial.ttf"]
            ),
            "moderna": (
                ["segoeuib.ttf", "calibrib.ttf", "arialbd.ttf"],
                ["segoeui.ttf", "calibri.ttf", "arial.ttf"]
            ),
            "impacto": (
                ["impact.ttf", "ariblk.ttf", "arialbd.ttf"],
                ["impact.ttf", "arialbd.ttf", "arial.ttf"]
            ),
            "clasica": (
                ["arialbd.ttf", "verdanab.ttf"],
                ["arial.ttf", "verdana.ttf"]
            ),
            "elegante": (
                ["georgiab.ttf", "timesbd.ttf", "arialbd.ttf"],
                ["georgia.ttf", "times.ttf", "arial.ttf"]
            ),
        }
        bold_list, reg_list = mapa.get(estilo or "infantil", mapa["infantil"])
        candidatas = bold_list if negrita else reg_list
        for nombre in candidatas:
            p = fonts_dir / nombre
            if p.is_file():
                return str(p)
        return obtener_fuente_por_defecto()
    return obtener_fuente_por_defecto()


# Buscar fuentes disponibles según el sistema operativo
def obtener_fuente_por_defecto() -> str:
    """Detecta una fuente gruesa y legible adecuada para videos infantiles."""
    if sys.platform.startswith("win"):
        candidatas = [
            r"C:\Windows\Fonts\comicbd.ttf",   # Comic Sans Bold (muy amigable para niños)
            r"C:\Windows\Fonts\arialbd.ttf",   # Arial Bold
            r"C:\Windows\Fonts\impact.ttf",    # Impact
            r"C:\Windows\Fonts\segoeuib.ttf",  # Segoe UI Bold
            r"C:\Windows\Fonts\arial.ttf"      # Arial Regular
        ]
        for f in candidatas:
            if os.path.isfile(f):
                return f
        return "arialbd.ttf"
    elif sys.platform.startswith("darwin"): # macOS
        candidatas = [
            "/Library/Fonts/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Comic Sans MS.ttf"
        ]
        for f in candidatas:
            if os.path.isfile(f):
                return f
        return "Arial"
    else: # Linux
        candidatas = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
        ]
        for f in candidatas:
            if os.path.isfile(f):
                return f
        return "DejaVuSans-Bold"


def auto_detectar_ffmpeg():
    """
    Intenta localizar ffmpeg y ffprobe en rutas locales o comunes de Windows
    y las agrega dinámicamente al PATH del proceso si no estaban cargadas.
    """
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        return

    # 1. Buscar en subcarpeta local ./ffmpeg de forma recursiva
    local_ffmpeg = Path(__file__).parent / "ffmpeg"
    if local_ffmpeg.is_dir():
        for sub in local_ffmpeg.glob("**/ffmpeg.exe"):
            os.environ["PATH"] = str(sub.parent.resolve()) + os.pathsep + os.environ["PATH"]
            if shutil.which("ffmpeg"):
                return

    rutas_candidatas = [
        Path(__file__).parent / "ffmpeg" / "bin",
        Path(__file__).parent / "bin",
        Path("C:/ffmpeg/bin"),
        Path("C:/Program Files/ffmpeg/bin"),
        Path("C:/ProgramData/chocolatey/bin"),
        Path.home() / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages"
    ]
    
    for r in rutas_candidatas:
        if r.is_dir():
            exe_ffmpeg = r / "ffmpeg.exe" if sys.platform.startswith("win") else r / "ffmpeg"
            if exe_ffmpeg.is_file():
                os.environ["PATH"] = str(r.resolve()) + os.pathsep + os.environ["PATH"]
                return
        elif "WinGet" in str(r) and r.is_dir():
            try:
                for sub in r.glob("**/ffmpeg.exe"):
                    os.environ["PATH"] = str(sub.parent.resolve()) + os.pathsep + os.environ["PATH"]
                    return
            except Exception:
                pass


# =============================================================================
# 1. VERIFICACIÓN DE DEPENDENCIAS (FFmpeg, FFprobe, edge-tts)
# =============================================================================

def verificar_dependencias() -> Tuple[bool, List[str]]:
    """
    Verifica que ffmpeg, ffprobe y edge-tts estén disponibles.
    Devuelve (exito, lista_de_mensajes_de_error).
    """
    auto_detectar_ffmpeg()
    errores = []
    
    # 1. Verificar FFmpeg en PATH
    if shutil.which("ffmpeg") is None:
        errores.append(
            "❌ [FFmpeg no encontrado en el sistema]\n"
            "   FFmpeg es indispensable para procesar y ensamblar los videos.\n"
            "   💡 Solución rápida en 1 clic:\n"
            "   - Haz doble clic en el archivo: descargar_ffmpeg.bat (en esta misma carpeta).\n"
            "     Se descargará y configurará automáticamente sin tocar el PATH.\n"
            "   - O si prefieres usar terminal (PowerShell):\n"
            "       winget install Gyan.FFmpeg\n"
        )
        
    # 2. Verificar FFprobe en PATH
    if shutil.which("ffprobe") is None:
        errores.append(
            "❌ [FFprobe no encontrado en el PATH del sistema]\n"
            "   FFprobe se incluye junto a FFmpeg y se usa para medir duraciones.\n"
            "   Asegúrate de que la carpeta de FFmpeg contenga tanto ffmpeg.exe como ffprobe.exe.\n"
        )
        
    # 3. Verificar edge-tts
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        errores.append(
            "❌ [Librería Python 'edge-tts' no instalada]\n"
            "   Se requiere para generar la voz en off de forma gratuita y sin API key.\n"
            "   💡 Cómo instalarla:\n"
            "       pip install edge-tts\n"
        )
        
    return len(errores) == 0, errores


# =============================================================================
# 2. METADATOS Y MEDICIÓN CON FFPROBE
# =============================================================================

def obtener_info_media(ruta_archivo: Path) -> Dict[str, Any]:
    """
    Obtiene la duración en segundos y la presencia de audio usando ffprobe.
    """
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration:stream=codec_type",
        "-of", "json",
        str(ruta_archivo)
    ]
    try:
        resultado = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True
        )
        datos = json.loads(resultado.stdout)
        duracion = float(datos.get("format", {}).get("duration", 0.0))
        streams = datos.get("streams", [])
        tiene_audio = any(s.get("codec_type") == "audio" for s in streams)
        tiene_video = any(s.get("codec_type") == "video" for s in streams)
        return {
            "duracion": duracion,
            "tiene_audio": tiene_audio,
            "tiene_video": tiene_video
        }
    except Exception as e:
        raise RuntimeError(f"Error al analizar el archivo '{ruta_archivo}' con ffprobe: {e}")


# =============================================================================
# 3. LECTURA Y VALIDACIÓN DEL GUION
# =============================================================================

def leer_guion(ruta_guion: Path, carpeta_trabajo: Optional[Path] = None) -> Dict[str, Any]:
    """
    Lee y valida la estructura del archivo guion.json.
    Si el archivo no existe pero se encontraron escenas (escena-*.mp4) en la carpeta,
    crea un guion.json inicial automáticamente para comodidad del usuario.
    """
    if not ruta_guion.is_file():
        # Intentar auto-generar guion si hay escenas en la carpeta
        if carpeta_trabajo and carpeta_trabajo.is_dir():
            posibles_escenas = sorted(list(carpeta_trabajo.glob("escena-*.mp4")) + list((carpeta_trabajo / "escenas").glob("escena-*.mp4")))
            if posibles_escenas:
                print(f"ℹ️  No se encontró guion.json. Creando plantilla automática con {len(posibles_escenas)} escenas encontradas...")
                lista_escenas_auto = []
                for p in posibles_escenas:
                    lista_escenas_auto.append({
                        "video": p.name,
                        "texto_voz": f"Texto de voz para {p.stem}",
                        "texto_pantalla": p.stem.replace("escena-", "").upper()
                    })
                plantilla = {
                    "titulo": carpeta_trabajo.name,
                    "voz": VOZ_DEFECTO,
                    "escenas": lista_escenas_auto
                }
                with open(ruta_guion, "w", encoding="utf-8") as f:
                    json.dump(plantilla, f, indent=2, ensure_ascii=False)
                print(f"✓ Plantilla '{ruta_guion.name}' creada. Puedes editarla para personalizar textos y voz.")
                return plantilla
                
        raise FileNotFoundError(f"No se encontró el archivo de guion: {ruta_guion}")
        
    try:
        with open(ruta_guion, "r", encoding="utf-8") as f:
            datos = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"El archivo '{ruta_guion}' no tiene un formato JSON válido: {e}")
        
    if "escenas" not in datos or not isinstance(datos["escenas"], list) or len(datos["escenas"]) == 0:
        raise ValueError("El guion.json debe contener una lista 'escenas' con al menos una escena.")
        
    for idx, escena in enumerate(datos["escenas"], start=1):
        if "video" not in escena:
            raise ValueError(f"La escena #{idx} no tiene la clave obligatoria 'video'.")
        if "texto_voz" not in escena:
            escena["texto_voz"] = ""
        if "texto_pantalla" not in escena:
            escena["texto_pantalla"] = ""
            
    return datos


# =============================================================================
# 4. GENERACIÓN DE VOZ (TTS con edge-tts)
# =============================================================================

async def _generar_audio_edge(texto: str, voz: str, ruta_salida: Path):
    """Llama asíncronamente a edge-tts para generar un archivo MP3."""
    import edge_tts
    comunicador = edge_tts.Communicate(texto, voz)
    await comunicador.save(str(ruta_salida))


def generar_voz(
    texto: str,
    voz: str,
    ruta_salida: Path,
    reutilizar_existente: bool = True
) -> bool:
    """
    Genera el audio en formato MP3 con edge-tts.
    Si el archivo ya existe y reutilizar_existente=True, lo reutiliza sin volver a generarlo.
    Retorna True si fue generado de nuevo, False si se reutilizó.
    """
    if reutilizar_existente and ruta_salida.is_file() and ruta_salida.stat().st_size > 0:
        return False
        
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(_generar_audio_edge(texto, voz, ruta_salida))
    return True


def limpiar_texto_busqueda(texto: str) -> str:
    """Elimina tildes, mayúsculas y caracteres especiales para comparaciones limpias."""
    return unicodedata.normalize('NFKD', texto).encode('ASCII', 'ignore').decode('utf-8').lower()


def es_video_final_o_ignorable(nombre: str, nombre_proyecto: str = "") -> bool:
    """
    Determina si un archivo de video es un render final, compilado o salida
    (y por tanto NO debe ser tratado como una escena individual).
    """
    norm = limpiar_texto_busqueda(Path(nombre).stem).strip()
    if not norm:
        return True

    # Patrones inequívocos de videos finales o compilados
    if (
        norm.startswith("final_")
        or norm.startswith("final-")
        or norm.startswith("compilacion")
        or norm.startswith("compilado")
        or norm.endswith("- final")
        or norm.endswith("_final")
        or norm.endswith("-final")
        or "video-final" in norm
        or "video_final" in norm
        or "salida" in norm
        or "con_narracion" in norm
        or "con narracion" in norm
    ):
        return True

    if nombre_proyecto:
        proj_norm = limpiar_texto_busqueda(nombre_proyecto).strip()
        if proj_norm and norm == proj_norm:
            return True

    return False


def extraer_numero_escena(nombre: str) -> Optional[int]:
    """
    Extrae el número lógico de escena de un nombre de archivo de video o audio.
    Evita confundir números de versión ('v48') o fechas ('1 dic 26') con el número de escena.
    Ejemplos:
      - 'Aladdin-Escena-2-Lampara-Silueta.mp4' -> 2
      - 'blancanieves-Escena-3-el castillo.mp4' -> 3
      - 'Escena-4r.mp4' -> 4
      - 'Narración Aladdín escena 1.mp3' -> 1
      - '1-rojo-.mp4' -> 1
      - '2.mp4' -> 2
      - 'v48 Aladdín 1 dic 26 - FINAL.mp4' -> None
    """
    norm = limpiar_texto_busqueda(Path(nombre).stem).strip()
    if not norm:
        return None

    # 1. Palabra clave explícita de escena + número (prioridad máxima)
    m_esc = re.search(r"(?:^|[^a-z0-9])(?:escena|esena|scene)[\s_-]*0*(\d+)(?:[^\d]|$)", norm)
    if m_esc:
        return int(m_esc.group(1))

    # 2. Palabra clave de audio / narración + número (ej: 'narracion-2.mp3', 'audio-5-escena-5.mp3')
    m_aud = re.search(r"(?:^|[^a-z0-9])(?:narracion|audio)[\s_-]*0*(\d+)(?:[^\d]|$)", norm)
    if m_aud:
        return int(m_aud.group(1))

    # 3. Número al comienzo del archivo (ej: '1-rojo-.mp4', '2.mp4', '03_intro.mp4')
    m_ini = re.match(r"^0*(\d+)(?:[\s_.-]|$)", norm)
    if m_ini:
        return int(m_ini.group(1))

    return None


def buscar_audio_existente_escena(carpeta_trabajo: Path, idx: int, nombre_video: str, audio_especificado: Optional[str] = None) -> Optional[Path]:
    """
    Busca de forma inteligente si ya existe un archivo de audio para la escena en
    'narracion/', 'audios/' o en la raíz del proyecto.
    Usa coincidencias con límites estrictos de dígitos para evitar traslapes entre escenas
    (ej. que escena 1 nunca coincida con escena 10 ni con fechas en el nombre).
    """
    carpetas_buscar = [
        carpeta_trabajo / "narracion",
        carpeta_trabajo / "audios",
        carpeta_trabajo
    ]

    stem_v = Path(nombre_video).stem if nombre_video else ""
    stem_v_norm = limpiar_texto_busqueda(stem_v) if stem_v else ""

    # Determinar el número real de escena a partir del video (o usar idx si no tiene número)
    num_escena = extraer_numero_escena(nombre_video) if nombre_video else None
    if num_escena is None:
        num_escena = idx

    # 1. Si se especificó un archivo de audio explícito en el guion, probarlo primero
    if audio_especificado:
        for c_dir in carpetas_buscar:
            if not c_dir.is_dir():
                continue
            for n in [audio_especificado, Path(audio_especificado).name]:
                f = c_dir / n
                if f.is_file() and f.stat().st_size > 0:
                    return f

    # Patrones regex estrictos (con límite no numérico después del número)
    pat_escena = re.compile(rf"(?:^|[^a-z0-9])(?:escena|esena|scene)[\s_-]*0*{num_escena}(?:[^\d]|$)")
    pat_audio = re.compile(rf"(?:^|[^a-z0-9])(?:narracion|audio)[\s_-]*0*{num_escena}(?:[^\d]|$)")
    pat_inicio = re.compile(rf"^0*{num_escena}(?:[\s_.-]|$)")

    extensiones_audio = {".mp3", ".wav", ".m4a", ".aac"}

    for c_dir in carpetas_buscar:
        if not c_dir.is_dir():
            continue

        try:
            archivos = sorted(
                [a for a in c_dir.iterdir() if a.is_file() and a.suffix.lower() in extensiones_audio and a.stat().st_size > 0],
                key=lambda p: p.name.lower()
            )
        except Exception:
            continue

        if not archivos:
            continue

        # Separar narraciones propias del usuario vs archivos autogenerados 'audio-N-...'
        propios = []
        autogenerados = []
        for archivo in archivos:
            norm = limpiar_texto_busqueda(archivo.stem).strip()
            # Descartar audios basura ligados a videos finales
            if "- final" in norm or "_final" in norm or "video-final" in norm:
                continue
            if re.match(r"^audio-\d+-", norm):
                autogenerados.append((archivo, norm))
            else:
                propios.append((archivo, norm))

        # Evaluar primero narraciones propias del usuario, luego autogenerados
        for grupo in (propios, autogenerados):
            # Prioridad 1: mismo nombre base que el video (ej. Aladdin-Escena-1-Derrumbe-Gancho.mp3)
            if stem_v_norm:
                for archivo, norm in grupo:
                    if norm == stem_v_norm:
                        return archivo

            # Prioridad 2: contiene explícitamente 'escena N' / 'Escena-N' / 'escena_N'
            for archivo, norm in grupo:
                if pat_escena.search(norm):
                    return archivo

            # Prioridad 3: contiene 'narracion N' o 'audio N'
            for archivo, norm in grupo:
                if pat_audio.search(norm):
                    return archivo

            # Prioridad 4: es exactamente 'N' o comienza con 'N-' / 'N '
            for archivo, norm in grupo:
                if norm == str(num_escena) or pat_inicio.match(norm):
                    return archivo

    return None


def buscar_video_existente_escena(carpeta_trabajo: Path, idx: int, nombre_video: str = "") -> Optional[Path]:
    """
    Busca de forma inteligente el archivo de video para la escena.
    Soporta nombres exactos y nombres flexibles con palabras antes o después:
      - 'Aladdin-Escena-1-Derrumbe-Gancho.mp4'
      - 'blancanieves-Escena-2-el castillo.mp4'
      - 'Escena-2.mp4', 'escena 2.mp4', 'escena_2.mp4'
      - '1-rojo-.mp4', '2.mp4'
    Nunca retorna videos finales ni compilados.
    """
    carpetas_buscar = [
        carpeta_trabajo / "escenas",
        carpeta_trabajo
    ]
    nombre_proyecto = carpeta_trabajo.name

    # 1. Probar ruta exacta si se pasó nombre_video (y no es un video final)
    if nombre_video and not es_video_final_o_ignorable(nombre_video, nombre_proyecto):
        for c in carpetas_buscar:
            f = c / nombre_video
            if f.is_file() and f.stat().st_size > 0:
                return f

    # 2. Extraer número de escena esperado
    num_esperado = extraer_numero_escena(nombre_video) if nombre_video else None
    if num_esperado is None:
        num_esperado = idx

    pat_estandar = re.compile(rf"^(?:escena|esena|scene)[\s_-]*0*{num_esperado}$")
    pat_escena = re.compile(rf"(?:^|[^a-z0-9])(?:escena|esena|scene)[\s_-]*0*{num_esperado}(?:[^\d]|$)")
    pat_inicio = re.compile(rf"^0*{num_esperado}(?:[\s_.-]|$)")

    for c in carpetas_buscar:
        if not c.is_dir():
            continue
        try:
            archivos = sorted(
                [
                    f for f in c.iterdir()
                    if f.is_file()
                    and f.suffix.lower() in EXTENSIONES_MEDIA_ESCENA
                    and f.stat().st_size > 0
                    and not es_video_final_o_ignorable(f.name, nombre_proyecto)
                ],
                key=lambda p: (0 if p.suffix.lower() in EXTENSIONES_VIDEO else 1, p.name.lower())
            )
        except Exception:
            continue

        if not archivos:
            continue

        # Prioridad 1: nombre estándar limpio ('escena-2.mp4', 'Escena 2.mp4', 'esena 2.mp4')
        for f in archivos:
            norm = limpiar_texto_busqueda(f.stem).strip()
            if pat_estandar.match(norm):
                return f

        # Prioridad 2: cualquier archivo con 'Escena-N' en cualquier parte ('Aladdin-Escena-2-Lampara.mp4')
        for f in archivos:
            norm = limpiar_texto_busqueda(f.stem).strip()
            if pat_escena.search(norm):
                return f

        # Prioridad 3: solo dentro de 'escenas/', archivo que empiece por el número ('2.mp4', '2-azul.mp4')
        if c.name.lower() == "escenas":
            for f in archivos:
                norm = limpiar_texto_busqueda(f.stem).strip()
                if pat_inicio.match(norm):
                    return f

    return None


def buscar_musica_proyecto(carpeta_trabajo: Path, nombre_especificado: Optional[str] = None) -> Optional[Path]:
    """
    Busca la pista de música / canción continua global para todo el video.
    - Si nombre_especificado == "": el usuario desactivó/quitó la música explícitamente -> retorna None.
    - Si nombre_especificado tiene valor: busca ese archivo en 'musica/' del proyecto,
      en la carpeta de música del canal (ej. 'Canciones del canal' / 'musica de fondo') o en la raíz.
    - Si nombre_especificado is None: busca automáticamente solo dentro de 'musica/' local del proyecto.
    """
    if nombre_especificado is not None and str(nombre_especificado).strip() == "":
        return None

    extensiones_audio = EXTENSIONES_AUDIO_MUSICA
    carpeta_musica = carpeta_trabajo / "musica"
    carpeta_musica_canal = obtener_carpeta_musica_canal(carpeta_trabajo.parent, crear=False)

    if nombre_especificado:
        p_directa = Path(nombre_especificado)
        if p_directa.is_file() and p_directa.stat().st_size > 0:
            return p_directa
        nombre_base = p_directa.name
        for base in [carpeta_musica, carpeta_musica_canal, carpeta_trabajo]:
            cand = base / nombre_base
            if cand.is_file() and cand.stat().st_size > 0:
                return cand
        return None

    # Autodetección solo si existe carpeta 'musica/' con algún archivo de audio
    if carpeta_musica.is_dir():
        try:
            archivos = sorted(
                [
                    f for f in carpeta_musica.iterdir()
                    if f.is_file() and f.suffix.lower() in extensiones_audio and f.stat().st_size > 0
                ],
                key=lambda p: p.name.lower()
            )
            if archivos:
                return archivos[0]
        except Exception:
            pass

    return None


def buscar_musica_escena(carpeta_trabajo: Path, nombre_musica: Optional[str]) -> Optional[Path]:
    """
    Busca una canción / pista musical asignada a una escena individual.
    Revisa 'musica_escenas/', 'musica/', la carpeta de música del canal y la raíz del proyecto,
    sin mezclarse nunca con 'narracion/'.
    """
    if not nombre_musica or not str(nombre_musica).strip():
        return None
    p_dir = Path(str(nombre_musica).strip())
    if p_dir.is_file() and p_dir.stat().st_size > 0:
        return p_dir
    nombre_base = p_dir.name
    carpeta_musica_canal = obtener_carpeta_musica_canal(carpeta_trabajo.parent, crear=False)
    for base in [
        carpeta_trabajo / "musica_escenas",
        carpeta_trabajo / "musica",
        carpeta_musica_canal,
        carpeta_trabajo,
    ]:
        cand = base / nombre_base
        if cand.is_file() and cand.stat().st_size > 0:
            return cand
    return None


def procesar_audios_escenas(
    escenas: List[Dict[str, Any]],
    carpeta_trabajo: Path,
    voz: str,
    carpeta_audios: Optional[Path] = None,
    sin_voz: bool = False
) -> List[Optional[Path]]:
    """
    Para cada escena del guion, genera o busca su archivo MP3 de narración.
    Si sin_voz=True, omite la generación y retorna None para cada escena.
    """
    if sin_voz:
        print("\n🔇 Modo sin voz en off activado: se omitirá la narración y se mantendrá el audio ambiente original.")
        return [None] * len(escenas)

    if carpeta_audios is None:
        if (carpeta_trabajo / "narracion").is_dir():
            carpeta_audios = carpeta_trabajo / "narracion"
        elif (carpeta_trabajo / "audios").is_dir():
            carpeta_audios = carpeta_trabajo / "audios"
        else:
            carpeta_audios = carpeta_trabajo / "narracion"
            
    carpeta_audios.mkdir(parents=True, exist_ok=True)
    
    rutas_audio = []
    print(f"\n🎙️  Procesando narración por voz (Voz: {voz})...")
    
    for idx, escena in enumerate(escenas, start=1):
        nombre_base = Path(escena["video"]).stem
        archivo_defecto = carpeta_audios / f"audio-{idx}-{nombre_base}.mp3"
        audio_especificado = escena.get("audio")
        usar_tts = escena.get("usar_tts", False) or escena.get("forzar_tts", False)

        # 1. Buscar si ya existe un audio previo generado en otro lado (si no se forzó voz TTS)
        audio_existente = None
        if not usar_tts:
            audio_existente = buscar_audio_existente_escena(
                carpeta_trabajo=carpeta_trabajo,
                idx=idx,
                nombre_video=escena.get("video", ""),
                audio_especificado=audio_especificado
            )

        texto = escena.get("texto_voz", "").strip()

        if audio_existente:
            print(f"   ✓ [Escena {idx}] Usando audio incorporado existente: {audio_existente.name} (en {audio_existente.parent.name}/)")
            rutas_audio.append(audio_existente)
        else:
            tiene_palabras = bool(texto and re.search(r"[a-zA-Z0-9áéíóúÁÉÍÓÚñÑüÜ]", texto))
            if not tiene_palabras:
                print(f"   ✓ [Escena {idx}] Sin texto de voz ni audio previo -> se omite narración en esta escena.")
                rutas_audio.append(None)
            else:
                origen_msg = " (Modo TTS solicitado por el usuario)" if usar_tts else ""
                print(f"   [Escena {idx}] Generando voz TTS con edge-tts{origen_msg}: \"{texto}\" -> {archivo_defecto.name}")
                generar_voz(texto, voz, archivo_defecto)
                rutas_audio.append(archivo_defecto)

    return rutas_audio


# =============================================================================
# 5. VALIDACIÓN DE DURACIONES (Video vs Narración)
# =============================================================================

def validar_duraciones(
    escenas: List[Dict[str, Any]],
    carpeta_trabajo: Path,
    rutas_audio: List[Optional[Path]],
    velocidad_video: float = 1.0
) -> List[Dict[str, Any]]:
    """
    Compara la duración de cada escena de video contra su audio de narración.
    Si el audio dura más que el video, emite una advertencia clara y calcula
    la extensión necesaria (congelando el último frame) para NO cortar la voz.
    """
    vel_v = max(0.5, min(2.0, float(velocidad_video or 1.0)))
    print("\n⏱️  Validando duraciones de escenas...")
    detalles = []

    for idx, (escena, ruta_audio) in enumerate(zip(escenas, rutas_audio), start=1):
        nombre_v = escena.get("video", "")
        ruta_video = buscar_video_existente_escena(carpeta_trabajo, idx, nombre_v)
        if not ruta_video or not ruta_video.is_file():
            raise FileNotFoundError(
                f"❌ No se encontró el video o imagen de la Escena #{idx}: '{nombre_v}'. "
                f"Asegúrate de que el archivo contenga 'Escena-{idx}' en su nombre en '{carpeta_trabajo}' o en '{carpeta_trabajo / 'escenas'}'."
            )

        es_img = es_imagen(ruta_video)
        if es_img:
            dur_v = max(0.5, float(escena.get("duracion", 5.0)) / vel_v)
            tiene_audio_orig = False
        else:
            info_v = obtener_info_media(ruta_video)
            dur_v = max(0.2, float(info_v["duracion"]) / vel_v)
            tiene_audio_orig = bool(info_v["tiene_audio"])

        efecto_escena = str(escena.get("efecto", "none") or "none").strip()

        if ruta_audio is not None and Path(ruta_audio).is_file():
            info_a = obtener_info_media(ruta_audio)
            dur_a = info_a["duracion"]
            extension = 0.0

            if dur_a > dur_v:
                extension = dur_a - dur_v
                if es_img:
                    print(f"   ✓ [Escena {idx} 🖼️ Imagen] Duración ajustada a narración: {dur_a:.2f} s (Efecto: {efecto_escena})")
                else:
                    print(
                        f"   ⚠️  [ALERTA en Escena {idx} - {ruta_video.name}]:\n"
                        f"      La narración ({dur_a:.2f} s) es más larga que la escena ({dur_v:.2f} s).\n"
                        f"      Diferencia: +{extension:.2f} s.\n"
                        f"      -> Para NO cortar la voz, se extenderá el último fotograma de la escena."
                    )
            else:
                etq = "🖼️ Imagen" if es_img else "🎬 Video"
                print(f"   ✓ [Escena {idx} {etq}] Duración: {dur_v:.2f} s | Voz: {dur_a:.2f} s (Efecto: {efecto_escena})")
        else:
            dur_a = 0.0
            extension = 0.0
            etq = "🖼️ Imagen" if es_img else "🎬 Video"
            print(f"   ✓ [Escena {idx} {etq}] Duración: {dur_v:.2f} s (Sin voz en off | Efecto: {efecto_escena})")

        ruta_mus_escena = buscar_musica_escena(carpeta_trabajo, escena.get("musica"))
        try:
            ini_mus_escena = max(0.0, float(escena.get("inicio_musica", 0.0) or 0.0))
        except Exception:
            ini_mus_escena = 0.0
        try:
            fin_mus_escena = max(0.0, float(escena.get("fin_musica", 0.0) or 0.0))
        except Exception:
            fin_mus_escena = 0.0
        try:
            vel_mus_escena = max(0.5, min(2.0, float(escena.get("velocidad_musica", 1.0) or 1.0)))
        except Exception:
            vel_mus_escena = 1.0
        try:
            vol_mus_escena = max(0.0, min(2.0, float(escena.get("volumen_musica", 0.85) if escena.get("volumen_musica") is not None else 0.85)))
        except Exception:
            vol_mus_escena = 0.85
        ajustar_a_musica = bool(escena.get("ajustar_escena_a_musica", False))

        recorte_dur_video = None
        if ruta_mus_escena and fin_mus_escena > ini_mus_escena + 0.05 and ajustar_a_musica:
            dur_tramo = max(0.5, (fin_mus_escena - ini_mus_escena) / vel_mus_escena)
            dur_objetivo_escena = max(dur_tramo, dur_a)
            if es_img:
                dur_v = dur_objetivo_escena
                extension = 0.0
            else:
                if dur_objetivo_escena > dur_v:
                    extension = max(extension, dur_objetivo_escena - dur_v)
                elif dur_objetivo_escena < dur_v - 0.05:
                    recorte_dur_video = dur_objetivo_escena
                    dur_v = dur_objetivo_escena
                    extension = 0.0

        if ruta_mus_escena and vol_mus_escena > 0:
            nota_fin = f"→{fin_mus_escena:.1f}s" if fin_mus_escena > ini_mus_escena + 0.05 else "→fin"
            nota_aj = " [ajusta escena]" if (ajustar_a_musica and fin_mus_escena > ini_mus_escena + 0.05) else ""
            nota_me = f" | 🎵 {ruta_mus_escena.name} ({ini_mus_escena:.1f}s{nota_fin}, {vel_mus_escena:.2f}x, {int(vol_mus_escena*100)}%){nota_aj}"
            print(f"      {nota_me}")

        detalles.append({
            "idx": idx,
            "ruta_video": ruta_video,
            "ruta_audio": ruta_audio,
            "duracion_video": dur_v,
            "duracion_audio": dur_a,
            "extension_necesaria": extension,
            "recorte_duracion_video": recorte_dur_video,
            "tiene_audio_original": tiene_audio_orig,
            "texto_pantalla": escena.get("texto_pantalla", ""),
            "es_imagen": es_img,
            "efecto": efecto_escena,
            "ruta_musica_escena": ruta_mus_escena,
            "inicio_musica_escena": ini_mus_escena,
            "fin_musica_escena": fin_mus_escena,
            "velocidad_musica_escena": vel_mus_escena,
            "volumen_musica_escena": vol_mus_escena,
        })

    return detalles


# =============================================================================
# 6. FILTROS DE TEXTO Y ESCAPADO PARA FFMPEG
# =============================================================================

def escapar_texto_drawtext(texto: str) -> str:
    """
    Escapa caracteres especiales para el filtro drawtext de FFmpeg.
    """
    # En FFmpeg drawtext: se escapan \, :, ', %, [, ]
    caracteres = [
        ('\\', r'\\'),
        (':', r'\:'),
        ("'", r"\'"),
        ('%', r'\%'),
        ('[', r'\['),
        (']', r'\]'),
    ]
    for orig, reemplazo in caracteres:
        texto = texto.replace(orig, reemplazo)
    return texto


def escapar_ruta_fuente(ruta_fuente: str) -> str:
    r"""
    Normaliza y escapa la ruta del archivo de fuente para FFmpeg en Windows y Linux.
    En Windows, 'C:\Fonts\fuente.ttf' debe convertirse en 'C\:/Fonts/fuente.ttf'.
    """
    p = Path(ruta_fuente).resolve()
    ruta_str = str(p).replace("\\", "/")
    if sys.platform.startswith("win") and len(ruta_str) > 1 and ruta_str[1] == ":":
        # Escapar los dos puntos de la letra de unidad (ej. C\:/...)
        ruta_str = ruta_str[0] + r"\:" + ruta_str[2:]
    return ruta_str


# =============================================================================
# 7. PROCESAMIENTO DE ESCENAS INDIVIDUALES Y ENSAMBLE
# =============================================================================

def construir_filtro_drawtext(
    texto_pantalla: str,
    ruta_fuente_defecto: str,
    ancho: int,
    alto: int,
    estilo_texto: Optional[Dict[str, Any]] = None
) -> str:
    """
    Construye filtros drawtext de FFmpeg (uno por línea, cada uno centrado exactamente
    con x=(w-text_w)/2) respetando color, fondo con opacidad, negrita, estilo tipográfico,
    tamaño y posición. Calcula automáticamente el salto de línea y márgenes laterales
    para garantizar que el texto NUNCA se corte por los bordes y coincida con la vista previa.
    """
    import textwrap

    cfg = estilo_texto or {}
    color_texto = str(cfg.get("color", "#FFE500") or "#FFE500").strip()
    usar_fondo = bool(cfg.get("usar_fondo", False))
    color_fondo = str(cfg.get("color_fondo", "#000000") or "#000000").strip()
    try:
        opacidad_fondo = max(0.0, min(1.0, float(cfg.get("opacidad_fondo", 0.75))))
    except Exception:
        opacidad_fondo = 0.75
    negrita = bool(cfg.get("negrita", True))
    fuente_estilo = str(cfg.get("fuente", "infantil") or "infantil").strip()
    tamano = str(cfg.get("tamano", "grande") or "grande").strip()
    posicion = str(cfg.get("posicion", "centro") or "centro").strip()
    usar_borde = bool(cfg.get("borde", True))

    ruta_fuente = obtener_fuente_por_estilo(fuente_estilo, negrita)
    if not os.path.isfile(ruta_fuente):
        ruta_fuente = ruta_fuente_defecto
    fuente_escapada = escapar_ruta_fuente(ruta_fuente)

    # Tamaño base proporcional a la dimensión menor (evita letras gigantes en 9:16 vertical)
    base_dim = min(ancho, alto)
    mapa_ratio = {
        "pequeno": 0.052,
        "mediano": 0.068,
        "grande":  0.084,
        "xl":      0.100,
    }
    fontsize = max(20, int(round(base_dim * mapa_ratio.get(tamano, 0.068))))

    texto_limpio = texto_pantalla.strip()
    letras = [c for c in texto_limpio if c.isalpha()]
    ratio_mayus = (sum(1 for c in letras if c.isupper()) / len(letras)) if letras else 0.0

    # Factor real de ancho promedio por carácter (Comic Sans Bold y mayúsculas son más anchas)
    factor_char = 0.76 if ratio_mayus >= 0.6 else 0.60
    if fuente_estilo == "infantil":
        factor_char += 0.06
    elif fuente_estilo == "impacto":
        factor_char -= 0.08
    if negrita:
        factor_char += 0.04
    if usar_borde:
        factor_char += 0.04

    ancho_util = ancho * 0.82  # Deja 9% de margen limpio a izquierda y derecha
    max_chars = max(8, int(ancho_util / (fontsize * factor_char)))

    lineas_envueltas = []
    for parrafo in texto_limpio.splitlines():
        parrafo = parrafo.strip()
        if not parrafo:
            continue
        env = textwrap.wrap(parrafo, width=max_chars, break_long_words=False, break_on_hyphens=False) or [parrafo]
        lineas_envueltas.extend(env)

    if not lineas_envueltas:
        lineas_envueltas = [texto_limpio]

    # Auto-ajuste de seguridad si una palabra/línea larga aún excede el 84% del ancho
    max_len_linea = max(len(l) for l in lineas_envueltas)
    ancho_estimado = max_len_linea * fontsize * factor_char
    if ancho_estimado > ancho * 0.84:
        fontsize = max(20, int(fontsize * ((ancho * 0.84) / ancho_estimado)))

    # Si hay muchas líneas (> 4), reducir suavemente la fuente y re-envolver para evitar líneas huérfanas
    if len(lineas_envueltas) > 4:
        escala_vertical = max(0.76, 4.0 / len(lineas_envueltas))
        fontsize = max(24, int(round(fontsize * escala_vertical)))
        max_chars_re = max(10, int(ancho_util / (fontsize * factor_char)))
        re_lineas = []
        for parrafo in texto_limpio.splitlines():
            parrafo = parrafo.strip()
            if not parrafo:
                continue
            env = textwrap.wrap(parrafo, width=max_chars_re, break_long_words=False, break_on_hyphens=False) or [parrafo]
            re_lineas.extend(env)
        if re_lineas:
            lineas_envueltas = re_lineas

    # Espaciado vertical entre líneas y cálculo del bloque completo
    step_y = int(round(fontsize * (1.42 if usar_fondo else 1.28)))
    bloque_h = len(lineas_envueltas) * step_y

    if posicion == "arriba":
        y_inicio = int(round(alto * 0.12))
    elif posicion == "abajo":
        y_inicio = max(int(alto * 0.12), int(round(alto * 0.80 - bloque_h)))
    else:
        y_inicio = max(int(alto * 0.08), int(round((alto - bloque_h) / 2)))

    borde_w = max(2, int(round(fontsize * (0.08 if negrita else 0.055))))
    pad_box = max(8, int(round(fontsize * 0.24)))

    filtros_linea = []
    for i, linea in enumerate(lineas_envueltas):
        txt_escapado = escapar_texto_drawtext(linea)
        y_linea = y_inicio + i * step_y
        partes = [
            f"fontfile='{fuente_escapada}'",
            f"text='{txt_escapado}'",
            f"fontcolor={color_texto}",
            f"fontsize={fontsize}",
            "x=(w-text_w)/2",
            f"y={y_linea}",
        ]
        if usar_fondo:
            partes.append("box=1")
            partes.append(f"boxcolor={color_fondo}@{opacidad_fondo:.2f}")
            partes.append(f"boxborderw={pad_box}")
        if usar_borde:
            partes.append("bordercolor=black")
            partes.append(f"borderw={borde_w}")
            partes.append("shadowcolor=black@0.65")
            partes.append("shadowx=3")
            partes.append("shadowy=3")
        filtros_linea.append("drawtext=" + ":".join(partes))

    return ",".join(filtros_linea)


def procesar_escena(
    detalle: Dict[str, Any],
    ruta_salida_escena: Path,
    ruta_fuente: str,
    sin_texto: bool = False,
    volumen_video: float = 0.25,
    volumen_voz: float = 1.0,
    ancho: int = ANCHO_DEFECTO,
    alto: int = ALTO_DEFECTO,
    estilo_texto: Optional[Dict[str, Any]] = None,
    encuadre: str = "cover",
    velocidad_video: float = 1.0
):
    """
    Procesa una única escena (video MP4 o imagen estática JPG/PNG/WEBP):
    1. Si es imagen, la convierte a video de la duración deseada (o la de su narración)
       aplicando efectos de cámara Ken Burns (zoom_in, zoom_out, zoom_in_fast, pan_left, pan_right).
    2. Si es video y tiene efecto de zoom/paneo, aplica el movimiento suave sobre el video.
    3. Ajusta velocidad (setpts/atempo) y encuadre ('cover', 'blur', 'contain').
    4. Si la narración es más larga, extiende el último frame con tpad (videos) o alarga el zoompan (imágenes).
    5. Coloca el texto en pantalla con el estilo personalizado (color, fondo, negrita, fuente, tamaño, posición).
    6. Mezcla el audio garantizando resolución exacta (ancho x alto) a 24 fps.
    """
    ruta_v = detalle["ruta_video"]
    ruta_a = detalle["ruta_audio"]
    ext = float(detalle.get("extension_necesaria", 0.0))
    tiene_audio_orig = bool(detalle.get("tiene_audio_original", False))
    texto_pantalla = detalle.get("texto_pantalla", "")
    es_img = bool(detalle.get("es_imagen", es_imagen(ruta_v)))
    efecto = str(detalle.get("efecto", "none") or "none").strip()
    modo_encuadre = str(encuadre or "cover").lower().strip()
    if modo_encuadre not in ("cover", "blur", "contain"):
        modo_encuadre = "cover"
    vel_v = max(0.5, min(2.0, float(velocidad_video or 1.0)))
    cambiar_vel_v = (not es_img) and (abs(vel_v - 1.0) > 0.001)

    dur_base = max(0.2, float(detalle.get("duracion_video", 5.0)))
    dur_escena = max(0.5, dur_base + ext)

    video_filters = []
    post_filters = []
    video_input_args = []
    usar_fondo_blur = False

    if es_img:
        total_frames = max(1, int(round(dur_escena * FPS_DEFECTO)))
        if efecto in EFECTOS_CAMARA_VALIDOS:
            # Entrada de 1 solo fotograma -> zoompan genera los 'total_frames' fluidos a 24fps (muy rápido)
            video_input_args = ["-i", str(ruta_v)]
            w_work = ancho * 2
            h_work = alto * 2
            # Llenar el lienzo sin bordes negros para que el zoom/paneo se vea como en CapCut
            video_filters.append(f"scale={w_work}:{h_work}:force_original_aspect_ratio=increase,crop={w_work}:{h_work},setsar=1")
            if efecto == "zoom_in":
                zp = f"zoompan=z='1+0.25*on/{total_frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "zoom_in_fast":
                zp = f"zoompan=z='1+0.45*on/{total_frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "zoom_out":
                zp = f"zoompan=z='1.25-0.25*on/{total_frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "pan_right":
                zp = f"zoompan=z='1.18':x='(iw-iw/zoom)*on/{total_frames}':y='ih/2-(ih/zoom/2)':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "pan_left":
                zp = f"zoompan=z='1.18':x='(iw-iw/zoom)*(1-on/{total_frames})':y='ih/2-(ih/zoom/2)':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "pan_up":
                zp = f"zoompan=z='1.18':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{total_frames})':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "pan_down":
                zp = f"zoompan=z='1.18':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*on/{total_frames}':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "zoom_in_left":
                zp = f"zoompan=z='1+0.28*on/{total_frames}':x='(iw-iw/zoom)*0.15':y='ih/2-(ih/zoom/2)':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "zoom_in_right":
                zp = f"zoompan=z='1+0.28*on/{total_frames}':x='(iw-iw/zoom)*0.85':y='ih/2-(ih/zoom/2)':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "zoom_in_up":
                zp = f"zoompan=z='1+0.28*on/{total_frames}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.15':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "zoom_in_down":
                zp = f"zoompan=z='1+0.28*on/{total_frames}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.85':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            elif efecto == "diag_right":
                zp = f"zoompan=z='1.12+0.18*on/{total_frames}':x='(iw-iw/zoom)*on/{total_frames}':y='(ih-ih/zoom)*on/{total_frames}':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            else:  # diag_left
                zp = f"zoompan=z='1.30-0.18*on/{total_frames}':x='(iw-iw/zoom)*(1-on/{total_frames})':y='(ih-ih/zoom)*on/{total_frames}':d={total_frames}:s={ancho}x{alto}:fps={FPS_DEFECTO}"
            video_filters.append(zp)
        else:
            # Imagen fija sin efecto -> loop directo a 24fps respetando el modo de encuadre
            video_input_args = ["-loop", "1", "-framerate", str(FPS_DEFECTO), "-t", f"{dur_escena:.3f}", "-i", str(ruta_v)]
            if modo_encuadre == "blur":
                usar_fondo_blur = True
            elif modo_encuadre == "contain":
                video_filters.append(f"scale={ancho}:{alto}:force_original_aspect_ratio=decrease,pad={ancho}:{alto}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS_DEFECTO}")
            else:  # cover (por defecto: llena la pantalla igual que la vista previa)
                video_filters.append(f"scale={ancho}:{alto}:force_original_aspect_ratio=increase,crop={ancho}:{alto},setsar=1,fps={FPS_DEFECTO}")
    else:
        video_input_args = ["-i", str(ruta_v)]
        if efecto in EFECTOS_CAMARA_VALIDOS:
            # Efecto de cámara suave sobre video
            if cambiar_vel_v:
                video_filters.append(f"setpts=PTS/{vel_v:.4f}")
            video_filters.append(f"scale={ancho}:{alto}:force_original_aspect_ratio=increase,crop={ancho}:{alto},setsar=1,fps={FPS_DEFECTO}")
            if ext > 0.0:
                video_filters.append(f"tpad=stop_mode=clone:stop_duration={ext:.3f}")
            dur_safe = max(0.5, dur_escena)
            if efecto == "zoom_in":
                video_filters.append(f"scale=w='trunc(iw*(1+0.20*min(t/{dur_safe:.3f},1))/2)*2':h=-2:eval=frame,crop={ancho}:{alto}")
            elif efecto == "zoom_in_fast":
                video_filters.append(f"scale=w='trunc(iw*(1+0.38*min(t/{dur_safe:.3f},1))/2)*2':h=-2:eval=frame,crop={ancho}:{alto}")
            elif efecto == "zoom_out":
                video_filters.append(f"scale=w='trunc(iw*(1.20-0.20*min(t/{dur_safe:.3f},1))/2)*2':h=-2:eval=frame,crop={ancho}:{alto}")
            elif efecto == "pan_right":
                video_filters.append(f"scale=w='trunc(iw*1.16/2)*2':h=-2,crop={ancho}:{alto}:x='(iw-{ancho})*min(t/{dur_safe:.3f},1)':y='(ih-{alto})/2'")
            elif efecto == "pan_left":
                video_filters.append(f"scale=w='trunc(iw*1.16/2)*2':h=-2,crop={ancho}:{alto}:x='(iw-{ancho})*(1-min(t/{dur_safe:.3f},1))':y='(ih-{alto})/2'")
            elif efecto == "pan_up":
                video_filters.append(f"scale=w='trunc(iw*1.16/2)*2':h=-2,crop={ancho}:{alto}:x='(iw-{ancho})/2':y='(ih-{alto})*(1-min(t/{dur_safe:.3f},1))'")
            elif efecto == "pan_down":
                video_filters.append(f"scale=w='trunc(iw*1.16/2)*2':h=-2,crop={ancho}:{alto}:x='(iw-{ancho})/2':y='(ih-{alto})*min(t/{dur_safe:.3f},1)'")
            elif efecto == "zoom_in_left":
                video_filters.append(f"scale=w='trunc(iw*(1+0.24*min(t/{dur_safe:.3f},1))/2)*2':h=-2:eval=frame,crop={ancho}:{alto}:x='(iw-{ancho})*0.15':y='(ih-{alto})/2'")
            elif efecto == "zoom_in_right":
                video_filters.append(f"scale=w='trunc(iw*(1+0.24*min(t/{dur_safe:.3f},1))/2)*2':h=-2:eval=frame,crop={ancho}:{alto}:x='(iw-{ancho})*0.85':y='(ih-{alto})/2'")
            elif efecto == "zoom_in_up":
                video_filters.append(f"scale=w='trunc(iw*(1+0.24*min(t/{dur_safe:.3f},1))/2)*2':h=-2:eval=frame,crop={ancho}:{alto}:x='(iw-{ancho})/2':y='(ih-{alto})*0.15'")
            elif efecto == "zoom_in_down":
                video_filters.append(f"scale=w='trunc(iw*(1+0.24*min(t/{dur_safe:.3f},1))/2)*2':h=-2:eval=frame,crop={ancho}:{alto}:x='(iw-{ancho})/2':y='(ih-{alto})*0.85'")
            elif efecto == "diag_right":
                video_filters.append(f"scale=w='trunc(iw*(1.12+0.16*min(t/{dur_safe:.3f},1))/2)*2':h=-2:eval=frame,crop={ancho}:{alto}:x='(iw-{ancho})*min(t/{dur_safe:.3f},1)':y='(ih-{alto})*min(t/{dur_safe:.3f},1)'")
            else:  # diag_left
                video_filters.append(f"scale=w='trunc(iw*(1.28-0.16*min(t/{dur_safe:.3f},1))/2)*2':h=-2:eval=frame,crop={ancho}:{alto}:x='(iw-{ancho})*(1-min(t/{dur_safe:.3f},1))':y='(ih-{alto})*min(t/{dur_safe:.3f},1)'")
        else:
            # Video estándar sin efecto de movimiento respetando el modo de encuadre
            if modo_encuadre == "blur":
                usar_fondo_blur = True
                if ext > 0.0:
                    post_filters.append(f"tpad=stop_mode=clone:stop_duration={ext:.3f}")
            elif modo_encuadre == "contain":
                if cambiar_vel_v:
                    video_filters.append(f"setpts=PTS/{vel_v:.4f}")
                video_filters.append(f"scale={ancho}:{alto}:force_original_aspect_ratio=decrease,pad={ancho}:{alto}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS_DEFECTO}")
                if ext > 0.0:
                    video_filters.append(f"tpad=stop_mode=clone:stop_duration={ext:.3f}")
            else:  # cover (por defecto: llena toda la pantalla sin bordes negros, 100% fiel a la vista previa)
                if cambiar_vel_v:
                    video_filters.append(f"setpts=PTS/{vel_v:.4f}")
                video_filters.append(f"scale={ancho}:{alto}:force_original_aspect_ratio=increase,crop={ancho}:{alto},setsar=1,fps={FPS_DEFECTO}")
                if ext > 0.0:
                    video_filters.append(f"tpad=stop_mode=clone:stop_duration={ext:.3f}")

    # 3. Filtro drawtext para texto en pantalla personalizable
    if not sin_texto and texto_pantalla and texto_pantalla.strip():
        filtro_texto = construir_filtro_drawtext(
            texto_pantalla=texto_pantalla,
            ruta_fuente_defecto=ruta_fuente,
            ancho=ancho,
            alto=alto,
            estilo_texto=estilo_texto
        )
        if usar_fondo_blur:
            post_filters.append(filtro_texto)
        else:
            video_filters.append(filtro_texto)

    recorte_dur_v = detalle.get("recorte_duracion_video")
    if recorte_dur_v is not None and not es_img:
        recorte_f = f"trim=0:{dur_escena:.3f},setpts=PTS-STARTPTS"
        if usar_fondo_blur:
            post_filters.insert(0, recorte_f)
        else:
            video_filters.append(recorte_f)

    if usar_fondo_blur:
        etiqueta_blur_out = "vbase" if post_filters else "outv"
        prefijo_vel = f"setpts=PTS/{vel_v:.4f}," if cambiar_vel_v else ""
        v_graph_str = (
            f"[0:v]{prefijo_vel}split=2[vbg][vfg];"
            f"[vbg]scale={ancho}:{alto}:force_original_aspect_ratio=increase,crop={ancho}:{alto},boxblur=24:4,setsar=1[vbgb];"
            f"[vfg]scale={ancho}:{alto}:force_original_aspect_ratio=decrease,setsar=1[vfgb];"
            f"[vbgb][vfgb]overlay=(W-w)/2:(H-h)/2,fps={FPS_DEFECTO}[{etiqueta_blur_out}]"
        )
        if post_filters:
            v_graph_str += f";[vbase]{','.join(post_filters)}[outv]"
    else:
        v_filter_str = ",".join(video_filters)
        v_graph_str = f"[0:v]{v_filter_str}[outv]"

    # Construcción unificada de mezcla de audio profesional:
    # Soporta cualquier combinación de: audio original del video + narración/TTS + música individual de esta escena
    tiene_narracion_valida = (ruta_a is not None and Path(ruta_a).is_file() and volumen_voz > 0.0)
    video_con_sonido = ((not es_img) and tiene_audio_orig and volumen_video > 0.0)
    prefijo_atempo_v = f"atempo={vel_v:.4f}," if cambiar_vel_v else ""
    sufijo_trim_v_aud = f",atrim=0:{dur_escena:.3f},asetpts=PTS-STARTPTS" if (recorte_dur_v is not None and not es_img) else ""

    ruta_mus_e = detalle.get("ruta_musica_escena")
    vol_mus_e = max(0.0, min(2.0, float(detalle.get("volumen_musica_escena", 0.85) or 0.0)))
    ini_mus_e = max(0.0, float(detalle.get("inicio_musica_escena", 0.0) or 0.0))
    fin_mus_e = max(0.0, float(detalle.get("fin_musica_escena", 0.0) or 0.0))
    vel_mus_e = max(0.5, min(2.0, float(detalle.get("velocidad_musica_escena", 1.0) or 1.0)))
    tiene_musica_escena = (ruta_mus_e is not None and Path(ruta_mus_e).is_file() and vol_mus_e > 0.0)

    inputs = [*video_input_args]
    next_idx = 1
    audio_filters = []
    audio_labels = []

    if video_con_sonido:
        audio_filters.append(
            f"[0:a]{prefijo_atempo_v}volume={volumen_video:.2f},aresample=44100,aformat=channel_layouts=stereo{sufijo_trim_v_aud}[bg]"
        )
        audio_labels.append("[bg]")

    if tiene_narracion_valida:
        idx_narr = next_idx
        next_idx += 1
        inputs.extend(["-i", str(ruta_a)])
        audio_filters.append(
            f"[{idx_narr}:a]volume={volumen_voz:.2f},aresample=44100,aformat=channel_layouts=stereo,"
            f"apad=whole_dur={dur_escena:.3f},atrim=0:{dur_escena:.3f}[voice]"
        )
        audio_labels.append("[voice]")

    if tiene_musica_escena:
        dur_me = 0.0
        try:
            info_me = obtener_info_media(Path(ruta_mus_e))
            dur_me = float(info_me.get("duracion", 0.0))
        except Exception:
            dur_me = 0.0
        if dur_me > 0.5 and ini_mus_e >= dur_me:
            ini_mus_e = max(0.0, dur_me - 0.5)
        if dur_me > 0.5 and fin_mus_e > dur_me:
            fin_mus_e = dur_me

        tiene_fin_explicito = (fin_mus_e > ini_mus_e + 0.05)
        idx_me = next_idx
        next_idx += 1

        if tiene_fin_explicito:
            # Recorte exacto Inicio -> Fin (sin loop, termina limpio en fin_mus_e)
            inputs.extend(["-i", str(ruta_mus_e)])
            cad_me = [
                f"atrim=start={ini_mus_e:.3f}:end={fin_mus_e:.3f}",
                "asetpts=PTS-STARTPTS"
            ]
            if abs(vel_mus_e - 1.0) > 0.001:
                cad_me.append(f"atempo={vel_mus_e:.4f}")
            dur_sonido = min(dur_escena, max(0.1, (fin_mus_e - ini_mus_e) / vel_mus_e))
            cad_me.extend([
                f"atrim=0:{dur_escena:.3f}",
                "asetpts=PTS-STARTPTS",
                "aresample=44100",
                "aformat=channel_layouts=stereo",
                f"volume={vol_mus_e:.2f}"
            ])
            if ini_mus_e > 0.0:
                cad_me.append("afade=t=in:st=0:d=0.06")
            if dur_sonido > 0.6:
                d_fo = min(0.18, dur_sonido * 0.15)
                cad_me.append(f"afade=t=out:st={max(0.0, dur_sonido - d_fo):.3f}:d={d_fo:.3f}")
            if dur_sonido < dur_escena - 0.05:
                cad_me.append(f"apad=whole_dur={dur_escena:.3f}")
                cad_me.append(f"atrim=0:{dur_escena:.3f}")
        else:
            # Sin fin explícito: suena desde ini_mus_e hasta el final de la escena
            inputs.extend(["-stream_loop", "-1", "-i", str(ruta_mus_e)])
            cad_me = []
            if ini_mus_e > 0.0:
                cad_me.append(f"atrim=start={ini_mus_e:.3f}")
                cad_me.append("asetpts=PTS-STARTPTS")
            if abs(vel_mus_e - 1.0) > 0.001:
                cad_me.append(f"atempo={vel_mus_e:.4f}")
            cad_me.extend([
                f"atrim=0:{dur_escena:.3f}",
                "asetpts=PTS-STARTPTS",
                "aresample=44100",
                "aformat=channel_layouts=stereo",
                f"volume={vol_mus_e:.2f}"
            ])
            if ini_mus_e > 0.0:
                cad_me.append("afade=t=in:st=0:d=0.06")
            if dur_escena > 1.0:
                d_fo = min(0.15, dur_escena * 0.1)
                cad_me.append(f"afade=t=out:st={max(0.0, dur_escena - d_fo):.3f}:d={d_fo:.3f}")

        audio_filters.append(f"[{idx_me}:a]{','.join(cad_me)}[mus_e]")
        audio_labels.append("[mus_e]")

    if len(audio_labels) == 0:
        audio_part = f"anullsrc=channel_layout=stereo:sample_rate=44100:d={dur_escena:.3f}[outa]"
    elif len(audio_labels) == 1:
        lbl = audio_labels[0]
        audio_part = ";".join(audio_filters).rsplit(lbl, 1)[0] + "[outa]"
    else:
        audio_part = (
            ";".join(audio_filters)
            + f";{''.join(audio_labels)}amix=inputs={len(audio_labels)}:duration=longest:dropout_transition=0:normalize=0,atrim=0:{dur_escena:.3f}[outa]"
        )

    filter_complex = f"{v_graph_str};{audio_part}"
        
    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[outv]",
        "-map", "[outa]",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", BITRATE_AUDIO,
        "-ar", "44100",
        str(ruta_salida_escena)
    ]
    
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Error procesando escena {detalle['idx']}:\n{res.stderr}")


def ensamblar_video_final(
    rutas_escenas_procesadas: List[Path],
    ruta_video_final: Path,
    transicion: str = "fade",
    duracion_transicion: float = 0.5,
    ruta_musica: Optional[Path] = None,
    volumen_musica: float = 0.35,
    fade_out_musica: float = 1.5,
    ruta_marca_agua: Optional[Path] = None,
    config_marca_agua: Optional[Dict[str, Any]] = None,
    ancho_video: int = ANCHO_DEFECTO,
    alto_video: int = ALTO_DEFECTO,
    inicio_musica: float = 0.0,
    velocidad_musica: float = 1.0,
    fin_musica: float = 0.0
):
    """
    Une todas las escenas procesadas en un único archivo final con las especificaciones
    requeridas (H.264, AAC 128k, +faststart, 24 fps).
    Soporta:
      - Transiciones de fundido cruzado / disolver (xfade para video y acrossfade para audio)
      - Pista de música / canción continua para todo el video (recorte automático + fade-out)
      - Marca de agua / logo del canal superpuesto de forma fija y limpia sobre el video final.
    """
    ruta_video_final.parent.mkdir(parents=True, exist_ok=True)
    n = len(rutas_escenas_procesadas)
    if n == 0:
        raise ValueError("No hay escenas para ensamblar.")

    usar_musica = (
        ruta_musica is not None
        and Path(ruta_musica).is_file()
        and float(volumen_musica) > 0.0
    )
    usar_wm = (
        ruta_marca_agua is not None
        and Path(ruta_marca_agua).is_file()
    )

    inputs = []
    for p in rutas_escenas_procesadas:
        inputs.extend(["-i", str(p)])

    # Medir duración real de cada clip (necesario tanto para xfade como para recortar la música exactamente)
    duraciones = []
    for p in rutas_escenas_procesadas:
        info = obtener_info_media(p)
        duraciones.append(max(0.4, float(info.get("duracion", 5.0))))

    es_corte = (
        n <= 1 or
        transicion in ("corte", "ninguna", "none", "", None) or
        duracion_transicion <= 0
    )

    etiqueta_video_escenas = "v_esc" if usar_wm else "v"
    etiqueta_audio_escenas = "a_esc" if usar_musica else "a"

    if es_corte:
        dur_total_video = sum(duraciones)
        if n == 1:
            filter_base = f"[0:v]copy[{etiqueta_video_escenas}];[0:a]acopy[{etiqueta_audio_escenas}]"
        else:
            filter_concat_in = "".join(f"[{i}:v][{i}:a]" for i in range(n))
            filter_base = f"{filter_concat_in}concat=n={n}:v=1:a=1[{etiqueta_video_escenas}][{etiqueta_audio_escenas}]"
        modo_txt = "Corte directo (concat)"
    else:
        dur = float(duracion_transicion)
        dur_max_permitida = min(duraciones) * 0.45
        if dur > dur_max_permitida:
            dur = max(0.1, dur_max_permitida)
            print(f"⚠️ Duración de transición ajustada a {dur:.2f}s para adecuarse a la escena más corta.")

        transiciones_validas = (
            "fade", "dissolve", "fadeblack", "fadewhite",
            "wipeleft", "wiperight", "slideleft", "slideright",
            "slideup", "slidedown", "circleopen", "circleclose",
            "smoothleft", "smoothright", "zoomin"
        )
        tipo_xfade = transicion if transicion in transiciones_validas else "fade"
        modo_txt = f"Transición '{tipo_xfade}' con {dur:.2f}s de fundido (xfade + acrossfade)"

        v_filters = []
        a_filters = []

        offset = duraciones[0] - dur
        dur_acumulada = duraciones[0] + duraciones[1] - dur
        v_prev = etiqueta_video_escenas if n == 2 else "v1"
        a_prev = etiqueta_audio_escenas if n == 2 else "a1"

        v_filters.append(f"[0:v][1:v]xfade=transition={tipo_xfade}:duration={dur:.3f}:offset={offset:.3f}[{v_prev}]")
        a_filters.append(f"[0:a][1:a]acrossfade=d={dur:.3f}[{a_prev}]")

        for i in range(2, n):
            v_curr = etiqueta_video_escenas if i == n - 1 else f"v{i}"
            a_curr = etiqueta_audio_escenas if i == n - 1 else f"a{i}"
            offset = dur_acumulada - dur
            dur_acumulada += duraciones[i] - dur
            v_filters.append(f"[{v_prev}][{i}:v]xfade=transition={tipo_xfade}:duration={dur:.3f}:offset={offset:.3f}[{v_curr}]")
            a_filters.append(f"[{a_prev}][{i}:a]acrossfade=d={dur:.3f}[{a_curr}]")
            v_prev = v_curr
            a_prev = a_curr

        dur_total_video = max(0.5, dur_acumulada)
        filter_base = ";".join(v_filters + a_filters)

    idx_next_input = n
    idx_musica = None
    idx_wm = None

    inicio_m = 0.0
    fin_m = 0.0
    vel_m = 1.0
    tiene_fin_m = False
    if usar_musica:
        idx_musica = idx_next_input
        idx_next_input += 1
        try:
            inicio_m = max(0.0, float(inicio_musica or 0.0))
        except Exception:
            inicio_m = 0.0
        try:
            fin_m = max(0.0, float(fin_musica or 0.0))
        except Exception:
            fin_m = 0.0
        try:
            vel_m = max(0.5, min(2.0, float(velocidad_musica or 1.0)))
        except Exception:
            vel_m = 1.0
        dur_cancion = 0.0
        try:
            info_mus = obtener_info_media(Path(ruta_musica))
            dur_cancion = float(info_mus.get("duracion", 0.0))
        except Exception:
            dur_cancion = 0.0
        if dur_cancion > 0.5 and inicio_m >= dur_cancion:
            inicio_m = max(0.0, dur_cancion - 0.5)
        if dur_cancion > 0.5 and fin_m > dur_cancion:
            fin_m = dur_cancion
        tiene_fin_m = (fin_m > inicio_m + 0.05)
        if tiene_fin_m:
            inputs.extend(["-i", str(ruta_musica)])
        else:
            inputs.extend(["-stream_loop", "-1", "-i", str(ruta_musica)])

    if usar_wm:
        idx_wm = idx_next_input
        idx_next_input += 1
        inputs.extend(["-i", str(ruta_marca_agua)])

    def _construir_filtro_musica(dur_objetivo: float) -> str:
        cadena = []
        if tiene_fin_m:
            cadena.append(f"atrim=start={inicio_m:.3f}:end={fin_m:.3f}")
            cadena.append("asetpts=PTS-STARTPTS")
        elif inicio_m > 0.0:
            cadena.append(f"atrim=start={inicio_m:.3f}")
            cadena.append("asetpts=PTS-STARTPTS")
        if abs(vel_m - 1.0) > 0.001:
            cadena.append(f"atempo={vel_m:.4f}")
        cadena.extend([
            f"atrim=0:{dur_objetivo:.3f}",
            "asetpts=PTS-STARTPTS",
            "aresample=44100",
            "aformat=channel_layouts=stereo",
            f"volume={float(volumen_musica):.2f}"
        ])
        if inicio_m > 0.0:
            cadena.append("afade=t=in:st=0:d=0.08")
        dur_efectiva = min(dur_objetivo, (fin_m - inicio_m) / vel_m) if tiene_fin_m else dur_objetivo
        if fade_out_musica > 0 and dur_efectiva > 1.5:
            d_fade = min(float(fade_out_musica), dur_efectiva * 0.2)
            st_fade = max(0.0, dur_efectiva - d_fade)
            cadena.append(f"afade=t=out:st={st_fade:.3f}:d={d_fade:.3f}")
        if tiene_fin_m and dur_efectiva < dur_objetivo - 0.05:
            cadena.append(f"apad=whole_dur={dur_objetivo:.3f}")
            cadena.append(f"atrim=0:{dur_objetivo:.3f}")
        filtro_m = ",".join(cadena)
        return (
            f"[{idx_musica}:a]{filtro_m}[mus];"
            f"[{etiqueta_audio_escenas}][mus]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]"
        )

    def _construir_filtro_wm() -> str:
        wcfg = config_marca_agua or {}
        tam_pct = max(6, min(35, int(wcfg.get("tamano", 14))))
        opac = max(0.1, min(1.0, float(wcfg.get("opacidad", 0.80))))
        pos = str(wcfg.get("posicion", "abajo_der") or "abajo_der")

        ancho_logo = max(40, int(round(ancho_video * (tam_pct / 100.0))))
        # Asegurar número par para compatibilidad con escaladores YUV
        ancho_logo = ancho_logo - (ancho_logo % 2)
        margen = max(16, int(round(min(ancho_video, alto_video) * 0.035)))

        if pos == "arriba_izq":
            xy = f"x={margen}:y={margen}"
        elif pos == "arriba_der":
            xy = f"x=W-w-{margen}:y={margen}"
        elif pos == "abajo_izq":
            xy = f"x={margen}:y=H-h-{margen}"
        else:  # abajo_der
            xy = f"x=W-w-{margen}:y=H-h-{margen}"

        return (
            f"[{idx_wm}:v]scale={ancho_logo}:-1,format=rgba,colorchannelmixer=aa={opac:.2f}[wm];"
            f"[{etiqueta_video_escenas}][wm]overlay={xy}:format=auto[v]"
        )

    partes_extra = []
    if usar_musica:
        partes_extra.append(_construir_filtro_musica(dur_total_video))
        nota_ini = f", iniciando desde {inicio_m:.2f}s" if inicio_m > 0.0 else ""
        nota_vel = f", velocidad {vel_m:.2f}x" if abs(vel_m - 1.0) > 0.001 else ""
        print(f"   🎵 Música continua: '{Path(ruta_musica).name}' al {int(volumen_musica*100)}%{nota_ini}{nota_vel} (ajustada a {dur_total_video:.1f}s)")
    if usar_wm:
        partes_extra.append(_construir_filtro_wm())
        print(f"   🏷️  Marca de agua aplicada: '{Path(ruta_marca_agua).name}'")

    filter_complex = ";".join([filter_base] + partes_extra)

    print(f"   🎬 Uniendo {n} escenas con: {modo_txt}...")

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-map", "[a]",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-r", str(FPS_DEFECTO),
        "-c:a", "aac",
        "-b:a", BITRATE_AUDIO,
        "-movflags", "+faststart",
        str(ruta_video_final)
    ]

    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        if not es_corte:
            print(f"⚠️ Advertencia con xfade ({res.stderr[-200:].strip()}), reintentando automáticamente con corte directo...")
            filter_concat_in = "".join(f"[{i}:v][{i}:a]" for i in range(n))
            base_fb = f"{filter_concat_in}concat=n={n}:v=1:a=1[{etiqueta_video_escenas}][{etiqueta_audio_escenas}]"
            extras_fb = []
            if usar_musica:
                extras_fb.append(_construir_filtro_musica(sum(duraciones)))
            if usar_wm:
                extras_fb.append(_construir_filtro_wm())
            filter_complex_fb = ";".join([base_fb] + extras_fb)
            cmd_fb = [
                "ffmpeg", "-y", *inputs,
                "-filter_complex", filter_complex_fb,
                "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "fast", "-crf", "20",
                "-pix_fmt", "yuv420p", "-r", str(FPS_DEFECTO),
                "-c:a", "aac", "-b:a", BITRATE_AUDIO, "-movflags", "+faststart",
                str(ruta_video_final)
            ]
            res_fb = subprocess.run(cmd_fb, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if res_fb.returncode != 0:
                raise RuntimeError(f"Error al ensamblar el video final:\n{res_fb.stderr}")
        else:
            raise RuntimeError(f"Error al ensamblar el video final:\n{res.stderr}")


# =============================================================================
# 8. MODO COMPILACIÓN (Unir N videos terminados en un video largo)
# =============================================================================

def compilar_videos_terminados(
    lista_videos: List[Path],
    ruta_salida: Path,
    formato: str = "16:9",
    transicion: str = "fade",
    duracion_transicion: float = 0.5,
    encuadre: str = "cover"
):
    """
    Une N videos terminados en un único video largo, normalizando resolución
    y relación de aspecto (por defecto 16:9 horizontal 1280x720 para YouTube)
    con soporte opcional de fundido xfade + acrossfade o corte directo.
    """
    if not lista_videos:
        raise ValueError("La lista de videos a compilar está vacía.")
        
    for v in lista_videos:
        if not v.is_file():
            raise FileNotFoundError(f"No existe el video a compilar: {v}")
            
    ancho, alto = obtener_dimensiones_formato(formato)
    modo_enc = str(encuadre or "cover").lower().strip()
    if modo_enc not in ("cover", "blur", "contain"):
        modo_enc = "cover"
    n = len(lista_videos)
    print(f"\n📦 Compilando {n} videos en '{ruta_salida.name}' con formato {formato} ({ancho}x{alto}, encuadre: {modo_enc})...")
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)

    inputs = []
    for idx, v in enumerate(lista_videos):
        inputs.extend(["-i", str(v)])

    def _filtro_escala_comp(idx_in: int) -> str:
        if modo_enc == "blur":
            return (
                f"[{idx_in}:v]split=2[cbg{idx_in}][cfg{idx_in}];"
                f"[cbg{idx_in}]scale={ancho}:{alto}:force_original_aspect_ratio=increase,crop={ancho}:{alto},boxblur=24:4,setsar=1[cbgb{idx_in}];"
                f"[cfg{idx_in}]scale={ancho}:{alto}:force_original_aspect_ratio=decrease,setsar=1[cfgb{idx_in}];"
                f"[cbgb{idx_in}][cfgb{idx_in}]overlay=(W-w)/2:(H-h)/2,fps={FPS_DEFECTO},format=yuv420p[vin{idx_in}]"
            )
        if modo_enc == "contain":
            return (
                f"[{idx_in}:v]scale={ancho}:{alto}:force_original_aspect_ratio=decrease,"
                f"pad={ancho}:{alto}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS_DEFECTO},format=yuv420p[vin{idx_in}]"
            )
        return (
            f"[{idx_in}:v]scale={ancho}:{alto}:force_original_aspect_ratio=increase,"
            f"crop={ancho}:{alto},setsar=1,fps={FPS_DEFECTO},format=yuv420p[vin{idx_in}]"
        )

    es_corte = (
        n <= 1 or
        transicion in ("corte", "ninguna", "none", "", None) or
        duracion_transicion <= 0
    )

    scale_filters = []
    for idx in range(n):
        scale_filters.append(_filtro_escala_comp(idx))
        scale_filters.append(
            f"[{idx}:a]aformat=sample_rates=44100:channel_layouts=stereo[ain{idx}]"
        )

    if es_corte:
        filter_concat_in = "".join(f"[vin{i}][ain{i}]" for i in range(n))
        filter_complex = ";".join(scale_filters + [f"{filter_concat_in}concat=n={n}:v=1:a=1[vout][a]"])
        map_v = "[vout]"
    else:
        duraciones = []
        for v in lista_videos:
            info = obtener_info_media(v)
            duraciones.append(max(0.5, float(info.get("duracion", 5.0))))

        dur = float(duracion_transicion)
        dur_max_permitida = min(duraciones) * 0.45
        if dur > dur_max_permitida:
            dur = max(0.1, dur_max_permitida)
            print(f"⚠️ Duración de transición de compilación ajustada a {dur:.2f}s.")

        transiciones_validas = (
            "fade", "dissolve", "fadeblack", "fadewhite",
            "wipeleft", "wiperight", "slideleft", "slideright",
            "slideup", "slidedown", "circleopen", "circleclose",
            "smoothleft", "smoothright", "zoomin"
        )
        tipo_xfade = transicion if transicion in transiciones_validas else "fade"

        v_filters = []
        a_filters = []

        offset = duraciones[0] - dur
        dur_acumulada = duraciones[0] + duraciones[1] - dur
        v_prev = "vout" if n == 2 else "v1"
        a_prev = "a" if n == 2 else "a1"

        v_filters.append(f"[vin0][vin1]xfade=transition={tipo_xfade}:duration={dur:.3f}:offset={offset:.3f}[{v_prev}]")
        a_filters.append(f"[ain0][ain1]acrossfade=d={dur:.3f}[{a_prev}]")

        for i in range(2, n):
            v_curr = "vout" if i == n - 1 else f"v{i}"
            a_curr = "a" if i == n - 1 else f"a{i}"
            offset = dur_acumulada - dur
            dur_acumulada += duraciones[i] - dur
            v_filters.append(f"[{v_prev}][vin{i}]xfade=transition={tipo_xfade}:duration={dur:.3f}:offset={offset:.3f}[{v_curr}]")
            a_filters.append(f"[{a_prev}][ain{i}]acrossfade=d={dur:.3f}[{a_curr}]")
            v_prev = v_curr
            a_prev = a_curr

        filter_complex = ";".join(scale_filters + v_filters + a_filters)
        map_v = "[vout]"

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", map_v,
        "-map", "[a]",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", BITRATE_AUDIO,
        "-movflags", "+faststart",
        str(ruta_salida)
    ]

    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        if not es_corte:
            print(f"⚠️ Advertencia con xfade en compilación, reintentando con corte directo...")
            filter_concat_in = "".join(f"[vin{i}][ain{i}]" for i in range(n))
            filter_complex_fb = ";".join(scale_filters + [f"{filter_concat_in}concat=n={n}:v=1:a=1[vout][a]"])
            cmd_fb = [
                "ffmpeg", "-y", *inputs,
                "-filter_complex", filter_complex_fb,
                "-map", "[vout]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "fast", "-crf", "20",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", BITRATE_AUDIO,
                "-movflags", "+faststart", str(ruta_salida)
            ]
            res_fb = subprocess.run(cmd_fb, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if res_fb.returncode != 0:
                raise RuntimeError(f"Error en la compilación de videos:\n{res_fb.stderr}")
        else:
            raise RuntimeError(f"Error en la compilación de videos:\n{res.stderr}")

    info = obtener_info_media(ruta_salida)
    print(f"🎉 Compilación completada con éxito: {ruta_salida}")
    print(f"⏱️  Duración total del video compilado: {info['duracion']:.2f} s")


# =============================================================================
# 9. GESTOR DE ESPACIOS DE TRABAJO (CANALES) Y NUEVOS PROYECTOS
# =============================================================================

def listar_canales(carpeta_base: Optional[Path] = None):
    """Muestra los canales y proyectos existentes en el espacio de trabajo."""
    cfg = cargar_config()
    canales_dict = cfg.get("canales", {})
    
    # También incluir carpetas dentro de canales/ si existen
    dir_defecto = obtener_directorio_canales_defecto()
    if dir_defecto.exists():
        for d in dir_defecto.iterdir():
            if d.is_dir() and not d.name.startswith(".") and d.name not in canales_dict:
                canales_dict[d.name] = str(d.resolve())
                
    print("\n" + "=" * 65)
    print("📁 ESPACIOS DE TRABAJO (CANALES CONFIGURADOS)")
    print("=" * 65)
    
    if not canales_dict:
        print("Aún no se han configurado canales. Usa --iniciar-proyecto para crear uno.")
        return
        
    for canal_nombre, ruta_str in canales_dict.items():
        ruta_c = Path(ruta_str) if ruta_str else dir_defecto / canal_nombre
        print(f"\n📺 Canal: [{canal_nombre}]")
        print(f"   📂 Ruta en PC: {ruta_c.resolve()}")
        if ruta_c.is_dir():
            proyectos = [p for p in sorted(ruta_c.iterdir()) if p.is_dir() and not p.name.startswith(".")]
            if not proyectos:
                print("   (Sin videos creados todavía)")
            for proj in proyectos:
                escenas = list((proj / "escenas").glob("*.mp4")) + list(proj.glob("escena-*.mp4"))
                guion_existe = "✓ guion.json" if (proj / "guion.json").exists() else "✗ sin guion"
                print(f"   └── 🎬 {proj.name} ({len(escenas)} escenas, {guion_existe})")
        else:
            print("   (La carpeta aún no existe en el disco)")
    print("=" * 65 + "\n")


def inicializar_proyecto(
    canal: str,
    nombre_proyecto: Optional[str] = None,
    carpeta_base: Optional[Path] = None,
    numero_video: Optional[int] = None,
    nombre_corto: Optional[str] = None,
    fecha_pub: Optional[str] = None
) -> Path:
    """
    Crea la estructura de carpetas aislada para un canal y proyecto específico:
    {carpeta_canal} / v{num} {nombre_corto} {fecha} /
      ├── escenas/     (para escena-1.mp4 ... escena-4.mp4)
      ├── narracion/   (para los audios de voz)
      ├── salida/      (copia del video)
      ├── guion.json   (guion de voz y textos)
      └── {nombre_carpeta} - FINAL.mp4 (se generará aquí)
    """
    if carpeta_base is not None:
        carpeta_canal = carpeta_base / canal
    else:
        carpeta_canal = obtener_ruta_canal(canal)
        
    carpeta_canal.mkdir(parents=True, exist_ok=True)
    
    # Si no se pasó nombre_proyecto directo, construir con la convención v{num} {nombre} {fecha}
    if not nombre_proyecto:
        num = numero_video if numero_video is not None else detectar_siguiente_numero_video(carpeta_canal)
        nc = nombre_corto.strip() if nombre_corto else "nuevo video"
        fp = fecha_pub.strip() if fecha_pub else obtener_fecha_sugerida()
        nombre_proyecto = f"v{num} {nc} {fp}"
        
    carpeta_proyecto = carpeta_canal / nombre_proyecto
    carpeta_escenas = carpeta_proyecto / "escenas"
    carpeta_narracion = carpeta_proyecto / "narracion"
    carpeta_salida = carpeta_proyecto / "salida"
    
    carpeta_escenas.mkdir(parents=True, exist_ok=True)
    carpeta_narracion.mkdir(parents=True, exist_ok=True)
    carpeta_salida.mkdir(parents=True, exist_ok=True)
    
    ruta_guion = carpeta_proyecto / "guion.json"
    if not ruta_guion.exists():
        plantilla = {
            "titulo": f"{nombre_proyecto} ({canal})",
            "voz": VOZ_DEFECTO,
            "escenas": [
                {
                    "video": "escena-1.mp4",
                    "texto_voz": "¡A! De avión. Pequi aprendió la A.",
                    "texto_pantalla": "A"
                },
                {
                    "video": "escena-2.mp4",
                    "texto_voz": "¡E! De elefante.",
                    "texto_pantalla": "E"
                },
                {
                    "video": "escena-3.mp4",
                    "texto_voz": "¡I! De iguana.",
                    "texto_pantalla": "I"
                },
                {
                    "video": "escena-4.mp4",
                    "texto_voz": "¡O de oso y U de uvas! Ya te sabes las vocales.",
                    "texto_pantalla": "O - U"
                }
            ]
        }
        with open(ruta_guion, "w", encoding="utf-8") as f:
            json.dump(plantilla, f, indent=2, ensure_ascii=False)
            
    print(f"\n📁 Proyecto creado con éxito:")
    print(f"   Canal: '{canal}'")
    print(f"   Carpeta del video: {carpeta_proyecto.name}")
    print(f"   Ruta completa: {carpeta_proyecto.resolve()}")
    print(f"   Coloca tus escenas en: {carpeta_escenas}")
    print(f"   Los audios de narración se guardarán en: {carpeta_narracion}")
    print(f"   Edita el guion en: {ruta_guion}")
    return carpeta_proyecto


# =============================================================================
# 10. FLUJO PRINCIPAL DE EDICIÓN
# =============================================================================

def ejecutar_edicion(
    carpeta: Path,
    ruta_guion: Optional[Path] = None,
    ruta_salida: Optional[Path] = None,
    voz_override: Optional[str] = None,
    sin_texto: bool = False,
    sin_voz: bool = False,
    volumen_video: float = 0.25,
    volumen_voz: float = 1.0,
    ruta_fuente: Optional[str] = None,
    formato: str = "9:16",
    transicion: Optional[str] = None,
    duracion_transicion: Optional[float] = None,
    musica_fondo: Optional[str] = None,
    volumen_musica: Optional[float] = None,
    estilo_texto: Optional[Dict[str, Any]] = None,
    canal_nombre: Optional[str] = None,
    usar_marca_agua: Optional[bool] = None,
    encuadre: Optional[str] = None,
    inicio_musica: Optional[float] = None,
    velocidad_musica: Optional[float] = None,
    velocidad_video: Optional[float] = None,
    fin_musica: Optional[float] = None
):
    """Ejecuta el pipeline completo de automatización de video."""
    carpeta = Path(carpeta).resolve()
    if not carpeta.is_dir():
        raise NotADirectoryError(f"La carpeta especificada no existe: {carpeta}")
        
    if ruta_guion is None:
        ruta_guion = carpeta / "guion.json"
        
    # 1. Cargar guion (o auto-generar si hay escenas)
    datos_guion = leer_guion(ruta_guion, carpeta_trabajo=carpeta)
    titulo = datos_guion.get("titulo", "Video Infantil")
    voz = voz_override or datos_guion.get("voz", VOZ_DEFECTO)
    formato_final = formato or datos_guion.get("formato", "9:16")
    encuadre_final = (encuadre or datos_guion.get("encuadre") or "cover").lower().strip()
    if encuadre_final not in ("cover", "blur", "contain"):
        encuadre_final = "cover"
    ancho, alto = obtener_dimensiones_formato(formato_final)
    tipo_transicion = transicion if transicion is not None else datos_guion.get("transicion", "fade")
    dur_transicion = duracion_transicion if duracion_transicion is not None else float(datos_guion.get("duracion_transicion", 0.5))
    estilo_texto_final = estilo_texto if estilo_texto is not None else datos_guion.get("estilo_texto")
    
    musica_cfg = musica_fondo if musica_fondo is not None else datos_guion.get("musica_fondo")
    ruta_musica = buscar_musica_proyecto(carpeta, musica_cfg)
    vol_musica = float(volumen_musica) if volumen_musica is not None else float(datos_guion.get("volumen_musica", 0.35))
    try:
        inicio_mus = max(0.0, float(inicio_musica if inicio_musica is not None else datos_guion.get("inicio_musica", 0.0) or 0.0))
    except Exception:
        inicio_mus = 0.0
    try:
        fin_mus = max(0.0, float(fin_musica if fin_musica is not None else datos_guion.get("fin_musica", 0.0) or 0.0))
    except Exception:
        fin_mus = 0.0
    try:
        vel_mus = max(0.5, min(2.0, float(velocidad_musica if velocidad_musica is not None else datos_guion.get("velocidad_musica", 1.0) or 1.0)))
    except Exception:
        vel_mus = 1.0
    try:
        vel_vid = max(0.5, min(2.0, float(velocidad_video if velocidad_video is not None else datos_guion.get("velocidad_video", 1.0) or 1.0)))
    except Exception:
        vel_vid = 1.0

    canal_efectivo = canal_nombre or carpeta.parent.name
    wm_cfg = obtener_marca_agua_canal(canal_efectivo)
    activar_wm = wm_cfg.get("activa", False) if usar_marca_agua is None else bool(usar_marca_agua)
    ruta_wm = Path(wm_cfg["ruta"]) if (activar_wm and wm_cfg.get("existe") and wm_cfg.get("ruta")) else None
    
    # Filtrar solo las escenas marcadas como activas
    todas_escenas = datos_guion.get("escenas", [])
    escenas = [e for e in todas_escenas if e.get("activa", True) is not False]
    if not escenas:
        raise ValueError("No hay escenas activas marcadas para procesar. Marca la casilla de al menos una escena.")
    
    print("=" * 70)
    print(f"🎬 INICIANDO EDICIÓN AUTOMATIZADA: {titulo}")
    print(f"📂 Carpeta de trabajo: {carpeta}")
    print(f"📐 Formato de video: {formato_final} ({ancho}x{alto})")
    print(f"🎯 Escenas seleccionadas: {len(escenas)} de {len(todas_escenas)}")
    if sin_voz or volumen_voz <= 0:
        print("🗣️  Voz en off: DESACTIVADA (0%)")
    else:
        print(f"🗣️  Voz seleccionada: {voz} (Volumen: {int(volumen_voz*100)}%)")
    print(f"🔊 Audio ambiente video original: {int(volumen_video*100)}% {'(Silenciado)' if volumen_video <= 0 else ''}")
    if ruta_musica and vol_musica > 0:
        nota_ini = f", desde {inicio_mus:.2f}s" if inicio_mus > 0 else ""
        print(f"🎵 Música de fondo continua: {ruta_musica.name} (Volumen: {int(vol_musica*100)}%{nota_ini})")
    print(f"📝 Escenas a procesar: {len(escenas)}")
    print("=" * 70)
    
    # 2. Determinar fuente
    if ruta_fuente is None or not os.path.isfile(ruta_fuente):
        ruta_fuente = obtener_fuente_por_defecto()
    print(f"🔤 Fuente de texto en pantalla: {ruta_fuente}")
    
    # 3. Procesar narración / audios
    rutas_audio = procesar_audios_escenas(escenas, carpeta, voz, sin_voz=(sin_voz or volumen_voz <= 0))
    
    # 4. Validar duraciones
    detalles_escenas = validar_duraciones(escenas, carpeta, rutas_audio, velocidad_video=vel_vid)
    
    # 5. Procesar cada escena individualmente
    carpeta_temp = carpeta / ".temp_procesamiento"
    carpeta_temp.mkdir(parents=True, exist_ok=True)
    rutas_procesadas = []
    
    try:
        print("\n🎨 Renderizando escenas con texto y audio mezclado...")
        for detalle in detalles_escenas:
            idx = detalle["idx"]
            salida_temp = carpeta_temp / f"escena_procesada_{idx}.mp4"
            txt_mostrar = f"\"{detalle['texto_pantalla']}\"" if detalle['texto_pantalla'] else "(sin texto)"
            print(f"   [Paso {idx}/{len(detalles_escenas)}] Escena #{idx} (Texto: {txt_mostrar})...", end="", flush=True)
            
            procesar_escena(
                detalle=detalle,
                ruta_salida_escena=salida_temp,
                ruta_fuente=ruta_fuente,
                sin_texto=sin_texto,
                volumen_video=volumen_video,
                volumen_voz=0.0 if sin_voz else volumen_voz,
                ancho=ancho,
                alto=alto,
                estilo_texto=estilo_texto_final,
                encuadre=encuadre_final,
                velocidad_video=vel_vid
            )
            print(" [OK]")
            rutas_procesadas.append(salida_temp)
            
        # 6. Ensamblar video final
        if ruta_salida is None:
            # Se guarda con el nombre formal del video dentro de su carpeta de proyecto
            # Ejemplo: 'v18 pequi formas 22 nov 26 - FINAL.mp4'
            nombre_video_final = f"{carpeta.name} - FINAL.mp4"
            ruta_salida = carpeta / nombre_video_final
        else:
            ruta_salida = Path(ruta_salida).resolve()
            
        print(f"\n🚀 Ensamblando video final en: {ruta_salida.name}...")
        ensamblar_video_final(
            rutas_escenas_procesadas=rutas_procesadas,
            ruta_video_final=ruta_salida,
            transicion=tipo_transicion,
            duracion_transicion=dur_transicion,
            ruta_musica=ruta_musica,
            volumen_musica=vol_musica,
            ruta_marca_agua=ruta_wm,
            config_marca_agua=wm_cfg,
            ancho_video=ancho,
            alto_video=alto,
            inicio_musica=inicio_mus,
            velocidad_musica=vel_mus,
            fin_musica=fin_mus
        )
        
        # También crear una copia o enlace en carpeta / 'salida' / 'video-final.mp4' para compatibilidad
        try:
            carpeta_salida = carpeta / "salida"
            carpeta_salida.mkdir(parents=True, exist_ok=True)
            copia_salida = carpeta_salida / "video-final.mp4"
            if copia_salida.resolve() != ruta_salida.resolve():
                shutil.copy2(ruta_salida, copia_salida)
        except Exception:
            pass
        
        # 7. Resumen de resultados
        info_final = obtener_info_media(ruta_salida)
        print("\n" + "=" * 70)
        print("🎉 ¡VIDEO GENERADO EXITOSAMENTE!")
        print(f"📍 Ubicación: {ruta_salida}")
        print(f"⏱️  Duración final: {info_final['duracion']:.2f} segundos")
        print(f"📐 Formato: {ancho}x{alto} ({formato_final}, encuadre: {encuadre_final}), {FPS_DEFECTO} fps")
        print(f"🎵 Códec Audio: AAC {BITRATE_AUDIO} (Ambiente al 25% + Voz)")
        print("✨ Listo para subir a YouTube Shorts y TikTok.")
        print("=" * 70)
        
    finally:
        # Limpieza de archivos temporales
        if carpeta_temp.exists():
            shutil.rmtree(carpeta_temp, ignore_errors=True)


# =============================================================================
# 11. INTERFAZ DE LÍNEA DE COMANDOS (CLI)
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Automatizador de edición de videos para niños (YouTube Shorts y TikTok)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  1. Procesar un video normal:
     python video_editor.py --carpeta "canales/pequi/vocales"

  2. Especificar guion y archivo de salida:
     python video_editor.py --carpeta "./mi_video" --guion "./mi_video/guion.json" --salida "./video-final.mp4"

  3. Cambiar la voz y omitir texto en pantalla:
     python video_editor.py --carpeta "./mi_video" --voz "es-MX-JorgeNeural" --sin-texto

  4. Crear un nuevo proyecto organizado por canal (Workspace):
     python video_editor.py --iniciar-proyecto --canal "pequi_aventuras" --proyecto "aprende_colores"

  5. Modo compilado (unir varios videos terminados):
     python video_editor.py --compilar "video1.mp4" "video2.mp4" "video3.mp4" --salida "compilacion-larga.mp4"
        """
    )
    
    parser.add_argument("--carpeta", type=str, help="Ruta a la carpeta del proyecto con las escenas y guion.json")
    parser.add_argument("--guion", type=str, help="Ruta alternativa al archivo guion.json")
    parser.add_argument("--salida", type=str, help="Ruta de exportación para el archivo final (ej. video-final.mp4)")
    parser.add_argument("--voz", type=str, default=None, help=f"Voz TTS de edge-tts (defecto: {VOZ_DEFECTO})")
    parser.add_argument("--sin-texto", action="store_true", help="No agregar texto en pantalla")
    parser.add_argument("--sin-voz", action="store_true", help="Desactivar voz en off (conserva solo el audio ambiente original)")
    parser.add_argument("--volumen-video", type=float, default=0.25, help="Volumen del audio original del video (0.0 = silenciar por completo, 1.0 = normal)")
    parser.add_argument("--volumen-voz", type=float, default=1.0, help="Volumen de la narración de voz (1.0 = normal, 1.5 = alta)")
    parser.add_argument("--fuente", type=str, default=None, help="Ruta a un archivo de fuente .ttf personalizado")
    parser.add_argument("--formato", type=str, default="9:16", choices=["9:16", "16:9", "16:9-fhd", "1:1"], help="Relación de aspecto: '9:16' (Shorts), '16:9' (YouTube 720p), '16:9-fhd' (YouTube 1080p), '1:1' (Cuadrado)")
    parser.add_argument("--encuadre", type=str, default="cover", choices=["cover", "blur", "contain"], help="Modo de encuadre: 'cover' (llenar sin bordes), 'blur' (fondo difuminado), 'contain' (ajustar con bordes negros)")
    
    # Gestión de Canales / Espacios de trabajo
    parser.add_argument("--iniciar-proyecto", action="store_true", help="Crea la estructura de carpetas para un nuevo proyecto de canal")
    parser.add_argument("--listar-canales", action="store_true", help="Lista los canales y proyectos existentes en el espacio de trabajo")
    parser.add_argument("--canal", type=str, default="CanalPequi", help="Nombre del canal o espacio de trabajo (ej. CanalPequi, CanalSecundario)")
    parser.add_argument("--proyecto", type=str, default=None, help="Nombre del proyecto/video dentro del canal")
    parser.add_argument("--numero", type=int, default=None, help="Número correlativo del video (ej. 19 para v19). Si no se indica, se autodetecta.")
    parser.add_argument("--nombre-corto", type=str, default=None, help="Nombre corto del video (ej. 'pequi formas')")
    parser.add_argument("--fecha", type=str, default=None, help="Fecha de publicación (ej. '22 nov 26')")
    parser.add_argument("--directorio-canales", type=str, default=None, help="Ruta personalizada para la carpeta raíz de canales")
    
    # Modo compilado
    parser.add_argument("--compilar", nargs="+", help="Modo compilado: lista de videos terminados para unir en un video largo")
    
    args = parser.parse_args()
    
    # 1. Verificar dependencias antes de empezar (solo si no es listar canales o iniciar proyecto básico)
    dir_canales = Path(args.directorio_canales) if args.directorio_canales else obtener_directorio_canales_defecto()
    
    if args.listar_canales:
        listar_canales(carpeta_base=dir_canales)
        sys.exit(0)
        
    if args.iniciar_proyecto:
        inicializar_proyecto(
            canal=args.canal,
            nombre_proyecto=args.proyecto,
            carpeta_base=dir_canales,
            numero_video=args.numero,
            nombre_corto=args.nombre_corto,
            fecha_pub=args.fecha
        )
        sys.exit(0)

    dependencias_ok, mensajes_error = verificar_dependencias()
    if not dependencias_ok:
        print("\n" + "!" * 75)
        print("⚠️  ATENCIÓN: Se encontraron dependencias faltantes en tu sistema:")
        print("!" * 75)
        for err in mensajes_error:
            print(err)
        print("Por favor instala las herramientas indicadas para que el programa pueda continuar.\n")
        sys.exit(1)
        
    # 3. Acción: Modo Compilación
    if args.compilar:
        salida_comp = Path(args.salida) if args.salida else Path("compilacion_final.mp4")
        videos = [Path(v) for v in args.compilar]
        formato_comp = args.formato if args.formato != "9:16" else "16:9"
        compilar_videos_terminados(lista_videos=videos, ruta_salida=salida_comp, formato=formato_comp)
        sys.exit(0)
        
    # 4. Acción: Edición normal de video
    if not args.carpeta:
        parser.print_help()
        print("\n⚠️  Debes especificar al menos --carpeta con la ubicación de las escenas y guion.json,")
        print("   o usar --iniciar-proyecto para crear una nueva estructura de canal.")
        sys.exit(1)
        
    ejecutar_edicion(
        carpeta=Path(args.carpeta),
        ruta_guion=Path(args.guion) if args.guion else None,
        ruta_salida=Path(args.salida) if args.salida else None,
        voz_override=args.voz,
        sin_texto=args.sin_texto,
        sin_voz=args.sin_voz,
        volumen_video=args.volumen_video,
        volumen_voz=args.volumen_voz,
        ruta_fuente=args.fuente,
        formato=args.formato,
        encuadre=args.encuadre
    )


if __name__ == "__main__":
    main()
