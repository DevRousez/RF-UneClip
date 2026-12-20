// =============================================================================
// FRONTEND INTERACTIVO - EDITOR DE VIDEOS INFANTILES (Shorts & TikTok)
// =============================================================================

let canalActual = "";
let proyectoActual = "";
let datosProyecto = null;
let escenaSeleccionadaIdx = 0;
let indiceEscenaParaSubir = -1;
let indiceAudioParaSubir = -1;
let intervaloPollingRender = null;

// Elementos del DOM
const selectCanal = document.getElementById("selectCanal");
const selectProyecto = document.getElementById("selectProyecto");
const btnNuevoProyecto = document.getElementById("btnNuevoProyecto");
const btnGuardarGuion = document.getElementById("btnGuardarGuion");
const btnAgregarEscena = document.getElementById("btnAgregarEscena");
const btnAutoEfectosImagenes = document.getElementById("btnAutoEfectosImagenes");
const btnComenzarEdicion = document.getElementById("btnComenzarEdicion");

const EFECTOS_CAMARA_CATALOGO = [
  { id: "zoom_in", label: "🔍 Zoom adentro", corto: "🔍 Zoom+" },
  { id: "zoom_out", label: "🔎 Zoom afuera", corto: "🔎 Zoom-" },
  { id: "zoom_in_fast", label: "⚡ Zoom rápido", corto: "⚡ Zoom++" },
  { id: "pan_right", label: "➡️ Paneo derecha", corto: "➡️ Pan→" },
  { id: "pan_left", label: "⬅️ Paneo izquierda", corto: "⬅️ Pan←" },
  { id: "pan_up", label: "⬆️ Paneo arriba", corto: "⬆️ Pan↑" },
  { id: "pan_down", label: "⬇️ Paneo abajo", corto: "⬇️ Pan↓" },
  { id: "zoom_in_left", label: "↖️ Zoom + Izquierda", corto: "↖️ Zoom↖" },
  { id: "zoom_in_right", label: "↗️ Zoom + Derecha", corto: "↗️ Zoom↗" },
  { id: "zoom_in_up", label: "⏫ Zoom + Subir", corto: "⏫ Zoom↑" },
  { id: "zoom_in_down", label: "⏬ Zoom + Bajar", corto: "⏬ Zoom↓" },
  { id: "diag_right", label: "↘️ Diagonal Der. + Zoom", corto: "↘️ Diag↘" },
  { id: "diag_left", label: "↙️ Diagonal Izq. + Alejar", corto: "↙️ Diag↙" }
];
const contenedorEscenas = document.getElementById("contenedorEscenas");
const selectFormato = document.getElementById("selectFormato");
const selectEncuadre = document.getElementById("selectEncuadre");
const selectVelocidadVideo = document.getElementById("selectVelocidadVideo");
const previewMockup = document.getElementById("previewMockup");
const pantallaPreview = document.getElementById("pantallaPreview");
const formatoEspecificaciones = document.getElementById("formatoEspecificaciones");
const compiladorFormato = document.getElementById("compiladorFormato");
const selectVoz = document.getElementById("selectVoz");
const selectVolumenVideo = document.getElementById("selectVolumenVideo");
const selectVolumenVoz = document.getElementById("selectVolumenVoz");
const checkSinVoz = document.getElementById("checkSinVoz");
const checkSinTexto = document.getElementById("checkSinTexto");
const selectMusicaCanal = document.getElementById("selectMusicaCanal");
const btnAdjuntarMusica = document.getElementById("btnAdjuntarMusica");
const textoMusicaFondo = document.getElementById("textoMusicaFondo");
const btnQuitarMusica = document.getElementById("btnQuitarMusica");
const selectVolumenMusica = document.getElementById("selectVolumenMusica");
const btnRecortarMusica = document.getElementById("btnRecortarMusica");
const textoRecorteMusica = document.getElementById("textoRecorteMusica");
const modalRecortarMusica = document.getElementById("modalRecortarMusica");
const tituloModalRecorteMusica = document.getElementById("tituloModalRecorteMusica");
const subtituloModalRecorteMusica = document.getElementById("subtituloModalRecorteMusica");
const barraOrigenMusicaEscena = document.getElementById("barraOrigenMusicaEscena");
const btnSubirMusicaEscenaModal = document.getElementById("btnSubirMusicaEscenaModal");
const selectCancionExistenteEscena = document.getElementById("selectCancionExistenteEscena");
const btnQuitarMusicaEscenaModal = document.getElementById("btnQuitarMusicaEscenaModal");
const cajaReproductorRecorte = document.getElementById("cajaReproductorRecorte");
const trimMusicaNombre = document.getElementById("trimMusicaNombre");
const trimPosicionActual = document.getElementById("trimPosicionActual");
const audioRecortePreview = document.getElementById("audioRecortePreview");
const btnMarcarPuntoMusica = document.getElementById("btnMarcarPuntoMusica");
const trimPuntoBtnTexto = document.getElementById("trimPuntoBtnTexto");
const btnMarcarFinMusica = document.getElementById("btnMarcarFinMusica");
const trimFinBtnTexto = document.getElementById("trimFinBtnTexto");
const trimResumenTramo = document.getElementById("trimResumenTramo");
const btnProbarDesdeInicio = document.getElementById("btnProbarDesdeInicio");
const inputInicioMusica = document.getElementById("inputInicioMusica");
const inputFinMusica = document.getElementById("inputFinMusica");
const btnResetFinMusica = document.getElementById("btnResetFinMusica");
const grupoAjustarEscenaMusica = document.getElementById("grupoAjustarEscenaMusica");
const checkAjustarEscenaMusica = document.getElementById("checkAjustarEscenaMusica");
const hintAjustarEscenaMusica = document.getElementById("hintAjustarEscenaMusica");
const selectVelocidadMusica = document.getElementById("selectVelocidadMusica");
const grupoVelocidadVideoModal = document.getElementById("grupoVelocidadVideoModal");
const selectVelocidadVideoModal = document.getElementById("selectVelocidadVideoModal");
const grupoVolumenMusicaEscena = document.getElementById("grupoVolumenMusicaEscena");
const selectVolumenMusicaEscena = document.getElementById("selectVolumenMusicaEscena");
const btnResetInicioMusica = document.getElementById("btnResetInicioMusica");
const btnCerrarModalRecorte = document.getElementById("btnCerrarModalRecorte");
const btnGuardarYSiguienteEscena = document.getElementById("btnGuardarYSiguienteEscena");
const numSiguienteEscenaModal = document.getElementById("numSiguienteEscenaModal");
const btnAplicarRecorteMusica = document.getElementById("btnAplicarRecorteMusica");
const btnAplicarYProbarVideo = document.getElementById("btnAplicarYProbarVideo");
const textoBtnProbarModalRecorte = document.getElementById("textoBtnProbarModalRecorte");
const inputArchivoMusica = document.getElementById("inputArchivoMusica");
const inputArchivoMusicaEscena = document.getElementById("inputArchivoMusicaEscena");
const musicaPreview = document.getElementById("musicaPreview");
const musicaEscenaPreview = document.getElementById("musicaEscenaPreview");

let modoModalMusica = "global"; // "global" | "escena"
let indiceEscenaModalMusica = -1;
let cancionTempModalEscena = "";
let probandoTramoModal = false;
let finMusicaEscenaActiva = 0;
let finMusicaGlobalActiva = 0;
const selectTransicion = document.getElementById("selectTransicion");
const selectDuracionTransicion = document.getElementById("selectDuracionTransicion");
const inputDuracionTransicion = document.getElementById("inputDuracionTransicion");
const compiladorTransicion = document.getElementById("compiladorTransicion");
const compiladorDuracionTransicion = document.getElementById("compiladorDuracionTransicion");
const videoPreview = document.getElementById("videoPreview");
const imagePreview = document.getElementById("imagePreview");
const screenPlaceholder = document.getElementById("screenPlaceholder");
const screenOverlayText = document.getElementById("screenOverlayText");
const btnToggleEstiloTexto = document.getElementById("btnToggleEstiloTexto");
const modalEstiloTexto = document.getElementById("modalEstiloTexto");
const btnCerrarModalEstiloTexto = document.getElementById("btnCerrarModalEstiloTexto");
const previewTextoModal = document.getElementById("previewTextoModal");
const selectFuenteTexto = document.getElementById("selectFuenteTexto");
const inputColorTexto = document.getElementById("inputColorTexto");
const btnNegritaTexto = document.getElementById("btnNegritaTexto");
const checkBordeTexto = document.getElementById("checkBordeTexto");
const checkFondoTexto = document.getElementById("checkFondoTexto");
const inputColorFondoTexto = document.getElementById("inputColorFondoTexto");
const selectOpacidadFondoTexto = document.getElementById("selectOpacidadFondoTexto");
const selectTamanoTexto = document.getElementById("selectTamanoTexto");
const selectPosicionTexto = document.getElementById("selectPosicionTexto");
const btnPlayPauseVideo = document.getElementById("btnPlayPauseVideo");
const iconoPlayPause = document.getElementById("iconoPlayPause");
const textoPlayPause = document.getElementById("textoPlayPause");
const btnReiniciarVideo = document.getElementById("btnReiniciarVideo");
const btnReproducirTodo = document.getElementById("btnReproducirTodo");
const textoReproducirTodo = document.getElementById("textoReproducirTodo");
const audioPreview = document.getElementById("audioPreview");
const btnMuteVideo = document.getElementById("btnMuteVideo");
const playerTimeDisplay = document.getElementById("playerTimeDisplay");
const overlayPlayButton = document.getElementById("overlayPlayButton");

let modoSecuenciaCompleta = false;
let indiceSecuenciaActual = 0;
let listaEscenasSecuencia = [];
let timerImagenPreview = null;
let inicioImagenMs = 0;
let duracionImagenActual = 5.0;
let transcurridoImagenSeg = 0;
let imagenReproduciendo = false;
let callbackFinImagen = null;
const inputArchivoEscena = document.getElementById("inputArchivoEscena");
const inputArchivoAudio = document.getElementById("inputArchivoAudio");
const pistaVideo = document.getElementById("pistaVideo");
const pistaAudio = document.getElementById("pistaAudio");
const pistaTexto = document.getElementById("pistaTexto");
const pistaMusica = document.getElementById("pistaMusica");
const duracionEstimada = document.getElementById("duracionEstimada");
const toastContainer = document.getElementById("toastContainer");

function obtenerDuracionTransicion() {
  if (!selectDuracionTransicion) return 0.5;
  if (selectDuracionTransicion.value === "custom") {
    const val = parseFloat(inputDuracionTransicion ? inputDuracionTransicion.value : "0.5");
    return isNaN(val) || val <= 0 ? 0.5 : val;
  }
  return parseFloat(selectDuracionTransicion.value) || 0.5;
}

// =============================================================================
// NOTIFICACIONES FLOTANTES (No bloqueantes)
// =============================================================================

function mostrarNotificacion(mensaje, tipo = "exito") {
  if (!toastContainer) return;
  const toast = document.createElement("div");
  toast.className = `toast toast-${tipo}`;

  let icono = "✓";
  if (tipo === "error") icono = "❌";
  else if (tipo === "info") icono = "ℹ️";

  toast.innerHTML = `<span>${icono}</span> <span>${mensaje}</span>`;
  toastContainer.appendChild(toast);

  setTimeout(() => {
    if (toast.parentNode) {
      toast.parentNode.removeChild(toast);
    }
  }, 2800);
}

// Modales
const modalNuevoProyecto = document.getElementById("modalNuevoProyecto");
const btnConfirmarNuevoProyecto = document.getElementById("btnConfirmarNuevoProyecto");
const btnCancelarNuevoProyecto = document.getElementById("btnCancelarNuevoProyecto");
const nuevoCanalNombre = document.getElementById("nuevoCanalNombre");
const nuevoNumeroVideo = document.getElementById("nuevoNumeroVideo");
const nuevoNombreCorto = document.getElementById("nuevoNombreCorto");
const nuevaFechaPub = document.getElementById("nuevaFechaPub");
const previewNombreCarpeta = document.getElementById("previewNombreCarpeta");

const overlayRender = document.getElementById("overlayRender");
const renderProgressBar = document.getElementById("renderProgressBar");
const renderEstado = document.getElementById("renderEstado");
const renderLogOutput = document.getElementById("renderLogOutput");
const renderRutaSalida = document.getElementById("renderRutaSalida");
const renderAcciones = document.getElementById("renderAcciones");
const btnCerrarRender = document.getElementById("btnCerrarRender");
const btnDescargarVideoFinal = document.getElementById("btnDescargarVideoFinal");
const btnAbrirCarpetaSalida = document.getElementById("btnAbrirCarpetaSalida");

// Modal Compilador
const btnAbrirCompilador = document.getElementById("btnAbrirCompilador");
const modalCompilador = document.getElementById("modalCompilador");
const btnCerrarCompilador = document.getElementById("btnCerrarCompilador");
const btnEjecutarCompilacion = document.getElementById("btnEjecutarCompilacion");

// Marca de agua por canal
const btnConfigurarMarcaAgua = document.getElementById("btnConfigurarMarcaAgua");
const textoMarcaPersonalBtn = document.getElementById("textoMarcaPersonalBtn");
const watermarkPreview = document.getElementById("watermarkPreview");
const modalMarcaAgua = document.getElementById("modalMarcaAgua");
const wmCanalTitulo = document.getElementById("wmCanalTitulo");
const wmPreviewImg = document.getElementById("wmPreviewImg");
const wmPreviewEmpty = document.getElementById("wmPreviewEmpty");
const btnSubirLogoCanal = document.getElementById("btnSubirLogoCanal");
const btnQuitarLogoCanal = document.getElementById("btnQuitarLogoCanal");
const wmActivaDefecto = document.getElementById("wmActivaDefecto");
const wmPosicion = document.getElementById("wmPosicion");
const wmTamano = document.getElementById("wmTamano");
const wmOpacidad = document.getElementById("wmOpacidad");
const btnCerrarModalWm = document.getElementById("btnCerrarModalWm");
const btnGuardarConfigWm = document.getElementById("btnGuardarConfigWm");
const inputArchivoMarcaAgua = document.getElementById("inputArchivoMarcaAgua");

let marcaAguaCanalActual = null;


// =============================================================================
// 1. INICIALIZACIÓN Y CARGA DE DATOS
// =============================================================================

async function inicializar() {
  await cargarCanales();
  configurarEventos();
}

function actualizarUIMarcaAgua() {
  const wm = marcaAguaCanalActual;
  const tieneLogo = Boolean(wm && wm.existe && wm.url);
  const activa = tieneLogo && Boolean(wm.activa);

  if (btnConfigurarMarcaAgua) {
    btnConfigurarMarcaAgua.classList.toggle("wm-configured", activa);
    btnConfigurarMarcaAgua.title = tieneLogo
      ? `Marca Personal del canal '${canalActual}': ${wm.archivo} (${wm.activa ? 'Activa por defecto' : 'Desactivada'})`
      : `Configurar Marca Personal / logo predeterminado para '${canalActual}'`;
  }
  if (textoMarcaPersonalBtn) {
    textoMarcaPersonalBtn.textContent = activa ? "Marca Personal ✓" : "Marca Personal";
  }

  if (watermarkPreview) {
    if (activa) {
      if (watermarkPreview.getAttribute("data-src") !== wm.url) {
        watermarkPreview.setAttribute("data-src", wm.url);
        watermarkPreview.src = wm.url;
      }
      watermarkPreview.style.display = "block";
      watermarkPreview.style.width = `${wm.tamano || 14}%`;
      watermarkPreview.style.opacity = String(wm.opacidad !== undefined ? wm.opacidad : 0.8);

      const pos = wm.posicion || "abajo_der";
      watermarkPreview.style.top = pos.startsWith("arriba") ? "3.5%" : "auto";
      watermarkPreview.style.bottom = pos.startsWith("abajo") ? "3.5%" : "auto";
      watermarkPreview.style.left = pos.endsWith("izq") ? "3.5%" : "auto";
      watermarkPreview.style.right = pos.endsWith("der") ? "3.5%" : "auto";
    } else {
      watermarkPreview.style.display = "none";
    }
  }
}

function pintarModalMarcaAgua() {
  const wm = marcaAguaCanalActual || { existe: false, activa: false, posicion: "abajo_der", tamano: 14, opacidad: 0.8 };
  if (wmCanalTitulo) wmCanalTitulo.textContent = canalActual || "(sin canal)";
  if (wmPreviewImg && wmPreviewEmpty) {
    if (wm.existe && wm.url) {
      wmPreviewImg.src = wm.url;
      wmPreviewImg.style.display = "block";
      wmPreviewEmpty.style.display = "none";
    } else {
      wmPreviewImg.style.display = "none";
      wmPreviewEmpty.style.display = "block";
    }
  }
  if (btnQuitarLogoCanal) btnQuitarLogoCanal.style.display = wm.existe ? "inline-flex" : "none";
  if (wmActivaDefecto) wmActivaDefecto.checked = Boolean(wm.activa);
  if (wmPosicion) wmPosicion.value = wm.posicion || "abajo_der";
  if (wmTamano) wmTamano.value = String(wm.tamano || 14);
  if (wmOpacidad) {
    const opt = Array.from(wmOpacidad.options).find(o => parseFloat(o.value) === parseFloat(wm.opacidad !== undefined ? wm.opacidad : 0.8));
    if (opt) wmOpacidad.value = opt.value;
  }
}

async function cargarCanales(canalPreferido = null, proyectoPreferido = null) {
  try {
    const res = await fetch("/api/canales");
    const data = await res.json();

    selectCanal.innerHTML = "";
    if (!data.canales || data.canales.length === 0) {
      selectCanal.innerHTML = "<option value=''>Sin canales</option>";
      selectProyecto.innerHTML = "<option value=''>Sin proyectos</option>";
      marcaAguaCanalActual = null;
      actualizarUIMarcaAgua(true);
      return;
    }

    data.canales.forEach(c => {
      const opt = document.createElement("option");
      opt.value = c.nombre;
      opt.textContent = c.nombre;
      selectCanal.appendChild(opt);
    });

    const objetivo = canalPreferido || canalActual;
    const canalObj = data.canales.find(c => c.nombre === objetivo) || data.canales[0];

    canalActual = canalObj.nombre;
    selectCanal.value = canalObj.nombre;
    marcaAguaCanalActual = canalObj.marca_agua || null;
    actualizarUIMarcaAgua(true);

    actualizarSelectorProyectos(canalObj.proyectos, proyectoPreferido);
  } catch (err) {
    console.error("Error al cargar canales:", err);
  }
}

function actualizarSelectorProyectos(proyectos, proyectoPreferido = null) {
  selectProyecto.innerHTML = "";
  if (!proyectos || proyectos.length === 0) {
    selectProyecto.innerHTML = "<option value=''>Sin proyectos</option>";
    proyectoActual = "";
    limpiarVista();
    return;
  }

  proyectos.forEach(p => {
    const opt = document.createElement("option");
    opt.value = p;
    opt.textContent = p;
    selectProyecto.appendChild(opt);
  });

  if (proyectoPreferido && proyectos.includes(proyectoPreferido)) {
    proyectoActual = proyectoPreferido;
  } else {
    proyectoActual = proyectos[0];
  }
  selectProyecto.value = proyectoActual;
  cargarProyecto(canalActual, proyectoActual);
}

async function cargarProyecto(canal, proyecto) {
  if (!canal || !proyecto) return;
  detenerReproduccionSecuencia(false);
  try {
    const res = await fetch(`/api/proyecto?canal=${encodeURIComponent(canal)}&proyecto=${encodeURIComponent(proyecto)}`);
    const data = await res.json();
    if (data.error) {
      mostrarNotificacion("Error: " + data.error, "error");
      return;
    }
    datosProyecto = data;
    renderizarProyecto();
  } catch (err) {
    console.error("Error al cargar proyecto:", err);
  }
}

function limpiarVista() {
  detenerReproduccionSecuencia(false);
  contenedorEscenas.innerHTML = "<p style='color: var(--text-dim); padding: 20px;'>Crea un proyecto o selecciona uno para comenzar.</p>";
  pistaVideo.innerHTML = "";
  pistaAudio.innerHTML = "";
  pistaTexto.innerHTML = "";
  if (pistaMusica) pistaMusica.innerHTML = "";
  screenOverlayText.textContent = "";
  actualizarUIMusica();
}

function obtenerInicioMusica() {
  const val = datosProyecto?.guion?.inicio_musica;
  const num = parseFloat(val);
  if (isNaN(num) || num < 0) return 0;
  return Math.round(num * 10) / 10;
}

function obtenerFinMusica() {
  const val = datosProyecto?.guion?.fin_musica;
  const num = parseFloat(val);
  if (isNaN(num) || num <= 0) return 0;
  return Math.round(num * 10) / 10;
}

function obtenerVelocidadMusica() {
  const raw = datosProyecto?.guion?.velocidad_musica ?? (selectVelocidadMusica ? selectVelocidadMusica.value : 1.0);
  const num = parseFloat(raw);
  if (isNaN(num) || num < 0.5 || num > 2.0) return 1.0;
  return Math.round(num * 100) / 100;
}

function obtenerVelocidadVideo() {
  const raw = selectVelocidadVideo ? selectVelocidadVideo.value : (datosProyecto?.guion?.velocidad_video ?? 1.0);
  const num = parseFloat(raw);
  if (isNaN(num) || num < 0.5 || num > 2.0) return 1.0;
  return Math.round(num * 100) / 100;
}

function aplicarPitchSeguro(mediaEl, rate) {
  if (!mediaEl) return;
  try {
    if ("preservesPitch" in mediaEl) mediaEl.preservesPitch = true;
    if ("mozPreservesPitch" in mediaEl) mediaEl.mozPreservesPitch = true;
    if ("webkitPreservesPitch" in mediaEl) mediaEl.webkitPreservesPitch = true;
    mediaEl.playbackRate = rate;
  } catch (e) {}
}

function formatearTiempoDecimas(segundos) {
  if (isNaN(segundos) || segundos < 0) return "00:00.0";
  const m = Math.floor(segundos / 60);
  const s = Math.floor(segundos % 60);
  const dec = Math.floor((segundos - Math.floor(segundos)) * 10);
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}.${dec}`;
}

function reproducirMusicaDesde(musicaUrl, inicioSeg, volMus, muted, velMus = 1.0, finSeg = 0) {
  if (!musicaPreview) return;
  const inicio = Math.max(0, Number(inicioSeg) || 0);
  const fin = Math.max(0, Number(finSeg) || 0);
  const vel = Math.max(0.5, Math.min(2.0, Number(velMus) || 1.0));
  finMusicaGlobalActiva = (fin > inicio + 0.05) ? fin : 0;
  musicaPreview.loop = (finMusicaGlobalActiva <= 0);
  musicaPreview.volume = Math.min(1, Math.max(0, volMus));
  musicaPreview.muted = Boolean(muted);
  aplicarPitchSeguro(musicaPreview, vel);

  const arrancar = () => {
    const dur = isFinite(musicaPreview.duration) ? musicaPreview.duration : 0;
    const tSeguro = (dur > 0.5 && inicio >= dur) ? Math.max(0, dur - 0.5) : inicio;
    aplicarPitchSeguro(musicaPreview, vel);
    try {
      musicaPreview.currentTime = tSeguro;
    } catch (e) {}
    musicaPreview.play().catch(e => console.warn("Música diferida:", e));
  };

  if (musicaPreview.getAttribute("data-src") === musicaUrl && musicaPreview.readyState >= 1) {
    arrancar();
  } else {
    musicaPreview.setAttribute("data-src", musicaUrl);
    musicaPreview.src = musicaUrl;
    musicaPreview.addEventListener("loadedmetadata", arrancar, { once: true });
    musicaPreview.load();
  }
}

function actualizarUIMusica() {
  const musica = datosProyecto ? datosProyecto.musica_fondo : null;
  const durM = datosProyecto ? (datosProyecto.duracion_musica || 0) : 0;
  const nombreCarpetaMus = datosProyecto?.carpeta_musica_canal || "musica de fondo";
  const listaCanciones = datosProyecto?.canciones_disponibles || [];
  const inicioM = obtenerInicioMusica();
  const finM = obtenerFinMusica();
  const velM = obtenerVelocidadMusica();
  const hayFin = finM > inicioM + 0.05;
  const hayAjuste = inicioM > 0 || hayFin || Math.abs(velM - 1.0) > 0.001;

  if (selectMusicaCanal) {
    const etqVacia = listaCanciones.length > 0
      ? `-- Elegir música (${listaCanciones.length}) --`
      : "-- Sin canción --";
    selectMusicaCanal.innerHTML = `<option value="">${etqVacia}</option>`;
    const agregadas = new Set();

    listaCanciones.forEach(c => {
      if (!c || !c.nombre || agregadas.has(c.nombre.toLowerCase())) return;
      agregadas.add(c.nombre.toLowerCase());
      const opt = document.createElement("option");
      opt.value = c.nombre;
      const dTxt = c.duracion > 0 ? ` (${formatearTiempo(c.duracion)})` : "";
      opt.textContent = `🎵 ${c.nombre}${dTxt}`;
      selectMusicaCanal.appendChild(opt);
    });

    if (musica && !agregadas.has(musica.toLowerCase())) {
      const opt = document.createElement("option");
      opt.value = musica;
      const dTxt = durM > 0 ? ` (${formatearTiempo(durM)})` : "";
      opt.textContent = `🎵 ${musica}${dTxt}`;
      selectMusicaCanal.appendChild(opt);
    }

    selectMusicaCanal.value = musica || "";
    selectMusicaCanal.title = musica
      ? `Canción seleccionada: ${musica} (Carpeta del canal: '${nombreCarpetaMus}')`
      : `Elegir una canción de la carpeta '${nombreCarpetaMus}' de este canal`;
  }

  if (btnAdjuntarMusica && textoMusicaFondo) {
    textoMusicaFondo.textContent = "Importar";
    btnAdjuntarMusica.classList.remove("has-music");
    btnAdjuntarMusica.title = `Importar un nuevo audio desde tu PC y guardarlo en '${nombreCarpetaMus}' (${canalActual || "canal actual"})`;
  }
  if (btnQuitarMusica) {
    btnQuitarMusica.style.display = musica ? "inline-flex" : "none";
  }
  if (btnRecortarMusica) {
    btnRecortarMusica.style.display = musica ? "inline-flex" : "none";
    btnRecortarMusica.classList.toggle("has-trim", Boolean(musica && hayAjuste));
    if (textoRecorteMusica) {
      const partes = [];
      if (hayFin) partes.push(`${inicioM.toFixed(1)}s→${finM.toFixed(1)}s`);
      else if (inicioM > 0) partes.push(`${inicioM.toFixed(1)}s`);
      if (Math.abs(velM - 1.0) > 0.001) partes.push(`${velM.toFixed(2).replace(/0$/, "")}x`);
      textoRecorteMusica.textContent = partes.length ? partes.join(" • ") : "Sincronizar";
    }
  }
}

function obtenerUrlMusicaArchivo(nombreArchivo) {
  if (!nombreArchivo || !canalActual || !proyectoActual) return "";
  return `/media/${encodeURIComponent(canalActual)}/${encodeURIComponent(proyectoActual)}/${encodeURIComponent(nombreArchivo)}`;
}

function detenerMusicaEscena() {
  finMusicaEscenaActiva = 0;
  if (!musicaEscenaPreview) return;
  musicaEscenaPreview.pause();
  musicaEscenaPreview.removeAttribute("src");
  musicaEscenaPreview.removeAttribute("data-src");
}

function reproducirMusicaEscenaActual(escena) {
  if (!musicaEscenaPreview) return;
  if (!escena || !escena.musica) {
    detenerMusicaEscena();
    return;
  }
  const volE = escena.volumen_musica !== undefined && escena.volumen_musica !== null ? parseFloat(escena.volumen_musica) : 0.85;
  if (isNaN(volE) || volE <= 0) {
    detenerMusicaEscena();
    return;
  }
  const iniE = Math.max(0, parseFloat(escena.inicio_musica || 0) || 0);
  const finE = Math.max(0, parseFloat(escena.fin_musica || 0) || 0);
  const velE = Math.max(0.5, Math.min(2.0, parseFloat(escena.velocidad_musica || 1.0) || 1.0));
  const url = obtenerUrlMusicaArchivo(escena.musica);
  const muted = videoPreview ? videoPreview.muted : false;

  finMusicaEscenaActiva = (finE > iniE + 0.05) ? finE : 0;
  musicaEscenaPreview.loop = (finMusicaEscenaActiva <= 0);
  musicaEscenaPreview.volume = Math.min(1, Math.max(0, volE));
  musicaEscenaPreview.muted = Boolean(muted);
  aplicarPitchSeguro(musicaEscenaPreview, velE);

  const arrancar = () => {
    const dur = isFinite(musicaEscenaPreview.duration) ? musicaEscenaPreview.duration : 0;
    const tSeguro = (dur > 0.5 && iniE >= dur) ? Math.max(0, dur - 0.5) : iniE;
    aplicarPitchSeguro(musicaEscenaPreview, velE);
    try {
      musicaEscenaPreview.currentTime = tSeguro;
    } catch (e) {}
    musicaEscenaPreview.play().catch(e => console.warn("Música escena diferida:", e));
  };

  if (musicaEscenaPreview.getAttribute("data-src") === url && musicaEscenaPreview.readyState >= 1) {
    arrancar();
  } else {
    musicaEscenaPreview.setAttribute("data-src", url);
    musicaEscenaPreview.src = url;
    musicaEscenaPreview.addEventListener("loadedmetadata", arrancar, { once: true });
    musicaEscenaPreview.load();
  }
}

function poblarSelectCancionesProyecto(seleccionada = "") {
  if (!selectCancionExistenteEscena) return;
  const nombreCarp = datosProyecto?.carpeta_musica_canal || "carpeta del canal";
  selectCancionExistenteEscena.innerHTML = `<option value="">-- Elegir de '${nombreCarp}' --</option>`;
  const lista = datosProyecto?.canciones_disponibles || [];
  const nombresAgregados = new Set();

  lista.forEach(c => {
    if (!c || !c.nombre || nombresAgregados.has(c.nombre.toLowerCase())) return;
    nombresAgregados.add(c.nombre.toLowerCase());
    const opt = document.createElement("option");
    opt.value = c.nombre;
    const durTxt = c.duracion > 0 ? ` (${formatearTiempo(c.duracion)})` : "";
    opt.textContent = `🎵 ${c.nombre}${durTxt}`;
    selectCancionExistenteEscena.appendChild(opt);
  });

  if (datosProyecto?.musica_fondo && !nombresAgregados.has(datosProyecto.musica_fondo.toLowerCase())) {
    const opt = document.createElement("option");
    opt.value = datosProyecto.musica_fondo;
    opt.textContent = `🎵 ${datosProyecto.musica_fondo}`;
    selectCancionExistenteEscena.appendChild(opt);
    nombresAgregados.add(datosProyecto.musica_fondo.toLowerCase());
  }

  if (seleccionada && !nombresAgregados.has(seleccionada.toLowerCase())) {
    const opt = document.createElement("option");
    opt.value = seleccionada;
    opt.textContent = `🎵 ${seleccionada}`;
    selectCancionExistenteEscena.appendChild(opt);
  }
  selectCancionExistenteEscena.value = seleccionada || "";
}

function cargarAudioEnModalRecorte(nombreArchivo, inicioSeg, velM, durConocida = 0) {
  if (!audioRecortePreview) return;
  if (!nombreArchivo) {
    audioRecortePreview.pause();
    audioRecortePreview.removeAttribute("src");
    audioRecortePreview.removeAttribute("data-src");
    if (trimMusicaNombre) trimMusicaNombre.textContent = "🎵 Sin canción seleccionada (sube un MP3 o elige una arriba)";
    if (trimPosicionActual) trimPosicionActual.textContent = "Posición: 00:00.0";
    if (trimPuntoBtnTexto) trimPuntoBtnTexto.textContent = "0.0s";
    return;
  }
  const durTxt = durConocida > 0 ? ` (${formatearTiempo(durConocida)})` : "";
  if (trimMusicaNombre) trimMusicaNombre.textContent = `🎵 ${nombreArchivo}${durTxt}`;
  if (inputInicioMusica) {
    if (durConocida > 1) inputInicioMusica.max = String(Math.max(0, Math.floor((durConocida - 0.5) * 10) / 10));
    else inputInicioMusica.removeAttribute("max");
  }
  if (trimPosicionActual) trimPosicionActual.textContent = `Posición: ${formatearTiempoDecimas(inicioSeg)}`;
  if (trimPuntoBtnTexto) trimPuntoBtnTexto.textContent = `${inicioSeg.toFixed(1)}s`;

  const url = obtenerUrlMusicaArchivo(nombreArchivo);
  if (audioRecortePreview.getAttribute("data-src") !== url) {
    audioRecortePreview.setAttribute("data-src", url);
    audioRecortePreview.src = url;
    audioRecortePreview.addEventListener("loadedmetadata", () => {
      aplicarPitchSeguro(audioRecortePreview, velM);
      try { audioRecortePreview.currentTime = inicioSeg; } catch (e) {}
    }, { once: true });
    audioRecortePreview.load();
  } else {
    aplicarPitchSeguro(audioRecortePreview, velM);
    try { audioRecortePreview.currentTime = inicioSeg; } catch (e) {}
  }
}

function actualizarResumenTramoModal() {
  const ini = Math.max(0, parseFloat(inputInicioMusica ? inputInicioMusica.value : "0") || 0);
  const fin = Math.max(0, parseFloat(inputFinMusica ? inputFinMusica.value : "0") || 0);
  const vel = selectVelocidadMusica ? (parseFloat(selectVelocidadMusica.value) || 1.0) : 1.0;
  const tieneFin = fin > ini + 0.05;

  if (trimResumenTramo) {
    if (tieneFin) {
      const durReal = (fin - ini) / vel;
      const extraVel = Math.abs(vel - 1.0) > 0.001 ? ` (a ${vel}x = ${durReal.toFixed(1)}s)` : "";
      trimResumenTramo.textContent = `✂️ Tramo recortado: ${formatearTiempoDecimas(ini)} → ${formatearTiempoDecimas(fin)} (${(fin - ini).toFixed(1)}s)${extraVel}`;
      trimResumenTramo.style.color = "#fde68a";
    } else if (ini > 0) {
      trimResumenTramo.textContent = `✂️ Arranca en ${formatearTiempoDecimas(ini)} hasta el final de la escena (pon un Fin para cortar antes)`;
      trimResumenTramo.style.color = "#c4b5fd";
    } else {
      trimResumenTramo.textContent = `🎵 Desde 00:00.0 hasta el final (marca Inicio y Fin para cortar un tramo exacto)`;
      trimResumenTramo.style.color = "#94a3b8";
    }
  }

  if (modoModalMusica === "escena") {
    const escenas = datosProyecto?.guion?.escenas || [];
    const esc = escenas[indiceEscenaModalMusica];
    const durEscOrig = esc ? ((datosProyecto?.duraciones_video?.[esc.video] || 10) / obtenerVelocidadVideo()) : 10;
    if (hintAjustarEscenaMusica) {
      if (tieneFin) {
        const durTramo = (fin - ini) / vel;
        hintAjustarEscenaMusica.textContent = `(escena ${durEscOrig.toFixed(1)}s → ${durTramo.toFixed(1)}s)`;
      } else {
        hintAjustarEscenaMusica.textContent = "(define un segundo de Fin arriba para activar)";
      }
    }
    if (btnGuardarYSiguienteEscena) {
      const haySiguiente = (indiceEscenaModalMusica >= 0 && indiceEscenaModalMusica + 1 < escenas.length);
      btnGuardarYSiguienteEscena.style.display = (haySiguiente && tieneFin) ? "inline-flex" : "none";
      if (numSiguienteEscenaModal && haySiguiente) {
        numSiguienteEscenaModal.textContent = String(indiceEscenaModalMusica + 2);
      }
    }
  } else {
    if (btnGuardarYSiguienteEscena) btnGuardarYSiguienteEscena.style.display = "none";
  }
}

function abrirModalRecortarMusica() {
  if (!modalRecortarMusica || !datosProyecto || !datosProyecto.musica_fondo) {
    mostrarNotificacion("Primero adjunta una canción MP3 al proyecto.", "info");
    return;
  }
  modoModalMusica = "global";
  indiceEscenaModalMusica = -1;
  cancionTempModalEscena = "";
  probandoTramoModal = false;

  const musica = datosProyecto.musica_fondo;
  const durM = datosProyecto.duracion_musica || 0;
  const inicioM = obtenerInicioMusica();
  const finM = obtenerFinMusica();
  const velM = obtenerVelocidadMusica();
  const velV = obtenerVelocidadVideo();

  if (tituloModalRecorteMusica) tituloModalRecorteMusica.textContent = "🎛️ Recortar y Sincronizar Canción General";
  if (subtituloModalRecorteMusica) subtituloModalRecorteMusica.textContent = "Ideal para videos musicales continuos: corta Inicio y Fin del audio y ajusta la velocidad de la canción o de las escenas.";
  if (barraOrigenMusicaEscena) barraOrigenMusicaEscena.style.display = "none";
  if (grupoVelocidadVideoModal) grupoVelocidadVideoModal.style.display = "block";
  if (grupoVolumenMusicaEscena) grupoVolumenMusicaEscena.style.display = "none";
  if (grupoAjustarEscenaMusica) grupoAjustarEscenaMusica.style.display = "none";
  if (btnGuardarYSiguienteEscena) btnGuardarYSiguienteEscena.style.display = "none";
  if (textoBtnProbarModalRecorte) textoBtnProbarModalRecorte.textContent = "🎬 Aplicar y Probar con Video";

  if (inputInicioMusica) inputInicioMusica.value = String(inicioM);
  if (inputFinMusica) inputFinMusica.value = finM > 0 ? String(finM) : "";
  if (selectVelocidadMusica) {
    const optVm = Array.from(selectVelocidadMusica.options).find(o => Math.abs(parseFloat(o.value) - velM) < 0.01);
    selectVelocidadMusica.value = optVm ? optVm.value : "1.0";
  }
  if (selectVelocidadVideoModal) {
    const optVv = Array.from(selectVelocidadVideoModal.options).find(o => Math.abs(parseFloat(o.value) - velV) < 0.01);
    selectVelocidadVideoModal.value = optVv ? optVv.value : "1.0";
  }

  cargarAudioEnModalRecorte(musica, inicioM, velM, durM);
  actualizarResumenTramoModal();
  modalRecortarMusica.style.display = "flex";
}

function abrirModalMusicaEscena(idx, preseleccion = null) {
  if (!modalRecortarMusica || !datosProyecto || !datosProyecto.guion || !datosProyecto.guion.escenas[idx]) return;
  const escena = datosProyecto.guion.escenas[idx];

  modoModalMusica = "escena";
  indiceEscenaModalMusica = idx;
  probandoTramoModal = false;
  cancionTempModalEscena = (preseleccion && preseleccion.musica) ? preseleccion.musica : (escena.musica || "");

  const iniE = (preseleccion && preseleccion.inicio !== undefined) ? preseleccion.inicio : Math.max(0, parseFloat(escena.inicio_musica || 0) || 0);
  const finE = (preseleccion && preseleccion.fin !== undefined) ? preseleccion.fin : Math.max(0, parseFloat(escena.fin_musica || 0) || 0);
  const velE = (preseleccion && preseleccion.velocidad !== undefined) ? preseleccion.velocidad : Math.max(0.5, Math.min(2.0, parseFloat(escena.velocidad_musica || 1.0) || 1.0));
  const defVol = (checkSinVoz && checkSinVoz.checked) ? 1.0 : 0.35;
  const volE = (preseleccion && preseleccion.volumen !== undefined)
    ? preseleccion.volumen
    : ((escena.volumen_musica !== undefined && escena.volumen_musica !== null) ? parseFloat(escena.volumen_musica) : defVol);
  const ajustarE = (preseleccion && preseleccion.ajustar !== undefined) ? Boolean(preseleccion.ajustar) : Boolean(escena.ajustar_escena_a_musica);
  const durE = (datosProyecto.duraciones_musica_escenas && cancionTempModalEscena)
    ? (datosProyecto.duraciones_musica_escenas[cancionTempModalEscena] || 0)
    : 0;

  if (tituloModalRecorteMusica) tituloModalRecorteMusica.textContent = `✂️ Recortar Canción — Escena #${idx + 1}`;
  if (subtituloModalRecorteMusica) subtituloModalRecorteMusica.textContent = "Elige el tramo exacto (Inicio → Fin, ej. 0s a 14s) para esta escena. Luego puedes continuar justo desde ese segundo en la siguiente escena.";
  if (barraOrigenMusicaEscena) barraOrigenMusicaEscena.style.display = "block";
  if (grupoVelocidadVideoModal) grupoVelocidadVideoModal.style.display = "none";
  if (grupoVolumenMusicaEscena) grupoVolumenMusicaEscena.style.display = "block";
  if (grupoAjustarEscenaMusica) grupoAjustarEscenaMusica.style.display = "block";
  if (checkAjustarEscenaMusica) checkAjustarEscenaMusica.checked = ajustarE;
  if (textoBtnProbarModalRecorte) textoBtnProbarModalRecorte.textContent = `▶ Aplicar y Probar Escena #${idx + 1}`;
  if (btnQuitarMusicaEscenaModal) btnQuitarMusicaEscenaModal.style.display = cancionTempModalEscena ? "inline-flex" : "none";

  poblarSelectCancionesProyecto(cancionTempModalEscena);

  if (inputInicioMusica) inputInicioMusica.value = String(iniE);
  if (inputFinMusica) inputFinMusica.value = finE > 0 ? String(finE) : "";
  if (selectVelocidadMusica) {
    const optVm = Array.from(selectVelocidadMusica.options).find(o => Math.abs(parseFloat(o.value) - velE) < 0.01);
    selectVelocidadMusica.value = optVm ? optVm.value : "1.0";
  }
  if (selectVolumenMusicaEscena) {
    const optVol = Array.from(selectVolumenMusicaEscena.options).find(o => Math.abs(parseFloat(o.value) - volE) < 0.05);
    selectVolumenMusicaEscena.value = optVol ? optVol.value : "1.0";
  }

  cargarAudioEnModalRecorte(cancionTempModalEscena, iniE, velE, durE);
  actualizarResumenTramoModal();
  modalRecortarMusica.style.display = "flex";
}

function cerrarModalRecortarMusica() {
  probandoTramoModal = false;
  if (audioRecortePreview) audioRecortePreview.pause();
  if (modalRecortarMusica) modalRecortarMusica.style.display = "none";
}

async function aplicarInicioMusica(probarConVideo = false, abrirSiguiente = false) {
  if (!datosProyecto || !datosProyecto.guion) return;

  if (modoModalMusica === "escena") {
    const idx = indiceEscenaModalMusica;
    const escena = datosProyecto.guion.escenas[idx];
    if (!escena) return;

    const nombreElegido = cancionTempModalEscena || (selectCancionExistenteEscena ? selectCancionExistenteEscena.value : "");
    if (!nombreElegido) {
      mostrarNotificacion("Primero sube un MP3 o selecciona una canción ya cargada arriba.", "info");
      return;
    }

    let valIni = parseFloat(inputInicioMusica ? inputInicioMusica.value : "0");
    if (isNaN(valIni) || valIni < 0) valIni = 0;
    let valFin = parseFloat(inputFinMusica ? inputFinMusica.value : "0");
    if (isNaN(valFin) || valFin < 0) valFin = 0;

    const durM = (datosProyecto.duraciones_musica_escenas && datosProyecto.duraciones_musica_escenas[nombreElegido]) || 0;
    if (durM > 0.5 && valIni >= durM) {
      valIni = Math.max(0, Math.floor((durM - 0.5) * 10) / 10);
    }
    if (durM > 0.5 && valFin > durM) {
      valFin = Math.round(durM * 10) / 10;
    }
    if (valFin > 0 && valFin <= valIni + 0.05) {
      mostrarNotificacion("El segundo de Fin debe ser mayor al segundo de Inicio (o déjalo vacío para automático).", "error");
      return;
    }
    valIni = Math.round(valIni * 10) / 10;
    valFin = valFin > 0 ? Math.round(valFin * 10) / 10 : 0;

    const velM = selectVelocidadMusica ? parseFloat(selectVelocidadMusica.value) || 1.0 : 1.0;
    const volM = selectVolumenMusicaEscena ? parseFloat(selectVolumenMusicaEscena.value) : 1.0;
    const ajustarE = checkAjustarEscenaMusica ? Boolean(checkAjustarEscenaMusica.checked) : false;

    escena.musica = nombreElegido;
    escena.inicio_musica = valIni;
    escena.fin_musica = valFin;
    escena.velocidad_musica = velM;
    escena.volumen_musica = isNaN(volM) ? 1.0 : volM;
    escena.ajustar_escena_a_musica = ajustarE;

    renderizarProyecto();
    await guardarGuion(true);

    const resumen = [`${nombreElegido}`];
    if (valFin > valIni) resumen.push(`${valIni.toFixed(1)}s→${valFin.toFixed(1)}s`);
    else if (valIni > 0) resumen.push(`desde ${valIni.toFixed(1)}s`);
    if (Math.abs(velM - 1.0) > 0.001) resumen.push(`${velM}x`);
    mostrarNotificacion(`✂️ Escena #${idx + 1}: ${resumen.join(" • ")} guardada.`);

    if (abrirSiguiente && idx + 1 < datosProyecto.guion.escenas.length) {
      const siguienteIdx = idx + 1;
      abrirModalMusicaEscena(siguienteIdx, {
        musica: nombreElegido,
        inicio: valFin > valIni ? valFin : valIni,
        fin: 0,
        velocidad: velM,
        volumen: escena.volumen_musica,
        ajustar: ajustarE
      });
      mostrarNotificacion(`⏭️ Listo para recortar Escena #${siguienteIdx + 1} desde ${(valFin > valIni ? valFin : valIni).toFixed(1)}s`, "info");
      return;
    }

    cerrarModalRecortarMusica();
    if (probarConVideo) {
      seleccionarEscena(idx, true);
    }
    return;
  }

  let valIni = parseFloat(inputInicioMusica ? inputInicioMusica.value : "0");
  if (isNaN(valIni) || valIni < 0) valIni = 0;
  let valFin = parseFloat(inputFinMusica ? inputFinMusica.value : "0");
  if (isNaN(valFin) || valFin < 0) valFin = 0;

  const durM = datosProyecto.duracion_musica || 0;
  if (durM > 0.5 && valIni >= durM) {
    valIni = Math.max(0, Math.floor((durM - 0.5) * 10) / 10);
  }
  if (durM > 0.5 && valFin > durM) {
    valFin = Math.round(durM * 10) / 10;
  }
  if (valFin > 0 && valFin <= valIni + 0.05) {
    mostrarNotificacion("El segundo de Fin debe ser mayor al segundo de Inicio (o déjalo vacío para automático).", "error");
    return;
  }
  valIni = Math.round(valIni * 10) / 10;
  valFin = valFin > 0 ? Math.round(valFin * 10) / 10 : 0;

  const velM = selectVelocidadMusica ? parseFloat(selectVelocidadMusica.value) || 1.0 : 1.0;
  const velV = selectVelocidadVideoModal ? parseFloat(selectVelocidadVideoModal.value) || 1.0 : obtenerVelocidadVideo();

  datosProyecto.guion.inicio_musica = valIni;
  datosProyecto.guion.fin_musica = valFin;
  datosProyecto.guion.velocidad_musica = velM;
  datosProyecto.guion.velocidad_video = velV;
  if (selectVelocidadVideo) {
    const optVv = Array.from(selectVelocidadVideo.options).find(o => Math.abs(parseFloat(o.value) - velV) < 0.01);
    if (optVv) selectVelocidadVideo.value = optVv.value;
  }
  if (videoPreview) aplicarPitchSeguro(videoPreview, velV);
  if (musicaPreview) aplicarPitchSeguro(musicaPreview, velM);

  actualizarUIMusica();
  actualizarLineaTiempo();
  cerrarModalRecortarMusica();
  await guardarGuion(true);

  const resumen = [];
  if (valFin > valIni) resumen.push(`tramo ${valIni.toFixed(1)}s→${valFin.toFixed(1)}s`);
  else if (valIni > 0) resumen.push(`inicio ${valIni.toFixed(1)}s`);
  if (Math.abs(velM - 1.0) > 0.001) resumen.push(`canción ${velM}x`);
  if (Math.abs(velV - 1.0) > 0.001) resumen.push(`video ${velV}x`);
  if (resumen.length) {
    mostrarNotificacion(`🎛️ Sincronización guardada: ${resumen.join(" • ")}.`);
  } else {
    mostrarNotificacion("🎵 Recorte y velocidad restablecidos a valores normales.", "info");
  }

  if (probarConVideo) {
    if (modoSecuenciaCompleta) detenerReproduccionSecuencia(false);
    iniciarReproduccionSecuencia();
  }
}


// =============================================================================
// 2. RENDERIZADO DE ESCENAS Y LÍNEA DE TIEMPO
// =============================================================================

function renderizarProyecto() {
  if (!datosProyecto || !datosProyecto.guion) return;

  const guion = datosProyecto.guion;
  const escenas = guion.escenas || [];
  
  // Establecer voz
  if (guion.voz) {
    selectVoz.value = guion.voz;
  }

  // Establecer formato (9:16, 16:9, etc.) y encuadre (cover, blur, contain)
  if (guion.formato && selectFormato) {
    selectFormato.value = guion.formato;
  }
  if (selectEncuadre) {
    selectEncuadre.value = guion.encuadre || "cover";
  }
  if (selectVelocidadVideo) {
    const vv = parseFloat(guion.velocidad_video || 1.0);
    const optVv = Array.from(selectVelocidadVideo.options).find(o => Math.abs(parseFloat(o.value) - vv) < 0.01);
    selectVelocidadVideo.value = optVv ? optVv.value : "1.0";
  }
  if (selectVelocidadMusica) {
    const vm = parseFloat(guion.velocidad_musica || 1.0);
    const optVm = Array.from(selectVelocidadMusica.options).find(o => Math.abs(parseFloat(o.value) - vm) < 0.01);
    selectVelocidadMusica.value = optVm ? optVm.value : "1.0";
  }
  if (videoPreview) aplicarPitchSeguro(videoPreview, obtenerVelocidadVideo());
  actualizarVistaFormato();

  // Establecer transición y duración si vienen en el guion
  if (guion.transicion && selectTransicion) {
    selectTransicion.value = guion.transicion;
  }
  if (guion.duracion_transicion !== undefined && selectDuracionTransicion) {
    const dStr = String(guion.duracion_transicion);
    const opcionExistente = Array.from(selectDuracionTransicion.options).find(o => o.value === dStr);
    if (opcionExistente) {
      selectDuracionTransicion.value = dStr;
      if (inputDuracionTransicion) inputDuracionTransicion.style.display = "none";
    } else {
      selectDuracionTransicion.value = "custom";
      if (inputDuracionTransicion) {
        inputDuracionTransicion.value = dStr;
        inputDuracionTransicion.style.display = "inline-block";
      }
    }
  }

  // Por defecto 'Sin texto en pantalla' marcado para no sobrecargar de texto el video
  if (checkSinTexto) {
    if (guion.sin_texto !== undefined) {
      checkSinTexto.checked = Boolean(guion.sin_texto);
    } else {
      checkSinTexto.checked = true;
    }
  }

  if (checkSinVoz && guion.sin_voz !== undefined) {
    checkSinVoz.checked = Boolean(guion.sin_voz);
  }

  if (selectVolumenVideo && guion.volumen_video !== undefined) {
    const optVid = Array.from(selectVolumenVideo.options).find(o => Math.abs(parseFloat(o.value) - parseFloat(guion.volumen_video)) < 0.03);
    if (optVid) selectVolumenVideo.value = optVid.value;
  }
  if (selectVolumenVoz && guion.volumen_voz !== undefined) {
    const optVoz = Array.from(selectVolumenVoz.options).find(o => Math.abs(parseFloat(o.value) - parseFloat(guion.volumen_voz)) < 0.05);
    if (optVoz) selectVolumenVoz.value = optVoz.value;
  }

  // Restaurar volumen de música de fondo si viene en el guion
  if (selectVolumenMusica && guion.volumen_musica !== undefined) {
    const vStr = String(guion.volumen_musica);
    const optM = Array.from(selectVolumenMusica.options).find(o => parseFloat(o.value) === parseFloat(vStr));
    if (optM) {
      selectVolumenMusica.value = optM.value;
    }
  }
  actualizarUIMusica();

  // Restaurar estilo de texto en pantalla
  cargarEstiloTextoEnUI(guion.estilo_texto);
  aplicarEstiloTextoEnVivo();

  // 1. Renderizar lista de escenas
  contenedorEscenas.innerHTML = "";
  escenas.forEach((escena, idx) => {
    const activa = escena.activa !== false;
    const card = document.createElement("div");
    card.className = `scene-card ${idx === escenaSeleccionadaIdx ? "active" : ""} ${activa ? "" : "disabled"}`;
    card.dataset.index = idx;

    const existeVideo = datosProyecto.archivos_existentes && datosProyecto.archivos_existentes[escena.video];
    const esImg = esEscenaImagen(escena);
    const audioExistente = datosProyecto.archivos_audio_existentes ? (datosProyecto.archivos_audio_existentes[idx] || datosProyecto.archivos_audio_existentes[String(idx)]) : null;
    const durV = esImg
      ? Math.max(0.5, parseFloat(escena.duracion !== undefined ? escena.duracion : (datosProyecto.duraciones_video?.[escena.video] || 5)))
      : (datosProyecto.duraciones_video ? (datosProyecto.duraciones_video[escena.video] || 10) : 10);
    const efectoActual = escena.efecto || "none";
    
    card.innerHTML = `
      <div class="scene-card-header">
        <div style="display: flex; align-items: center; gap: 6px; flex-wrap: wrap;">
          <input type="checkbox" class="check-escena-activa" data-index="${idx}" ${activa ? "checked" : ""} title="Marcar para incluir en la edición / Desmarcar para excluir">
          <span class="scene-badge">Escena ${idx + 1}</span>
          <span class="scene-type-tag ${esImg ? 'is-img' : 'is-vid'}">${esImg ? '🖼️ Imagen' : '🎬 Video'}</span>
          <button type="button" class="btn-play-escena" data-index="${idx}" title="Previsualizar esta escena en el visor">▶ Ver</button>
        </div>
        <div style="display: flex; align-items: center; gap: 8px;">
          <div class="scene-file">
            <span class="file-status ${existeVideo ? 'status-ok' : 'status-missing'}" title="${existeVideo ? 'Archivo listo' : 'Falta archivo'}"></span>
            <span>${escena.video} (~${durV.toFixed(1)}s)</span>
          </div>
          <button class="btn-eliminar-escena" data-index="${idx}" title="Eliminar escena">🗑️</button>
        </div>
      </div>

      <div class="scene-fx-row">
        <div class="scene-fx-item">
          <span>✨ Efecto:</span>
          <select class="form-control select-efecto-escena" data-index="${idx}" title="Movimiento de cámara sobre la imagen o video">
            <option value="none" ${efectoActual === 'none' ? 'selected' : ''}>Fijo (Sin efecto)</option>
            ${EFECTOS_CAMARA_CATALOGO.map(fx => `<option value="${fx.id}" ${efectoActual === fx.id ? 'selected' : ''}>${fx.label}</option>`).join('')}
          </select>
        </div>
        ${esImg ? `
          <div class="scene-fx-item" title="Cuánto tiempo (en segundos) se mostrará esta imagen. Si tiene narración más larga, se alarga automáticamente.">
            <span>⏱️ Duración (s):</span>
            <input type="number" class="form-control input-duracion-imagen" data-index="${idx}" min="1" max="120" step="0.5" value="${durV.toFixed(1)}" style="width: 64px;" />
          </div>
        ` : ''}
      </div>

      <div class="form-group">
        <label>Texto en Pantalla (Palabra clave):</label>
        <input type="text" class="form-control input-texto-pantalla" data-index="${idx}" value="${escena.texto_pantalla || ''}" placeholder="Ej: A, ROJO, CÍRCULO">
      </div>

      <div class="form-group">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; flex-wrap: wrap; gap: 4px;">
          <label style="margin: 0;">Voz en Off (Narración):</label>
          <div style="display: flex; align-items: center; gap: 6px;">
            <span style="font-size: 11px; font-weight: 600; color: ${audioExistente ? (escena.usar_tts ? '#f59e0b' : 'var(--success)') : 'var(--text-dim)'};">
              ${audioExistente ? (escena.usar_tts ? '⚡ Usando texto (TTS)' : '✓ Audio propio: ' + audioExistente) : '⚡ Se generará con TTS'}
            </span>
            ${audioExistente ? `
              <button type="button" class="btn-toggle-tts" data-index="${idx}" style="font-size: 10px; padding: 2px 7px; background: ${escena.usar_tts ? 'rgba(16, 185, 129, 0.2)' : 'rgba(99, 102, 241, 0.25)'}; border: 1px solid ${escena.usar_tts ? '#10b981' : '#818cf8'}; color: ${escena.usar_tts ? '#34d399' : '#c7d2fe'}; border-radius: 4px; cursor: pointer;" title="${escena.usar_tts ? 'Volver a usar el archivo de audio propio adjunto' : 'Ignorar el archivo de audio propio y generar narración con TTS desde el texto'}">
                ${escena.usar_tts ? '🎙️ Usar audio propio' : '📝 Usar narración de texto'}
              </button>
            ` : ''}
          </div>
        </div>
        <textarea class="form-control input-texto-voz" data-index="${idx}" placeholder="Texto que narrará la voz en off...">${escena.texto_voz || ''}</textarea>
      </div>

      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px;">
        <div class="dropzone btn-adjuntar-escena" data-index="${idx}" title="Cargar video MP4 o imagen JPG/PNG/WEBP">
          🖼️ ${existeVideo ? 'Cambiar Video / Imagen' : 'Adjuntar Video / Imagen'}
        </div>
        <div class="dropzone btn-adjuntar-audio" data-index="${idx}" title="Cargar narración MP3 propia">
          🎙️ ${audioExistente ? 'Cambiar Narración' : 'Adjuntar Narración'}
        </div>
      </div>

      ${(() => {
        const musE = escena.musica || "";
        const iniE = parseFloat(escena.inicio_musica || 0) || 0;
        const finE = parseFloat(escena.fin_musica || 0) || 0;
        const velE = parseFloat(escena.velocidad_musica || 1.0) || 1.0;
        const volE = escena.volumen_musica !== undefined && escena.volumen_musica !== null ? parseFloat(escena.volumen_musica) : 0.85;
        if (musE) {
          const detalles = [];
          if (finE > iniE + 0.05) detalles.push(`✂️ ${iniE.toFixed(1)}s→${finE.toFixed(1)}s`);
          else if (iniE > 0) detalles.push(`✂️ ${iniE.toFixed(1)}s`);
          if (Math.abs(velE - 1.0) > 0.001) detalles.push(`${velE}x`);
          detalles.push(`🔊 ${Math.round(volE * 100)}%`);
          return `
            <div class="scene-music-bar has-scene-music btn-config-musica-escena" data-index="${idx}" title="Música propia de la Escena ${idx + 1}: ${musE} (${detalles.join(' • ')}). Clic para recortar o cambiar.">
              <span class="scene-music-info">🎵 ${musE} <span style="opacity:0.85; font-weight:500;">(${detalles.join(' • ')})</span></span>
              <span class="scene-music-actions">
                <button type="button" class="btn-scene-music-mini btn-config-musica-escena" data-index="${idx}">✂️ Recortar</button>
                <button type="button" class="btn-scene-music-del btn-quitar-musica-escena" data-index="${idx}" title="Quitar canción de esta escena">✖</button>
              </span>
            </div>
          `;
        }
        return `
          <div class="scene-music-bar btn-config-musica-escena" data-index="${idx}" title="Agregar y recortar una canción específica para sincronizar esta escena">
            <span class="scene-music-info">🎵 + Canción / recorte solo para esta escena</span>
            <span class="scene-music-actions">
              <button type="button" class="btn-scene-music-mini btn-config-musica-escena" data-index="${idx}">+ MP3</button>
            </span>
          </div>
        `;
      })()}
    `;

    // Clic en la tarjeta para previsualizar
    card.addEventListener("click", (e) => {
      if (
        e.target.tagName !== "INPUT" &&
        e.target.tagName !== "TEXTAREA" &&
        e.target.tagName !== "SELECT" &&
        !e.target.classList.contains("dropzone") &&
        !e.target.classList.contains("btn-eliminar-escena") &&
        !e.target.classList.contains("btn-play-escena") &&
        !e.target.classList.contains("btn-toggle-tts") &&
        !e.target.closest(".scene-music-bar")
      ) {
        seleccionarEscena(idx, false);
      }
    });

    contenedorEscenas.appendChild(card);
  });

  // Eventos para efecto de cámara y duración de imagen por escena
  document.querySelectorAll(".select-efecto-escena").forEach(sel => {
    sel.addEventListener("change", (e) => {
      e.stopPropagation();
      const i = parseInt(sel.dataset.index);
      escenas[i].efecto = sel.value;
      actualizarLineaTiempo();
      if (i === escenaSeleccionadaIdx) {
        seleccionarEscena(i, true);
      }
    });
  });

  document.querySelectorAll(".input-duracion-imagen").forEach(inp => {
    inp.addEventListener("input", (e) => {
      e.stopPropagation();
      const i = parseInt(inp.dataset.index);
      const val = Math.max(0.5, parseFloat(inp.value) || 5.0);
      escenas[i].duracion = val;
      if (datosProyecto.duraciones_video) {
        datosProyecto.duraciones_video[escenas[i].video] = val;
      }
      actualizarLineaTiempo();
    });
  });

  // Botón para alternar entre audio propio y texto TTS
  document.querySelectorAll(".btn-toggle-tts").forEach(btn => {
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const i = parseInt(btn.dataset.index);
      const esc = escenas[i];
      esc.usar_tts = !esc.usar_tts;

      const audioF = datosProyecto.archivos_audio_existentes ? (datosProyecto.archivos_audio_existentes[i] || datosProyecto.archivos_audio_existentes[String(i)]) : "";
      if (esc.usar_tts) {
        mostrarNotificacion(`Escena ${i + 1}: Modo narración de texto (TTS) activado.`, "info");
      } else {
        mostrarNotificacion(`Escena ${i + 1}: Usando audio propio (${audioF}).`, "exito");
      }

      await guardarGuion(true);
      renderizarProyecto();
    });
  });

  // Evento para botones directos de reproducir escena
  document.querySelectorAll(".btn-play-escena").forEach(btn => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const i = parseInt(btn.dataset.index);
      seleccionarEscena(i, true);
    });
  });

  // Eventos para música individual por escena (abrir modal de recorte / quitar)
  document.querySelectorAll(".btn-config-musica-escena").forEach(el => {
    el.addEventListener("click", (e) => {
      e.stopPropagation();
      if (e.target.closest(".btn-quitar-musica-escena")) return;
      const i = parseInt(el.dataset.index);
      abrirModalMusicaEscena(i);
    });
  });

  document.querySelectorAll(".btn-quitar-musica-escena").forEach(btn => {
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const i = parseInt(btn.dataset.index);
      await quitarMusicaDeEscena(i);
    });
  });

  // 2. Eventos para checkboxes de activación y botones de eliminación
  document.querySelectorAll(".check-escena-activa").forEach(chk => {
    chk.addEventListener("change", (e) => {
      e.stopPropagation();
      const i = parseInt(e.target.dataset.index);
      escenas[i].activa = e.target.checked;
      const card = e.target.closest(".scene-card");
      if (card) {
        card.classList.toggle("disabled", !e.target.checked);
      }
      actualizarLineaTiempo();
    });
  });

  document.querySelectorAll(".btn-eliminar-escena").forEach(btn => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const i = parseInt(btn.dataset.index);
      if (escenas.length <= 1) {
        mostrarNotificacion("El video debe tener al menos una escena", "info");
        return;
      }
      escenas.splice(i, 1);
      if (escenaSeleccionadaIdx >= escenas.length) {
        escenaSeleccionadaIdx = Math.max(0, escenas.length - 1);
      }
      renderizarProyecto();
      mostrarNotificacion(`Escena ${i + 1} eliminada`, "info");
    });
  });

  // 3. Configurar inputs para actualización en tiempo real
  document.querySelectorAll(".input-texto-pantalla").forEach(input => {
    input.addEventListener("input", (e) => {
      const i = parseInt(e.target.dataset.index);
      escenas[i].texto_pantalla = e.target.value;
      if (i === escenaSeleccionadaIdx) {
        screenOverlayText.textContent = checkSinTexto.checked ? "" : e.target.value;
      }
      actualizarLineaTiempo();
    });
  });

  document.querySelectorAll(".input-texto-voz").forEach(textarea => {
    textarea.addEventListener("input", (e) => {
      const i = parseInt(e.target.dataset.index);
      escenas[i].texto_voz = e.target.value;
      actualizarLineaTiempo();
    });
  });

  document.querySelectorAll(".btn-adjuntar-escena").forEach(btn => {
    btn.addEventListener("click", () => {
      indiceEscenaParaSubir = parseInt(btn.dataset.index);
      inputArchivoEscena.click();
    });
  });

  document.querySelectorAll(".btn-adjuntar-audio").forEach(btn => {
    btn.addEventListener("click", () => {
      indiceAudioParaSubir = parseInt(btn.dataset.index);
      inputArchivoAudio.click();
    });
  });

  actualizarVistaFormato();
  seleccionarEscena(escenaSeleccionadaIdx);
  actualizarLineaTiempo();
}

function actualizarVistaFormato() {
  if (!selectFormato) return;
  const fmt = selectFormato.value;
  const enc = selectEncuadre ? selectEncuadre.value : "cover";

  if (previewMockup) {
    previewMockup.classList.remove("format-16-9", "format-1-1");
    if (fmt === "16:9" || fmt === "16:9-fhd") {
      previewMockup.classList.add("format-16-9");
    } else if (fmt === "1:1") {
      previewMockup.classList.add("format-1-1");
    }
  }

  if (pantallaPreview) {
    pantallaPreview.classList.remove("fit-contain", "fit-blur");
    if (enc === "contain") {
      pantallaPreview.classList.add("fit-contain");
    } else if (enc === "blur") {
      pantallaPreview.classList.add("fit-blur");
    }
  }
  const objFit = enc === "cover" ? "cover" : "contain";
  if (videoPreview) videoPreview.style.objectFit = objFit;
  if (imagePreview) imagePreview.style.objectFit = objFit;

  const etqEnc = enc === "blur" ? "Fondo difuminado" : (enc === "contain" ? "Ajustar con bordes" : "Pantalla completa");
  if (formatoEspecificaciones) {
    if (fmt === "16:9") {
      formatoEspecificaciones.textContent = `Horizontal 1280x720 (16:9) • ${etqEnc} • 24fps H.264 + AAC`;
    } else if (fmt === "16:9-fhd") {
      formatoEspecificaciones.textContent = `Horizontal 1920x1080 (16:9 FHD) • ${etqEnc} • 24fps H.264 + AAC`;
    } else if (fmt === "1:1") {
      formatoEspecificaciones.textContent = `Cuadrado 1080x1080 (1:1) • ${etqEnc} • 24fps H.264 + AAC`;
    } else {
      formatoEspecificaciones.textContent = `Vertical 720x1280 (9:16) • ${etqEnc} • 24fps H.264 + AAC`;
    }
  }
}

if (selectFormato) {
  selectFormato.addEventListener("change", () => {
    if (datosProyecto && datosProyecto.guion) {
      datosProyecto.guion.formato = selectFormato.value;
    }
    actualizarVistaFormato();
    actualizarLineaTiempo();
  });
}

if (selectEncuadre) {
  selectEncuadre.addEventListener("change", () => {
    if (datosProyecto && datosProyecto.guion) {
      datosProyecto.guion.encuadre = selectEncuadre.value;
    }
    actualizarVistaFormato();
  });
}

function formatearTiempo(segundos) {
  if (isNaN(segundos) || segundos < 0) return "00:00";
  const m = Math.floor(segundos / 60);
  const s = Math.floor(segundos % 60);
  return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
}

function esEscenaImagen(escena) {
  if (!escena || !escena.video) return false;
  if (datosProyecto && datosProyecto.tipos_media && datosProyecto.tipos_media[escena.video]) {
    return datosProyecto.tipos_media[escena.video] === "imagen";
  }
  return /\.(jpg|jpeg|png|webp|bmp)$/i.test(escena.video);
}

function obtenerEstiloTextoActual() {
  return {
    fuente: selectFuenteTexto ? selectFuenteTexto.value : "infantil",
    color: inputColorTexto ? inputColorTexto.value : "#FFE500",
    negrita: btnNegritaTexto ? btnNegritaTexto.classList.contains("active") : true,
    borde: checkBordeTexto ? checkBordeTexto.checked : true,
    usar_fondo: checkFondoTexto ? checkFondoTexto.checked : false,
    color_fondo: inputColorFondoTexto ? inputColorFondoTexto.value : "#000000",
    opacidad_fondo: selectOpacidadFondoTexto ? parseFloat(selectOpacidadFondoTexto.value) : 0.75,
    tamano: selectTamanoTexto ? selectTamanoTexto.value : "grande",
    posicion: selectPosicionTexto ? selectPosicionTexto.value : "centro"
  };
}

function cargarEstiloTextoEnUI(cfg) {
  if (!cfg) return;
  if (selectFuenteTexto && cfg.fuente) selectFuenteTexto.value = cfg.fuente;
  if (inputColorTexto && cfg.color) inputColorTexto.value = cfg.color;
  if (btnNegritaTexto && cfg.negrita !== undefined) {
    btnNegritaTexto.classList.toggle("active", Boolean(cfg.negrita));
  }
  if (checkBordeTexto && cfg.borde !== undefined) checkBordeTexto.checked = Boolean(cfg.borde);
  if (checkFondoTexto && cfg.usar_fondo !== undefined) checkFondoTexto.checked = Boolean(cfg.usar_fondo);
  if (inputColorFondoTexto && cfg.color_fondo) inputColorFondoTexto.value = cfg.color_fondo;
  if (selectOpacidadFondoTexto && cfg.opacidad_fondo !== undefined) {
    const opt = Array.from(selectOpacidadFondoTexto.options).find(o => parseFloat(o.value) === parseFloat(cfg.opacidad_fondo));
    if (opt) selectOpacidadFondoTexto.value = opt.value;
  }
  if (selectTamanoTexto && cfg.tamano) selectTamanoTexto.value = cfg.tamano;
  if (selectPosicionTexto && cfg.posicion) selectPosicionTexto.value = cfg.posicion;
}

function hexARgba(hex, alpha) {
  const clean = (hex || "#000000").replace("#", "");
  const r = parseInt(clean.substring(0, 2), 16) || 0;
  const g = parseInt(clean.substring(2, 4), 16) || 0;
  const b = parseInt(clean.substring(4, 6), 16) || 0;
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

function aplicarEstiloTextoEnVivo() {
  if (!screenOverlayText) return;
  const est = obtenerEstiloTextoActual();

  const mapaFuentes = {
    infantil: "'Comic Sans MS', 'Trebuchet MS', sans-serif",
    moderna: "'Segoe UI', system-ui, sans-serif",
    impacto: "Impact, 'Arial Black', sans-serif",
    clasica: "Arial, Helvetica, sans-serif",
    elegante: "Georgia, 'Times New Roman', serif"
  };
  const mapaTamanos = {
    pequeno: "14px",
    mediano: "18px",
    grande: "22px",
    xl: "26px"
  };

  screenOverlayText.style.fontFamily = mapaFuentes[est.fuente] || mapaFuentes.infantil;
  screenOverlayText.style.color = est.color;
  screenOverlayText.style.fontWeight = est.negrita ? "900" : "400";
  screenOverlayText.style.fontSize = mapaTamanos[est.tamano] || "18px";

  if (est.usar_fondo) {
    screenOverlayText.style.backgroundColor = hexARgba(est.color_fondo, est.opacidad_fondo);
    screenOverlayText.style.padding = "6px 14px";
  } else {
    screenOverlayText.style.backgroundColor = "transparent";
    screenOverlayText.style.padding = "2px 6px";
  }

  if (est.borde) {
    const px = est.negrita ? "2px" : "1.5px";
    screenOverlayText.style.textShadow = `${px} ${px} 0 #000, -${px} ${px} 0 #000, ${px} -${px} 0 #000, -${px} -${px} 0 #000, 0px 3px 8px rgba(0,0,0,0.85)`;
  } else {
    screenOverlayText.style.textShadow = "0px 2px 6px rgba(0,0,0,0.5)";
  }

  if (est.posicion === "arriba") {
    screenOverlayText.style.top = "12%";
    screenOverlayText.style.transform = "translate(-50%, 0%)";
  } else if (est.posicion === "abajo") {
    screenOverlayText.style.top = "80%";
    screenOverlayText.style.transform = "translate(-50%, -100%)";
  } else {
    screenOverlayText.style.top = "50%";
    screenOverlayText.style.transform = "translate(-50%, -50%)";
  }

  // Sincronizar también la muestra en vivo dentro del modal de Estilo de Texto
  if (previewTextoModal) {
    const txtActual = datosProyecto?.guion?.escenas?.[escenaSeleccionadaIdx]?.texto_pantalla || "TEXTO DE EJEMPLO";
    previewTextoModal.textContent = txtActual;
    previewTextoModal.style.fontFamily = screenOverlayText.style.fontFamily;
    previewTextoModal.style.color = screenOverlayText.style.color;
    previewTextoModal.style.fontWeight = screenOverlayText.style.fontWeight;
    previewTextoModal.style.fontSize = screenOverlayText.style.fontSize;
    previewTextoModal.style.backgroundColor = screenOverlayText.style.backgroundColor;
    previewTextoModal.style.padding = screenOverlayText.style.padding;
    previewTextoModal.style.textShadow = screenOverlayText.style.textShadow;
  }

  if (datosProyecto && datosProyecto.guion) {
    datosProyecto.guion.estilo_texto = est;
  }
}

function aplicarPresetTexto(preset) {
  const presets = {
    clasico:  { fuente: "infantil", color: "#FFE500", negrita: true,  borde: true,  usar_fondo: false, color_fondo: "#000000", opacidad_fondo: 0.75, tamano: "grande",  posicion: "centro" },
    viral:    { fuente: "moderna",  color: "#FFFFFF", negrita: true,  borde: false, usar_fondo: true,  color_fondo: "#000000", opacidad_fondo: 0.75, tamano: "mediano", posicion: "abajo"  },
    impacto:  { fuente: "impacto",  color: "#FFFFFF", negrita: true,  borde: true,  usar_fondo: true,  color_fondo: "#DC2626", opacidad_fondo: 0.90, tamano: "grande",  posicion: "arriba" },
    infantil: { fuente: "infantil", color: "#FFE500", negrita: true,  borde: true,  usar_fondo: true,  color_fondo: "#7C3AED", opacidad_fondo: 0.90, tamano: "grande",  posicion: "centro" },
    limpio:   { fuente: "moderna",  color: "#111827", negrita: true,  borde: false, usar_fondo: true,  color_fondo: "#FFFFFF", opacidad_fondo: 0.90, tamano: "mediano", posicion: "abajo"  }
  };
  const p = presets[preset];
  if (!p) return;
  cargarEstiloTextoEnUI(p);
  if (checkSinTexto && checkSinTexto.checked) {
    checkSinTexto.checked = false;
    if (datosProyecto && datosProyecto.guion) {
      datosProyecto.guion.sin_texto = false;
      screenOverlayText.textContent = datosProyecto.guion.escenas?.[escenaSeleccionadaIdx]?.texto_pantalla || "";
    }
    actualizarLineaTiempo();
  }
  aplicarEstiloTextoEnVivo();
  mostrarNotificacion(`🎨 Estilo de texto '${preset}' aplicado en vivo.`);
}

function limpiarClasesEfecto(el) {
  if (!el) return;
  el.classList.remove(
    ...EFECTOS_CAMARA_CATALOGO.map(fx => `fx-${fx.id}`),
    "fx-paused"
  );
}

async function asignarEfectosAleatoriosImagenesUI() {
  if (!datosProyecto || !datosProyecto.guion || !Array.isArray(datosProyecto.guion.escenas)) return;
  const escenas = datosProyecto.guion.escenas;
  const indicesImg = [];
  escenas.forEach((esc, idx) => {
    if (esEscenaImagen(esc)) indicesImg.push(idx);
  });

  if (indicesImg.length === 0) {
    mostrarNotificacion("No hay escenas de imagen en este proyecto para asignar efectos aleatorios.", "info");
    return;
  }

  // Barajar el catálogo completo (Fisher-Yates) para un orden aleatorio sin repeticiones
  const ordenCiclo = EFECTOS_CAMARA_CATALOGO.map(fx => fx.id);
  for (let i = ordenCiclo.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [ordenCiclo[i], ordenCiclo[j]] = [ordenCiclo[j], ordenCiclo[i]];
  }

  const ultimoIdx = indicesImg[indicesImg.length - 1];
  const anteriores = indicesImg.slice(0, -1);

  anteriores.forEach((idxEsc, pos) => {
    let fx = ordenCiclo[pos % ordenCiclo.length];
    // Evitar repetir 'zoom_in' justo antes de la última escena
    if (pos === anteriores.length - 1 && fx === "zoom_in" && ordenCiclo.length > 1) {
      fx = ordenCiclo.find(c => c !== "zoom_in") || "zoom_out";
    }
    escenas[idxEsc].efecto = fx;
  });

  // Regla fija: la última escena de imagen SIEMPRE lleva Zoom hacia adentro
  escenas[ultimoIdx].efecto = "zoom_in";

  renderizarProyecto();
  await guardarGuion(true);
  mostrarNotificacion(`🎲 Efectos aleatorios sin repetir asignados a ${indicesImg.length} imagen(es) (Escena #${ultimoIdx + 1} final: 🔍 Zoom adentro).`);
}

function aplicarEfectoPreview(el, efecto, duracion, reproduciendo = true) {
  if (!el) return;
  limpiarClasesEfecto(el);
  if (!efecto || efecto === "none") return;
  el.style.setProperty("--fx-dur", `${Math.max(1, duracion)}s`);
  // Forzar reflow para reiniciar animación desde el inicio
  void el.offsetWidth;
  el.classList.add(`fx-${efecto}`);
  if (!reproduciendo) {
    el.classList.add("fx-paused");
  }
}

function detenerTemporizadorImagen() {
  if (timerImagenPreview) {
    clearInterval(timerImagenPreview);
    timerImagenPreview = null;
  }
  imagenReproduciendo = false;
  callbackFinImagen = null;
}

function iniciarTemporizadorImagen(duracionSeg, alTerminar = null, desdeSeg = 0) {
  detenerTemporizadorImagen();
  duracionImagenActual = Math.max(0.5, duracionSeg);
  transcurridoImagenSeg = desdeSeg;
  inicioImagenMs = Date.now() - (desdeSeg * 1000);
  imagenReproduciendo = true;
  callbackFinImagen = alTerminar;

  if (imagePreview) imagePreview.classList.remove("fx-paused");
  actualizarBotonPlayPause(true);

  timerImagenPreview = setInterval(() => {
    const t = (Date.now() - inicioImagenMs) / 1000;
    transcurridoImagenSeg = Math.min(duracionImagenActual, t);
    actualizarIndicadorTiempo();
    if (t >= duracionImagenActual) {
      const cb = callbackFinImagen;
      detenerTemporizadorImagen();
      if (typeof cb === "function") {
        cb();
      } else {
        actualizarBotonPlayPause(false);
      }
    }
  }, 100);
}

function actualizarIndicadorTiempo() {
  if (!playerTimeDisplay) return;

  // Si la escena activa en pantalla es una imagen
  if (imagePreview && imagePreview.style.display !== "none") {
    const tiempoActual = formatearTiempo(transcurridoImagenSeg);
    const durTotal = formatearTiempo(duracionImagenActual);
    if (modoSecuenciaCompleta && listaEscenasSecuencia.length > 0) {
      playerTimeDisplay.textContent = `[${indiceSecuenciaActual + 1}/${listaEscenasSecuencia.length}] ${tiempoActual} / ${durTotal}`;
    } else {
      playerTimeDisplay.textContent = `${tiempoActual} / ${durTotal}`;
    }
    return;
  }

  if (!videoPreview || !videoPreview.duration || isNaN(videoPreview.duration)) {
    playerTimeDisplay.textContent = "00:00 / 00:00";
    return;
  }
  const tiempoActual = formatearTiempo(videoPreview.currentTime);
  const duracionTotal = formatearTiempo(videoPreview.duration);
  if (modoSecuenciaCompleta && listaEscenasSecuencia.length > 0) {
    playerTimeDisplay.textContent = `[${indiceSecuenciaActual + 1}/${listaEscenasSecuencia.length}] ${tiempoActual} / ${duracionTotal}`;
  } else {
    playerTimeDisplay.textContent = `${tiempoActual} / ${duracionTotal}`;
  }
}

function actualizarBotonPlayPause(reproduciendo) {
  if (iconoPlayPause) iconoPlayPause.textContent = reproduciendo ? "⏸" : "▶";
  if (textoPlayPause) textoPlayPause.textContent = reproduciendo ? "Pausar" : "Reproducir";
  if (overlayPlayButton) {
    const tieneVideo = videoPreview && videoPreview.src && videoPreview.style.display !== "none";
    const tieneImagen = imagePreview && imagePreview.src && imagePreview.style.display !== "none";
    overlayPlayButton.style.display = ((tieneVideo || tieneImagen) && !reproduciendo) ? "flex" : "none";
  }
}

async function alternarReproduccion() {
  const esImgVisible = imagePreview && imagePreview.style.display !== "none";

  if (esImgVisible) {
    if (imagenReproduciendo) {
      if (timerImagenPreview) {
        clearInterval(timerImagenPreview);
        timerImagenPreview = null;
      }
      imagenReproduciendo = false;
      imagePreview.classList.add("fx-paused");
      if (audioPreview) audioPreview.pause();
      if (musicaEscenaPreview) musicaEscenaPreview.pause();
      if (modoSecuenciaCompleta && musicaPreview) musicaPreview.pause();
      actualizarBotonPlayPause(false);
    } else {
      const reiniciar = transcurridoImagenSeg >= duracionImagenActual - 0.1;
      const desde = reiniciar ? 0 : transcurridoImagenSeg;
      const escenaActualImg = datosProyecto?.guion?.escenas?.[escenaSeleccionadaIdx];
      if (reiniciar) {
        aplicarEfectoPreview(imagePreview, escenaActualImg?.efecto || "none", duracionImagenActual, true);
      }
      if (audioPreview && audioPreview.src) {
        if (reiniciar) audioPreview.currentTime = 0;
        audioPreview.play().catch(() => {});
      }
      if (escenaActualImg && escenaActualImg.musica) {
        if (reiniciar || !musicaEscenaPreview || !musicaEscenaPreview.src) {
          reproducirMusicaEscenaActual(escenaActualImg);
        } else {
          musicaEscenaPreview.play().catch(() => {});
        }
      }
      if (modoSecuenciaCompleta && musicaPreview && musicaPreview.src) {
        musicaPreview.play().catch(() => {});
      }
      const alFin = modoSecuenciaCompleta ? () => reproducirPasoSecuencia(indiceSecuenciaActual + 1) : () => detenerMusicaEscena();
      iniciarTemporizadorImagen(duracionImagenActual, alFin, desde);
    }
    return;
  }

  if (modoSecuenciaCompleta) {
    if (!videoPreview) return;
    if (videoPreview.paused) {
      try {
        await videoPreview.play();
        if (audioPreview && audioPreview.src) {
          audioPreview.play().catch(e => console.warn("Audio diferido:", e));
        }
        if (musicaEscenaPreview && musicaEscenaPreview.src) {
          musicaEscenaPreview.play().catch(e => console.warn("Música escena diferida:", e));
        }
        if (musicaPreview && musicaPreview.src) {
          musicaPreview.play().catch(e => console.warn("Música diferida:", e));
        }
        actualizarBotonPlayPause(true);
      } catch (e) {
        console.warn("Reproducción con sonido bloqueada, silenciando:", e);
        videoPreview.muted = true;
        if (btnMuteVideo) btnMuteVideo.textContent = "🔇";
        try {
          await videoPreview.play();
          actualizarBotonPlayPause(true);
        } catch (err2) {
          actualizarBotonPlayPause(false);
        }
      }
    } else {
      videoPreview.pause();
      if (audioPreview) audioPreview.pause();
      if (musicaEscenaPreview) musicaEscenaPreview.pause();
      if (musicaPreview) musicaPreview.pause();
      actualizarBotonPlayPause(false);
    }
    return;
  }

  if (!datosProyecto || !datosProyecto.guion) return;
  const escenas = datosProyecto.guion.escenas || [];
  const escena = escenas[escenaSeleccionadaIdx];
  if (!escena) return;

  const existeVideo = datosProyecto.archivos_existentes && datosProyecto.archivos_existentes[escena.video];
  if (!existeVideo) {
    mostrarNotificacion(`No hay video o imagen adjunta para la escena ${escenaSeleccionadaIdx + 1} (${escena.video}).`, "info");
    return;
  }

  if (!videoPreview.src || videoPreview.style.display === "none") {
    seleccionarEscena(escenaSeleccionadaIdx, true);
    return;
  }

  if (videoPreview.paused) {
    try {
      await videoPreview.play();
      if (escena.musica) {
        if (!musicaEscenaPreview || !musicaEscenaPreview.src || videoPreview.currentTime < 0.25) {
          reproducirMusicaEscenaActual(escena);
        } else {
          musicaEscenaPreview.play().catch(() => {});
        }
      }
      actualizarBotonPlayPause(true);
    } catch (e) {
      console.warn("Reproducción bloqueada con audio, silenciando para iniciar:", e);
      videoPreview.muted = true;
      if (btnMuteVideo) btnMuteVideo.textContent = "🔇";
      try {
        await videoPreview.play();
        actualizarBotonPlayPause(true);
      } catch (err2) {
        console.error("No se pudo reproducir el video:", err2);
        actualizarBotonPlayPause(false);
      }
    }
  } else {
    videoPreview.pause();
    if (musicaEscenaPreview) musicaEscenaPreview.pause();
    actualizarBotonPlayPause(false);
  }
}

// -----------------------------------------------------------------------------
// VISTA PREVIA COMPLETA DE SECUENCIA (Sin unir previamente)
// -----------------------------------------------------------------------------

function alternarReproduccionSecuencia() {
  if (modoSecuenciaCompleta) {
    detenerReproduccionSecuencia(false);
  } else {
    iniciarReproduccionSecuencia();
  }
}

function iniciarReproduccionSecuencia() {
  if (!datosProyecto || !datosProyecto.guion) {
    mostrarNotificacion("Carga o crea un proyecto primero.", "info");
    return;
  }

  const escenas = datosProyecto.guion.escenas || [];
  listaEscenasSecuencia = [];
  escenas.forEach((escena, idx) => {
    const activa = escena.activa !== false;
    const existeVideo = datosProyecto.archivos_existentes && datosProyecto.archivos_existentes[escena.video];
    if (activa && existeVideo) {
      listaEscenasSecuencia.push(idx);
    }
  });

  if (listaEscenasSecuencia.length === 0) {
    mostrarNotificacion("No hay escenas activas con video MP4 para previsualizar la secuencia completa.", "info");
    return;
  }

  modoSecuenciaCompleta = true;
  if (btnReproducirTodo) {
    btnReproducirTodo.classList.add("active-sequence");
    if (textoReproducirTodo) textoReproducirTodo.textContent = "Detener Vista Previa";
  }

  // Iniciar canción continua de fondo si el proyecto tiene una cargada y volumen > 0
  if (musicaPreview) {
    const musica = datosProyecto.musica_fondo;
    const volMus = selectVolumenMusica ? parseFloat(selectVolumenMusica.value) : 0.35;
    const inicioM = obtenerInicioMusica();
    const finM = obtenerFinMusica();
    const velM = obtenerVelocidadMusica();
    if (musica && volMus > 0) {
      const musicaUrl = `/media/${encodeURIComponent(canalActual)}/${encodeURIComponent(proyectoActual)}/musica/${encodeURIComponent(musica)}`;
      reproducirMusicaDesde(musicaUrl, inicioM, volMus, videoPreview ? videoPreview.muted : false, velM, finM);
    } else {
      finMusicaGlobalActiva = 0;
      musicaPreview.pause();
      musicaPreview.removeAttribute("src");
      musicaPreview.removeAttribute("data-src");
    }
  }

  mostrarNotificacion(`🎬 Iniciando vista previa completa (${listaEscenasSecuencia.length} escenas)...`, "info");
  reproducirPasoSecuencia(0);
}

function detenerReproduccionSecuencia(finalizado = false) {
  detenerTemporizadorImagen();
  if (!modoSecuenciaCompleta) return;
  modoSecuenciaCompleta = false;
  if (btnReproducirTodo) {
    btnReproducirTodo.classList.remove("active-sequence");
    if (textoReproducirTodo) textoReproducirTodo.textContent = "Ver Todo Completo";
  }
  if (audioPreview) {
    audioPreview.pause();
    audioPreview.removeAttribute("src");
  }
  if (musicaPreview) {
    musicaPreview.pause();
    musicaPreview.removeAttribute("src");
    musicaPreview.removeAttribute("data-src");
  }
  detenerMusicaEscena();
  if (videoPreview) {
    videoPreview.loop = false;
  }
  if (finalizado) {
    mostrarNotificacion("✓ Fin de la vista previa de secuencia completa.", "exito");
    actualizarBotonPlayPause(false);
    actualizarIndicadorTiempo();
  }
}

async function reproducirPasoSecuencia(idxSecuencia) {
  if (!modoSecuenciaCompleta) return;
  detenerTemporizadorImagen();

  if (idxSecuencia >= listaEscenasSecuencia.length) {
    detenerReproduccionSecuencia(true);
    return;
  }

  indiceSecuenciaActual = idxSecuencia;
  const idxOriginal = listaEscenasSecuencia[idxSecuencia];
  escenaSeleccionadaIdx = idxOriginal;

  document.querySelectorAll(".scene-card").forEach((c, i) => {
    c.classList.toggle("active", i === idxOriginal);
  });
  document.querySelectorAll(".clip-video, .clip-audio, .clip-text").forEach(c => {
    if (parseInt(c.dataset.sceneIndex) === idxOriginal) {
      c.classList.add("active-timeline-clip");
    } else {
      c.classList.remove("active-timeline-clip");
    }
  });

  const escena = datosProyecto.guion.escenas[idxOriginal];
  if (!escena) return;

  if (screenOverlayText) {
    screenOverlayText.textContent = checkSinTexto.checked ? "" : (escena.texto_pantalla || "");
    aplicarEstiloTextoEnVivo();
  }

  const mediaUrl = `/media/${encodeURIComponent(canalActual)}/${encodeURIComponent(proyectoActual)}/${encodeURIComponent(escena.video)}`;
  const esImg = esEscenaImagen(escena);

  // Audio / Narración sincronizada si existe
  const audioNombre = datosProyecto.archivos_audio_existentes ? (datosProyecto.archivos_audio_existentes[idxOriginal] || datosProyecto.archivos_audio_existentes[String(idxOriginal)]) : null;
  const reproducirAudio = !escena.usar_tts && audioNombre && (!checkSinVoz || !checkSinVoz.checked);
  const durAudioReal = datosProyecto.duraciones_audio ? (datosProyecto.duraciones_audio[idxOriginal] || datosProyecto.duraciones_audio[String(idxOriginal)] || 0) : 0;

  if (audioPreview) {
    if (reproducirAudio) {
      const audioUrl = `/media/${encodeURIComponent(canalActual)}/${encodeURIComponent(proyectoActual)}/${encodeURIComponent(audioNombre)}`;
      audioPreview.src = audioUrl;
      audioPreview.currentTime = 0;
    } else {
      audioPreview.pause();
      audioPreview.removeAttribute("src");
    }
  }

  if (esImg && imagePreview) {
    if (videoPreview) {
      videoPreview.pause();
      videoPreview.style.display = "none";
    }
    imagePreview.src = mediaUrl;
    imagePreview.style.display = "block";
    if (screenPlaceholder) screenPlaceholder.style.display = "none";

    const durBase = Math.max(0.5, parseFloat(escena.duracion !== undefined ? escena.duracion : 5.0) / obtenerVelocidadVideo());
    const durTotal = reproducirAudio ? Math.max(durBase, durAudioReal) : durBase;
    aplicarEfectoPreview(imagePreview, escena.efecto || "none", durTotal, true);

    if (audioPreview && reproducirAudio) {
      audioPreview.play().catch(e => console.warn("Audio diferido:", e));
    }
    reproducirMusicaEscenaActual(escena);
    iniciarTemporizadorImagen(durTotal, () => reproducirPasoSecuencia(indiceSecuenciaActual + 1), 0);
    actualizarIndicadorTiempo();
    return;
  }

  if (imagePreview) {
    imagePreview.style.display = "none";
    limpiarClasesEfecto(imagePreview);
  }

  if (videoPreview) {
    videoPreview.loop = false;
    if (videoPreview.getAttribute("data-src") !== mediaUrl) {
      videoPreview.setAttribute("data-src", mediaUrl);
      videoPreview.src = mediaUrl;
      videoPreview.load();
    } else {
      videoPreview.currentTime = 0;
    }
    videoPreview.style.display = "block";
    if (screenPlaceholder) screenPlaceholder.style.display = "none";
    const durV = (datosProyecto.duraciones_video ? (datosProyecto.duraciones_video[escena.video] || 6) : 6) / obtenerVelocidadVideo();
    aplicarPitchSeguro(videoPreview, obtenerVelocidadVideo());
    aplicarEfectoPreview(videoPreview, escena.efecto || "none", durV, true);
  }

  try {
    if (videoPreview) {
      await videoPreview.play();
    }
    if (audioPreview && reproducirAudio) {
      audioPreview.play().catch(e => console.warn("Audio diferido:", e));
    }
    reproducirMusicaEscenaActual(escena);
    actualizarBotonPlayPause(true);
  } catch (err) {
    console.warn("Reproducción con sonido bloqueada, silenciando para continuar secuencia:", err);
    if (videoPreview) {
      videoPreview.muted = true;
      if (btnMuteVideo) btnMuteVideo.textContent = "🔇";
      try {
        await videoPreview.play();
        actualizarBotonPlayPause(true);
      } catch (err2) {
        console.error("No se pudo reproducir escena en secuencia:", err2);
      }
    }
  }

  actualizarIndicadorTiempo();
}

function seleccionarEscena(idx, forzarPlay = false) {
  detenerReproduccionSecuencia(false);
  detenerTemporizadorImagen();
  detenerMusicaEscena();
  escenaSeleccionadaIdx = idx;
  document.querySelectorAll(".scene-card").forEach((c, i) => {
    c.classList.toggle("active", i === idx);
  });

  document.querySelectorAll(".clip-video, .clip-audio, .clip-text").forEach(c => {
    if (parseInt(c.dataset.sceneIndex) === idx) {
      c.classList.add("active-timeline-clip");
    } else {
      c.classList.remove("active-timeline-clip");
    }
  });

  if (!datosProyecto || !datosProyecto.guion || !datosProyecto.guion.escenas[idx]) return;
  const escena = datosProyecto.guion.escenas[idx];

  // Actualizar texto en pantalla y aplicar estilo en vivo
  screenOverlayText.textContent = checkSinTexto.checked ? "" : (escena.texto_pantalla || "");
  aplicarEstiloTextoEnVivo();

  const existeMedia = datosProyecto.archivos_existentes && datosProyecto.archivos_existentes[escena.video];
  const esImg = esEscenaImagen(escena);

  if (existeMedia) {
    const mediaUrl = `/media/${encodeURIComponent(canalActual)}/${encodeURIComponent(proyectoActual)}/${encodeURIComponent(escena.video)}`;

    if (esImg && imagePreview) {
      videoPreview.pause();
      videoPreview.style.display = "none";
      limpiarClasesEfecto(videoPreview);

      imagePreview.src = mediaUrl;
      imagePreview.style.display = "block";
      screenPlaceholder.style.display = "none";

      const durImg = Math.max(0.5, parseFloat(escena.duracion !== undefined ? escena.duracion : 5.0));
      duracionImagenActual = durImg;
      transcurridoImagenSeg = 0;

      if (forzarPlay) {
        aplicarEfectoPreview(imagePreview, escena.efecto || "none", durImg, true);
        reproducirMusicaEscenaActual(escena);
        iniciarTemporizadorImagen(durImg, () => detenerMusicaEscena(), 0);
      } else {
        aplicarEfectoPreview(imagePreview, escena.efecto || "none", durImg, false);
        actualizarBotonPlayPause(false);
        actualizarIndicadorTiempo();
      }
      return;
    }

    // Es video MP4
    if (imagePreview) {
      imagePreview.style.display = "none";
      limpiarClasesEfecto(imagePreview);
    }
    if (videoPreview.getAttribute("data-src") !== mediaUrl) {
      videoPreview.setAttribute("data-src", mediaUrl);
      videoPreview.src = mediaUrl;
      videoPreview.load();
    }
    videoPreview.style.display = "block";
    screenPlaceholder.style.display = "none";

    const durV = datosProyecto.duraciones_video ? (datosProyecto.duraciones_video[escena.video] || 6) : 6;
    if (forzarPlay) {
      aplicarEfectoPreview(videoPreview, escena.efecto || "none", durV, true);
      videoPreview.muted = false;
      if (btnMuteVideo) btnMuteVideo.textContent = "🔊";
      videoPreview.play().then(() => {
        reproducirMusicaEscenaActual(escena);
        actualizarBotonPlayPause(true);
      }).catch(err => {
        console.warn("Reproducción con sonido no permitida directamente por el navegador, silenciando:", err);
        videoPreview.muted = true;
        if (btnMuteVideo) btnMuteVideo.textContent = "🔇";
        videoPreview.play().then(() => {
          actualizarBotonPlayPause(true);
        }).catch(err2 => {
          console.error("Error reproduciendo:", err2);
          actualizarBotonPlayPause(false);
        });
      });
    } else {
      limpiarClasesEfecto(videoPreview);
      actualizarBotonPlayPause(!videoPreview.paused);
    }
  } else {
    videoPreview.pause();
    videoPreview.removeAttribute("src");
    videoPreview.removeAttribute("data-src");
    videoPreview.style.display = "none";
    limpiarClasesEfecto(videoPreview);
    if (imagePreview) {
      imagePreview.style.display = "none";
      imagePreview.removeAttribute("src");
      limpiarClasesEfecto(imagePreview);
    }
    screenPlaceholder.style.display = "flex";
    actualizarBotonPlayPause(false);
    if (playerTimeDisplay) playerTimeDisplay.textContent = "00:00 / 00:00";
    if (forzarPlay) {
      mostrarNotificacion(`No hay video o imagen para la escena ${idx + 1} (${escena.video}). Usa "🖼️ Adjuntar Video / Imagen" para cargarlo.`, "info");
    }
  }
}

function actualizarLineaTiempo() {
  if (!datosProyecto || !datosProyecto.guion) return;

  const escenas = datosProyecto.guion.escenas || [];
  pistaVideo.innerHTML = "";
  pistaAudio.innerHTML = "";
  pistaTexto.innerHTML = "";

  let duracionTotal = 0;
  let escenasActivasCount = 0;
  const trans = selectTransicion ? selectTransicion.value : "fade";
  const durTrans = typeof obtenerDuracionTransicion === "function" ? obtenerDuracionTransicion() : 0.5;
  const velV = obtenerVelocidadVideo();

  escenas.forEach((escena, idx) => {
    // Si la escena fue desmarcada, no se añade a la línea de tiempo
    if (escena.activa === false) {
      return;
    }
    escenasActivasCount++;

    const durVBase = datosProyecto.duraciones_video ? (datosProyecto.duraciones_video[escena.video] || 10) : 10;
    const durV = durVBase / velV;
    
    // Obtener audio real si existe o estimar duración por texto
    const audioExistente = datosProyecto.archivos_audio_existentes ? (datosProyecto.archivos_audio_existentes[idx] || datosProyecto.archivos_audio_existentes[String(idx)]) : null;
    const durA_real = datosProyecto.duraciones_audio ? (datosProyecto.duraciones_audio[idx] || datosProyecto.duraciones_audio[String(idx)] || 0) : 0;

    const usarTTS = Boolean(escena.usar_tts);
    const audioActivo = !usarTTS && audioExistente;

    const longitudTexto = (escena.texto_voz || "").trim().length;
    const durA_estimada = longitudTexto > 0 ? Math.max(1.5, longitudTexto / 13) : 0;
    const durA = (audioActivo && durA_real > 0) ? durA_real : durA_estimada;

    const esAlertaAudio = durA > durV;
    const durMaxEscena = Math.max(durV, durA);
    duracionTotal += durMaxEscena;

    // Si hay más de una escena y la transición no es corte directo, mostrar el indicador de fundido
    if (escenasActivasCount > 1 && trans !== "corte") {
      const badgeT = document.createElement("div");
      badgeT.className = "timeline-transition-badge";
      const iconoTrans = trans === "fadeblack" ? "🌑" : (trans === "wipeleft" ? "↔️" : "✨");
      badgeT.title = `Transición '${trans}' con fundido cruzado de ${durTrans}s (xfade + acrossfade)`;
      badgeT.innerHTML = `${iconoTrans} ${durTrans}s`;
      pistaVideo.appendChild(badgeT);
    }

    const estaActiva = (idx === escenaSeleccionadaIdx);
    const existeVideo = datosProyecto.archivos_existentes && datosProyecto.archivos_existentes[escena.video];

    // 1. Clip Video / Imagen
    const esImg = esEscenaImagen(escena);
    const clipV = document.createElement("div");
    clipV.className = `timeline-clip clip-video ${estaActiva ? 'active-timeline-clip' : ''}`;
    clipV.dataset.sceneIndex = idx;
    const volVid = parseFloat(selectVolumenVideo.value);
    const mapaFx = Object.fromEntries(EFECTOS_CAMARA_CATALOGO.map(fx => [fx.id, fx.corto]));
    const fxTxt = escena.efecto && mapaFx[escena.efecto] ? ` • ${mapaFx[escena.efecto]}` : "";
    const estadoAudioVideo = esImg ? `🖼️ Img${fxTxt}` : (volVid === 0 ? `🔇 Mute${fxTxt}` : `🔊 ${Math.round(volVid * 100)}%${fxTxt}`);
    clipV.innerHTML = `<span>${esImg ? '🖼️' : '🎬'} Escena ${idx + 1} (${escena.video}) [${estadoAudioVideo}]</span><span class="clip-badge">${durV.toFixed(1)}s</span>`;
    clipV.title = existeVideo ? `${esImg ? 'Imagen' : 'Video'} lista: ${escena.video} (~${durV.toFixed(1)}s)` : `⚠️ Falta archivo: ${escena.video}`;
    if (esImg) {
      clipV.style.background = "linear-gradient(135deg, #0ea5e9, #6366f1)";
    }
    if (!existeVideo) {
      clipV.style.border = "1px dashed rgba(239, 68, 68, 0.7)";
      clipV.style.opacity = "0.75";
    }
    clipV.addEventListener("click", () => seleccionarEscena(idx));
    pistaVideo.appendChild(clipV);

    // 2. Clip Audio
    const clipA = document.createElement("div");
    clipA.dataset.sceneIndex = idx;
    const volVoz = parseFloat(selectVolumenVoz.value);
    const narracionDesactivada = (checkSinVoz && checkSinVoz.checked) || (volVoz === 0);

    if (narracionDesactivada) {
      clipA.className = `timeline-clip clip-audio ${estaActiva ? 'active-timeline-clip' : ''}`;
      clipA.style.opacity = "0.4";
      clipA.style.background = "#4b5563";
      clipA.innerHTML = `<span>🎙️ Escena ${idx + 1}: 🔇 Narración desactivada</span><span class="clip-badge">0s</span>`;
      clipA.title = "Narración silenciada o desactivada";
    } else {
      clipA.className = `timeline-clip clip-audio ${estaActiva ? 'active-timeline-clip' : ''} ${esAlertaAudio ? 'warning' : ''}`;
      const txtAlerta = esAlertaAudio ? `⚠️ +${(durA - durV).toFixed(1)}s` : '';
      const etiquetaAudio = audioActivo ? 'Propio' : (longitudTexto > 0 ? 'TTS' : 'Sin audio');
      clipA.innerHTML = `<span>🎙️ Voz #${idx + 1} (${etiquetaAudio} ${Math.round(volVoz * 100)}%) ${txtAlerta}</span><span class="clip-badge">${durA.toFixed(1)}s</span>`;
      clipA.title = audioActivo ? `Audio propio incorporado: ${audioExistente} (${durA.toFixed(1)}s)` : (longitudTexto > 0 ? `Narración de texto por voz TTS (${durA.toFixed(1)}s)` : "Sin texto de narración");
    }
    clipA.addEventListener("click", () => seleccionarEscena(idx));
    pistaAudio.appendChild(clipA);

    // 3. Clip Texto
    const clipT = document.createElement("div");
    clipT.dataset.sceneIndex = idx;
    clipT.className = `timeline-clip clip-text ${estaActiva ? 'active-timeline-clip' : ''}`;
    const textoMostrar = checkSinTexto.checked ? "(desactivado)" : (escena.texto_pantalla || "(sin texto)");
    const badgeFormato = selectFormato ? selectFormato.value.replace("-fhd", "") : "9:16";
    clipT.innerHTML = `<span>📝 "${textoMostrar}"</span><span class="clip-badge">${badgeFormato}</span>`;
    clipT.title = checkSinTexto.checked ? "Texto desactivado para este render" : (escena.texto_pantalla || "Sin texto");
    clipT.addEventListener("click", () => seleccionarEscena(idx));
    pistaTexto.appendChild(clipT);
  });

  if (escenasActivasCount === 0) {
    duracionEstimada.textContent = "⚠️ Ninguna escena activa seleccionada";
    pistaVideo.innerHTML = "<div style='color: var(--text-dim); padding: 8px;'>Marca al menos una escena para incluirla en la edición.</div>";
  } else {
    if (escenasActivasCount > 1 && trans !== "corte") {
      duracionTotal = Math.max(0.5, duracionTotal - (durTrans * (escenasActivasCount - 1)));
    }
    const infoTrans = (escenasActivasCount > 1 && trans !== "corte") ? ` (con ${escenasActivasCount - 1} fundidos ✨ ${durTrans}s)` : "";
    duracionEstimada.textContent = `Duración estimada (${escenasActivasCount} escenas): ~${duracionTotal.toFixed(1)}s${infoTrans}`;
  }

  // 4. Pista de Música (Canción general continua O canciones individuales por escena)
  if (pistaMusica) {
    pistaMusica.innerHTML = "";
    const musica = datosProyecto.musica_fondo;
    const durM = datosProyecto.duracion_musica || 0;
    const volMus = selectVolumenMusica ? parseFloat(selectVolumenMusica.value) : 0.35;
    const escenasActivasConIdx = [];
    let countMusicaPorEscena = 0;
    escenas.forEach((e, i) => {
      if (e.activa === false) return;
      escenasActivasConIdx.push({ escena: e, idx: i });
      if (e.musica) countMusicaPorEscena++;
    });

    if (!musica && countMusicaPorEscena > 0) {
      // Modo pistas individuales por escena: mostrar un bloque alineado por cada escena
      escenasActivasConIdx.forEach(({ escena, idx }) => {
        const clipME = document.createElement("div");
        const estaActiva = (idx === escenaSeleccionadaIdx);
        if (escena.musica) {
          const iniE = parseFloat(escena.inicio_musica || 0) || 0;
          const finE = parseFloat(escena.fin_musica || 0) || 0;
          const velE = parseFloat(escena.velocidad_musica || 1.0) || 1.0;
          const volE = escena.volumen_musica !== undefined && escena.volumen_musica !== null ? parseFloat(escena.volumen_musica) : 0.85;
          const tags = [];
          if (finE > iniE + 0.05) tags.push(`${iniE.toFixed(1)}s→${finE.toFixed(1)}s`);
          else if (iniE > 0) tags.push(`${iniE.toFixed(1)}s`);
          if (Math.abs(velE - 1.0) > 0.001) tags.push(`${velE}x`);
          tags.push(`${Math.round(volE * 100)}%`);
          clipME.className = `timeline-clip clip-music-scene ${estaActiva ? 'active-timeline-clip' : ''}`;
          clipME.innerHTML = `<span>🎵 E${idx + 1}: ${escena.musica}</span><span class="clip-badge">✂️ ${tags.join(" • ")}</span>`;
          clipME.title = `Escena ${idx + 1}: ${escena.musica} (${tags.join(" • ")}). Clic para recortar o cambiar.`;
        } else {
          clipME.className = `timeline-clip clip-music-scene empty-slot ${estaActiva ? 'active-timeline-clip' : ''}`;
          clipME.innerHTML = `<span>+ 🎵 Escena ${idx + 1}</span><span class="clip-badge">Sin música</span>`;
          clipME.title = `Clic para agregar y recortar una canción en la Escena ${idx + 1}`;
        }
        clipME.addEventListener("click", () => abrirModalMusicaEscena(idx));
        pistaMusica.appendChild(clipME);
      });
    } else {
      const clipM = document.createElement("div");
      if (!musica) {
        clipM.className = "timeline-clip clip-music empty-music";
        clipM.innerHTML = `<span>🎵 Sin canción general — Haz clic para adjuntar un MP3 para todo el video (o agrega canciones por escena a la izquierda)</span><span class="clip-badge">+ MP3</span>`;
        clipM.title = "Adjuntar canción MP3 general para todo el video";
        clipM.addEventListener("click", () => {
          if (inputArchivoMusica) inputArchivoMusica.click();
        });
      } else if (volMus <= 0) {
        clipM.className = "timeline-clip clip-music muted-music";
        clipM.innerHTML = `<span>🎵 ${musica} (🔇 Silenciada 0%)</span><span class="clip-badge">0%</span>`;
        clipM.title = "Música silenciada (cambia el volumen de música para activarla)";
      } else {
        clipM.className = "timeline-clip clip-music";
        const inicioM = obtenerInicioMusica();
        const finM = obtenerFinMusica();
        const velM = obtenerVelocidadMusica();
        const tieneFinM = finM > inicioM + 0.05;
        const durDisponible = (tieneFinM ? (finM - inicioM) : (durM > inicioM ? (durM - inicioM) : durM)) / velM;
        let notaInicio = tieneFinM ? ` • ✂️ ${inicioM.toFixed(1)}s→${finM.toFixed(1)}s` : (inicioM > 0 ? ` • ✂️ Inicia ${inicioM.toFixed(1)}s` : "");
        let notaVel = Math.abs(velM - 1.0) > 0.001 ? ` • 🎚️ ${velM}x` : "";
        let notaEscenas = countMusicaPorEscena > 0 ? ` • + ${countMusicaPorEscena} escena(s) con pista propia` : "";
        let notaAjuste = "";
        if (durM > 0 && duracionTotal > 0) {
          if (durDisponible > duracionTotal + 1) {
            notaAjuste = ` • Recorte final auto → ${formatearTiempo(duracionTotal)} (fade-out)`;
          } else if (!tieneFinM && durDisponible < duracionTotal - 1) {
            notaAjuste = ` • 🔁 Loop auto hasta ${formatearTiempo(duracionTotal)}`;
          } else {
            notaAjuste = ` • ✓ Tramo ${formatearTiempo(durDisponible)}`;
          }
        }
        const tags = [];
        if (tieneFinM) tags.push(`${inicioM.toFixed(1)}s→${finM.toFixed(1)}s`);
        else if (inicioM > 0) tags.push(`${inicioM.toFixed(1)}s`);
        if (Math.abs(velM - 1.0) > 0.001) tags.push(`${velM}x`);
        tags.push(`🔊 ${Math.round(volMus * 100)}%`);
        clipM.innerHTML = `<span>🎵 Canción general: ${musica}${notaInicio}${notaVel}${notaAjuste}${notaEscenas}</span><span class="clip-badge">🎛️ ${tags.join(" • ")}</span>`;
        clipM.title = `Canción general: ${musica}. Haz clic para recortar inicio o cambiar velocidad.`;
        clipM.addEventListener("click", () => {
          abrirModalRecortarMusica();
        });
      }
      pistaMusica.appendChild(clipM);
    }
  }
}


// =============================================================================
// 3. ADJUNTAR ARCHIVOS DE VIDEO Y AUDIO (Subida con estado de carga inline)
// =============================================================================

inputArchivoEscena.addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file || indiceEscenaParaSubir < 0) return;

  const idx = indiceEscenaParaSubir;
  const extSubida = (file.name.includes(".") ? file.name.substring(file.name.lastIndexOf(".")).toLowerCase() : ".mp4");
  const esImgSubida = /\.(jpg|jpeg|png|webp|bmp)$/i.test(extSubida);
  const nombreDestino = `escena-${idx + 1}${extSubida}`;

  // Estado inline de carga en el botón de la tarjeta
  const btnSubir = document.querySelector(`.btn-adjuntar-escena[data-index="${idx}"]`);
  let textoOriginal = "";
  if (btnSubir) {
    textoOriginal = btnSubir.innerHTML;
    btnSubir.innerHTML = "⏳ Subiendo...";
    btnSubir.style.pointerEvents = "none";
    btnSubir.style.opacity = "0.7";
  }

  const formData = new FormData();
  formData.append("canal", canalActual);
  formData.append("proyecto", proyectoActual);
  formData.append("nombre_destino", nombreDestino);
  formData.append("indice_escena", String(idx));
  formData.append("archivo", file);

  try {
    const res = await fetch("/api/subir_escena", {
      method: "POST",
      body: formData
    });
    const data = await res.json();
    if (data.ok) {
      mostrarNotificacion(`✓ ${esImgSubida ? 'Imagen' : 'Video'} Escena ${idx + 1} (${data.nombre}) cargada correctamente`);
      await cargarProyecto(canalActual, proyectoActual);
      seleccionarEscena(idx, true);
    } else {
      mostrarNotificacion("Error al subir archivo: " + data.error, "error");
      if (btnSubir) {
        btnSubir.innerHTML = textoOriginal;
        btnSubir.style.pointerEvents = "auto";
        btnSubir.style.opacity = "1";
      }
    }
  } catch (err) {
    mostrarNotificacion("Error de conexión al subir archivo", "error");
    if (btnSubir) {
      btnSubir.innerHTML = textoOriginal;
      btnSubir.style.pointerEvents = "auto";
      btnSubir.style.opacity = "1";
    }
  } finally {
    inputArchivoEscena.value = "";
    indiceEscenaParaSubir = -1;
  }
});

inputArchivoAudio.addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file || indiceAudioParaSubir < 0) return;

  const idx = indiceAudioParaSubir;
  const ext = file.name.substring(file.name.lastIndexOf(".")) || ".mp3";
  const nombreDestino = `escena-${idx + 1}${ext}`;

  // Estado inline de carga en el botón de la tarjeta
  const btnSubir = document.querySelector(`.btn-adjuntar-audio[data-index="${idx}"]`);
  let textoOriginal = "";
  if (btnSubir) {
    textoOriginal = btnSubir.innerHTML;
    btnSubir.innerHTML = "⏳ Subiendo...";
    btnSubir.style.pointerEvents = "none";
    btnSubir.style.opacity = "0.7";
  }

  const formData = new FormData();
  formData.append("canal", canalActual);
  formData.append("proyecto", proyectoActual);
  formData.append("nombre_destino", nombreDestino);
  formData.append("archivo", file);

  try {
    const res = await fetch("/api/subir_audio", {
      method: "POST",
      body: formData
    });
    const data = await res.json();
    if (data.ok) {
      mostrarNotificacion(`✓ Audio Escena ${idx + 1} (${data.nombre}) incorporado correctamente`);
      await cargarProyecto(canalActual, proyectoActual);
    } else {
      mostrarNotificacion("Error al subir audio: " + data.error, "error");
      if (btnSubir) {
        btnSubir.innerHTML = textoOriginal;
        btnSubir.style.pointerEvents = "auto";
        btnSubir.style.opacity = "1";
      }
    }
  } catch (err) {
    mostrarNotificacion("Error de red al subir audio", "error");
    if (btnSubir) {
      btnSubir.innerHTML = textoOriginal;
      btnSubir.style.pointerEvents = "auto";
      btnSubir.style.opacity = "1";
    }
  } finally {
    inputArchivoAudio.value = "";
    indiceAudioParaSubir = -1;
  }
});

// Subida y control de Música / Canción continua para todo el video
if (btnAdjuntarMusica && inputArchivoMusica) {
  btnAdjuntarMusica.addEventListener("click", () => {
    if (!canalActual || !proyectoActual) {
      mostrarNotificacion("Selecciona un proyecto primero.", "info");
      return;
    }
    inputArchivoMusica.click();
  });

  inputArchivoMusica.addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const textoPrevio = textoMusicaFondo ? textoMusicaFondo.textContent : "";
    if (textoMusicaFondo) textoMusicaFondo.textContent = "⏳ Subiendo...";
    if (btnAdjuntarMusica) btnAdjuntarMusica.style.pointerEvents = "none";

    const formData = new FormData();
    formData.append("canal", canalActual);
    formData.append("proyecto", proyectoActual);
    formData.append("nombre_destino", file.name);
    formData.append("archivo", file);

    try {
      const res = await fetch("/api/subir_musica", {
        method: "POST",
        body: formData
      });
      if (!res.ok) {
        throw new Error(`HTTP ${res.status} (asegúrate de haber reiniciado iniciar_editor.bat)`);
      }
      const data = await res.json();
      if (data.ok) {
        const durNueva = data.duracion || 0;
        if (datosProyecto) {
          datosProyecto.musica_fondo = data.nombre;
          datosProyecto.duracion_musica = durNueva;
          if (!datosProyecto.duraciones_musica_escenas) datosProyecto.duraciones_musica_escenas = {};
          datosProyecto.duraciones_musica_escenas[data.nombre] = durNueva;
          if (!datosProyecto.canciones_disponibles) datosProyecto.canciones_disponibles = [];
          if (!datosProyecto.canciones_disponibles.some(c => c.nombre.toLowerCase() === data.nombre.toLowerCase())) {
            datosProyecto.canciones_disponibles.push({
              nombre: data.nombre,
              carpeta: data.carpeta_destino || datosProyecto.carpeta_musica_canal || "musica de fondo",
              origen: "canal",
              duracion: durNueva
            });
          }
          if (datosProyecto.guion) {
            datosProyecto.guion.musica_fondo = data.nombre;
            datosProyecto.guion.inicio_musica = 0;
            datosProyecto.guion.fin_musica = 0;
            datosProyecto.guion.velocidad_musica = 1.0;
          }
        }
        // Si la voz está desactivada y el volumen de música estaba en fondo (35%), subirlo automáticamente a 100% para comodidad
        const sinVozActiva = (checkSinVoz && checkSinVoz.checked) || (selectVolumenVoz && selectVolumenVoz.value === "0");
        if (sinVozActiva && selectVolumenMusica && selectVolumenMusica.value === "0.35") {
          selectVolumenMusica.value = "1.0";
        }
        actualizarUIMusica();
        actualizarLineaTiempo();
        await guardarGuion(true);
        const destCarp = data.carpeta_destino || datosProyecto?.carpeta_musica_canal || "carpeta del canal";
        mostrarNotificacion(`📥 '${data.nombre}' guardada en '${destCarp}' (${canalActual}) y aplicada al video.`);
      } else {
        if (textoMusicaFondo) textoMusicaFondo.textContent = textoPrevio;
        mostrarNotificacion("Error al subir música: " + data.error, "error");
      }
    } catch (err) {
      console.error("Error subiendo música:", err);
      if (textoMusicaFondo) textoMusicaFondo.textContent = textoPrevio;
      mostrarNotificacion("Error al subir música: " + (err.message || "Sin conexión con el servidor"), "error");
    } finally {
      if (btnAdjuntarMusica) btnAdjuntarMusica.style.pointerEvents = "auto";
      inputArchivoMusica.value = "";
    }
  });
}

if (selectMusicaCanal) {
  selectMusicaCanal.addEventListener("change", async () => {
    if (!datosProyecto || !datosProyecto.guion) return;
    const elegida = selectMusicaCanal.value;
    if (!elegida) {
      if (btnQuitarMusica) btnQuitarMusica.click();
      return;
    }
    const durConocida = (datosProyecto.duraciones_musica_escenas && datosProyecto.duraciones_musica_escenas[elegida]) || 0;
    datosProyecto.musica_fondo = elegida;
    datosProyecto.duracion_musica = durConocida;
    datosProyecto.guion.musica_fondo = elegida;
    datosProyecto.guion.inicio_musica = 0;
    datosProyecto.guion.fin_musica = 0;
    datosProyecto.guion.velocidad_musica = 1.0;

    const sinVozActiva = (checkSinVoz && checkSinVoz.checked) || (selectVolumenVoz && selectVolumenVoz.value === "0");
    if (sinVozActiva && selectVolumenMusica && selectVolumenMusica.value === "0.35") {
      selectVolumenMusica.value = "1.0";
      datosProyecto.guion.volumen_musica = 1.0;
    }
    if (musicaPreview) {
      musicaPreview.pause();
      musicaPreview.removeAttribute("src");
      musicaPreview.removeAttribute("data-src");
    }
    actualizarUIMusica();
    actualizarLineaTiempo();
    await guardarGuion(true);
    mostrarNotificacion(`🎵 Música seleccionada: '${elegida}'.`);
  });
}

if (btnQuitarMusica) {
  btnQuitarMusica.addEventListener("click", async () => {
    if (!canalActual || !proyectoActual) return;
    try {
      const res = await fetch("/api/quitar_musica", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ canal: canalActual, proyecto: proyectoActual })
      });
      const data = await res.json();
      if (data.ok) {
        if (datosProyecto) {
          datosProyecto.musica_fondo = null;
          datosProyecto.duracion_musica = 0;
          if (datosProyecto.guion) {
            datosProyecto.guion.musica_fondo = "";
            datosProyecto.guion.inicio_musica = 0;
            datosProyecto.guion.velocidad_musica = 1.0;
          }
        }
        if (musicaPreview) {
          musicaPreview.pause();
          musicaPreview.removeAttribute("src");
          musicaPreview.removeAttribute("data-src");
        }
        actualizarUIMusica();
        actualizarLineaTiempo();
        mostrarNotificacion("Música de fondo removida del proyecto.", "info");
      }
    } catch (err) {
      mostrarNotificacion("Error al quitar música", "error");
    }
  });
}

if (selectVolumenMusica) {
  selectVolumenMusica.addEventListener("change", () => {
    const volMus = parseFloat(selectVolumenMusica.value);
    if (datosProyecto && datosProyecto.guion) {
      datosProyecto.guion.volumen_musica = volMus;
    }
    if (musicaPreview) {
      musicaPreview.volume = Math.min(1, Math.max(0, volMus));
    }
    actualizarLineaTiempo();
  });
}

async function quitarMusicaDeEscena(idx) {
  if (!canalActual || !proyectoActual || !datosProyecto?.guion?.escenas?.[idx]) return;
  try {
    const res = await fetch("/api/quitar_musica_escena", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ canal: canalActual, proyecto: proyectoActual, indice_escena: idx })
    });
    const data = await res.json();
    if (data.ok) {
      const esc = datosProyecto.guion.escenas[idx];
      esc.musica = "";
      esc.inicio_musica = 0;
      esc.velocidad_musica = 1.0;
      if (idx === escenaSeleccionadaIdx) detenerMusicaEscena();
      if (modoModalMusica === "escena" && indiceEscenaModalMusica === idx) {
        cancionTempModalEscena = "";
        if (btnQuitarMusicaEscenaModal) btnQuitarMusicaEscenaModal.style.display = "none";
        if (selectCancionExistenteEscena) selectCancionExistenteEscena.value = "";
        cargarAudioEnModalRecorte("", 0, 1.0, 0);
      }
      renderizarProyecto();
      mostrarNotificacion(`Música removida de la Escena #${idx + 1}.`, "info");
    }
  } catch (err) {
    mostrarNotificacion("Error al quitar música de la escena", "error");
  }
}

if (inputArchivoMusicaEscena) {
  inputArchivoMusicaEscena.addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file || indiceEscenaModalMusica < 0) return;

    const idx = indiceEscenaModalMusica;
    const textoPrevio = btnSubirMusicaEscenaModal ? btnSubirMusicaEscenaModal.textContent : "📁 Subir MP3";
    if (btnSubirMusicaEscenaModal) {
      btnSubirMusicaEscenaModal.textContent = "⏳ Subiendo...";
      btnSubirMusicaEscenaModal.disabled = true;
    }

    const formData = new FormData();
    formData.append("canal", canalActual);
    formData.append("proyecto", proyectoActual);
    formData.append("nombre_destino", file.name);
    formData.append("indice_escena", String(idx));
    formData.append("archivo", file);

    try {
      const res = await fetch("/api/subir_musica_escena", {
        method: "POST",
        body: formData
      });
      if (!res.ok) throw new Error(`HTTP ${res.status} (reinicia iniciar_editor.bat)`);
      const data = await res.json();
      if (data.ok) {
        cancionTempModalEscena = data.nombre;
        const durNueva = data.duracion || 0;
        if (datosProyecto) {
          if (!datosProyecto.duraciones_musica_escenas) datosProyecto.duraciones_musica_escenas = {};
          datosProyecto.duraciones_musica_escenas[data.nombre] = durNueva;
          if (!datosProyecto.canciones_disponibles) datosProyecto.canciones_disponibles = [];
          if (!datosProyecto.canciones_disponibles.some(c => c.nombre.toLowerCase() === data.nombre.toLowerCase())) {
            datosProyecto.canciones_disponibles.push({ nombre: data.nombre, carpeta: "musica_escenas", duracion: durNueva });
          }
          const esc = datosProyecto.guion?.escenas?.[idx];
          if (esc) {
            esc.musica = data.nombre;
            esc.inicio_musica = 0;
            esc.velocidad_musica = 1.0;
          }
        }
        poblarSelectCancionesProyecto(data.nombre);
        if (inputInicioMusica) inputInicioMusica.value = "0";
        if (selectVelocidadMusica) selectVelocidadMusica.value = "1.0";
        if (btnQuitarMusicaEscenaModal) btnQuitarMusicaEscenaModal.style.display = "inline-flex";
        cargarAudioEnModalRecorte(data.nombre, 0, 1.0, durNueva);
        renderizarProyecto();
        const destCarpE = data.carpeta_destino || datosProyecto?.carpeta_musica_canal || "carpeta del canal";
        mostrarNotificacion(`📥 '${data.nombre}' guardada en '${destCarpE}' y asignada a la Escena #${idx + 1}.`);
      } else {
        mostrarNotificacion("Error al subir música: " + data.error, "error");
      }
    } catch (err) {
      mostrarNotificacion("Error al subir música de escena: " + (err.message || err), "error");
    } finally {
      if (btnSubirMusicaEscenaModal) {
        btnSubirMusicaEscenaModal.textContent = textoPrevio;
        btnSubirMusicaEscenaModal.disabled = false;
      }
      inputArchivoMusicaEscena.value = "";
    }
  });
}


// =============================================================================
// 4. GUARDAR GUION Y PROCESAR EDICIÓN
// =============================================================================

async function guardarGuion(silencioso = false) {
  if (!datosProyecto || !datosProyecto.guion) return;

  datosProyecto.guion.voz = selectVoz.value;
  if (selectFormato) {
    datosProyecto.guion.formato = selectFormato.value;
  }
  if (selectEncuadre) {
    datosProyecto.guion.encuadre = selectEncuadre.value;
  }
  if (selectTransicion) {
    datosProyecto.guion.transicion = selectTransicion.value;
  }
  datosProyecto.guion.duracion_transicion = obtenerDuracionTransicion();
  if (checkSinTexto) {
    datosProyecto.guion.sin_texto = checkSinTexto.checked;
  }
  if (checkSinVoz) {
    datosProyecto.guion.sin_voz = checkSinVoz.checked;
  }
  if (selectVolumenVideo) {
    datosProyecto.guion.volumen_video = parseFloat(selectVolumenVideo.value);
  }
  if (selectVolumenVoz) {
    datosProyecto.guion.volumen_voz = parseFloat(selectVolumenVoz.value);
  }
  if (datosProyecto.musica_fondo !== undefined) {
    datosProyecto.guion.musica_fondo = datosProyecto.musica_fondo || "";
  }
  if (selectVolumenMusica) {
    datosProyecto.guion.volumen_musica = parseFloat(selectVolumenMusica.value);
  }
  datosProyecto.guion.inicio_musica = obtenerInicioMusica();
  datosProyecto.guion.fin_musica = obtenerFinMusica();
  datosProyecto.guion.velocidad_musica = obtenerVelocidadMusica();
  datosProyecto.guion.velocidad_video = obtenerVelocidadVideo();
  datosProyecto.guion.estilo_texto = obtenerEstiloTextoActual();

  try {
    const res = await fetch("/api/proyecto/guardar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        canal: canalActual,
        proyecto: proyectoActual,
        guion: datosProyecto.guion
      })
    });
    const data = await res.json();
    if (!silencioso) {
      if (data.ok) mostrarNotificacion("✓ Guion guardado correctamente");
      else mostrarNotificacion("Error al guardar: " + data.error, "error");
    }
  } catch (err) {
    if (!silencioso) mostrarNotificacion("Error de red al guardar: " + err, "error");
  }
}

btnGuardarGuion.addEventListener("click", () => guardarGuion(false));

if (btnAutoEfectosImagenes) {
  btnAutoEfectosImagenes.addEventListener("click", (e) => {
    e.preventDefault();
    asignarEfectosAleatoriosImagenesUI();
  });
}

async function agregarNuevaEscena() {
  if (!datosProyecto || !datosProyecto.guion) {
    mostrarNotificacion("Espera a que cargue el proyecto o crea uno.", "info");
    return;
  }
  if (!datosProyecto.guion.escenas) datosProyecto.guion.escenas = [];
  const escenas = datosProyecto.guion.escenas;
  const nextNum = escenas.length + 1;
  const nuevaEscena = {
    video: `escena-${nextNum}.mp4`,
    texto_pantalla: `ESCENA ${nextNum}`,
    texto_voz: `Texto narrado para la escena ${nextNum}...`,
    activa: true
  };
  escenas.push(nuevaEscena);

  // Guardar en guion.json en disco automáticamente
  await guardarGuion(true);

  renderizarProyecto();
  seleccionarEscena(escenas.length - 1, false);
  mostrarNotificacion(`✓ Escena ${nextNum} añadida y guardada al guion`);

  if (contenedorEscenas) {
    setTimeout(() => {
      contenedorEscenas.scrollTop = contenedorEscenas.scrollHeight;
    }, 100);
  }
  const timelineBody = document.querySelector(".timeline-body");
  if (timelineBody) {
    setTimeout(() => {
      timelineBody.scrollLeft = timelineBody.scrollWidth;
    }, 100);
  }
}

if (btnAgregarEscena) {
  btnAgregarEscena.addEventListener("click", (e) => {
    e.preventDefault();
    agregarNuevaEscena();
  });
}

selectVolumenVideo.addEventListener("change", () => {
  actualizarLineaTiempo();
});

selectVolumenVoz.addEventListener("change", () => {
  const muteado = (selectVolumenVoz.value === "0");
  selectVoz.disabled = muteado;
  if (checkSinVoz) checkSinVoz.checked = muteado;
  actualizarLineaTiempo();
});

if (checkSinVoz) {
  checkSinVoz.addEventListener("change", () => {
    const desactivada = checkSinVoz.checked;
    selectVoz.disabled = desactivada;
    selectVolumenVoz.disabled = desactivada;
    if (desactivada) {
      selectVolumenVoz.value = "0";
    } else if (selectVolumenVoz.value === "0") {
      selectVolumenVoz.value = "1.5";
    }
    actualizarLineaTiempo();
  });
}

if (checkSinTexto) {
  checkSinTexto.addEventListener("change", () => {
    if (datosProyecto && datosProyecto.guion) {
      datosProyecto.guion.sin_texto = checkSinTexto.checked;
    }
    screenOverlayText.textContent = checkSinTexto.checked ? "" : (datosProyecto.guion?.escenas?.[escenaSeleccionadaIdx]?.texto_pantalla || "");
    aplicarEstiloTextoEnVivo();
    actualizarLineaTiempo();
  });
}

// Modal flotante de Estilo de Texto en Pantalla
if (btnToggleEstiloTexto && modalEstiloTexto) {
  btnToggleEstiloTexto.addEventListener("click", () => {
    if (checkSinTexto && checkSinTexto.checked) {
      checkSinTexto.checked = false;
      if (datosProyecto && datosProyecto.guion) {
        datosProyecto.guion.sin_texto = false;
        screenOverlayText.textContent = datosProyecto.guion.escenas?.[escenaSeleccionadaIdx]?.texto_pantalla || "";
      }
      actualizarLineaTiempo();
    }
    aplicarEstiloTextoEnVivo();
    modalEstiloTexto.style.display = "flex";
  });
}

if (btnCerrarModalEstiloTexto && modalEstiloTexto) {
  btnCerrarModalEstiloTexto.addEventListener("click", async () => {
    modalEstiloTexto.style.display = "none";
    await guardarGuion(true);
  });
}

document.querySelectorAll(".btn-text-preset").forEach(btn => {
  btn.addEventListener("click", () => {
    aplicarPresetTexto(btn.dataset.preset);
  });
});

[selectFuenteTexto, inputColorTexto, checkBordeTexto, checkFondoTexto, inputColorFondoTexto, selectOpacidadFondoTexto, selectTamanoTexto, selectPosicionTexto].forEach(el => {
  if (!el) return;
  el.addEventListener("input", aplicarEstiloTextoEnVivo);
  el.addEventListener("change", aplicarEstiloTextoEnVivo);
});

if (btnNegritaTexto) {
  btnNegritaTexto.addEventListener("click", () => {
    btnNegritaTexto.classList.toggle("active");
    aplicarEstiloTextoEnVivo();
  });
}

btnComenzarEdicion.addEventListener("click", async () => {
  if (!canalActual || !proyectoActual) {
    mostrarNotificacion("Selecciona un canal y proyecto primero.", "info");
    return;
  }

  const escenasActivas = (datosProyecto?.guion?.escenas || []).filter(e => e.activa !== false);
  if (escenasActivas.length === 0) {
    mostrarNotificacion("Debes marcar al menos una escena para comenzar la edición.", "info");
    return;
  }

  // Guardar guion actual antes de iniciar
  await guardarGuion(true);

  // Mostrar modal de render
  overlayRender.style.display = "flex";
  renderProgressBar.style.width = "0%";
  renderEstado.textContent = "Iniciando renderizado con FFmpeg...";
  renderLogOutput.textContent = "Preparando pistas de audio, video y fuentes...\n";
  renderAcciones.style.display = "none";

  const volVid = parseFloat(selectVolumenVideo.value);
  const volVoz = parseFloat(selectVolumenVoz.value);
  const sinVoz = (checkSinVoz && checkSinVoz.checked) || (volVoz === 0);
  const formatoSeleccionado = selectFormato ? selectFormato.value : "9:16";
  const encuadreSeleccionado = selectEncuadre ? selectEncuadre.value : "cover";
  const transicionSeleccionada = selectTransicion ? selectTransicion.value : "fade";
  const duracionTransicionSeleccionada = obtenerDuracionTransicion();
  const musicaSeleccionada = datosProyecto ? (datosProyecto.musica_fondo || "") : "";
  const volMusica = selectVolumenMusica ? parseFloat(selectVolumenMusica.value) : 0.35;
  const inicioMusicaSeleccionado = obtenerInicioMusica();
  const finMusicaSeleccionado = obtenerFinMusica();
  const velocidadMusicaSeleccionada = obtenerVelocidadMusica();
  const velocidadVideoSeleccionada = obtenerVelocidadVideo();

  try {
    const res = await fetch("/api/comenzar_edicion", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        canal: canalActual,
        proyecto: proyectoActual,
        voz: selectVoz.value,
        sin_texto: checkSinTexto.checked,
        sin_voz: sinVoz,
        volumen_video: volVid,
        volumen_voz: volVoz,
        formato: formatoSeleccionado,
        encuadre: encuadreSeleccionado,
        transicion: transicionSeleccionada,
        duracion_transicion: duracionTransicionSeleccionada,
        musica_fondo: musicaSeleccionada,
        volumen_musica: volMusica,
        inicio_musica: inicioMusicaSeleccionado,
        fin_musica: finMusicaSeleccionado,
        velocidad_musica: velocidadMusicaSeleccionada,
        velocidad_video: velocidadVideoSeleccionada,
        estilo_texto: obtenerEstiloTextoActual(),
        usar_marca_agua: marcaAguaCanalActual ? Boolean(marcaAguaCanalActual.activa && marcaAguaCanalActual.existe) : false
      })
    });
    const data = await res.json();

    if (!data.ok) {
      renderEstado.textContent = "Error al iniciar: " + data.error;
      renderLogOutput.textContent += "\n❌ " + data.error;
      renderAcciones.style.display = "flex";
      return;
    }

    iniciarSondeoProgreso();
  } catch (err) {
    renderEstado.textContent = "Error de conexión: " + err;
    renderAcciones.style.display = "flex";
  }
});

function iniciarSondeoProgreso() {
  if (intervaloPollingRender) clearInterval(intervaloPollingRender);

  intervaloPollingRender = setInterval(async () => {
    try {
      const res = await fetch("/api/estado_edicion");
      const estado = await res.json();

      renderProgressBar.style.width = `${estado.progreso}%`;
      renderEstado.textContent = estado.mensaje;
      renderLogOutput.textContent = estado.logs.join("\n");
      renderLogOutput.scrollTop = renderLogOutput.scrollHeight;

      if (estado.finalizado) {
        clearInterval(intervaloPollingRender);
        renderAcciones.style.display = "flex";
        if (estado.exito) {
          renderTitulo.textContent = "🎉 ¡Edición Completada Exitosamente!";
          if (estado.ruta_video_final) {
            renderRutaSalida.style.display = "block";
            renderRutaSalida.textContent = "📍 Ubicación: " + estado.ruta_video_final;
          }
          // Recargar datos
          cargarProyecto(canalActual, proyectoActual);
        } else {
          renderTitulo.textContent = "❌ Error en la Edición";
        }
      }
    } catch (err) {
      console.error("Error al sondear estado:", err);
    }
  }, 600);
}

btnCerrarRender.addEventListener("click", () => {
  overlayRender.style.display = "none";
});

btnDescargarVideoFinal.addEventListener("click", () => {
  if (!canalActual || !proyectoActual) return;
  window.location.href = `/api/descargar_video?canal=${encodeURIComponent(canalActual)}&proyecto=${encodeURIComponent(proyectoActual)}`;
});

btnAbrirCarpetaSalida.addEventListener("click", async () => {
  await fetch("/api/abrir_carpeta", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ canal: canalActual, proyecto: proyectoActual })
  });
});


// =============================================================================
// 5. EVENTOS DE CANALES Y MODAL NUEVO PROYECTO
// =============================================================================

function actualizarPreviewCarpeta() {
  const num = nuevoNumeroVideo.value || "1";
  const nombre = nuevoNombreCorto.value.trim() || "pequi video";
  const fecha = nuevaFechaPub.value.trim() || "22 nov 26";
  previewNombreCarpeta.textContent = `v${num} ${nombre} ${fecha}`;
}

function configurarEventos() {
  selectCanal.addEventListener("change", async (e) => {
    canalActual = e.target.value;
    const res = await fetch("/api/canales");
    const data = await res.json();
    const canalObj = data.canales.find(c => c.nombre === canalActual);
    if (canalObj) {
      marcaAguaCanalActual = canalObj.marca_agua || null;
      actualizarUIMarcaAgua();
      actualizarSelectorProyectos(canalObj.proyectos);
    }
  });

  if (btnConfigurarMarcaAgua && modalMarcaAgua) {
    btnConfigurarMarcaAgua.addEventListener("click", async () => {
      if (!canalActual) {
        mostrarNotificacion("Selecciona un canal primero.", "info");
        return;
      }
      try {
        const res = await fetch(`/api/marca_agua?canal=${encodeURIComponent(canalActual)}`);
        marcaAguaCanalActual = await res.json();
      } catch (err) {
        console.warn("Error consultando marca de agua:", err);
      }
      pintarModalMarcaAgua();
      modalMarcaAgua.style.display = "flex";
    });
  }

  if (btnCerrarModalWm && modalMarcaAgua) {
    btnCerrarModalWm.addEventListener("click", () => {
      modalMarcaAgua.style.display = "none";
    });
  }

  if (btnSubirLogoCanal && inputArchivoMarcaAgua) {
    btnSubirLogoCanal.addEventListener("click", () => {
      inputArchivoMarcaAgua.click();
    });

    inputArchivoMarcaAgua.addEventListener("change", async (e) => {
      const file = e.target.files[0];
      if (!file || !canalActual) return;

      const txtPrev = btnSubirLogoCanal.textContent;
      btnSubirLogoCanal.textContent = "⏳ Subiendo logo...";
      btnSubirLogoCanal.disabled = true;

      const fd = new FormData();
      fd.append("canal", canalActual);
      fd.append("nombre_destino", file.name);
      fd.append("archivo", file);

      try {
        const res = await fetch("/api/marca_agua/subir", { method: "POST", body: fd });
        const data = await res.json();
        if (data.ok) {
          marcaAguaCanalActual = data.marca_agua;
          pintarModalMarcaAgua();
          actualizarUIMarcaAgua(true);
          mostrarNotificacion(`🏷️ Logo predeterminado guardado para '${canalActual}'.`);
        } else {
          mostrarNotificacion("Error al subir logo: " + data.error, "error");
        }
      } catch (err) {
        mostrarNotificacion("Error de conexión al subir logo", "error");
      } finally {
        btnSubirLogoCanal.textContent = txtPrev;
        btnSubirLogoCanal.disabled = false;
        inputArchivoMarcaAgua.value = "";
      }
    });
  }

  if (btnQuitarLogoCanal) {
    btnQuitarLogoCanal.addEventListener("click", async () => {
      if (!canalActual) return;
      try {
        const res = await fetch("/api/marca_agua/quitar", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ canal: canalActual })
        });
        const data = await res.json();
        if (data.ok) {
          marcaAguaCanalActual = data.marca_agua;
          pintarModalMarcaAgua();
          actualizarUIMarcaAgua(true);
          mostrarNotificacion(`Marca de agua eliminada de '${canalActual}'.`, "info");
        }
      } catch (err) {
        mostrarNotificacion("Error al quitar logo", "error");
      }
    });
  }

  if (btnGuardarConfigWm) {
    btnGuardarConfigWm.addEventListener("click", async () => {
      if (!canalActual) return;
      try {
        const res = await fetch("/api/marca_agua/config", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            canal: canalActual,
            activa: wmActivaDefecto ? wmActivaDefecto.checked : true,
            posicion: wmPosicion ? wmPosicion.value : "abajo_der",
            tamano: wmTamano ? parseInt(wmTamano.value) : 14,
            opacidad: wmOpacidad ? parseFloat(wmOpacidad.value) : 0.8
          })
        });
        const data = await res.json();
        if (data.ok) {
          marcaAguaCanalActual = data.marca_agua;
          actualizarUIMarcaAgua(true);
          modalMarcaAgua.style.display = "none";
          mostrarNotificacion(`✓ Marca de agua configurada para el canal '${canalActual}'.`);
        } else {
          mostrarNotificacion("Error: " + data.error, "error");
        }
      } catch (err) {
        mostrarNotificacion("Error de conexión al guardar configuración", "error");
      }
    });
  }

  selectProyecto.addEventListener("change", (e) => {
    proyectoActual = e.target.value;
    cargarProyecto(canalActual, proyectoActual);
  });

  // Escuchar cambios en los campos para actualizar la vista previa en vivo del nombre de carpeta
  nuevoNumeroVideo.addEventListener("input", actualizarPreviewCarpeta);
  nuevoNombreCorto.addEventListener("input", actualizarPreviewCarpeta);
  nuevaFechaPub.addEventListener("input", actualizarPreviewCarpeta);

  // Modal Configurar Ubicación de Carpeta
  const btnConfigurarRutaCanal = document.getElementById("btnConfigurarRutaCanal");
  const modalConfigurarRuta = document.getElementById("modalConfigurarRuta");
  const configCanalNombre = document.getElementById("configCanalNombre");
  const configRutaCarpeta = document.getElementById("configRutaCarpeta");
  const btnCancelarConfigRuta = document.getElementById("btnCancelarConfigRuta");
  const btnGuardarConfigRuta = document.getElementById("btnGuardarConfigRuta");

  btnConfigurarRutaCanal.addEventListener("click", async () => {
    configCanalNombre.value = canalActual;
    const res = await fetch("/api/canales");
    const data = await res.json();
    const cObj = data.canales.find(c => c.nombre === canalActual);
    configRutaCarpeta.value = cObj ? cObj.ruta : "";
    modalConfigurarRuta.style.display = "flex";
  });

  btnCancelarConfigRuta.addEventListener("click", () => {
    modalConfigurarRuta.style.display = "none";
  });

  btnGuardarConfigRuta.addEventListener("click", async () => {
    const canal = configCanalNombre.value.trim();
    const ruta = configRutaCarpeta.value.trim();
    if (!canal || !ruta) {
      mostrarNotificacion("Por favor ingresa la ruta de la carpeta.", "info");
      return;
    }

    try {
      const res = await fetch("/api/canales/configurar_ruta", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ canal, ruta })
      });
      const data = await res.json();
      if (data.ok) {
        modalConfigurarRuta.style.display = "none";
        mostrarNotificacion("✓ Ubicación vinculada correctamente a: " + data.ruta);
        await cargarCanales(canal);
      } else {
        mostrarNotificacion("Error: " + data.error, "error");
      }
    } catch (err) {
      mostrarNotificacion("Error de conexión: " + err, "error");
    }
  });

  btnNuevoProyecto.addEventListener("click", async () => {
    nuevoCanalNombre.value = canalActual || "kids studio";
    
    // Consultar el siguiente número correlativo al backend
    try {
      const res = await fetch(`/api/siguiente_video?canal=${encodeURIComponent(nuevoCanalNombre.value)}`);
      const data = await res.json();
      nuevoNumeroVideo.value = data.numero || 1;
      nuevaFechaPub.value = data.fecha_sugerida || "22 nov 26";
      nuevoNombreCorto.value = (nuevoCanalNombre.value || "").toLowerCase().includes("kids") ? "pequi " : "";
      actualizarPreviewCarpeta();
    } catch (err) {
      console.warn("No se pudo obtener siguiente número:", err);
    }
    
    modalNuevoProyecto.style.display = "flex";
  });

  btnCancelarNuevoProyecto.addEventListener("click", () => {
    modalNuevoProyecto.style.display = "none";
  });

  btnConfirmarNuevoProyecto.addEventListener("click", async () => {
    const canal = nuevoCanalNombre.value.trim();
    const numero = nuevoNumeroVideo.value;
    const nombreCorto = nuevoNombreCorto.value.trim();
    const fecha = nuevaFechaPub.value.trim();

    if (!canal || !nombreCorto) {
      mostrarNotificacion("Por favor ingresa el canal y el nombre corto del video.", "info");
      return;
    }

    try {
      const res = await fetch("/api/canales/crear", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          canal: canal,
          numero: numero,
          nombre_corto: nombreCorto,
          fecha: fecha
        })
      });
      const data = await res.json();
      if (data.ok) {
        modalNuevoProyecto.style.display = "none";
        mostrarNotificacion(`✓ Video creado: v${numero} ${nombreCorto}`);
        const nombreProyectoCreado = data.nombre_proyecto || `v${numero} ${nombreCorto} ${fecha}`;
        // Recargar canales conservando el canal elegido y seleccionando el proyecto recién creado
        await cargarCanales(canal, nombreProyectoCreado);
      } else {
        mostrarNotificacion("Error: " + data.error, "error");
      }
    } catch (err) {
      mostrarNotificacion("Error de conexión: " + err, "error");
    }
  });

  // Modo compilado
  btnAbrirCompilador.addEventListener("click", () => {
    modalCompilador.style.display = "flex";
  });

  btnCerrarCompilador.addEventListener("click", () => {
    modalCompilador.style.display = "none";
  });

  const btnAutocompletarVideosCompilador = document.getElementById("btnAutocompletarVideosCompilador");
  if (btnAutocompletarVideosCompilador) {
    btnAutocompletarVideosCompilador.addEventListener("click", () => {
      if (!datosProyecto || !datosProyecto.guion) return;
      const textarea = document.getElementById("compiladorListaVideos");
      const rutas = [];
      const escenas = datosProyecto.guion.escenas || [];
      escenas.forEach((escena) => {
        if (escena.activa !== false) {
          rutas.push(`${canalActual}/${proyectoActual}/escenas/${escena.video}`);
        }
      });
      if (rutas.length > 0) {
        textarea.value = rutas.join("\n");
        mostrarNotificacion(`✓ ${rutas.length} escenas añadidas a la lista`);
      } else {
        mostrarNotificacion("No hay escenas activas en el proyecto actual", "info");
      }
    });
  }

  btnEjecutarCompilacion.addEventListener("click", async () => {
    const texto = document.getElementById("compiladorListaVideos").value.trim();
    const salida = document.getElementById("compiladorNombreSalida").value.trim() || "compilacion_larga.mp4";
    const lineas = texto.split("\n").map(l => l.trim()).filter(l => l.length > 0);

    if (lineas.length === 0) {
      mostrarNotificacion("Ingresa al menos una ruta de video.", "info");
      return;
    }

    modalCompilador.style.display = "none";
    overlayRender.style.display = "flex";
    renderProgressBar.style.width = "20%";
    renderEstado.textContent = "Compilando videos seleccionados...";
    renderLogOutput.textContent = `Uniendo ${lineas.length} videos en '${salida}'...\n`;
    renderAcciones.style.display = "none";

    const formatoComp = compiladorFormato ? compiladorFormato.value : "16:9";
    const transComp = compiladorTransicion ? compiladorTransicion.value : "fade";
    const durComp = compiladorDuracionTransicion ? parseFloat(compiladorDuracionTransicion.value) : 0.5;

    try {
      const res = await fetch("/api/compilar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          videos: lineas,
          salida: salida,
          formato: formatoComp,
          transicion: transComp,
          duracion_transicion: durComp
        })
      });
      const data = await res.json();
      iniciarSondeoProgreso();
    } catch (err) {
      renderEstado.textContent = "Error al iniciar compilación: " + err;
      renderAcciones.style.display = "flex";
    }
  });

  // Eventos de configuración de transición entre escenas
  if (selectTransicion) {
    selectTransicion.addEventListener("change", () => {
      if (datosProyecto && datosProyecto.guion) {
        datosProyecto.guion.transicion = selectTransicion.value;
      }
      actualizarLineaTiempo();
    });
  }

  if (selectDuracionTransicion) {
    selectDuracionTransicion.addEventListener("change", () => {
      if (selectDuracionTransicion.value === "custom") {
        if (inputDuracionTransicion) {
          inputDuracionTransicion.style.display = "inline-block";
          inputDuracionTransicion.focus();
        }
      } else {
        if (inputDuracionTransicion) {
          inputDuracionTransicion.style.display = "none";
          inputDuracionTransicion.value = selectDuracionTransicion.value;
        }
      }
      if (datosProyecto && datosProyecto.guion) {
        datosProyecto.guion.duracion_transicion = obtenerDuracionTransicion();
      }
      actualizarLineaTiempo();
    });
  }

  if (inputDuracionTransicion) {
    inputDuracionTransicion.addEventListener("input", () => {
      if (datosProyecto && datosProyecto.guion) {
        datosProyecto.guion.duracion_transicion = obtenerDuracionTransicion();
      }
      actualizarLineaTiempo();
    });
  }

  // Delegación global para añadir escena
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("#btnAgregarEscena");
    if (btn) {
      e.preventDefault();
      agregarNuevaEscena();
    }
  });

  // Eventos de barra de reproducción en vivo
  if (videoPreview) {
    videoPreview.addEventListener("play", () => actualizarBotonPlayPause(true));
    videoPreview.addEventListener("pause", () => actualizarBotonPlayPause(false));
    videoPreview.addEventListener("timeupdate", () => {
      actualizarIndicadorTiempo();
    });
    videoPreview.addEventListener("loadedmetadata", () => {
      actualizarIndicadorTiempo();
      actualizarBotonPlayPause(!videoPreview.paused);
    });
    videoPreview.addEventListener("ended", () => {
      if (modoSecuenciaCompleta) {
        reproducirPasoSecuencia(indiceSecuenciaActual + 1);
      } else {
        actualizarBotonPlayPause(false);
      }
    });
    videoPreview.addEventListener("error", (e) => {
      if (modoSecuenciaCompleta) {
        console.warn("Error en video durante secuencia completa, avanzando a la siguiente escena:", e);
        reproducirPasoSecuencia(indiceSecuenciaActual + 1);
      }
    });
    videoPreview.addEventListener("click", () => {
      alternarReproduccion();
    });
  }

  if (imagePreview) {
    imagePreview.addEventListener("click", () => {
      alternarReproduccion();
    });
  }

  if (btnPlayPauseVideo) {
    btnPlayPauseVideo.addEventListener("click", (e) => {
      e.preventDefault();
      alternarReproduccion();
    });
  }

  if (overlayPlayButton) {
    overlayPlayButton.addEventListener("click", (e) => {
      e.preventDefault();
      alternarReproduccion();
    });
  }

  if (btnReiniciarVideo) {
    btnReiniciarVideo.addEventListener("click", (e) => {
      e.preventDefault();
      if (modoSecuenciaCompleta) {
        if (musicaPreview && musicaPreview.src) {
          musicaPreview.currentTime = obtenerInicioMusica();
          musicaPreview.play().catch(() => {});
        }
        reproducirPasoSecuencia(0);
      } else if (imagePreview && imagePreview.style.display !== "none") {
        const escena = datosProyecto?.guion?.escenas?.[escenaSeleccionadaIdx];
        aplicarEfectoPreview(imagePreview, escena?.efecto || "none", duracionImagenActual, true);
        reproducirMusicaEscenaActual(escena);
        iniciarTemporizadorImagen(duracionImagenActual, () => detenerMusicaEscena(), 0);
      } else if (videoPreview && videoPreview.src && videoPreview.style.display !== "none") {
        const escena = datosProyecto?.guion?.escenas?.[escenaSeleccionadaIdx];
        videoPreview.currentTime = 0;
        videoPreview.play().then(() => {
          reproducirMusicaEscenaActual(escena);
          actualizarBotonPlayPause(true);
        }).catch(() => {});
      }
    });
  }

  if (btnReproducirTodo) {
    btnReproducirTodo.addEventListener("click", (e) => {
      e.preventDefault();
      alternarReproduccionSecuencia();
    });
  }

  if (btnMuteVideo) {
    btnMuteVideo.addEventListener("click", (e) => {
      e.preventDefault();
      videoPreview.muted = !videoPreview.muted;
      if (audioPreview) audioPreview.muted = videoPreview.muted;
      if (musicaPreview) musicaPreview.muted = videoPreview.muted;
      if (musicaEscenaPreview) musicaEscenaPreview.muted = videoPreview.muted;
      btnMuteVideo.textContent = videoPreview.muted ? "🔇" : "🔊";
      btnMuteVideo.title = videoPreview.muted ? "Activar sonido" : "Silenciar sonido";
    });
  }

  if (videoPreview) {
    videoPreview.addEventListener("loadedmetadata", () => {
      aplicarPitchSeguro(videoPreview, obtenerVelocidadVideo());
    });
    videoPreview.addEventListener("play", () => {
      aplicarPitchSeguro(videoPreview, obtenerVelocidadVideo());
    });
    videoPreview.addEventListener("ended", () => {
      if (!modoSecuenciaCompleta) {
        detenerMusicaEscena();
      }
    });
  }

  if (selectVelocidadVideo) {
    selectVelocidadVideo.addEventListener("change", () => {
      const vv = obtenerVelocidadVideo();
      if (datosProyecto && datosProyecto.guion) {
        datosProyecto.guion.velocidad_video = vv;
      }
      if (videoPreview) aplicarPitchSeguro(videoPreview, vv);
      actualizarLineaTiempo();
      mostrarNotificacion(`⚡ Velocidad de escenas ajustada a ${vv}x (visible en vivo).`, "info");
    });
  }

  // Eventos del Modal de Sincronización (General y Por Escena)
  if (btnSubirMusicaEscenaModal && inputArchivoMusicaEscena) {
    btnSubirMusicaEscenaModal.addEventListener("click", () => {
      inputArchivoMusicaEscena.click();
    });
  }
  if (selectCancionExistenteEscena) {
    selectCancionExistenteEscena.addEventListener("change", () => {
      const elegida = selectCancionExistenteEscena.value;
      cancionTempModalEscena = elegida;
      const durE = (datosProyecto?.duraciones_musica_escenas && elegida) ? (datosProyecto.duraciones_musica_escenas[elegida] || 0) : 0;
      const iniActual = parseFloat(inputInicioMusica ? inputInicioMusica.value : "0") || 0;
      const velActual = parseFloat(selectVelocidadMusica ? selectVelocidadMusica.value : "1.0") || 1.0;
      if (btnQuitarMusicaEscenaModal) btnQuitarMusicaEscenaModal.style.display = elegida ? "inline-flex" : "none";
      cargarAudioEnModalRecorte(elegida, iniActual, velActual, durE);
    });
  }
  if (btnQuitarMusicaEscenaModal) {
    btnQuitarMusicaEscenaModal.addEventListener("click", async () => {
      if (modoModalMusica === "escena" && indiceEscenaModalMusica >= 0) {
        await quitarMusicaDeEscena(indiceEscenaModalMusica);
      }
    });
  }
  if (selectVelocidadMusica) {
    selectVelocidadMusica.addEventListener("change", () => {
      const vm = parseFloat(selectVelocidadMusica.value) || 1.0;
      if (audioRecortePreview) aplicarPitchSeguro(audioRecortePreview, vm);
    });
  }
  if (btnRecortarMusica) {
    btnRecortarMusica.addEventListener("click", abrirModalRecortarMusica);
  }
  if (btnCerrarModalRecorte) {
    btnCerrarModalRecorte.addEventListener("click", cerrarModalRecortarMusica);
  }
  if (modalRecortarMusica) {
    modalRecortarMusica.addEventListener("click", (e) => {
      if (e.target === modalRecortarMusica) cerrarModalRecortarMusica();
    });
  }
  if (musicaEscenaPreview) {
    musicaEscenaPreview.addEventListener("timeupdate", () => {
      if (finMusicaEscenaActiva > 0 && musicaEscenaPreview.currentTime >= finMusicaEscenaActiva) {
        musicaEscenaPreview.pause();
      }
    });
  }
  if (musicaPreview) {
    musicaPreview.addEventListener("timeupdate", () => {
      if (finMusicaGlobalActiva > 0 && musicaPreview.currentTime >= finMusicaGlobalActiva) {
        musicaPreview.pause();
      }
    });
  }
  if (audioRecortePreview) {
    audioRecortePreview.addEventListener("timeupdate", () => {
      const t = audioRecortePreview.currentTime || 0;
      if (trimPosicionActual) trimPosicionActual.textContent = `Posición: ${formatearTiempoDecimas(t)}`;
      if (trimPuntoBtnTexto) trimPuntoBtnTexto.textContent = `${t.toFixed(1)}s`;
      if (trimFinBtnTexto) trimFinBtnTexto.textContent = `${t.toFixed(1)}s`;
      if (probandoTramoModal && inputFinMusica) {
        const finVal = parseFloat(inputFinMusica.value) || 0;
        const iniVal = parseFloat(inputInicioMusica ? inputInicioMusica.value : "0") || 0;
        if (finVal > iniVal + 0.05 && t >= finVal) {
          audioRecortePreview.pause();
          probandoTramoModal = false;
        }
      }
    });
  }
  if (btnMarcarPuntoMusica) {
    btnMarcarPuntoMusica.addEventListener("click", () => {
      const t = audioRecortePreview ? Math.round((audioRecortePreview.currentTime || 0) * 10) / 10 : 0;
      if (inputInicioMusica) inputInicioMusica.value = String(t);
      actualizarResumenTramoModal();
      mostrarNotificacion(`✂️ Inicio marcado en ${t.toFixed(1)}s`, "info");
    });
  }
  if (btnMarcarFinMusica) {
    btnMarcarFinMusica.addEventListener("click", () => {
      const t = audioRecortePreview ? Math.round((audioRecortePreview.currentTime || 0) * 10) / 10 : 0;
      const ini = parseFloat(inputInicioMusica ? inputInicioMusica.value : "0") || 0;
      if (t <= ini + 0.05) {
        mostrarNotificacion(`El Fin (${t.toFixed(1)}s) debe ser mayor al Inicio (${ini.toFixed(1)}s).`, "error");
        return;
      }
      if (inputFinMusica) inputFinMusica.value = String(t);
      actualizarResumenTramoModal();
      mostrarNotificacion(`🏁 Fin marcado en ${t.toFixed(1)}s (tramo de ${(t - ini).toFixed(1)}s)`, "info");
    });
  }
  if (btnProbarDesdeInicio) {
    btnProbarDesdeInicio.addEventListener("click", () => {
      if (!audioRecortePreview) return;
      const t = Math.max(0, parseFloat(inputInicioMusica ? inputInicioMusica.value : "0") || 0);
      const vm = selectVelocidadMusica ? parseFloat(selectVelocidadMusica.value) || 1.0 : 1.0;
      probandoTramoModal = true;
      aplicarPitchSeguro(audioRecortePreview, vm);
      try { audioRecortePreview.currentTime = t; } catch (e) {}
      audioRecortePreview.play().catch(() => {});
    });
  }
  if (inputInicioMusica) {
    inputInicioMusica.addEventListener("input", actualizarResumenTramoModal);
  }
  if (inputFinMusica) {
    inputFinMusica.addEventListener("input", actualizarResumenTramoModal);
  }
  if (selectVelocidadMusica) {
    selectVelocidadMusica.addEventListener("change", actualizarResumenTramoModal);
  }
  document.querySelectorAll(".btn-trim-nudge[data-trim-delta]").forEach(btn => {
    btn.addEventListener("click", () => {
      const targetTipo = btn.getAttribute("data-trim-target") || "inicio";
      const inp = targetTipo === "fin" ? inputFinMusica : inputInicioMusica;
      if (!inp) return;
      const delta = parseFloat(btn.getAttribute("data-trim-delta")) || 0;
      const baseActual = parseFloat(inp.value);
      const fallback = (targetTipo === "fin" && isNaN(baseActual))
        ? ((parseFloat(inputInicioMusica ? inputInicioMusica.value : "0") || 0) + 10)
        : (isNaN(baseActual) ? 0 : baseActual);
      const durM = modoModalMusica === "escena"
        ? ((datosProyecto?.duraciones_musica_escenas && cancionTempModalEscena ? datosProyecto.duraciones_musica_escenas[cancionTempModalEscena] : 0) || (audioRecortePreview && isFinite(audioRecortePreview.duration) ? audioRecortePreview.duration : 0))
        : (datosProyecto?.duracion_musica || (audioRecortePreview && isFinite(audioRecortePreview.duration) ? audioRecortePreview.duration : 0));
      let nuevo = Math.max(0, Math.round((fallback + delta) * 10) / 10);
      if (durM > 0.5 && nuevo > durM) nuevo = Math.round(durM * 10) / 10;
      inp.value = String(nuevo);
      actualizarResumenTramoModal();
      if (audioRecortePreview && targetTipo === "inicio") {
        try { audioRecortePreview.currentTime = nuevo; } catch (e) {}
      }
    });
  });
  if (btnResetInicioMusica) {
    btnResetInicioMusica.addEventListener("click", () => {
      if (inputInicioMusica) inputInicioMusica.value = "0";
      actualizarResumenTramoModal();
      if (audioRecortePreview) {
        try { audioRecortePreview.currentTime = 0; } catch (e) {}
      }
    });
  }
  if (btnResetFinMusica) {
    btnResetFinMusica.addEventListener("click", () => {
      if (inputFinMusica) inputFinMusica.value = "";
      actualizarResumenTramoModal();
    });
  }
  if (btnGuardarYSiguienteEscena) {
    btnGuardarYSiguienteEscena.addEventListener("click", () => aplicarInicioMusica(false, true));
  }
  if (btnAplicarRecorteMusica) {
    btnAplicarRecorteMusica.addEventListener("click", () => aplicarInicioMusica(false, false));
  }
  if (btnAplicarYProbarVideo) {
    btnAplicarYProbarVideo.addEventListener("click", () => aplicarInicioMusica(true, false));
  }

  configurarEventosDirectorIA();
}

// =============================================================================
// 6. DIRECTOR IA - EDICIÓN INTELIGENTE CON GEMINI / OPENAI / GROQ
// =============================================================================

let estadoConfigIA = null;

function actualizarVistaConfigIA(forzarMostrarPanel = null) {
  const modal = document.getElementById("modalDirectorIA");
  if (!modal || !estadoConfigIA) return;

  const selProv = document.getElementById("selectProveedorIA");
  const selMod = document.getElementById("selectModeloIA");
  const barraEstado = document.getElementById("iaEstadoBarra");
  const txtEstado = document.getElementById("iaEstadoTexto");
  const panelCfg = document.getElementById("panelConfigIA");
  const btnBorrar = document.getElementById("btnBorrarKeyIA");
  const linkKey = document.getElementById("linkObtenerApiKey");
  const filaVision = document.getElementById("filaVisionIA");
  const inputKey = document.getElementById("inputApiKeyIA");

  const prov = selProv ? selProv.value : (estadoConfigIA.proveedor || "gemini");
  const infoProv = (estadoConfigIA.proveedores && estadoConfigIA.proveedores[prov]) || { tiene_key: false, mascara: "", modelos: ["gemini-3.5-flash-lite"] };

  if (selMod) {
    const modPrev = selMod.value || estadoConfigIA.modelo;
    selMod.innerHTML = "";
    (infoProv.modelos || []).forEach(m => {
      const opt = document.createElement("option");
      opt.value = m;
      opt.textContent = m;
      selMod.appendChild(opt);
    });
    if ((infoProv.modelos || []).includes(modPrev)) selMod.value = modPrev;
    else if ((infoProv.modelos || []).includes(estadoConfigIA.modelo)) selMod.value = estadoConfigIA.modelo;
  }

  if (linkKey) {
    if (prov === "openai") {
      linkKey.href = "https://platform.openai.com/api-keys";
      linkKey.textContent = "↗ Obtener API Key en OpenAI Platform";
    } else if (prov === "groq") {
      linkKey.href = "https://console.groq.com/keys";
      linkKey.textContent = "↗ Obtener API Key gratis en Groq Console";
    } else {
      linkKey.href = "https://aistudio.google.com/apikey";
      linkKey.textContent = "↗ Obtener API Key gratis en Google AI Studio";
    }
  }

  if (filaVision) {
    filaVision.style.display = prov === "groq" ? "none" : "flex";
  }

  const nombresProv = { gemini: "Google Gemini", openai: "OpenAI", groq: "Groq" };
  if (barraEstado && txtEstado) {
    barraEstado.classList.remove("status-ready", "status-missing");
    if (infoProv.tiene_key) {
      barraEstado.classList.add("status-ready");
      txtEstado.textContent = `✓ ${nombresProv[prov] || prov} listo (${selMod ? selMod.value : ""}) • Key guardada: ${infoProv.mascara}`;
    } else {
      barraEstado.classList.add("status-missing");
      txtEstado.textContent = `⚠️ Falta guardar tu API Key de ${nombresProv[prov] || prov} para empezar`;
    }
  }

  if (btnBorrar) btnBorrar.style.display = infoProv.tiene_key ? "inline-flex" : "none";
  if (inputKey) {
    inputKey.placeholder = infoProv.tiene_key
      ? `Clave actual: ${infoProv.mascara} (pega otra para reemplazar)`
      : (prov === "gemini" ? "Pega tu API Key de AI Studio (AIzaSy...)" : "Pega tu API Key (sk-... / gsk_...)");
  }

  if (panelCfg) {
    if (forzarMostrarPanel === true) panelCfg.style.display = "block";
    else if (forzarMostrarPanel === false) panelCfg.style.display = "none";
    else if (!infoProv.tiene_key) panelCfg.style.display = "block";
  }
}

async function cargarConfiguracionIA(abrirPanelSiFaltaKey = true) {
  try {
    const res = await fetch("/api/ia/config");
    if (!res.ok) return;
    estadoConfigIA = await res.json();
    const selProv = document.getElementById("selectProveedorIA");
    if (selProv && estadoConfigIA.proveedor) selProv.value = estadoConfigIA.proveedor;
    actualizarVistaConfigIA(abrirPanelSiFaltaKey ? (estadoConfigIA.tiene_key_activa ? false : true) : null);
  } catch (e) {
    console.warn("No se pudo consultar /api/ia/config:", e);
  }
}

async function guardarConfiguracionIA(eliminarKey = false) {
  const selProv = document.getElementById("selectProveedorIA");
  const selMod = document.getElementById("selectModeloIA");
  const inputKey = document.getElementById("inputApiKeyIA");
  const btnGuardar = document.getElementById("btnGuardarKeyIA");

  const prov = selProv ? selProv.value : "gemini";
  const mod = selMod ? selMod.value : "";
  const rawKey = inputKey ? inputKey.value.trim() : "";

  if (!eliminarKey && !rawKey && !(estadoConfigIA?.proveedores?.[prov]?.tiene_key)) {
    mostrarNotificacion("Pega tu API Key antes de guardar.", "info");
    if (inputKey) inputKey.focus();
    return;
  }

  if (btnGuardar) btnGuardar.disabled = true;
  try {
    const res = await fetch("/api/ia/config", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        proveedor: prov,
        modelo: mod,
        api_key: eliminarKey ? "" : rawKey,
        eliminar_key: eliminarKey
      })
    });
    const data = await res.json();
    if (data.ok) {
      estadoConfigIA = data.config;
      if (inputKey) inputKey.value = "";
      actualizarVistaConfigIA(eliminarKey ? true : false);
      mostrarNotificacion(eliminarKey ? "🗑️ API Key eliminada." : "✓ Configuración de IA guardada en tu equipo.");
    } else {
      mostrarNotificacion("Error al guardar IA: " + data.error, "error");
    }
  } catch (e) {
    mostrarNotificacion("Error de conexión al guardar configuración IA.", "error");
  } finally {
    if (btnGuardar) btnGuardar.disabled = false;
  }
}

async function ejecutarEdicionConIA(renderizarAlTerminar = false) {
  if (!canalActual || !proyectoActual || !datosProyecto) {
    mostrarNotificacion("Selecciona o crea un proyecto primero.", "info");
    return;
  }
  const textarea = document.getElementById("textareaPromptIA");
  const checkVis = document.getElementById("checkAnalizarVisualIA");
  const cajaResp = document.getElementById("cajaRespuestaIA");
  const btnAplicar = document.getElementById("btnEjecutarIA");
  const btnRender = document.getElementById("btnEjecutarIAYRenderizar");
  const selProv = document.getElementById("selectProveedorIA");
  const selMod = document.getElementById("selectModeloIA");
  const inputKey = document.getElementById("inputApiKeyIA");

  const instruccion = textarea ? textarea.value.trim() : "";
  if (!instruccion) {
    mostrarNotificacion("Escribe qué quieres que edite la IA.", "info");
    if (textarea) textarea.focus();
    return;
  }

  // Si el usuario pegó su API Key en el campo pero aún no presionó Guardar Key, guardarla automáticamente
  if ((inputKey && inputKey.value.trim()) || (selProv && estadoConfigIA && (selProv.value !== estadoConfigIA.proveedor || (selMod && selMod.value !== estadoConfigIA.modelo)))) {
    await guardarConfiguracionIA(false);
  }

  if (!estadoConfigIA || !estadoConfigIA.tiene_key_activa) {
    actualizarVistaConfigIA(true);
    mostrarNotificacion("Primero pega y guarda tu API Key arriba.", "info");
    if (inputKey) inputKey.focus();
    return;
  }

  // Sincronizar en memoria los controles actuales del usuario antes de enviar a la IA
  await guardarGuion(true);

  if (btnAplicar) {
    btnAplicar.disabled = true;
    btnAplicar.textContent = "⏳ Editando con IA...";
  }
  if (btnRender) btnRender.disabled = true;
  if (cajaResp) {
    cajaResp.style.display = "block";
    cajaResp.classList.remove("is-error");
    cajaResp.textContent = "🤖 Analizando tu proyecto y aplicando cambios...";
  }

  try {
    const res = await fetch("/api/ia/editar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        canal: canalActual,
        proyecto: proyectoActual,
        instruccion,
        analizar_visual: checkVis ? Boolean(checkVis.checked) : true,
        guion: datosProyecto.guion
      })
    });
    const data = await res.json();
    if (!data.ok) {
      if (cajaResp) {
        cajaResp.classList.add("is-error");
        cajaResp.textContent = "❌ " + (data.error || "No se pudo completar la edición con IA.");
      }
      mostrarNotificacion(data.error || "Error en Director IA", "error");
      return;
    }

    if (data.proyecto_actualizado) {
      datosProyecto = data.proyecto_actualizado;
      renderizarProyecto();
    }
    if (data.modelo && estadoConfigIA && data.modelo !== estadoConfigIA.modelo) {
      cargarConfiguracionIA(false);
    }

    const notaVis = data.miniaturas_analizadas > 0 ? ` (👁️ ${data.miniaturas_analizadas} escenas analizadas visualmente)` : "";
    if (cajaResp) {
      cajaResp.classList.remove("is-error");
      cajaResp.textContent = `✨ ${data.resumen}${notaVis}`;
    }
    mostrarNotificacion("🤖 Cambios de la IA aplicados al proyecto.");

    if (renderizarAlTerminar || data.iniciar_render) {
      const modal = document.getElementById("modalDirectorIA");
      if (modal) modal.style.display = "none";
      if (btnComenzarEdicion) btnComenzarEdicion.click();
    }
  } catch (err) {
    if (cajaResp) {
      cajaResp.classList.add("is-error");
      cajaResp.textContent = "❌ Error de red comunicándose con el servidor local (verifica haber reiniciado iniciar_editor.bat).";
    }
    mostrarNotificacion("Error de conexión con Director IA", "error");
  } finally {
    if (btnAplicar) {
      btnAplicar.disabled = false;
      btnAplicar.textContent = "✨ Aplicar al Editor";
    }
    if (btnRender) btnRender.disabled = false;
  }
}

function configurarEventosDirectorIA() {
  const btnAbrir = document.getElementById("btnAbrirDirectorIA");
  const modal = document.getElementById("modalDirectorIA");
  const btnCerrar = document.getElementById("btnCerrarDirectorIA");
  const btnToggleCfg = document.getElementById("btnToggleConfigIA");
  const panelCfg = document.getElementById("panelConfigIA");
  const selProv = document.getElementById("selectProveedorIA");
  const selMod = document.getElementById("selectModeloIA");
  const btnGuardarKey = document.getElementById("btnGuardarKeyIA");
  const btnBorrarKey = document.getElementById("btnBorrarKeyIA");
  const btnEjecutar = document.getElementById("btnEjecutarIA");
  const btnEjecutarRender = document.getElementById("btnEjecutarIAYRenderizar");
  const textarea = document.getElementById("textareaPromptIA");

  if (btnAbrir && modal) {
    btnAbrir.addEventListener("click", async () => {
      modal.style.display = "flex";
      await cargarConfiguracionIA(true);
    });
  }
  if (btnCerrar && modal) {
    btnCerrar.addEventListener("click", () => {
      modal.style.display = "none";
    });
  }
  if (modal) {
    modal.addEventListener("click", (e) => {
      if (e.target === modal) modal.style.display = "none";
    });
  }
  if (btnToggleCfg && panelCfg) {
    btnToggleCfg.addEventListener("click", () => {
      panelCfg.style.display = panelCfg.style.display === "none" ? "block" : "none";
    });
  }
  if (selProv) {
    selProv.addEventListener("change", () => {
      actualizarVistaConfigIA(null);
    });
  }
  if (selMod) {
    selMod.addEventListener("change", async () => {
      if (estadoConfigIA && estadoConfigIA.tiene_key_activa) {
        await guardarConfiguracionIA(false);
      }
    });
  }
  if (btnGuardarKey) {
    btnGuardarKey.addEventListener("click", () => guardarConfiguracionIA(false));
  }
  if (btnBorrarKey) {
    btnBorrarKey.addEventListener("click", () => guardarConfiguracionIA(true));
  }
  document.querySelectorAll(".btn-ai-chip[data-prompt]").forEach(chip => {
    chip.addEventListener("click", () => {
      if (textarea) {
        textarea.value = chip.getAttribute("data-prompt") || "";
        textarea.focus();
      }
    });
  });
  if (btnEjecutar) {
    btnEjecutar.addEventListener("click", () => ejecutarEdicionConIA(false));
  }
  if (btnEjecutarRender) {
    btnEjecutarRender.addEventListener("click", () => ejecutarEdicionConIA(true));
  }
}

// Iniciar aplicación
document.addEventListener("DOMContentLoaded", inicializar);
