#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
SERVIDOR DE INTERFAZ GRÁFICA (GUI) - EDITOR DE VIDEOS INFANTILES
=============================================================================
Levanta un servidor web local interactivo estilo estudio de edición (CapCut)
con línea de tiempo multipista en tiempo real, previsualizador 9:16 vertical,
selector de canales (espacios de trabajo independientes) y renderizado con un clic.
=============================================================================
"""

import os
import sys
import json
import shutil
import urllib.parse
import threading
import webbrowser
import re
import subprocess
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from typing import Dict, Any, List, Optional, Tuple

# Importar funciones del motor central de video y Director IA
import video_editor
import ia_director

# Detección automática inmediata de FFmpeg portable
video_editor.auto_detectar_ffmpeg()

PUERTO = 8765
RUTA_WEB = Path(__file__).parent / "web"

# Estado global del proceso de renderizado en segundo plano
ESTADO_RENDER = {
    "en_progreso": False,
    "progreso": 0,
    "mensaje": "Listo para editar",
    "logs": [],
    "finalizado": False,
    "exito": True
}

# Caché en memoria de duraciones de pistas de audio por (ruta, mtime) para carga instantánea
_CACHE_DURACION_AUDIO: Dict[Tuple[str, float], float] = {}


def obtener_duracion_audio_rapida(ruta_audio: Path) -> float:
    if not ruta_audio or not ruta_audio.is_file() or not shutil.which("ffprobe"):
        return 0.0
    try:
        clave = (str(ruta_audio.resolve()), round(ruta_audio.stat().st_mtime, 2))
        if clave in _CACHE_DURACION_AUDIO:
            return _CACHE_DURACION_AUDIO[clave]
        dur = float(video_editor.obtener_info_media(ruta_audio).get("duracion", 0.0))
        _CACHE_DURACION_AUDIO[clave] = dur
        return dur
    except Exception:
        return 0.0


class VideoEditorHandler(SimpleHTTPRequestHandler):
    """Manejador HTTP para la GUI web y la API REST."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(RUTA_WEB), **kwargs)

    def end_headers(self):
        # Desactivar caché agresivo del navegador para que las ediciones web se vean siempre
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, format, *args):
        # Desactivar logs ruidosos en la consola estándar
        pass

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path

        # 1. API: Listar canales
        if path == "/api/canales":
            self.responder_json(self.obtener_canales())
            return

        # 1b. API: Versión del servidor
        if path == "/api/version":
            self.responder_json({"version": "6.5", "musica_continua": True, "musica_por_escena": True, "biblioteca_musica_canal": True, "recorte_inicio_fin": True, "efectos_aleatorios_imagenes": True, "director_ia": True, "marca_agua_canal": True, "encuadre": True, "recorte_musica": True, "control_velocidad": True})
            return

        # 1b-2. API: Obtener configuración pública del Director IA (sin exponer API Keys)
        if path == "/api/ia/config":
            self.responder_json(ia_director.obtener_config_ia_publica())
            return

        # 1c. API: Obtener configuración de marca de agua del canal
        if path == "/api/marca_agua":
            params = urllib.parse.parse_qs(url.query)
            canal = params.get("canal", [""])[0]
            wm = video_editor.obtener_marca_agua_canal(canal)
            wm_pub = {k: v for k, v in wm.items() if k != "ruta"}
            wm_pub["url"] = f"/api/marca_agua_img?canal={urllib.parse.quote(canal)}&t={int(os.path.getmtime(wm['ruta']))}" if wm.get("existe") and wm.get("ruta") else None
            self.responder_json(wm_pub)
            return

        # 1d. API: Servir imagen de marca de agua del canal
        if path == "/api/marca_agua_img":
            params = urllib.parse.parse_qs(url.query)
            canal = params.get("canal", [""])[0]
            wm = video_editor.obtener_marca_agua_canal(canal)
            if wm.get("existe") and wm.get("ruta") and Path(wm["ruta"]).is_file():
                self.servir_archivo_local(Path(wm["ruta"]))
                return
            self.send_error(404, "Marca de agua no configurada")
            return

        # 2. API: Cargar datos de un proyecto
        if path == "/api/proyecto":
            params = urllib.parse.parse_qs(url.query)
            canal = params.get("canal", [""])[0]
            proyecto = params.get("proyecto", [""])[0]
            self.responder_json(self.obtener_datos_proyecto(canal, proyecto))
            return

        # 3. API: Consultar estado de renderizado
        if path == "/api/estado_edicion":
            self.responder_json(ESTADO_RENDER)
            return

        # 4. API: Sugerir siguiente número de video y fecha
        if path == "/api/siguiente_video":
            params = urllib.parse.parse_qs(url.query)
            canal = params.get("canal", [""])[0]
            carpeta_canal = video_editor.obtener_ruta_canal(canal)
            sig_num = video_editor.detectar_siguiente_numero_video(carpeta_canal)
            fecha_sug = video_editor.obtener_fecha_sugerida()
            self.responder_json({
                "numero": sig_num,
                "prefijo": f"v{sig_num}",
                "fecha_sugerida": fecha_sug
            })
            return

        # 5. API: Descarga directa del video final al navegador
        if path == "/api/descargar_video":
            params = urllib.parse.parse_qs(url.query)
            canal = params.get("canal", [""])[0]
            proyecto = params.get("proyecto", [""])[0]
            carpeta_canal = video_editor.obtener_ruta_canal(canal)
            carpeta_p = carpeta_canal / proyecto
            candidatos = [
                carpeta_p / f"{proyecto} - FINAL.mp4",
                carpeta_p / "salida" / "video-final.mp4",
                carpeta_p / "video-final.mp4"
            ]
            for c in candidatos:
                if c.is_file():
                    self.servir_descarga_archivo(c)
                    return
            self.send_error(404, "El video final aún no ha sido generado")
            return

        # 6. Servir archivos multimedia (videos / audios) para vista previa
        if path.startswith("/media/"):
            # Quitar prefijo y decodificar ruta completa
            path_limpio = urllib.parse.unquote(path[len("/media/"):])
            partes = path_limpio.split("/")
            if len(partes) >= 3:
                canal = partes[0]
                proyecto = partes[1]
                nombre_archivo = "/".join(partes[2:])
                carpeta_canal = video_editor.obtener_ruta_canal(canal)
                carpeta_mus_canal = video_editor.obtener_carpeta_musica_canal(carpeta_canal, crear=False)
                nombre_solo = Path(nombre_archivo).name
                posibles_rutas = [
                    carpeta_canal / proyecto / nombre_archivo,
                    carpeta_canal / proyecto / "escenas" / nombre_archivo,
                    carpeta_canal / proyecto / "narracion" / nombre_archivo,
                    carpeta_canal / proyecto / "audios" / nombre_archivo,
                    carpeta_canal / proyecto / "musica" / nombre_archivo,
                    carpeta_canal / proyecto / "musica" / nombre_solo,
                    carpeta_canal / proyecto / "musica_escenas" / nombre_archivo,
                    carpeta_canal / proyecto / "musica_escenas" / nombre_solo,
                    carpeta_mus_canal / nombre_solo,
                    carpeta_canal / proyecto / "salida" / nombre_archivo,
                ]
                for r in posibles_rutas:
                    if r.is_file():
                        self.servir_archivo_local(r)
                        return

                # Si no se encontró por nombre exacto, buscar de forma inteligente por número de escena
                ext_solicitada = Path(nombre_archivo).suffix.lower()
                num = video_editor.extraer_numero_escena(nombre_archivo)
                if num is not None:
                    carpeta_proj = carpeta_canal / proyecto
                    if ext_solicitada in (".mp3", ".wav", ".m4a", ".aac"):
                        cand_a = video_editor.buscar_audio_existente_escena(carpeta_proj, num, nombre_archivo)
                        if cand_a and cand_a.is_file():
                            self.servir_archivo_local(cand_a)
                            return
                    else:
                        cand = video_editor.buscar_video_existente_escena(carpeta_proj, num, nombre_archivo)
                        if cand and cand.is_file():
                            self.servir_archivo_local(cand)
                            return
                print(f"[AVISO] Archivo multimedia no encontrado: '{nombre_archivo}' en {carpeta_canal / proyecto}")
            self.send_error(404, "Archivo no encontrado")
            return

        # 5. Archivos estáticos de la interfaz web
        super().do_GET()

    def do_POST(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path
        longitud = int(self.headers.get("Content-Length", 0))

        # 1. API: Crear canal / proyecto
        if path == "/api/canales/crear":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            canal = cuerpo.get("canal", "").strip()
            nombre_proyecto = cuerpo.get("proyecto", "").strip()
            numero = cuerpo.get("numero")
            nombre_corto = cuerpo.get("nombre_corto", "").strip()
            fecha = cuerpo.get("fecha", "").strip()
            
            if not canal:
                self.responder_json({"ok": False, "error": "El nombre del canal es obligatorio"})
                return
            try:
                carpeta_creada = video_editor.inicializar_proyecto(
                    canal=canal,
                    nombre_proyecto=nombre_proyecto if nombre_proyecto else None,
                    numero_video=int(numero) if numero is not None and str(numero).isdigit() else None,
                    nombre_corto=nombre_corto if nombre_corto else None,
                    fecha_pub=fecha if fecha else None
                )
                self.responder_json({"ok": True, "nombre_proyecto": carpeta_creada.name})
            except Exception as e:
                self.responder_json({"ok": False, "error": str(e)})
            return

        # 2. API: Configurar ruta externa de un canal
        if path == "/api/canales/configurar_ruta":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            canal = cuerpo.get("canal", "").strip()
            nueva_ruta = cuerpo.get("ruta", "").strip()
            if not canal or not nueva_ruta:
                self.responder_json({"ok": False, "error": "Canal y ruta son obligatorios"})
                return
            try:
                ruta_final = video_editor.vincular_ruta_canal(canal, nueva_ruta)
                self.responder_json({"ok": True, "ruta": str(ruta_final.resolve())})
            except Exception as e:
                self.responder_json({"ok": False, "error": str(e)})
            return

        # 3. API: Guardar guion.json
        if path == "/api/proyecto/guardar":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            canal = cuerpo.get("canal")
            proyecto = cuerpo.get("proyecto")
            guion = cuerpo.get("guion")
            carpeta_canal = video_editor.obtener_ruta_canal(canal)
            ruta_guion = carpeta_canal / proyecto / "guion.json"
            try:
                ruta_guion.parent.mkdir(parents=True, exist_ok=True)
                with open(ruta_guion, "w", encoding="utf-8") as f:
                    json.dump(guion, f, indent=2, ensure_ascii=False)
                self.responder_json({"ok": True})
            except Exception as e:
                self.responder_json({"ok": False, "error": str(e)})
            return

        # 3. API: Subir archivo de escena (video)
        if path == "/api/subir_escena":
            self.procesar_subida_archivo(longitud, subcarpeta="escenas")
            return

        # 3b. API: Subir archivo de narración (audio MP3)
        if path == "/api/subir_audio":
            self.procesar_subida_archivo(longitud, subcarpeta="narracion")
            return

        # 3c. API: Subir canción / música de fondo global (para todo el video)
        if path == "/api/subir_musica":
            self.procesar_subida_archivo(longitud, subcarpeta="musica")
            return

        # 3c-2. API: Subir canción individual para una escena específica
        if path == "/api/subir_musica_escena":
            self.procesar_subida_archivo(longitud, subcarpeta="musica_escenas")
            return

        # 3c-3. API: Quitar canción individual de una escena específica
        if path == "/api/quitar_musica_escena":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            canal = cuerpo.get("canal")
            proyecto = cuerpo.get("proyecto")
            idx_e = cuerpo.get("indice_escena")
            carpeta_canal = video_editor.obtener_ruta_canal(canal)
            ruta_guion = carpeta_canal / proyecto / "guion.json"
            try:
                if ruta_guion.exists() and idx_e is not None:
                    with open(ruta_guion, "r", encoding="utf-8") as f:
                        guion = json.load(f)
                    escenas_g = guion.get("escenas", [])
                    idx_int = int(idx_e)
                    if 0 <= idx_int < len(escenas_g):
                        escenas_g[idx_int]["musica"] = ""
                        escenas_g[idx_int]["inicio_musica"] = 0.0
                        escenas_g[idx_int]["fin_musica"] = 0.0
                        escenas_g[idx_int]["velocidad_musica"] = 1.0
                        escenas_g[idx_int]["ajustar_escena_a_musica"] = False
                        with open(ruta_guion, "w", encoding="utf-8") as f:
                            json.dump(guion, f, indent=2, ensure_ascii=False)
                self.responder_json({"ok": True})
            except Exception as e:
                self.responder_json({"ok": False, "error": str(e)})
            return

        # 3d. API: Quitar canción / música de fondo global
        if path == "/api/quitar_musica":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            canal = cuerpo.get("canal")
            proyecto = cuerpo.get("proyecto")
            carpeta_canal = video_editor.obtener_ruta_canal(canal)
            ruta_guion = carpeta_canal / proyecto / "guion.json"
            try:
                guion = {}
                if ruta_guion.exists():
                    with open(ruta_guion, "r", encoding="utf-8") as f:
                        guion = json.load(f)
                guion["musica_fondo"] = ""
                guion["inicio_musica"] = 0.0
                guion["fin_musica"] = 0.0
                guion["velocidad_musica"] = 1.0
                with open(ruta_guion, "w", encoding="utf-8") as f:
                    json.dump(guion, f, indent=2, ensure_ascii=False)
                self.responder_json({"ok": True})
            except Exception as e:
                self.responder_json({"ok": False, "error": str(e)})
            return

        # 3e. API: Subir logo / marca de agua predeterminada para un canal
        if path == "/api/marca_agua/subir":
            self.procesar_subida_marca_agua(longitud)
            return

        # 3f. API: Guardar ajustes de marca de agua del canal (activa, posición, tamaño, opacidad)
        if path == "/api/marca_agua/config":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            canal = (cuerpo.get("canal") or "").strip()
            if not canal:
                self.responder_json({"ok": False, "error": "Canal obligatorio"})
                return
            try:
                wm = video_editor.guardar_marca_agua_canal(canal, {
                    "activa": bool(cuerpo.get("activa", True)),
                    "posicion": cuerpo.get("posicion", "abajo_der"),
                    "tamano": int(cuerpo.get("tamano", 14)),
                    "opacidad": float(cuerpo.get("opacidad", 0.80))
                })
                wm_pub = {k: v for k, v in wm.items() if k != "ruta"}
                wm_pub["url"] = f"/api/marca_agua_img?canal={urllib.parse.quote(canal)}&t={int(os.path.getmtime(wm['ruta']))}" if wm.get("existe") and wm.get("ruta") else None
                self.responder_json({"ok": True, "marca_agua": wm_pub})
            except Exception as e:
                self.responder_json({"ok": False, "error": str(e)})
            return

        # 3g. API: Quitar marca de agua del canal
        if path == "/api/marca_agua/quitar":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            canal = (cuerpo.get("canal") or "").strip()
            if not canal:
                self.responder_json({"ok": False, "error": "Canal obligatorio"})
                return
            try:
                wm_prev = video_editor.obtener_marca_agua_canal(canal)
                if wm_prev.get("ruta") and Path(wm_prev["ruta"]).is_file():
                    try:
                        Path(wm_prev["ruta"]).unlink()
                    except Exception:
                        pass
                wm = video_editor.guardar_marca_agua_canal(canal, {"archivo": "", "activa": False})
                wm_pub = {k: v for k, v in wm.items() if k != "ruta"}
                wm_pub["url"] = None
                self.responder_json({"ok": True, "marca_agua": wm_pub})
            except Exception as e:
                self.responder_json({"ok": False, "error": str(e)})
            return

        # 3h. API: Guardar configuración del Director IA (proveedor, modelo, API Key)
        if path == "/api/ia/config":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            try:
                cfg_ia = ia_director.guardar_config_ia(
                    proveedor=cuerpo.get("proveedor", "gemini"),
                    modelo=cuerpo.get("modelo"),
                    api_key=cuerpo.get("api_key"),
                    eliminar_key=bool(cuerpo.get("eliminar_key", False)),
                )
                self.responder_json({"ok": True, "config": cfg_ia})
            except Exception as e:
                self.responder_json({"ok": False, "error": str(e)})
            return

        # 3i. API: Ejecutar edición asistida por Director IA (lenguaje natural + visión opcional)
        if path == "/api/ia/editar":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            canal = (cuerpo.get("canal") or "").strip()
            proyecto = (cuerpo.get("proyecto") or "").strip()
            instruccion = (cuerpo.get("instruccion") or "").strip()
            analizar_visual = bool(cuerpo.get("analizar_visual", True))
            guion_actual = cuerpo.get("guion")
            if not canal or not proyecto:
                self.responder_json({"ok": False, "error": "Selecciona un canal y proyecto primero."})
                return
            try:
                datos_proj = self.obtener_datos_proyecto(canal, proyecto)
                if "error" in datos_proj:
                    self.responder_json({"ok": False, "error": datos_proj["error"]})
                    return
                res_ia = ia_director.ejecutar_instruccion_ia(
                    canal=canal,
                    proyecto=proyecto,
                    datos_proyecto=datos_proj,
                    instruccion=instruccion,
                    analizar_visual=analizar_visual,
                    guion_actual_ui=guion_actual,
                )
                res_ia["proyecto_actualizado"] = self.obtener_datos_proyecto(canal, proyecto)
                self.responder_json(res_ia)
            except Exception as e:
                self.responder_json({"ok": False, "error": str(e)})
            return

        # 4. API: Comenzar edición
        if path == "/api/comenzar_edicion":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            canal = cuerpo.get("canal")
            proyecto = cuerpo.get("proyecto")
            voz = cuerpo.get("voz")
            sin_texto = cuerpo.get("sin_texto", False)
            sin_voz = cuerpo.get("sin_voz", False)
            volumen_video = float(cuerpo.get("volumen_video", 0.25))
            volumen_voz = float(cuerpo.get("volumen_voz", 1.0))
            formato = cuerpo.get("formato", "9:16")
            encuadre = cuerpo.get("encuadre", "cover")
            transicion = cuerpo.get("transicion", "fade")
            duracion_transicion = float(cuerpo.get("duracion_transicion", 0.5))
            musica_fondo = cuerpo.get("musica_fondo")
            volumen_musica = float(cuerpo.get("volumen_musica", 0.35))
            try:
                inicio_musica = max(0.0, float(cuerpo.get("inicio_musica", 0.0) or 0.0))
            except Exception:
                inicio_musica = 0.0
            try:
                fin_musica = max(0.0, float(cuerpo.get("fin_musica", 0.0) or 0.0))
            except Exception:
                fin_musica = 0.0
            try:
                velocidad_musica = max(0.5, min(2.0, float(cuerpo.get("velocidad_musica", 1.0) or 1.0)))
            except Exception:
                velocidad_musica = 1.0
            try:
                velocidad_video = max(0.5, min(2.0, float(cuerpo.get("velocidad_video", 1.0) or 1.0)))
            except Exception:
                velocidad_video = 1.0
            estilo_texto = cuerpo.get("estilo_texto")
            usar_marca_agua = cuerpo.get("usar_marca_agua")

            if ESTADO_RENDER["en_progreso"]:
                self.responder_json({"ok": False, "error": "Ya hay una edición en progreso"})
                return

            # Iniciar edición en segundo plano
            hilo = threading.Thread(
                target=self.ejecutar_edicion_en_segundo_plano,
                args=(canal, proyecto, voz, sin_texto, sin_voz, volumen_video, volumen_voz, formato, transicion, duracion_transicion, musica_fondo, volumen_musica, estilo_texto, usar_marca_agua, encuadre, inicio_musica, velocidad_musica, velocidad_video, fin_musica)
            )
            hilo.daemon = True
            hilo.start()
            self.responder_json({"ok": True})
            return

        # 5. API: Modo Compilado
        if path == "/api/compilar":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            videos_raw = cuerpo.get("videos", [])
            nombre_salida = cuerpo.get("salida", "compilacion_final.mp4")
            formato = cuerpo.get("formato", "16:9")
            encuadre = cuerpo.get("encuadre", "cover")
            transicion = cuerpo.get("transicion", "fade")
            duracion_transicion = float(cuerpo.get("duracion_transicion", 0.5))
            
            videos = []
            dir_canales = video_editor.obtener_directorio_canales_defecto()
            for v_str in videos_raw:
                v_clean = v_str.strip()
                if not v_clean:
                    continue
                p = Path(v_clean)
                if p.is_file():
                    videos.append(p.resolve())
                elif (dir_canales / p).is_file():
                    videos.append((dir_canales / p).resolve())
                else:
                    videos.append(p)
            
            hilo = threading.Thread(
                target=self.ejecutar_compilacion_en_segundo_plano,
                args=(videos, Path(nombre_salida), formato, transicion, duracion_transicion, encuadre)
            )
            hilo.daemon = True
            hilo.start()
            self.responder_json({"ok": True})
            return

        # 6. API: Abrir carpeta en Windows Explorer
        if path == "/api/abrir_carpeta":
            cuerpo = json.loads(self.rfile.read(longitud).decode("utf-8"))
            canal = cuerpo.get("canal")
            proyecto = cuerpo.get("proyecto")
            carpeta_canal = video_editor.obtener_ruta_canal(canal)
            carpeta_proyecto = carpeta_canal / proyecto
            if not carpeta_proyecto.exists():
                carpeta_proyecto = carpeta_canal
            try:
                if sys.platform.startswith("win"):
                    subprocess.Popen(["explorer.exe", str(carpeta_proyecto.resolve())])
                elif sys.platform.startswith("darwin"):
                    subprocess.Popen(["open", str(carpeta_proyecto.resolve())])
                else:
                    subprocess.Popen(["xdg-open", str(carpeta_proyecto.resolve())])
                self.responder_json({"ok": True})
            except Exception as e:
                self.responder_json({"ok": False, "error": str(e)})
            return

        self.send_error(404, "Ruta no encontrada")

    # =========================================================================
    # Métodos auxiliares
    # =========================================================================

    def responder_json(self, datos: Any):
        payload = json.dumps(datos, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def servir_descarga_archivo(self, ruta_archivo: Path):
        """Sirve el archivo forzando la descarga en el navegador del usuario."""
        try:
            with open(ruta_archivo, "rb") as f:
                contenido = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Content-Disposition", f'attachment; filename="{ruta_archivo.name}"')
            self.send_header("Content-Length", str(len(contenido)))
            self.end_headers()
            self.wfile.write(contenido)
        except Exception as e:
            self.send_error(500, f"Error al descargar archivo: {e}")

    def servir_archivo_local(self, ruta_archivo: Path):
        """Sirve archivos multimedia con soporte de streaming (HTTP 206 Partial Content) para navegadores."""
        try:
            tamano_total = ruta_archivo.stat().st_size
            ext = ruta_archivo.suffix.lower()
            mime_map = {
                ".mp4": "video/mp4",
                ".mov": "video/quicktime",
                ".webm": "video/webm",
                ".mkv": "video/x-matroska",
                ".mp3": "audio/mpeg",
                ".wav": "audio/wav",
                ".m4a": "audio/mp4",
                ".aac": "audio/aac",
                ".ogg": "audio/ogg",
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".webp": "image/webp",
                ".bmp": "image/bmp",
            }
            content_type = mime_map.get(ext, "application/octet-stream")

            range_header = self.headers.get("Range")
            if range_header and range_header.startswith("bytes="):
                # Soporte de streaming para videos (permite pausar, adelantar y reproducir sin trabas)
                partes_range = range_header[len("bytes="):].split("-")
                inicio = int(partes_range[0]) if partes_range[0] else 0
                fin = int(partes_range[1]) if len(partes_range) > 1 and partes_range[1] else tamano_total - 1
                if fin >= tamano_total:
                    fin = tamano_total - 1
                longitud_chunk = fin - inicio + 1

                self.send_response(206)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Range", f"bytes {inicio}-{fin}/{tamano_total}")
                self.send_header("Content-Length", str(longitud_chunk))
                self.send_header("Accept-Ranges", "bytes")
                self.end_headers()

                with open(ruta_archivo, "rb") as f:
                    f.seek(inicio)
                    self.wfile.write(f.read(longitud_chunk))
            else:
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(tamano_total))
                self.send_header("Accept-Ranges", "bytes")
                self.end_headers()
                with open(ruta_archivo, "rb") as f:
                    shutil.copyfileobj(f, self.wfile)
        except (ConnectionResetError, BrokenPipeError):
            pass
        except Exception as e:
            self.send_error(500, f"Error al servir archivo: {e}")

    def obtener_canales(self) -> Dict[str, Any]:
        cfg = video_editor.cargar_config()
        canales_dict = cfg.get("canales", {})
        dir_defecto = video_editor.obtener_directorio_canales_defecto()
        
        # Combinar canales de config con canales de la carpeta local
        if dir_defecto.exists():
            for d in dir_defecto.iterdir():
                if d.is_dir() and not d.name.startswith(".") and "%" not in d.name and d.name not in canales_dict:
                    canales_dict[d.name] = str(d.resolve())

        canales = []
        for nombre, ruta_str in canales_dict.items():
            ruta_c = Path(ruta_str) if ruta_str else dir_defecto / nombre
            proyectos = []
            if ruta_c.is_dir():
                proyectos = [
                    p.name for p in sorted(ruta_c.iterdir())
                    if p.is_dir() and not p.name.startswith(".") and not video_editor.es_carpeta_biblioteca_musica(p, ruta_c)
                ]
            wm = video_editor.obtener_marca_agua_canal(nombre)
            wm_pub = {k: v for k, v in wm.items() if k != "ruta"}
            wm_pub["url"] = f"/api/marca_agua_img?canal={urllib.parse.quote(nombre)}&t={int(os.path.getmtime(wm['ruta']))}" if wm.get("existe") and wm.get("ruta") else None
            canales.append({
                "nombre": nombre,
                "ruta": str(ruta_c.resolve()),
                "proyectos": proyectos,
                "marca_agua": wm_pub
            })
        return {"canales": canales}

    def obtener_datos_proyecto(self, canal: str, proyecto: str) -> Dict[str, Any]:
        carpeta_canal = video_editor.obtener_ruta_canal(canal)
        carpeta = carpeta_canal / proyecto
        ruta_guion = carpeta / "guion.json"

        if not carpeta.exists():
            return {"error": f"La carpeta del proyecto no existe: {carpeta}"}

        guion = {}
        if ruta_guion.exists():
            try:
                with open(ruta_guion, "r", encoding="utf-8") as f:
                    guion = json.load(f)
            except Exception as e:
                return {"error": f"Error leyendo guion.json: {e}"}

        if "escenas" not in guion or not isinstance(guion["escenas"], list):
            guion["escenas"] = []

        # 1. Sanear y sincronizar las escenas existentes en el guion (evita duplicados y videos finales)
        escenas_limpias = []
        numeros_cubiertos = set()
        rutas_cubiertas = set()
        nombres_cubiertos = set()
        guion_modificado = False

        for escena in guion["escenas"]:
            if not isinstance(escena, dict):
                guion_modificado = True
                continue

            nombre_v = str(escena.get("video", "")).strip()
            if not nombre_v or video_editor.es_video_final_o_ignorable(nombre_v, proyecto):
                guion_modificado = True
                continue

            num_esc = video_editor.extraer_numero_escena(nombre_v)
            texto_v = str(escena.get("texto_voz", "")).strip()
            es_autogenerada = texto_v.startswith("Texto de voz para escena ")

            # Descartar duplicados que hayan sido agregados automáticamente por número ya existente
            if es_autogenerada and num_esc is not None and num_esc in numeros_cubiertos:
                guion_modificado = True
                continue

            idx_tentativo = len(escenas_limpias) + 1
            existe_literal = (
                (carpeta / "escenas" / nombre_v).is_file()
                or (carpeta / nombre_v).is_file()
            )
            r = video_editor.buscar_video_existente_escena(carpeta, idx_tentativo, nombre_v)

            if r and r.is_file() and r.stat().st_size > 0:
                r_res = r.resolve()
                if es_autogenerada and r_res in rutas_cubiertas:
                    guion_modificado = True
                    continue

                # Si el nombre en el guion era genérico (ej. 'escena-1.mp4') y no existía literal,
                # vincular directamente al nombre real encontrado (ej. 'Aladdin-Escena-1-Derrumbe-Gancho.mp4')
                if not existe_literal and r_res not in rutas_cubiertas and r.name != nombre_v:
                    escena["video"] = r.name
                    nombre_v = r.name
                    guion_modificado = True

                rutas_cubiertas.add(r_res)
                nombres_cubiertos.add(r.name.lower())
                num_r = video_editor.extraer_numero_escena(r.name)
                if num_r is not None:
                    numeros_cubiertos.add(num_r)

            if num_esc is not None:
                numeros_cubiertos.add(num_esc)
            nombres_cubiertos.add(nombre_v.lower())
            escenas_limpias.append(escena)

        # 2. Auto-descubrir SOLO escenas genuinamente nuevas (videos o imágenes con números de escena aún no cubiertos)
        carpeta_escenas = carpeta / "escenas"
        candidatos_disco = []
        if carpeta_escenas.is_dir():
            for f in carpeta_escenas.iterdir():
                if (
                    f.is_file()
                    and f.suffix.lower() in video_editor.EXTENSIONES_MEDIA_ESCENA
                    and f.stat().st_size > 0
                    and not video_editor.es_video_final_o_ignorable(f.name, proyecto)
                ):
                    candidatos_disco.append(f)

        # Solo buscar en la raíz del proyecto si 'escenas/' no contiene archivos, y exigiendo patrón explícito de escena
        if not candidatos_disco:
            for f in carpeta.iterdir():
                if (
                    f.is_file()
                    and f.suffix.lower() in video_editor.EXTENSIONES_MEDIA_ESCENA
                    and f.stat().st_size > 0
                    and not video_editor.es_video_final_o_ignorable(f.name, proyecto)
                    and re.search(r"(?:escena|esena|scene)[\s_-]*\d+", f.name, re.IGNORECASE)
                ):
                    candidatos_disco.append(f)

        nuevos_por_num: Dict[int, Path] = {}
        for f in candidatos_disco:
            if f.resolve() in rutas_cubiertas or f.name.lower() in nombres_cubiertos:
                continue
            num_f = video_editor.extraer_numero_escena(f.name)
            if num_f is None or num_f in numeros_cubiertos:
                continue
            # Si hay varios archivos nuevos con el mismo número, elegir el más representativo
            prev = nuevos_por_num.get(num_f)
            if prev is None:
                nuevos_por_num[num_f] = f
            else:
                tiene_palabra_f = bool(re.search(r"(?:escena|esena|scene)", f.name, re.IGNORECASE))
                tiene_palabra_prev = bool(re.search(r"(?:escena|esena|scene)", prev.name, re.IGNORECASE))
                if (tiene_palabra_f and not tiene_palabra_prev) or (tiene_palabra_f == tiene_palabra_prev and len(f.name) < len(prev.name)):
                    nuevos_por_num[num_f] = f

        for num_f in sorted(nuevos_por_num.keys()):
            f_extra = nuevos_por_num[num_f]
            nueva_esc = {
                "video": f_extra.name,
                "texto_pantalla": f"ESCENA {num_f}",
                "texto_voz": "",
                "activa": True
            }
            if video_editor.es_imagen(f_extra):
                nueva_esc["duracion"] = 5.0
            escenas_limpias.append(nueva_esc)
            numeros_cubiertos.add(num_f)
            guion_modificado = True

        # 2b. Ordenar escenas por su número natural (1, 2, ..., 48) para evitar desfase
        # cuando los archivos de video se fueron agregando en varios lotes en distinto orden
        if not guion.get("orden_manual", False) and len(escenas_limpias) > 1:
            def _clave_orden_escena(par):
                idx_o, esc = par
                num_o = video_editor.extraer_numero_escena(str(esc.get("video", "")))
                return (0, num_o, idx_o) if num_o is not None else (1, 999999, idx_o)

            escenas_ordenadas = [
                esc for _, esc in sorted(enumerate(escenas_limpias), key=_clave_orden_escena)
            ]
            if [e.get("video") for e in escenas_ordenadas] != [e.get("video") for e in escenas_limpias]:
                escenas_limpias = escenas_ordenadas
                guion_modificado = True

        # 2c. Asignar automáticamente efectos aleatorios sin repetir a escenas de imagen recién detectadas
        # (y garantizar que la última escena de imagen siempre lleve 'zoom_in')
        if video_editor.asignar_efectos_aleatorios_imagenes(escenas_limpias, solo_sin_efecto=True):
            guion_modificado = True

        if len(escenas_limpias) != len(guion["escenas"]) or guion_modificado:
            guion["escenas"] = escenas_limpias
            try:
                with open(ruta_guion, "w", encoding="utf-8") as f:
                    json.dump(guion, f, indent=2, ensure_ascii=False)
            except Exception:
                pass

        # 3. Chequear presencia y duración de archivos de video/imagen y audio para cada escena
        archivos_existentes = {}
        duraciones_video = {}
        tipos_media = {}
        archivos_audio_existentes = {}
        duraciones_audio = {}

        for idx, escena in enumerate(guion.get("escenas", []), start=1):
            nombre_v = escena.get("video", "")
            r = video_editor.buscar_video_existente_escena(carpeta, idx, nombre_v)
            if r and r.is_file() and r.stat().st_size > 0:
                archivos_existentes[nombre_v] = True
                if r.name != nombre_v:
                    archivos_existentes[r.name] = True

                es_img = video_editor.es_imagen(r)
                tipo_m = "imagen" if es_img else "video"
                tipos_media[nombre_v] = tipo_m
                tipos_media[r.name] = tipo_m

                if es_img:
                    dur_img = max(0.5, float(escena.get("duracion", 5.0)))
                    duraciones_video[nombre_v] = dur_img
                    duraciones_video[r.name] = dur_img
                elif shutil.which("ffprobe"):
                    try:
                        info = video_editor.obtener_info_media(r)
                        duraciones_video[nombre_v] = info["duracion"]
                        duraciones_video[r.name] = info["duracion"]
                    except Exception:
                        duraciones_video[nombre_v] = 10.0
                else:
                    duraciones_video[nombre_v] = 10.0
            else:
                archivos_existentes[nombre_v] = False
                es_img_nom = video_editor.es_imagen(nombre_v)
                tipos_media[nombre_v] = "imagen" if es_img_nom else "video"
                duraciones_video[nombre_v] = max(0.5, float(escena.get("duracion", 5.0))) if es_img_nom else 10.0

            # Buscar audio existente incorporado respetando el número de escena del video
            audio_hallado = video_editor.buscar_audio_existente_escena(
                carpeta_trabajo=carpeta,
                idx=idx,
                nombre_video=nombre_v,
                audio_especificado=escena.get("audio")
            )
            if audio_hallado:
                archivos_audio_existentes[idx - 1] = audio_hallado.name
                if shutil.which("ffprobe"):
                    try:
                        info_a = video_editor.obtener_info_media(audio_hallado)
                        duraciones_audio[idx - 1] = info_a["duracion"]
                    except Exception:
                        duraciones_audio[idx - 1] = 0.0
            else:
                archivos_audio_existentes[idx - 1] = None
                duraciones_audio[idx - 1] = 0.0

        # Detectar música de fondo global del proyecto (subcarpeta 'musica/' o biblioteca del canal)
        musica_hallada = video_editor.buscar_musica_proyecto(carpeta, guion.get("musica_fondo"))
        duracion_musica = obtener_duracion_audio_rapida(musica_hallada) if musica_hallada else 0.0

        # Listar todas las canciones de la biblioteca del canal (ej. 'Canciones del canal' o 'musica de fondo')
        # además de cualquier pista local del proyecto en 'musica/' o 'musica_escenas/'
        carpeta_mus_canal = video_editor.obtener_carpeta_musica_canal(carpeta_canal, crear=False)
        canciones_disponibles = []
        duraciones_musica_escenas = {}
        vistos_mus = set()
        ext_aud_mus = video_editor.EXTENSIONES_AUDIO_MUSICA

        fuentes_musica = [
            (carpeta_mus_canal, carpeta_mus_canal.name, "canal"),
            (carpeta / "musica", "musica", "proyecto"),
            (carpeta / "musica_escenas", "musica_escenas", "proyecto"),
        ]
        for dir_m, etiqueta_dir, origen_m in fuentes_musica:
            if dir_m.is_dir():
                for fm in sorted(dir_m.iterdir(), key=lambda p: p.name.lower()):
                    if fm.is_file() and fm.suffix.lower() in ext_aud_mus and fm.stat().st_size > 0:
                        clave = fm.name.lower()
                        if clave in vistos_mus:
                            continue
                        vistos_mus.add(clave)
                        dur_fm = obtener_duracion_audio_rapida(fm)
                        duraciones_musica_escenas[fm.name] = dur_fm
                        canciones_disponibles.append({
                            "nombre": fm.name,
                            "carpeta": etiqueta_dir,
                            "origen": origen_m,
                            "duracion": dur_fm
                        })

        return {
            "canal": canal,
            "proyecto": proyecto,
            "ruta_carpeta": str(carpeta.resolve()),
            "guion": guion,
            "archivos_existentes": archivos_existentes,
            "archivos_audio_existentes": archivos_audio_existentes,
            "duraciones_video": duraciones_video,
            "duraciones_audio": duraciones_audio,
            "tipos_media": tipos_media,
            "musica_fondo": musica_hallada.name if musica_hallada else None,
            "duracion_musica": duracion_musica,
            "carpeta_musica_canal": carpeta_mus_canal.name,
            "canciones_disponibles": canciones_disponibles,
            "duraciones_musica_escenas": duraciones_musica_escenas
        }

    def procesar_subida_archivo(self, longitud: int, subcarpeta: str = "escenas"):
        """Maneja la recepción de un archivo (video o audio) desde el navegador."""
        content_type = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in content_type:
            self.responder_json({"ok": False, "error": "Formato inválido"})
            return

        cuerpo_bytes = self.rfile.read(longitud)
        boundary_raw = content_type.split("boundary=")[-1].strip()
        boundary_str = boundary_raw.split(";")[0].strip().strip('"')
        boundary = boundary_str.encode("utf-8")
        partes = cuerpo_bytes.split(b"--" + boundary)

        parametros = {}
        archivo_bytes = None

        for parte in partes:
            if b'Content-Disposition: form-data;' in parte:
                lineas = parte.split(b"\r\n\r\n", 1)
                cabecera = lineas[0].decode("utf-8", errors="ignore")
                contenido = lineas[1] if len(lineas) > 1 else b""
                if contenido.endswith(b"\r\n"):
                    contenido = contenido[:-2]

                if 'name="canal"' in cabecera:
                    parametros["canal"] = contenido.decode("utf-8", errors="ignore").strip()
                elif 'name="proyecto"' in cabecera:
                    parametros["proyecto"] = contenido.decode("utf-8", errors="ignore").strip()
                elif 'name="nombre_destino"' in cabecera:
                    parametros["nombre_destino"] = contenido.decode("utf-8", errors="ignore").strip()
                elif 'name="indice_escena"' in cabecera:
                    parametros["indice_escena"] = contenido.decode("utf-8", errors="ignore").strip()
                elif 'name="archivo"' in cabecera:
                    archivo_bytes = contenido

        canal = parametros.get("canal")
        proyecto = parametros.get("proyecto")
        nombre = parametros.get("nombre_destino")

        if not canal or not proyecto or not nombre or archivo_bytes is None or len(archivo_bytes) == 0:
            self.responder_json({"ok": False, "error": "Datos incompletos en la subida"})
            return

        # Sanitizar nombre de archivo para evitar caracteres inválidos en Windows
        nombre = re.sub(r'[<>:"/\\|?*]', "_", Path(nombre).name).strip()
        if not nombre:
            nombre = "archivo_subido.mp3" if subcarpeta in ("musica", "musica_escenas", "narracion") else "escena.mp4"

        carpeta_canal = video_editor.obtener_ruta_canal(canal)
        if subcarpeta in ("musica", "musica_escenas"):
            # Guardar la nueva canción directamente en la carpeta de música del canal
            carpeta_destino = video_editor.obtener_carpeta_musica_canal(carpeta_canal, crear=True)
        else:
            carpeta_destino = carpeta_canal / proyecto / subcarpeta
            carpeta_destino.mkdir(parents=True, exist_ok=True)
        ruta_guardar = carpeta_destino / nombre

        try:
            with open(ruta_guardar, "wb") as f:
                f.write(archivo_bytes)

            respuesta = {
                "ok": True,
                "ruta": str(ruta_guardar),
                "nombre": nombre,
                "carpeta_destino": carpeta_destino.name,
            }

            # Si es una escena (video o imagen) y se indicó índice, actualizar guion.json con el nombre real y defaults de imagen
            if subcarpeta == "escenas" and "indice_escena" in parametros:
                try:
                    idx_e = int(parametros["indice_escena"])
                    ruta_guion = carpeta_canal / proyecto / "guion.json"
                    if ruta_guion.exists():
                        with open(ruta_guion, "r", encoding="utf-8") as fg:
                            guion = json.load(fg)
                        escenas_g = guion.get("escenas", [])
                        if 0 <= idx_e < len(escenas_g):
                            escenas_g[idx_e]["video"] = nombre
                            if video_editor.es_imagen(nombre):
                                if "duracion" not in escenas_g[idx_e]:
                                    escenas_g[idx_e]["duracion"] = 5.0
                                if not escenas_g[idx_e].get("efecto") or escenas_g[idx_e].get("efecto") == "none":
                                    escenas_g[idx_e]["efecto"] = ""
                                    video_editor.asignar_efectos_aleatorios_imagenes(escenas_g, solo_sin_efecto=True)
                            with open(ruta_guion, "w", encoding="utf-8") as fg:
                                json.dump(guion, fg, indent=2, ensure_ascii=False)
                except Exception:
                    pass

            # Si es música de fondo global, actualizar guion.json y devolver duración
            if subcarpeta == "musica":
                ruta_guion = carpeta_canal / proyecto / "guion.json"
                if ruta_guion.exists():
                    try:
                        with open(ruta_guion, "r", encoding="utf-8") as fg:
                            guion = json.load(fg)
                        guion["musica_fondo"] = nombre
                        guion["inicio_musica"] = 0.0
                        guion["fin_musica"] = 0.0
                        guion["velocidad_musica"] = 1.0
                        with open(ruta_guion, "w", encoding="utf-8") as fg:
                            json.dump(guion, fg, indent=2, ensure_ascii=False)
                    except Exception:
                        pass
                respuesta["duracion"] = obtener_duracion_audio_rapida(ruta_guardar)

            # Si es música individual de una escena, actualizar guion.json y devolver duración
            if subcarpeta == "musica_escenas":
                if "indice_escena" in parametros:
                    try:
                        idx_e = int(parametros["indice_escena"])
                        ruta_guion = carpeta_canal / proyecto / "guion.json"
                        if ruta_guion.exists():
                            with open(ruta_guion, "r", encoding="utf-8") as fg:
                                guion = json.load(fg)
                            escenas_g = guion.get("escenas", [])
                            if 0 <= idx_e < len(escenas_g):
                                escenas_g[idx_e]["musica"] = nombre
                                escenas_g[idx_e]["inicio_musica"] = 0.0
                                escenas_g[idx_e]["fin_musica"] = 0.0
                                escenas_g[idx_e]["velocidad_musica"] = 1.0
                                if escenas_g[idx_e].get("volumen_musica") is None:
                                    escenas_g[idx_e]["volumen_musica"] = 1.0 if guion.get("sin_voz") else 0.35
                                with open(ruta_guion, "w", encoding="utf-8") as fg:
                                    json.dump(guion, fg, indent=2, ensure_ascii=False)
                    except Exception:
                        pass
                respuesta["duracion"] = obtener_duracion_audio_rapida(ruta_guardar)

            self.responder_json(respuesta)
        except Exception as e:
            self.responder_json({"ok": False, "error": str(e)})

    def procesar_subida_marca_agua(self, longitud: int):
        """Recibe la imagen del logo / marca de agua predeterminada de un canal."""
        content_type = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in content_type:
            self.responder_json({"ok": False, "error": "Formato inválido"})
            return

        cuerpo_bytes = self.rfile.read(longitud)
        boundary_raw = content_type.split("boundary=")[-1].strip()
        boundary_str = boundary_raw.split(";")[0].strip().strip('"')
        boundary = boundary_str.encode("utf-8")
        partes = cuerpo_bytes.split(b"--" + boundary)

        parametros = {}
        archivo_bytes = None
        for parte in partes:
            if b'Content-Disposition: form-data;' in parte:
                lineas = parte.split(b"\r\n\r\n", 1)
                cabecera = lineas[0].decode("utf-8", errors="ignore")
                contenido = lineas[1] if len(lineas) > 1 else b""
                if contenido.endswith(b"\r\n"):
                    contenido = contenido[:-2]
                if 'name="canal"' in cabecera:
                    parametros["canal"] = contenido.decode("utf-8", errors="ignore").strip()
                elif 'name="nombre_destino"' in cabecera:
                    parametros["nombre_destino"] = contenido.decode("utf-8", errors="ignore").strip()
                elif 'name="archivo"' in cabecera:
                    archivo_bytes = contenido

        canal = parametros.get("canal")
        nombre = parametros.get("nombre_destino") or "logo_canal.png"
        if not canal or archivo_bytes is None or len(archivo_bytes) == 0:
            self.responder_json({"ok": False, "error": "Datos incompletos al subir marca de agua"})
            return

        ext = Path(nombre).suffix.lower()
        if ext not in video_editor.EXTENSIONES_IMAGEN:
            ext = ".png"
        nombre_limpio = re.sub(r'[<>:"/\\|?*]', "_", Path(nombre).stem).strip() or "logo_canal"
        nombre_final = f"{nombre_limpio}{ext}"

        carpeta_canal = video_editor.obtener_ruta_canal(canal)
        carpeta_wm = carpeta_canal / ".marca_agua"
        carpeta_wm.mkdir(parents=True, exist_ok=True)
        # Limpiar logos anteriores del canal para que solo quede el activo
        for previo in carpeta_wm.iterdir():
            if previo.is_file():
                try:
                    previo.unlink()
                except Exception:
                    pass

        ruta_guardar = carpeta_wm / nombre_final
        try:
            with open(ruta_guardar, "wb") as f:
                f.write(archivo_bytes)
            wm = video_editor.guardar_marca_agua_canal(canal, {
                "archivo": nombre_final,
                "activa": True
            })
            wm_pub = {k: v for k, v in wm.items() if k != "ruta"}
            wm_pub["url"] = f"/api/marca_agua_img?canal={urllib.parse.quote(canal)}&t={int(os.path.getmtime(ruta_guardar))}"
            self.responder_json({"ok": True, "marca_agua": wm_pub})
        except Exception as e:
            self.responder_json({"ok": False, "error": str(e)})

    def ejecutar_edicion_en_segundo_plano(self, canal: str, proyecto: str, voz: str, sin_texto: bool, sin_voz: bool = False, volumen_video: float = 0.25, volumen_voz: float = 1.0, formato: str = "9:16", transicion: str = "fade", duracion_transicion: float = 0.5, musica_fondo: Optional[str] = None, volumen_musica: float = 0.35, estilo_texto: Optional[Dict[str, Any]] = None, usar_marca_agua: Optional[bool] = None, encuadre: str = "cover", inicio_musica: float = 0.0, velocidad_musica: float = 1.0, velocidad_video: float = 1.0, fin_musica: float = 0.0):
        """Ejecuta el renderizado y actualiza el estado de progreso en vivo."""
        global ESTADO_RENDER
        ESTADO_RENDER["en_progreso"] = True
        ESTADO_RENDER["progreso"] = 10
        ESTADO_RENDER["mensaje"] = "Verificando herramientas y archivos..."
        ESTADO_RENDER["logs"] = ["🎬 Iniciando proceso de renderizado..."]
        ESTADO_RENDER["finalizado"] = False
        ESTADO_RENDER["exito"] = False

        # Verificar dependencias
        video_editor.auto_detectar_ffmpeg()
        ok_dep, errores = video_editor.verificar_dependencias()
        
        # Si sin_voz=True, solo requerimos FFmpeg, edge-tts no es obligatorio
        if sin_voz and shutil.which("ffmpeg") and shutil.which("ffprobe"):
            ok_dep = True

        if not ok_dep:
            ESTADO_RENDER["en_progreso"] = False
            ESTADO_RENDER["finalizado"] = True
            ESTADO_RENDER["exito"] = False
            ESTADO_RENDER["mensaje"] = "Faltan herramientas (FFmpeg o edge-tts)"
            ESTADO_RENDER["logs"].extend(errores)
            return

        carpeta_canal = video_editor.obtener_ruta_canal(canal)
        carpeta_proyecto = carpeta_canal / proyecto
        ancho, alto = video_editor.obtener_dimensiones_formato(formato)

        try:
            ESTADO_RENDER["progreso"] = 25
            if sin_voz or volumen_voz <= 0:
                ESTADO_RENDER["mensaje"] = "Modo sin voz: procesando video con audio original..."
                ESTADO_RENDER["logs"].append("🔇 Voz en off desactivada.")
            else:
                ESTADO_RENDER["mensaje"] = f"Procesando narración (Voz: {voz}, Vol: {int(volumen_voz*100)}%)..."
                ESTADO_RENDER["logs"].append(f"🎙️ Narración activa al {int(volumen_voz*100)}%.")

            if volumen_video <= 0:
                ESTADO_RENDER["logs"].append("🔇 Audio original de los videos: SILENCIADO (0%).")
            else:
                ESTADO_RENDER["logs"].append(f"🔊 Audio original de los videos: {int(volumen_video*100)}%.")

            ruta_musica_detectada = video_editor.buscar_musica_proyecto(carpeta_proyecto, musica_fondo)
            if ruta_musica_detectada and volumen_musica > 0:
                nota_ini = f", tramo {inicio_musica:.1f}s→{fin_musica:.1f}s" if fin_musica > inicio_musica + 0.05 else (f", iniciando desde {inicio_musica:.1f}s" if inicio_musica > 0 else "")
                nota_vm = f", velocidad {velocidad_musica:.2f}x" if abs(velocidad_musica - 1.0) > 0.001 else ""
                ESTADO_RENDER["logs"].append(f"🎵 Canción continua en todo el video: '{ruta_musica_detectada.name}' al {int(volumen_musica*100)}%{nota_ini}{nota_vm}.")

            etq_enc = {"cover": "Llenar pantalla (Sin bordes negros)", "blur": "Fondo difuminado (Completo)", "contain": "Ajustar completo (Con bordes negros)"}.get(encuadre, "Llenar pantalla")
            nota_vv = f" • Velocidad video: {velocidad_video:.2f}x" if abs(velocidad_video - 1.0) > 0.001 else ""
            ESTADO_RENDER["logs"].append(f"📐 Formato seleccionado: {formato} ({ancho}x{alto}) a 24 fps • Encuadre: {etq_enc}{nota_vv}.")
            if transicion in ("corte", "none", "ninguna", "") or duracion_transicion <= 0:
                ESTADO_RENDER["logs"].append("⚡ Unión de escenas: Corte directo (sin transición).")
            else:
                ESTADO_RENDER["logs"].append(f"✨ Transición de escenas: {transicion} con {duracion_transicion:.2f}s de fundido (xfade + acrossfade).")

            wm_cfg = video_editor.obtener_marca_agua_canal(canal)
            wm_activa = wm_cfg.get("activa", False) if usar_marca_agua is None else bool(usar_marca_agua)
            if wm_activa and wm_cfg.get("existe"):
                ESTADO_RENDER["logs"].append(f"🏷️ Marca de agua del canal '{canal}': {wm_cfg['archivo']} ({wm_cfg['posicion']}, {wm_cfg['tamano']}%, opacidad {int(wm_cfg['opacidad']*100)}%).")

            # Ejecutar el motor
            video_editor.ejecutar_edicion(
                carpeta=carpeta_proyecto,
                voz_override=voz,
                sin_texto=sin_texto,
                sin_voz=sin_voz,
                volumen_video=volumen_video,
                volumen_voz=volumen_voz,
                formato=formato,
                transicion=transicion,
                duracion_transicion=duracion_transicion,
                musica_fondo=musica_fondo,
                volumen_musica=volumen_musica,
                estilo_texto=estilo_texto,
                canal_nombre=canal,
                usar_marca_agua=usar_marca_agua,
                encuadre=encuadre,
                inicio_musica=inicio_musica,
                velocidad_musica=velocidad_musica,
                velocidad_video=velocidad_video,
                fin_musica=fin_musica
            )

            nombre_final = f"{carpeta_proyecto.name} - FINAL.mp4"
            ruta_video_final = carpeta_proyecto / nombre_final
            if not ruta_video_final.exists():
                ruta_video_final = carpeta_proyecto / "salida" / "video-final.mp4"

            ESTADO_RENDER["progreso"] = 100
            ESTADO_RENDER["mensaje"] = "¡Edición finalizada con éxito!"
            ESTADO_RENDER["ruta_video_final"] = str(ruta_video_final.resolve())
            ESTADO_RENDER["url_descarga"] = f"/api/descargar_video?canal={urllib.parse.quote(canal)}&proyecto={urllib.parse.quote(proyecto)}"
            ESTADO_RENDER["url_stream"] = f"/media/{canal}/{proyecto}/{nombre_final}"
            ESTADO_RENDER["logs"].append(f"🎉 Video exportado en: {ruta_video_final.resolve()}")
            ESTADO_RENDER["logs"].append(f"📐 Resolución final: {ancho}x{alto} ({formato}), 24 fps, H.264 + AAC 128k, +faststart.")
            ESTADO_RENDER["finalizado"] = True
            ESTADO_RENDER["exito"] = True

        except Exception as e:
            ESTADO_RENDER["progreso"] = 100
            ESTADO_RENDER["mensaje"] = f"Error durante la edición: {e}"
            ESTADO_RENDER["logs"].append(f"❌ ERROR: {e}")
            ESTADO_RENDER["finalizado"] = True
            ESTADO_RENDER["exito"] = False

        finally:
            ESTADO_RENDER["en_progreso"] = False

    def ejecutar_compilacion_en_segundo_plano(self, videos: List[Path], salida: Path, formato: str = "16:9", transicion: str = "fade", duracion_transicion: float = 0.5, encuadre: str = "cover"):
        """Ejecuta la compilación de múltiples videos en segundo plano."""
        global ESTADO_RENDER
        ESTADO_RENDER["en_progreso"] = True
        ESTADO_RENDER["progreso"] = 30
        ancho, alto = video_editor.obtener_dimensiones_formato(formato)
        ESTADO_RENDER["mensaje"] = f"Compilando {len(videos)} videos en {formato} ({ancho}x{alto})..."
        ESTADO_RENDER["logs"] = [
            f"📦 Uniendo {len(videos)} videos en '{salida.name}'...",
            f"📐 Formato de compilación: {formato} ({ancho}x{alto} @ 24fps)"
        ]
        if transicion in ("corte", "none", "ninguna", "") or duracion_transicion <= 0:
            ESTADO_RENDER["logs"].append("⚡ Transición: Corte directo.")
        else:
            ESTADO_RENDER["logs"].append(f"✨ Transición: {transicion} con {duracion_transicion:.2f}s de fundido (xfade + acrossfade).")

        ESTADO_RENDER["finalizado"] = False

        try:
            video_editor.compilar_videos_terminados(lista_videos=videos, ruta_salida=salida, formato=formato, transicion=transicion, duracion_transicion=duracion_transicion, encuadre=encuadre)
            ESTADO_RENDER["progreso"] = 100
            ESTADO_RENDER["mensaje"] = "Compilación completada exitosamente"
            ESTADO_RENDER["logs"].append(f"🎉 Video compilado generado: {salida.resolve()}")
            ESTADO_RENDER["finalizado"] = True
            ESTADO_RENDER["exito"] = True
        except Exception as e:
            ESTADO_RENDER["progreso"] = 100
            ESTADO_RENDER["mensaje"] = f"Error al compilar: {e}"
            ESTADO_RENDER["logs"].append(f"❌ ERROR: {e}")
            ESTADO_RENDER["finalizado"] = True
            ESTADO_RENDER["exito"] = False
        finally:
            ESTADO_RENDER["en_progreso"] = False


def iniciar_servidor():
    """Inicia el servidor local y abre la ventana en el navegador."""
    servidor = ThreadingHTTPServer(("127.0.0.1", PUERTO), VideoEditorHandler)
    url = f"http://127.0.0.1:{PUERTO}"
    print("=" * 70)
    print("🌟 INTERFAZ GRÁFICA DE EDICIÓN DE VIDEOS INICIADA (v4.3 - Multihilo + Música Continua)")
    print(f"👉 Abre en tu navegador: {url}")
    print("=" * 70)
    
    # Abrir navegador automáticamente
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
        servidor.server_close()


if __name__ == "__main__":
    iniciar_servidor()
