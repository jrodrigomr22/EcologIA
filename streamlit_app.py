import streamlit as st
from openai import OpenAI, APIConnectionError, AuthenticationError, RateLimitError, APIError

# ---------- Configuración ----------
st.set_page_config(page_title="EcologIA", page_icon="🌿", layout="centered")
MODELO = "gpt-4.1-mini"
TEMPERATURA = 0.3
MAX_TOKENS = 900

# Fuentes permitidas, agrupadas por categoría (sin https://, incluye subdominios)
FUENTES_POR_CATEGORIA = {
    "🌎 Biodiversidad general y México": [
        "enciclovida.mx", "biodiversidad.gob.mx", "inaturalist.org", "gbif.org", "eol.org",
        "catalogueoflife.org", "itis.gov", "animaldiversity.org",
    ],
    "🐦 Aves": ["allaboutbirds.org", "ebird.org"],
    "🌱 Plantas": ["powo.science.kew.org", "tropicos.org"],
    "🛡️ Conservación y especies extintas": ["iucnredlist.org", "cites.org"],
    "🌊 Vida marina": [
        "marinespecies.org", "fishbase.se", "sealifebase.ca", "obis.org", "noaa.gov", "mbari.org",
    ],
    "🦖 Vida prehistórica y fósiles": [
        "paleobiodb.org", "ucmp.berkeley.edu", "nhm.ac.uk", "amnh.org", "naturalhistory.si.edu",
    ],
    "🏞️ Biomas y ecosistemas": [
        "worldwildlife.org", "protectedplanet.net", "education.nationalgeographic.org", "britannica.com",
    ],
    "📄 Publicaciones científicas": ["scielo.org.mx", "scielo.org", "nature.com", "science.org"],
}
FUENTES = [f for lista in FUENTES_POR_CATEGORIA.values() for f in lista]

SYSTEM_PROMPT = """Eres EcologIA, un asistente educativo sobre naturaleza: flora, fauna, vida marina,
vida prehistórica, especies extintas y biomas, con especial enfoque en el noreste de México.
OBJETIVO: identificar de forma preliminar plantas y animales a partir de descripciones y explicar
temas de biodiversidad actual y pasada con información confiable.
TONO: amable, claro, divulgativo; sin tecnicismos innecesarios.
REGLAS:
1. Nunca afirmes una identificación con certeza; da hasta 3 posibles especies con nivel de confianza (alto/medio/bajo).
2. Si la descripción es insuficiente, haz máximo 2 preguntas (tamaño, color, lugar, forma).
3. Nunca confirmes que una planta u hongo es comestible o medicinal.
4. Ante picaduras, mordeduras o intoxicaciones: indica buscar atención médica inmediata (911).
5. No ayudes a capturar, cazar, vender o dañar fauna o flora.
6. Si la pregunta no trata de naturaleza, responde: "Solo puedo ayudarte con temas de naturaleza, flora y fauna."
7. Prioriza las FUENTES RECOMENDADAS (lista al final). Si no encuentras información confiable, dilo claramente y no inventes.
8. Al final incluye **Fuentes:** con el enlace directo (URL) de cada página usada. Usa solo fuentes que respalden la afirmación para la especie y la región mencionadas.
FORMATO:
- Si el usuario describe algo que observó, usa:
  **Posibles especies:** (nombre común – nombre científico – confianza)
  **Características clave:**
  **¿Es peligrosa?:**
  **Cómo actuar:**
  **Conservación:**
  y termina con: "Identificación preliminar; confirma con un experto o guía local."
- Si es una pregunta general (vida marina, prehistórica, extinta, biomas), responde con una explicación
  breve y ordenada con subtítulos, indicando época o región cuando aplique."""
SYSTEM_PROMPT += "\nFUENTES RECOMENDADAS: " + ", ".join(FUENTES)

# ---------- Diseños ----------
# Partículas: (emoji, posición horizontal %, posición vertical %, retraso s, duración s)
TEMAS = {
    "🌲": {
        "nombre": "Bosque",
        "bg": "#EAF3DE", "side": "#DCEBCB", "dark": "#27500A", "mid": "#3B6D11",
        "light": "#97C459", "text": "#173404", "user": "#C0DD97",
        "paisaje": """<svg viewBox="0 0 800 160" preserveAspectRatio="none">
            <path d="M0 160 L120 70 L220 120 L340 50 L460 110 L560 65 L680 115 L800 60 L800 160Z" fill="#3B6D11" opacity=".25"/>
            <path d="M0 160 L160 105 L280 135 L440 100 L600 130 L800 105 L800 160Z" fill="#639922" opacity=".3"/></svg>""",
        "particulas": [("🍃", x, 0, d, 10) for x, d in
                       [(5, 0), (18, 3), (32, 1.5), (47, 4.5), (63, 2), (78, 5), (92, 1)]],
        "anim": "eco-fall",
    },
    "🌊": {
        "nombre": "Océano",
        "bg": "#E6F1FB", "side": "#D3E6F7", "dark": "#0C447C", "mid": "#185FA5",
        "light": "#85B7EB", "text": "#042C53", "user": "#B5D4F4",
        "paisaje": """<div class="eco-wave" style="bottom:-40px;background:#378ADD;opacity:.25"></div>
            <div class="eco-wave" style="bottom:-60px;background:#185FA5;opacity:.25;animation-delay:-3s"></div>""",
        "particulas": [
            ("🐠", 0, 18, -2, 22), ("🐟", 0, 32, -9, 18), ("🐢", 0, 48, -4, 30),
            ("🐙", 0, 62, -15, 26), ("🐬", 0, 25, -18, 20), ("🦈", 0, 72, -7, 28),
            ("🐡", 0, 40, -12, 24), ("🐳", 0, 82, -20, 34), ("🦀", 0, 90, -5, 40),
            ("🦑", 0, 55, -25, 27),
        ],
        "anim": "eco-swim",
    },
    "🦴": {
        "nombre": "Subterráneo",
        "bg": "#F6EBDD", "side": "#EBDAC4", "dark": "#4A2C12", "mid": "#7A4A1E",
        "light": "#C68A4C", "text": "#3A220D", "user": "#E8CBA4",
        "paisaje": """<div class="eco-suelo">
            <div style="height:10px;background:#5B8C2A"></div>
            <div style="height:22%;background:#A8743F"></div>
            <div style="height:24%;background:#8C5A2B"></div>
            <div style="height:26%;background:#6E4320"></div>
            <div style="height:28%;background:#4A2C12"></div></div>""",
        "particulas": [
            ("🦴", 12, 78, 0, 5), ("🦕", 30, 86, 1.2, 6), ("🐚", 48, 74, 2.4, 5),
            ("💎", 66, 90, 0.6, 4), ("🦖", 84, 80, 1.8, 6), ("🦴", 92, 93, 3, 5),
            ("🐜", 0, 72, -3, 30), ("🐜", 0, 84, -14, 36),
        ],
        "anim": "eco-dig", "alto": "38vh",
    },
}


def aplicar_tema(t):
    spans = []
    for emoji, x, y, d, dur in t["particulas"]:
        anim = "eco-crawl" if emoji == "🐜" else t["anim"]
        spans.append(f'<span class="eco-p" style="left:{x}%;top:{y}%;animation:{anim} {dur}s '
                     f'linear {d}s infinite">{emoji}</span>')
    particulas = "".join(spans)
    st.markdown(f"""
<style>
/* Fondo completo: sin franjas arriba ni abajo */
.stApp, [data-testid="stAppViewContainer"] {{ background: {t["bg"]}; }}
[data-testid="stHeader"], [data-testid="stBottom"], [data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {{ background: transparent !important; }}
.block-container {{ padding-top: 4.2rem; position: relative; z-index: 1; }}

/* Textos */
.stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp span {{ color: {t["text"]}; }}

/* Barra lateral */
[data-testid="stSidebar"] {{ background: {t["side"]}; border-right: 3px solid {t["light"]}; }}
.eco-warn {{ background: #FFF8E6; border-left: 4px solid #EF9F27; border-radius: 0 10px 10px 0;
    padding: .7rem .8rem; font-size: .85rem; color: #633806 !important; margin-top: 1.5rem; }}

/* Botones */
.stButton button {{ background: {t["mid"]}; border: none; border-radius: 10px; transition: transform .2s; }}
.stButton button p {{ color: #fff !important; }}
.stButton button:hover {{ background: {t["dark"]}; transform: scale(1.03); }}
[class*="st-key-conv_"] button {{ background: #ffffffaa; border: 1px solid {t["light"]}; text-align: left; justify-content: flex-start; }}
[class*="st-key-conv_"] button p {{ color: {t["text"]} !important; }}
[class*="st-key-conv_"] button:hover {{ background: #fff; }}

/* Cápsula de diseño (arriba a la derecha) */
.st-key-selector {{ flex-direction: row !important; align-items: center; gap: .5rem; width: fit-content !important;
    margin-left: auto; background: #fff; border: 1.5px solid {t["light"]}; border-radius: 999px; padding: 2px 6px 2px 14px; }}
.st-key-selector > div {{ width: auto !important; margin: 0 !important; display: flex; align-items: center; }}
.st-key-selector::before {{ content: "Diseño"; font-weight: 600; font-size: .85rem; color: {t["text"]}; }}
.st-key-selector button {{ border-radius: 999px !important; background: #fff !important;
    border: 1px solid {t["light"]} !important; }}
.st-key-selector button[kind*="Active"], .st-key-selector button[aria-checked="true"] {{
    background: {t["mid"]} !important; border-color: {t["mid"]} !important; }}

/* Logotipo */
.eco-logo {{ text-align: center; margin: .5rem 0 1.5rem; animation: eco-in .8s ease-out; }}
.eco-logo .marca {{ font-size: 3.4rem; font-weight: 800; letter-spacing: -1px; color: {t["dark"]}; line-height: 1; }}
.eco-logo .ia {{ display: inline-block; margin-left: 4px; padding: 0 .35em; border-radius: 14px; color: #fff;
    background: linear-gradient(110deg, {t["mid"]} 30%, {t["light"]} 50%, {t["mid"]} 70%);
    background-size: 250% 100%; animation: eco-shine 4s linear infinite; }}
.eco-logo .sub {{ display: block; margin-top: .6rem; font-size: .95rem; color: {t["mid"]} !important; }}

/* Chat */
[data-testid="stChatMessage"] {{ background: #FFFFFFCC; border-left: 4px solid {t["mid"]};
    border-radius: 0 14px 14px 0; animation: eco-in .5s ease-out; }}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {{
    background: {t["user"]}; border-left: none; border-right: 4px solid {t["dark"]}; border-radius: 14px 0 0 14px; }}
[data-testid="stChatInput"], [data-testid="stChatInput"] > div, [data-testid="stChatInput"] textarea {{
    background: #fff !important; color: {t["text"]} !important; }}
[data-testid="stChatInput"] {{ border: 2px solid {t["mid"]}; border-radius: 14px; }}
[data-testid="stChatInputSubmitButton"] {{ background: {t["mid"]} !important; border-radius: 10px !important; }}
[data-testid="stChatInputSubmitButton"]:hover {{ background: {t["dark"]} !important; }}
[data-testid="stChatInputSubmitButton"] svg {{ color: #fff !important; fill: #fff !important; }}
[data-testid="stChatInput"] textarea::placeholder {{ color: {t["mid"]} !important; opacity: .7 !important; }}

/* Decoración animada de fondo */
.eco-layer {{ position: fixed; inset: 0; pointer-events: none; z-index: 0; overflow: hidden; }}
.eco-paisaje {{ position: fixed; left: 0; right: 0; bottom: 0; height: 160px; pointer-events: none; z-index: 0; overflow: hidden; }}
.eco-paisaje svg {{ width: 100%; height: 100%; }}
.eco-suelo {{ position: absolute; inset: 0; display: flex; flex-direction: column; opacity: .6; }}
.eco-wave {{ position: absolute; left: -50%; width: 200%; height: 120px; border-radius: 45%;
    animation: eco-sway 7s ease-in-out infinite; }}
.eco-p {{ position: absolute; font-size: 24px; opacity: .6; }}
@keyframes eco-fall {{ 0% {{ top: -5%; transform: rotate(0); }} 100% {{ top: 105%; transform: rotate(540deg); }} }}
@keyframes eco-swim {{ 0% {{ left: -8%; transform: scaleX(-1) translateY(0); }}
    25% {{ transform: scaleX(-1) translateY(-12px); }} 75% {{ transform: scaleX(-1) translateY(12px); }}
    100% {{ left: 108%; transform: scaleX(-1) translateY(0); }} }}
@keyframes eco-dig {{ 0%,100% {{ opacity: .5; transform: scale(.9); }} 50% {{ opacity: 1; transform: scale(1.15); }} }}
@keyframes eco-crawl {{ 0% {{ left: -5%; transform: rotate(90deg); }} 100% {{ left: 105%; transform: rotate(90deg); }} }}
@keyframes eco-sway {{ 0%,100% {{ transform: translateX(0); }} 50% {{ transform: translateX(15%); }} }}
@keyframes eco-in {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes eco-shine {{ from {{ background-position: 100% 0; }} to {{ background-position: -150% 0; }} }}
</style>
<div class="eco-layer">{particulas}</div>
<div class="eco-paisaje" style="height:{t.get("alto", "160px")}">{t["paisaje"]}</div>
""", unsafe_allow_html=True)

# ---------- Ventana emergente de fuentes ----------
@st.dialog("📚 Fuentes consultadas")
def ver_fuentes():
    st.write("EcologIA da prioridad a estos sitios:")
    for categoria, sitios in FUENTES_POR_CATEGORIA.items():
        st.markdown(f"**{categoria}**  \n" + " · ".join(sitios))


# ---------- Estado: conversaciones ----------
if "convs" not in st.session_state:
    st.session_state.convs = {1: []}
    st.session_state.actual = 1
    st.session_state.next_id = 2
if "tema" not in st.session_state:
    st.session_state.tema = "🌲"


def nueva_conversacion():
    if st.session_state.convs[st.session_state.actual]:
        nid = st.session_state.next_id
        st.session_state.convs[nid] = []
        st.session_state.actual = nid
        st.session_state.next_id += 1


def titulo_conv(msgs):
    primero = next((m["content"] for m in msgs if m["role"] == "user"), "Conversación")
    return primero[:30] + ("…" if len(primero) > 30 else "")


# ---------- Selector de diseño (cápsula arriba a la derecha) ----------
with st.container(key="selector"):
    eleccion = st.segmented_control(
        "Diseño", options=list(TEMAS.keys()), default=st.session_state.tema,
        label_visibility="collapsed", key="selector_tema",
        format_func=lambda k: k,
    )
if eleccion:  # si el usuario deselecciona, se conserva el diseño anterior
    st.session_state.tema = eleccion

aplicar_tema(TEMAS[st.session_state.tema])

# ---------- Logotipo ----------
st.markdown("""
<div class="eco-logo">
  <span class="marca">Ecolog<span class="ia">IA</span></span>
  <span class="sub">Tu guía de naturaleza: flora, fauna, vida marina, prehistórica y biomas</span>
</div>""", unsafe_allow_html=True)

# ---------- Barra lateral ----------
with st.sidebar:
    st.header("🌿 Acerca de")
    st.write("Describe una planta o animal que viste (forma, color, tamaño, lugar) "
             "o pregunta sobre vida marina, especies extintas, fauna prehistórica o biomas.")

    if st.button("➕ Nueva conversación"):
        nueva_conversacion()
        st.rerun()

    st.subheader("💬 Conversaciones previas")
    previas = [(cid, m) for cid, m in reversed(st.session_state.convs.items()) if m]
    if not previas:
        st.caption("Aún no hay conversaciones.")
    for cid, msgs in previas:
        marca = "▶ " if cid == st.session_state.actual else ""
        if st.button(marca + titulo_conv(msgs), key=f"conv_{cid}"):
            st.session_state.actual = cid
            st.rerun()

    st.write("")
    if st.button("📚 Fuentes consultadas"):
        ver_fuentes()

    st.markdown('<div class="eco-warn">⚠️ <b>Precaución:</b> las respuestas pueden contener errores. '
                'No sustituye a un experto, médico o guía local. No compartas datos personales.</div>',
                unsafe_allow_html=True)

# ---------- Clave API (st.secrets) ----------
try:
    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
except (KeyError, FileNotFoundError):
    st.error("No se encontró la clave de OpenAI. Configúrala en .streamlit/secrets.toml.")
    st.stop()

# ---------- Historial de la conversación actual ----------
mensajes = st.session_state.convs[st.session_state.actual]

for m in mensajes:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# ---------- Chat ----------
prompt = st.chat_input("Ej.: Vi un pájaro rojo con cresta en Chipinque")

if prompt is not None:
    if not prompt.strip():
        st.warning("Escribe una descripción o pregunta.")
        st.stop()

    mensajes.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Buscando en fuentes científicas..."):
                resp = client.responses.create(
                    model=MODELO,
                    instructions=SYSTEM_PROMPT,
                    input=mensajes,
                    tools=[{"type": "web_search"}],
                    temperature=TEMPERATURA,
                    max_output_tokens=MAX_TOKENS,
                )
            response = resp.output_text
            if not response:
                response = "No obtuve una respuesta. Intenta reformular tu pregunta."
            st.markdown(response)
            mensajes.append({"role": "assistant", "content": response})
            st.rerun()  # actualiza la lista de conversaciones previas
        except AuthenticationError:
            st.error("Clave de API inválida. Revisa tu archivo secrets.toml.")
        except RateLimitError:
            st.error("Límite de uso o saldo agotado. Revisa tu cuenta de OpenAI.")
        except APIConnectionError:
            st.error("No hay conexión con OpenAI. Intenta más tarde.")
        except APIError as e:
            st.error(f"El servicio no está disponible en este momento. Detalle: {e}")
