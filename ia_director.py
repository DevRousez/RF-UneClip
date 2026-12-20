#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
DIRECTOR IA - ASISTENTE DE EDICIÓN AUTOMÁTICA POR LENGUAJE NATURAL
=============================================================================
Conecta el editor RF-UneClip con Google Gemini (AI Studio), OpenAI o Groq
usando únicamente la librería estándar de Python (sin dependencias externas).
Permite modificar ajustes globales, estilos de texto, recortes de música,
efectos de cámara y guiones escena por escena (incluso analizando visualmente
las imágenes o fotogramas de cada escena).
=============================================================================
"""

import re
import json
import base64
import shutil
import tempfile
import subprocess
import urllib.request
import urllib.error
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

import video_editor

PROVEEDORES_MODELOS = {
    "gemini": [
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash",
        "gemini-3.5-pro",
        "gemini-3-flash-preview",
    ],
    "openai": [
        "gpt-4o-mini",
        "gpt-4o",
    ],
    "groq": [
        "llama-3.3-70b-versatile",
    ],
}

_CACHE_MODELOS_GEMINI: List[str] = []


def _descubrir_modelos_gemini(api_key: str) -> List[str]:
    """Consulta en vivo los modelos compatibles con generateContent habilitados para esta API Key."""
    global _CACHE_MODELOS_GEMINI
    if not api_key:
        return []
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        encontrados = []
        excluir = ("embedding", "imagen", "veo", "aqa", "tts", "audio", "robotics", "learnlm")
        for m in data.get("models", []):
            metodos = m.get("supportedGenerationMethods", []) or []
            if "generateContent" not in metodos:
                continue
            nombre = str(m.get("name", "")).replace("models/", "").strip()
            if not nombre.startswith("gemini-"):
                continue
            if any(x in nombre.lower() for x in excluir):
                continue
            encontrados.append(nombre)

        if encontrados:
            # Ordenar priorizando 3.5-flash-lite / 3.5-flash / modelos más recientes flash
            def _prio(n: str) -> Tuple[int, str]:
                nl = n.lower()
                if nl == "gemini-3.5-flash-lite":
                    return (0, nl)
                if nl.startswith("gemini-3.5-flash"):
                    return (1, nl)
                if "3.5" in nl and "flash" in nl:
                    return (2, nl)
                if "3.5" in nl:
                    return (3, nl)
                if "3" in nl and "flash" in nl:
                    return (4, nl)
                if "flash" in nl:
                    return (5, nl)
                return (6, nl)

            ordenados = sorted(set(encontrados), key=_prio)
            _CACHE_MODELOS_GEMINI = ordenados
            return ordenados
    except Exception:
        pass
    return _CACHE_MODELOS_GEMINI

VOCES_VALIDAS = {
    "es-MX-DaliaNeural",
    "es-MX-JorgeNeural",
    "es-CO-SalomeNeural",
    "es-ES-ElviraNeural",
    "es-US-PalomaNeural",
}

FORMATOS_VALIDOS = {"9:16", "16:9", "16:9-fhd", "1:1"}
ENCUADRES_VALIDOS = {"cover", "blur", "contain"}
TRANSICIONES_VALIDAS = {
    "fade", "dissolve", "fadeblack", "fadewhite",
    "slideleft", "slideright", "slideup", "wipeleft",
    "circleopen", "zoomin", "corte",
}
FUENTES_VALIDAS = {"infantil", "moderna", "impacto", "clasica", "elegante"}
TAMANOS_TEXTO_VALIDOS = {"pequeno", "mediano", "grande", "xl"}
POSICIONES_TEXTO_VALIDAS = {"arriba", "centro", "abajo"}


def _enmascarar_key(key: str) -> str:
    k = (key or "").strip()
    if not k:
        return ""
    if len(k) <= 8:
        return "*" * len(k)
    return f"{k[:4]}...{k[-4:]}"


def obtener_config_ia_publica() -> Dict[str, Any]:
    """Devuelve el estado de configuración IA sin exponer las claves completas."""
    cfg = video_editor.cargar_config()
    ia = cfg.get("ia_config", {}) if isinstance(cfg.get("ia_config"), dict) else {}
    proveedor = ia.get("proveedor", "gemini")
    if proveedor not in PROVEEDORES_MODELOS:
        proveedor = "gemini"

    keys = ia.get("keys", {}) if isinstance(ia.get("keys"), dict) else {}
    key_gemini = str(keys.get("gemini", "") or "").strip()
    modelos_gemini = list(PROVEEDORES_MODELOS["gemini"])
    if key_gemini:
        vivos = _CACHE_MODELOS_GEMINI or _descubrir_modelos_gemini(key_gemini)
        if vivos:
            modelos_gemini = vivos + [m for m in modelos_gemini if m not in vivos]

    mapa_modelos = dict(PROVEEDORES_MODELOS)
    mapa_modelos["gemini"] = modelos_gemini

    modelos_prov = mapa_modelos[proveedor]
    modelo_guardado = str(ia.get("modelo") or "").strip()
    # Migrar modelos 2.x retirados para cuentas nuevas al modelo activo recomendado
    if proveedor == "gemini" and modelo_guardado in ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"):
        modelo_guardado = modelos_prov[0]
        ia["modelo"] = modelo_guardado
        cfg["ia_config"] = ia
        video_editor.guardar_config(cfg)

    modelo = modelo_guardado if modelo_guardado in modelos_prov else modelos_prov[0]

    estado_proveedores = {}
    for prov, lista_mod in mapa_modelos.items():
        k_val = str(keys.get(prov, "") or "").strip()
        estado_proveedores[prov] = {
            "tiene_key": bool(k_val),
            "mascara": _enmascarar_key(k_val),
            "modelos": lista_mod,
        }

    return {
        "proveedor": proveedor,
        "modelo": modelo,
        "tiene_key_activa": estado_proveedores[proveedor]["tiene_key"],
        "mascara_activa": estado_proveedores[proveedor]["mascara"],
        "proveedores": estado_proveedores,
    }


def guardar_config_ia(
    proveedor: str,
    modelo: Optional[str] = None,
    api_key: Optional[str] = None,
    eliminar_key: bool = False,
) -> Dict[str, Any]:
    """Guarda proveedor, modelo y API Key local en config.json (ignorado por git)."""
    global _CACHE_MODELOS_GEMINI
    cfg = video_editor.cargar_config()
    if "ia_config" not in cfg or not isinstance(cfg["ia_config"], dict):
        cfg["ia_config"] = {}
    ia = cfg["ia_config"]
    if "keys" not in ia or not isinstance(ia["keys"], dict):
        ia["keys"] = {}

    prov = (proveedor or "gemini").strip().lower()
    if prov not in PROVEEDORES_MODELOS:
        prov = "gemini"
    ia["proveedor"] = prov

    if eliminar_key:
        ia["keys"][prov] = ""
        if prov == "gemini":
            _CACHE_MODELOS_GEMINI = []
    elif api_key is not None and str(api_key).strip():
        ia["keys"][prov] = str(api_key).strip()
        if prov == "gemini":
            _CACHE_MODELOS_GEMINI = []
            _descubrir_modelos_gemini(ia["keys"][prov])

    modelos_validos = (_CACHE_MODELOS_GEMINI + PROVEEDORES_MODELOS["gemini"]) if prov == "gemini" else PROVEEDORES_MODELOS[prov]
    if modelo and (modelo in modelos_validos or modelo.startswith("gemini-")):
        ia["modelo"] = modelo
    elif ia.get("modelo") not in modelos_validos:
        ia["modelo"] = modelos_validos[0]

    video_editor.guardar_config(cfg)
    return obtener_config_ia_publica()


def _obtener_key_interna(proveedor: str) -> str:
    cfg = video_editor.cargar_config()
    ia = cfg.get("ia_config", {}) if isinstance(cfg.get("ia_config"), dict) else {}
    keys = ia.get("keys", {}) if isinstance(ia.get("keys"), dict) else {}
    return str(keys.get(proveedor, "") or "").strip()


def _extraer_miniatura_base64(ruta_media: Path) -> Optional[str]:
    """
    Extrae una miniatura JPEG ligera (~360px de ancho) en base64 a partir de una
    imagen o video usando FFmpeg para enviarla a modelos con visión sin saturar red.
    """
    if not ruta_media or not ruta_media.is_file() or not shutil.which("ffmpeg"):
        return None

    es_img = video_editor.es_imagen(ruta_media)
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        tmp_path = Path(tmp.name)

    try:
        cmd = ["ffmpeg", "-y", "-v", "error"]
        if not es_img:
            cmd.extend(["-ss", "0.5"])
        cmd.extend([
            "-i", str(ruta_media),
            "-vf", "scale=360:-2",
            "-vframes", "1",
            "-q:v", "7",
            str(tmp_path),
        ])
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=8)
        if res.returncode == 0 and tmp_path.is_file() and tmp_path.stat().st_size > 0:
            return base64.b64encode(tmp_path.read_bytes()).decode("ascii")
        return None
    except Exception:
        return None
    finally:
        try:
            if tmp_path.exists():
                tmp_path.unlink()
        except Exception:
            pass


def _analizar_pista_audio_ffmpeg(ruta_archivo: Path, segundos_muestra: float = 25.0) -> Dict[str, Any]:
    """
    Analiza localmente con FFmpeg el nivel de volumen real (dB) y detecta si hay
    silencio al inicio de una canción o video (ej. intro muda de 6-7s), sin gastar tokens.
    """
    resultado = {
        "archivo": ruta_archivo.name,
        "tiene_pista_audio": False,
        "es_silencioso": True,
        "volumen_medio_db": None,
        "volumen_max_db": None,
        "segundo_inicio_sonido": 0.0,
    }
    if not ruta_archivo or not ruta_archivo.is_file() or not shutil.which("ffmpeg"):
        return resultado

    try:
        info = video_editor.obtener_info_media(ruta_archivo)
        if not info.get("tiene_audio"):
            return resultado
        resultado["tiene_pista_audio"] = True
    except Exception:
        pass

    try:
        cmd = [
            "ffmpeg", "-v", "info",
            "-t", f"{segundos_muestra:.1f}",
            "-i", str(ruta_archivo),
            "-af", "silencedetect=noise=-38dB:d=0.35,volumedetect",
            "-f", "null", "-",
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=8)
        salida = res.stderr or ""

        m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", salida)
        m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", salida)
        if m_mean:
            vm = round(float(m_mean.group(1)), 1)
            resultado["volumen_medio_db"] = vm
            resultado["es_silencioso"] = vm < -46.0
        if m_max:
            resultado["volumen_max_db"] = round(float(m_max.group(1)), 1)

        # Detectar si empieza en silencio (silence_start <= 0.35s) y en qué segundo arranca el sonido real
        starts = [float(x) for x in re.findall(r"silence_start:\s*([-\d.]+)", salida)]
        ends = [float(x) for x in re.findall(r"silence_end:\s*([-\d.]+)", salida)]
        if starts and ends and starts[0] <= 0.35 and ends[0] > 0.4:
            resultado["segundo_inicio_sonido"] = round(ends[0], 1)
    except Exception:
        pass

    return resultado


def _construir_system_prompt() -> str:
    efectos_lista = ", ".join(video_editor.EFECTOS_CAMARA_VALIDOS) + ", none"
    return f"""Eres el Director IA integrado en el editor de video RF-UneClip.
Tu trabajo es recibir el estado actual del proyecto (JSON) y una instrucción en lenguaje natural del usuario, y devolver ÚNICAMENTE un objeto JSON válido con los cambios exactos que se deben aplicar al proyecto.

REGLAS ESTRICTAS DE FORMATO JSON DE SALIDA:
Responde SOLO con un objeto JSON (sin bloques markdown ```json, sin texto adicional fuera del JSON) con esta estructura (incluye únicamente las claves que necesites modificar; siempre incluye "resumen"):
{{
  "resumen": "Explicación breve y amigable en español de lo que hiciste (1 a 3 frases).",
  "iniciar_render": false,
  "efectos_aleatorios_imagenes": false,
  "ajustes_globales": {{
    "formato": "9:16 | 16:9 | 16:9-fhd | 1:1",
    "encuadre": "cover | blur | contain",
    "transicion": "fade | dissolve | fadeblack | fadewhite | slideleft | slideright | slideup | wipeleft | circleopen | zoomin | corte",
    "duracion_transicion": 0.5,
    "velocidad_video": 1.0,
    "voz": "es-MX-DaliaNeural | es-MX-JorgeNeural | es-CO-SalomeNeural | es-ES-ElviraNeural | es-US-PalomaNeural",
    "sin_texto": false,
    "sin_voz": false,
    "volumen_video": 0.25,
    "volumen_voz": 1.5,
    "musica_fondo": "nombre_archivo.mp3 o vacío '' para quitar canción general",
    "volumen_musica": 0.35,
    "inicio_musica": 0.0,
    "fin_musica": 0.0,
    "velocidad_musica": 1.0
  }},
  "estilo_texto": {{
    "fuente": "infantil | moderna | impacto | clasica | elegante",
    "color": "#FFE500",
    "negrita": true,
    "borde": true,
    "usar_fondo": false,
    "color_fondo": "#000000",
    "opacidad_fondo": 0.75,
    "tamano": "pequeno | mediano | grande | xl",
    "posicion": "arriba | centro | abajo"
  }},
  "escenas": [
    {{
      "numero": 1,
      "activa": true,
      "duracion": 5.0,
      "efecto": "uno de [{efectos_lista}]",
      "texto_pantalla": "TÍTULO CORTO EN PANTALLA",
      "texto_voz": "Frase que dirá el narrador TTS en esta escena.",
      "usar_tts": true,
      "musica": "nombre_cancion.mp3 o ''",
      "inicio_musica": 0.0,
      "fin_musica": 0.0,
      "velocidad_musica": 1.0,
      "volumen_musica": 0.85,
      "ajustar_escena_a_musica": false
    }}
  ]
}}

GUÍA DE COMPORTAMIENTO INTELIGENTE:
1. "numero" en "escenas" es 1-based (Escena 1 = 1, Escena 2 = 2, ...). Solo modifica las escenas necesarias o todas si el usuario pide guion/efectos/cortes para todo el video.
2. Si el usuario pide textos en pantalla o títulos, recuerda poner "ajustes_globales": {{"sin_texto": false}} para que se vean.
3. Si el usuario pide generar narración / guion hablado con voz IA, pon "ajustes_globales": {{"sin_voz": false}} y en cada escena modificada pon "usar_tts": true con un "texto_voz" natural, atractivo y acorde a la duración de la escena (~2.5 palabras por segundo).
4. Si el usuario pide efectos variados/aleatorios para imágenes, puedes activar "efectos_aleatorios_imagenes": true (el sistema asignará efectos sin repetir y dejará la última escena en "zoom_in"), o elegirlos tú escena por escena asegurando que la última escena de imagen tenga "zoom_in".
5. Si el usuario pide repartir o cortar una canción por escenas (ej. de 0 a 14s en escena 1, 14 a 28s en escena 2...), usa un nombre real de "canciones_disponibles", asigna "musica", "inicio_musica" y "fin_musica" en cada escena, y pon "musica_fondo": "" en "ajustes_globales" para que no suene duplicada la canción general.
6. Pon "iniciar_render": true SOLO si el usuario pide explícitamente en su mensaje que ya lo renderices / exportes / proceses el video final.
7. DIAGNÓSTICO Y REPARACIÓN DE AUDIO: NUNCA rechaces peticiones sobre revisar, escuchar o arreglar el audio ni digas jamás que eres un modelo gratuito/limitado o que no puedes escuchar audio. En el JSON recibes "diagnostico_audio_ffmpeg" con mediciones reales hechas por FFmpeg en decibeles (volumen_medio_db, es_silencioso, tiene_pista_audio, segundo_inicio_sonido) además de los volúmenes actuales. Si el usuario pide checar por qué no se escucha o sincronizar el audio:
   - Revisa si "sin_voz" está en true sin música activa, si "volumen_video" / "volumen_voz" / "volumen_musica" están en 0 o muy bajos, si los videos MP4 no traen pista de audio o son mudos (es_silencioso=true), o si hay una canción en "canciones_disponibles" sin asignar o con silencio inicial ("segundo_inicio_sonido" > 0.5, en cuyo caso ajusta "inicio_musica" a ese segundo).
   - Corrige automáticamente los volúmenes/parámetros necesarios para que el video sí se escuche fuerte y claro, y explica el diagnóstico en "resumen"."""


def _extraer_json_respuesta(texto: str) -> Dict[str, Any]:
    limpio = (texto or "").strip()
    if limpio.startswith("```"):
        lineas = limpio.splitlines()
        if lineas and lineas[0].startswith("```"):
            lineas = lineas[1:]
        if lineas and lineas[-1].strip().startswith("```"):
            lineas = lineas[:-1]
        limpio = "\n".join(lineas).strip()

    try:
        return json.loads(limpio)
    except json.JSONDecodeError:
        ini = limpio.find("{")
        fin = limpio.rfind("}")
        if ini != -1 and fin != -1 and fin > ini:
            return json.loads(limpio[ini : fin + 1])
        raise ValueError("La IA no devolvió un bloque JSON válido.")


def _llamar_gemini(
    api_key: str,
    modelo: str,
    system_prompt: str,
    user_payload_text: str,
    miniaturas_escenas: List[Tuple[int, str]],
) -> Tuple[Dict[str, Any], str]:
    parts: List[Dict[str, Any]] = [{"text": user_payload_text}]
    for num_esc, b64_jpg in miniaturas_escenas:
        parts.append({"text": f"[Vista visual de la Escena #{num_esc}]:"})
        parts.append({
            "inlineData": {
                "mimeType": "image/jpeg",
                "data": b64_jpg,
            }
        })

    body_bytes = json.dumps({
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {
            "temperature": 0.35,
            "responseMimeType": "application/json",
        },
    }).encode("utf-8")

    def _invocar(mod_id: str) -> Dict[str, Any]:
        mod_limpio = mod_id.replace("models/", "").strip()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{mod_limpio}:generateContent?key={api_key}"
        req = urllib.request.Request(
            url,
            data=body_bytes,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=65) as resp:
            return json.loads(resp.read().decode("utf-8"))

    candidatos_probar = [modelo.replace("models/", "").strip()]
    ultimo_error_msg = ""
    raw = None
    modelo_exitoso = candidatos_probar[0]

    idx_c = 0
    while idx_c < len(candidatos_probar):
        mod_actual = candidatos_probar[idx_c]
        idx_c += 1
        try:
            raw = _invocar(mod_actual)
            modelo_exitoso = mod_actual
            break
        except urllib.error.HTTPError as e:
            detalle = e.read().decode("utf-8", errors="ignore")
            try:
                err_json = json.loads(detalle)
                msg = err_json.get("error", {}).get("message", detalle)
            except Exception:
                msg = detalle or str(e)
            ultimo_error_msg = f"Error de Gemini API ({e.code}): {msg}"

            # Si el modelo dio 404 (no disponible para cuentas nuevas o renombrado), auto-descubrir reemplazo
            if e.code == 404 and idx_c == 1:
                m_sug = re.search(r"use\s+models/([a-zA-Z0-9._-]+)", msg, re.IGNORECASE)
                if m_sug:
                    sug = m_sug.group(1).strip()
                    if sug and sug not in candidatos_probar:
                        candidatos_probar.append(sug)
                for fb in ["gemini-3.5-flash-lite", "gemini-3.5-flash"]:
                    if fb not in candidatos_probar:
                        candidatos_probar.append(fb)
                for vivo in _descubrir_modelos_gemini(api_key)[:3]:
                    if vivo not in candidatos_probar:
                        candidatos_probar.append(vivo)
                continue
            if idx_c >= len(candidatos_probar):
                raise RuntimeError(ultimo_error_msg)
        except Exception as e:
            raise RuntimeError(f"Error de conexión con Gemini API: {e}")

    if raw is None:
        raise RuntimeError(ultimo_error_msg or "No se pudo invocar ningún modelo de Gemini.")

    if modelo_exitoso != modelo:
        guardar_config_ia("gemini", modelo=modelo_exitoso)

    candidatos = raw.get("candidates", [])
    if not candidatos:
        raise RuntimeError("Gemini no devolvió respuesta (verifica tu instrucción o cuota de API).")
    partes_resp = candidatos[0].get("content", {}).get("parts", [])
    texto_out = "".join(p.get("text", "") for p in partes_resp)
    return _extraer_json_respuesta(texto_out), modelo_exitoso


def _llamar_openai_compatible(
    endpoint_url: str,
    nombre_prov: str,
    api_key: str,
    modelo: str,
    system_prompt: str,
    user_payload_text: str,
    miniaturas_escenas: List[Tuple[int, str]],
    soporta_vision: bool = False,
) -> Dict[str, Any]:
    if soporta_vision and miniaturas_escenas:
        user_content: Any = [{"type": "text", "text": user_payload_text}]
        for num_esc, b64_jpg in miniaturas_escenas:
            user_content.append({"type": "text", "text": f"[Vista visual de la Escena #{num_esc}]:"})
            user_content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{b64_jpg}", "detail": "low"},
            })
    else:
        user_content = user_payload_text

    body = {
        "model": modelo,
        "temperature": 0.35,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
    }
    req = urllib.request.Request(
        endpoint_url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "RF-UneClip/6.2",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=65) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", errors="ignore")
        try:
            err_json = json.loads(detalle)
            msg = err_json.get("error", {}).get("message", detalle)
        except Exception:
            msg = detalle or str(e)
        raise RuntimeError(f"Error de {nombre_prov} API ({e.code}): {msg}")
    except Exception as e:
        raise RuntimeError(f"Error de conexión con {nombre_prov} API: {e}")

    choices = raw.get("choices", [])
    if not choices:
        raise RuntimeError(f"{nombre_prov} no devolvió ninguna respuesta.")
    texto_out = choices[0].get("message", {}).get("content", "")
    return _extraer_json_respuesta(texto_out)


def _aplicar_plan_al_guion(
    guion: Dict[str, Any],
    plan: Dict[str, Any],
) -> Dict[str, Any]:
    """Valida y fusiona de forma segura los cambios propuestos por la IA sobre el guion."""
    ajustes_ui: Dict[str, Any] = {}

    ag = plan.get("ajustes_globales")
    if isinstance(ag, dict):
        if ag.get("formato") in FORMATOS_VALIDOS:
            guion["formato"] = ag["formato"]
        if ag.get("encuadre") in ENCUADRES_VALIDOS:
            guion["encuadre"] = ag["encuadre"]
        if ag.get("transicion") in TRANSICIONES_VALIDAS:
            guion["transicion"] = ag["transicion"]
        if "duracion_transicion" in ag and ag["duracion_transicion"] is not None:
            try:
                guion["duracion_transicion"] = round(max(0.1, min(3.0, float(ag["duracion_transicion"]))), 2)
            except Exception:
                pass
        if "velocidad_video" in ag and ag["velocidad_video"] is not None:
            try:
                guion["velocidad_video"] = round(max(0.5, min(2.0, float(ag["velocidad_video"]))), 2)
            except Exception:
                pass
        if ag.get("voz") in VOCES_VALIDAS:
            guion["voz"] = ag["voz"]
        if "sin_texto" in ag and ag["sin_texto"] is not None:
            guion["sin_texto"] = bool(ag["sin_texto"])
        if "sin_voz" in ag and ag["sin_voz"] is not None:
            guion["sin_voz"] = bool(ag["sin_voz"])
        if "volumen_video" in ag and ag["volumen_video"] is not None:
            try:
                v_vid = round(max(0.0, min(1.5, float(ag["volumen_video"]))), 2)
                guion["volumen_video"] = v_vid
                ajustes_ui["volumen_video"] = v_vid
            except Exception:
                pass
        if "volumen_voz" in ag and ag["volumen_voz"] is not None:
            try:
                v_voz = round(max(0.0, min(2.0, float(ag["volumen_voz"]))), 2)
                guion["volumen_voz"] = v_voz
                ajustes_ui["volumen_voz"] = v_voz
            except Exception:
                pass
        if "musica_fondo" in ag and ag["musica_fondo"] is not None:
            guion["musica_fondo"] = str(ag["musica_fondo"]).strip()
        if "volumen_musica" in ag and ag["volumen_musica"] is not None:
            try:
                guion["volumen_musica"] = round(max(0.0, min(1.5, float(ag["volumen_musica"]))), 2)
            except Exception:
                pass
        if "inicio_musica" in ag and ag["inicio_musica"] is not None:
            try:
                guion["inicio_musica"] = round(max(0.0, float(ag["inicio_musica"])), 1)
            except Exception:
                pass
        if "fin_musica" in ag and ag["fin_musica"] is not None:
            try:
                guion["fin_musica"] = round(max(0.0, float(ag["fin_musica"])), 1)
            except Exception:
                pass
        if "velocidad_musica" in ag and ag["velocidad_musica"] is not None:
            try:
                guion["velocidad_musica"] = round(max(0.5, min(2.0, float(ag["velocidad_musica"]))), 2)
            except Exception:
                pass

    et = plan.get("estilo_texto")
    if isinstance(et, dict):
        actual_et = guion.get("estilo_texto", {})
        if not isinstance(actual_et, dict):
            actual_et = {}
        if et.get("fuente") in FUENTES_VALIDAS:
            actual_et["fuente"] = et["fuente"]
        if isinstance(et.get("color"), str) and et["color"].startswith("#") and len(et["color"]) in (4, 7):
            actual_et["color"] = et["color"]
        if "negrita" in et and et["negrita"] is not None:
            actual_et["negrita"] = bool(et["negrita"])
        if "borde" in et and et["borde"] is not None:
            actual_et["borde"] = bool(et["borde"])
        if "usar_fondo" in et and et["usar_fondo"] is not None:
            actual_et["usar_fondo"] = bool(et["usar_fondo"])
        if isinstance(et.get("color_fondo"), str) and et["color_fondo"].startswith("#") and len(et["color_fondo"]) in (4, 7):
            actual_et["color_fondo"] = et["color_fondo"]
        if "opacidad_fondo" in et and et["opacidad_fondo"] is not None:
            try:
                actual_et["opacidad_fondo"] = round(max(0.1, min(1.0, float(et["opacidad_fondo"]))), 2)
            except Exception:
                pass
        if et.get("tamano") in TAMANOS_TEXTO_VALIDOS:
            actual_et["tamano"] = et["tamano"]
        if et.get("posicion") in POSICIONES_TEXTO_VALIDAS:
            actual_et["posicion"] = et["posicion"]
        guion["estilo_texto"] = actual_et

    escenas_guion = guion.get("escenas", [])
    escenas_plan = plan.get("escenas")
    efectos_permitidos = set(video_editor.EFECTOS_CAMARA_VALIDOS) | {"none"}

    if isinstance(escenas_plan, list) and isinstance(escenas_guion, list):
        for cambio in escenas_plan:
            if not isinstance(cambio, dict):
                continue
            num = cambio.get("numero")
            if num is None:
                continue
            try:
                idx = int(num) - 1
            except Exception:
                continue
            if idx < 0 or idx >= len(escenas_guion):
                continue
            esc = escenas_guion[idx]
            if "activa" in cambio and cambio["activa"] is not None:
                esc["activa"] = bool(cambio["activa"])
            if "duracion" in cambio and cambio["duracion"] is not None:
                try:
                    esc["duracion"] = round(max(0.5, min(120.0, float(cambio["duracion"]))), 1)
                except Exception:
                    pass
            if cambio.get("efecto") in efectos_permitidos:
                esc["efecto"] = cambio["efecto"]
            if "texto_pantalla" in cambio and cambio["texto_pantalla"] is not None:
                esc["texto_pantalla"] = str(cambio["texto_pantalla"])
            if "texto_voz" in cambio and cambio["texto_voz"] is not None:
                esc["texto_voz"] = str(cambio["texto_voz"])
            if "usar_tts" in cambio and cambio["usar_tts"] is not None:
                esc["usar_tts"] = bool(cambio["usar_tts"])
            if "musica" in cambio and cambio["musica"] is not None:
                esc["musica"] = str(cambio["musica"]).strip()
            if "inicio_musica" in cambio and cambio["inicio_musica"] is not None:
                try:
                    esc["inicio_musica"] = round(max(0.0, float(cambio["inicio_musica"])), 1)
                except Exception:
                    pass
            if "fin_musica" in cambio and cambio["fin_musica"] is not None:
                try:
                    esc["fin_musica"] = round(max(0.0, float(cambio["fin_musica"])), 1)
                except Exception:
                    pass
            if "velocidad_musica" in cambio and cambio["velocidad_musica"] is not None:
                try:
                    esc["velocidad_musica"] = round(max(0.5, min(2.0, float(cambio["velocidad_musica"]))), 2)
                except Exception:
                    pass
            if "volumen_musica" in cambio and cambio["volumen_musica"] is not None:
                try:
                    esc["volumen_musica"] = round(max(0.0, min(1.5, float(cambio["volumen_musica"]))), 2)
                except Exception:
                    pass
            if "ajustar_escena_a_musica" in cambio and cambio["ajustar_escena_a_musica"] is not None:
                esc["ajustar_escena_a_musica"] = bool(cambio["ajustar_escena_a_musica"])

    if plan.get("efectos_aleatorios_imagenes"):
        video_editor.asignar_efectos_aleatorios_imagenes(escenas_guion, solo_sin_efecto=False)

    return ajustes_ui


def ejecutar_instruccion_ia(
    canal: str,
    proyecto: str,
    datos_proyecto: Dict[str, Any],
    instruccion: str,
    analizar_visual: bool = True,
    guion_actual_ui: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Procesa la orden del usuario con el modelo IA configurado, aplica los cambios
    al guion.json del proyecto y devuelve el resumen y estado actualizado.
    """
    instruccion_limpia = (instruccion or "").strip()
    if not instruccion_limpia:
        raise ValueError("Escribe una instrucción para que la IA edite el video.")

    cfg_pub = obtener_config_ia_publica()
    proveedor = cfg_pub["proveedor"]
    modelo = cfg_pub["modelo"]
    api_key = _obtener_key_interna(proveedor)

    if not api_key:
        nombres = {"gemini": "Google AI Studio (Gemini)", "openai": "OpenAI", "groq": "Groq"}
        raise ValueError(f"Aún no has guardado tu API Key de {nombres.get(proveedor, proveedor)}. Pégala arriba y presiona 'Guardar Key'.")

    carpeta_canal = video_editor.obtener_ruta_canal(canal)
    carpeta_proyecto = carpeta_canal / proyecto
    ruta_guion = carpeta_proyecto / "guion.json"

    guion = guion_actual_ui if isinstance(guion_actual_ui, dict) and guion_actual_ui.get("escenas") else datos_proyecto.get("guion", {})
    escenas = guion.get("escenas", [])
    dur_videos = datos_proyecto.get("duraciones_video", {})
    dur_audios = datos_proyecto.get("duraciones_audio", {})
    audios_exist = datos_proyecto.get("archivos_audio_existentes", {})

    resumen_escenas = []
    miniaturas: List[Tuple[int, str]] = []
    soporta_vision = proveedor in ("gemini", "openai")

    for idx, esc in enumerate(escenas, start=1):
        nombre_v = esc.get("video", "")
        es_img = video_editor.es_imagen(nombre_v)
        dur_v = esc.get("duracion", 5.0) if es_img else dur_videos.get(nombre_v, 10.0)
        aud_propio = audios_exist.get(idx - 1) or audios_exist.get(str(idx - 1))
        dur_a = dur_audios.get(idx - 1) or dur_audios.get(str(idx - 1)) or 0.0
        ruta_m = video_editor.buscar_video_existente_escena(carpeta_proyecto, idx, nombre_v)

        tiene_audio_mp4 = False
        if (not es_img) and ruta_m and shutil.which("ffprobe"):
            try:
                tiene_audio_mp4 = bool(video_editor.obtener_info_media(ruta_m).get("tiene_audio", False))
            except Exception:
                tiene_audio_mp4 = False

        resumen_escenas.append({
            "numero": idx,
            "archivo": nombre_v,
            "tipo": "imagen" if es_img else "video",
            "activa": esc.get("activa", True) is not False,
            "duracion_seg": round(float(dur_v or 5.0), 2),
            "tiene_pista_audio_en_video": tiene_audio_mp4,
            "efecto": esc.get("efecto", "zoom_in" if es_img else "none"),
            "texto_pantalla": esc.get("texto_pantalla", ""),
            "texto_voz": esc.get("texto_voz", ""),
            "tiene_audio_propio": bool(aud_propio),
            "duracion_audio_propio_seg": round(float(dur_a), 2),
            "usar_tts": bool(esc.get("usar_tts", False)),
            "musica": esc.get("musica", ""),
            "inicio_musica": esc.get("inicio_musica", 0.0),
            "fin_musica": esc.get("fin_musica", 0.0),
            "velocidad_musica": esc.get("velocidad_musica", 1.0),
            "volumen_musica": esc.get("volumen_musica", 0.85),
            "ajustar_escena_a_musica": bool(esc.get("ajustar_escena_a_musica", False)),
        })

        # Adjuntar hasta 12 miniaturas ligeras para que el modelo vea el contenido visual
        if analizar_visual and soporta_vision and len(miniaturas) < 12 and esc.get("activa", True) is not False:
            if ruta_m:
                b64 = _extraer_miniatura_base64(ruta_m)
                if b64:
                    miniaturas.append((idx, b64))

    # Diagnóstico real de audio con FFmpeg (canciones disponibles y muestra de video/narración)
    diagnostico_audio: Dict[str, Any] = {"canciones": [], "muestra_video_escena_1": None}
    for c_disp in (datos_proyecto.get("canciones_disponibles") or [])[:5]:
        nom_c = c_disp.get("nombre")
        ruta_c = video_editor.buscar_musica_escena(carpeta_proyecto, nom_c)
        if ruta_c:
            diagnostico_audio["canciones"].append(_analizar_pista_audio_ffmpeg(ruta_c))

    if escenas:
        r_v1 = video_editor.buscar_video_existente_escena(carpeta_proyecto, 1, escenas[0].get("video", ""))
        if r_v1 and not video_editor.es_imagen(r_v1):
            diagnostico_audio["muestra_video_escena_1"] = _analizar_pista_audio_ffmpeg(r_v1, segundos_muestra=10.0)

    contexto_proyecto = {
        "canal": canal,
        "proyecto": proyecto,
        "ajustes_actuales": {
            "formato": guion.get("formato", "9:16"),
            "encuadre": guion.get("encuadre", "cover"),
            "transicion": guion.get("transicion", "fade"),
            "duracion_transicion": guion.get("duracion_transicion", 0.5),
            "velocidad_video": guion.get("velocidad_video", 1.0),
            "voz": guion.get("voz", video_editor.VOZ_DEFECTO),
            "sin_texto": guion.get("sin_texto", True),
            "sin_voz": guion.get("sin_voz", False),
            "volumen_video": guion.get("volumen_video", 0.25),
            "volumen_voz": guion.get("volumen_voz", 1.5),
            "musica_fondo": datos_proyecto.get("musica_fondo") or guion.get("musica_fondo", ""),
            "duracion_musica_fondo_seg": round(float(datos_proyecto.get("duracion_musica", 0.0)), 2),
            "volumen_musica": guion.get("volumen_musica", 0.35),
            "inicio_musica": guion.get("inicio_musica", 0.0),
            "fin_musica": guion.get("fin_musica", 0.0),
            "velocidad_musica": guion.get("velocidad_musica", 1.0),
        },
        "diagnostico_audio_ffmpeg": diagnostico_audio,
        "estilo_texto_actual": guion.get("estilo_texto", {}),
        "canciones_disponibles": datos_proyecto.get("canciones_disponibles", []),
        "escenas": resumen_escenas,
    }

    user_payload = (
        f"ESTADO ACTUAL DEL PROYECTO:\n{json.dumps(contexto_proyecto, ensure_ascii=False, indent=2)}\n\n"
        f"INSTRUCCIÓN DEL USUARIO:\n{instruccion_limpia}"
    )
    sys_prompt = _construir_system_prompt()

    if proveedor == "gemini":
        plan, modelo = _llamar_gemini(api_key, modelo, sys_prompt, user_payload, miniaturas)
    elif proveedor == "openai":
        plan = _llamar_openai_compatible(
            "https://api.openai.com/v1/chat/completions",
            "OpenAI",
            api_key,
            modelo,
            sys_prompt,
            user_payload,
            miniaturas,
            soporta_vision=True,
        )
    else:
        plan = _llamar_openai_compatible(
            "https://api.groq.com/openai/v1/chat/completions",
            "Groq",
            api_key,
            modelo,
            sys_prompt,
            user_payload,
            [],
            soporta_vision=False,
        )

    ajustes_ui = _aplicar_plan_al_guion(guion, plan)

    ruta_guion.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta_guion, "w", encoding="utf-8") as f:
        json.dump(guion, f, indent=2, ensure_ascii=False)

    return {
        "ok": True,
        "resumen": str(plan.get("resumen") or "Cambios aplicados al proyecto con éxito."),
        "iniciar_render": bool(plan.get("iniciar_render", False)),
        "ajustes_ui": ajustes_ui,
        "miniaturas_analizadas": len(miniaturas),
        "proveedor": proveedor,
        "modelo": modelo,
    }
