"""
UltraIA v3.0 — IA Evolutiva para SkansinoBot PRO
✅ Memoria de conversación por usuario
✅ Sistema de órdenes y reglas aprendidas
✅ Personalidad configurable
✅ Capaz de escribir y explicar código
✅ OpenAI GPT integrado (activa con OPENAI_API_KEY)
✅ Autoaprendizaje desde archivos JSON
"""

import json
import os
import re
import random
import time
import threading
import requests
from datetime import datetime

# ===================== RUTAS DE ARCHIVOS =====================
BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
MEMORIA_FILE   = os.path.join(BASE_DIR, "ia_memoria.json")
ORDENES_FILE   = os.path.join(BASE_DIR, "ia_ordenes.json")
REGLAS_FILE    = os.path.join(BASE_DIR, "ia_reglas.json")
PERSONAL_FILE  = os.path.join(BASE_DIR, "ia_personalidad.json")
PERFIL_FILE    = os.path.join(BASE_DIR, "ia_perfil.json")
APREND_FILE    = os.path.join(BASE_DIR, "ia_aprendizaje.json")

MAX_HISTORIAL  = 30
OPENAI_KEY     = os.environ.get("OPENAI_API_KEY", "")
OPENAI_MODEL   = os.environ.get("OPENAI_MODEL", "openai/gpt-4o-mini")
OPENAI_BASE    = os.environ.get("OPENAI_BASE_URL", "https://openrouter.ai/api/v1")

# ===================== CORRECTOR DE TEXTO =====================
CORRECCIONES = {
    "kiero":"quiero","k":"que","q":"que","xq":"porque","pq":"porque",
    "tb":"también","tmb":"también","d":"de","x":"por","bn":"bien",
    "grax":"gracias","grasias":"gracias","haora":"ahora","io":"yo",
    "ola":"hola","stas":"estás","sta":"está","stoy":"estoy","ok":"de acuerdo",
    "aki":"aquí","ahi":"ahí","aser":"hacer","acer":"hacer","haser":"hacer",
    "komo":"cómo","bale":"vale","weno":"bueno","ntp":"no te preocupes",
}

def corregir_texto(texto: str) -> str:
    palabras = texto.split()
    result = []
    for p in palabras:
        limpia = p.strip(".,!?;:¡¿").lower()
        if limpia in CORRECCIONES:
            corr = CORRECCIONES[limpia]
            if p and p[0].isupper():
                corr = corr.capitalize()
            sufijo = re.sub(r'[a-zA-ZáéíóúñüÁÉÍÓÚÑÜ]', '', p)
            result.append(corr + sufijo)
        else:
            result.append(p)
    return " ".join(result)

def limpiar(texto: str) -> str:
    return re.sub(r'\s+', ' ', texto.strip().lower())

# ===================== PERSISTENCIA =====================
def _load(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except: pass
    return default

def _save(path, obj):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[UltraIA] Error guardando {path}: {e}")

# ===================== INTENCIONES DEL BOT =====================
INTENCIONES = {
    "saludo": ["hola","buenas","buen dia","buenos dias","buenas tardes","buenas noches","hey","saludos","hi","ola"],
    "despedida": ["adios","hasta luego","chao","bye","nos vemos","chau","hasta pronto","me voy"],
    "balance": ["cuanto tengo","mi balance","mis creditos","cuantos creditos","mi saldo","cuanto saldo"],
    "como_minar": ["como mino","como se mina","como minar","como ganar creditos","como gano","como funciona minar"],
    "como_invertir": ["como invierto","como depositar","como poner dinero","quiero invertir","como funciona invertir"],
    "como_retirar": ["como retiro","como sacar dinero","como retirar","quiero retirar","retiro minimo"],
    "dropshipping": ["que es dropshipping","como funciona la tienda","que venden","que puedo comprar","tienda","productos"],
    "referidos": ["como funciona referidos","referidos","como invitar","link de referido","cuanto da referido"],
    "jackpot": ["que es jackpot","como funciona jackpot","jackpot","sorteo"],
    "ayuda_general": ["ayuda","help","no entiendo","como funciona","que puedo hacer","que hace el bot"],
    "recomendacion_producto": ["que me recomiendas","que compro","mejor producto","producto barato","recomiendame"],
    "estrategia": ["estrategia","como ganar mas","tips","consejos","trucos","como maximizar","como crecer rapido"],
    "agradecimiento": ["gracias","thanks","thank you","muchas gracias","te lo agradezco"],
    "quien_eres": ["quien eres","que eres","como te llamas","tu nombre","eres una ia","eres un bot","quien soy yo"],
    "codigo": ["escribe codigo","crea codigo","programa","haz un script","ejemplo en python","como se hace en python",
               "codigo de","funcion para","script para","como programar","que es python","que es javascript",
               "enséñame a programar","aprende programacion","escribe una funcion"],
}

RESPUESTAS_BASE = {
    "saludo": ["¡Hola! ¿En qué te puedo ayudar hoy? 😊","¡Buenas! Aquí estoy para lo que necesites.","¡Hey! ¿Qué necesitas?"],
    "despedida": ["¡Hasta luego! Que te vaya bien. 👋","¡Chao! Vuelve cuando quieras.","¡Hasta pronto! 😊"],
    "balance": ["Para ver tu balance, toca el botón 💰 *Balance* en el menú.\nAhí verás tus créditos y estadísticas."],
    "como_minar": [
        "⛏️ *Cómo minar:*\n\n"
        "1. Toca *⛏️ Minar* en el menú\n"
        "2. Ganas entre 5 y 20 créditos por minada\n"
        "3. Puedes minar hasta 24 veces por día\n"
        "4. Cada hora recibes +5 créditos automáticos 🎁"
    ],
    "como_invertir": [
        "💵 *Cómo invertir USDT:*\n\n"
        "1. Escribe `/invertir <cantidad>` — Ej: `/invertir 10`\n"
        "2. Envía el USDT a la wallet indicada\n"
        "3. Usa `/comprobante <ID>` con la captura\n"
        "4. El admin verifica y acredita tus créditos\n\n"
        "💱 Tasa: 1 USDT = 1,000 créditos"
    ],
    "como_retirar": [
        "📤 *Cómo retirar:*\n\n"
        "1. Escribe `/retirar <usdt> <wallet>`\n"
        "2. El admin procesa el pago en 24-48h\n\n"
        "⚠️ Mínimo: 20 USDT | Comisión: 15%"
    ],
    "dropshipping": [
        "🛒 *Tienda Dropshipping:*\n\n"
        "Productos seleccionados con los mejores precios.\n"
        "Toca *🛒 Tienda* y elige lo que quieras.\n"
        "Cada compra a través del link nos apoya. 🙏"
    ],
    "referidos": [
        "👥 *Referidos:*\n\n"
        "• Comparte tu link único\n"
        "• Cuando alguien se registra, ganas +500 créditos\n"
        "• Sin límite de referidos\n\n"
        "Tu link está en *👥 Referidos* en el menú."
    ],
    "jackpot": [
        "🎰 *Jackpot Diario:*\n\n"
        "• Cada minada te da una entrada automática\n"
        "• Se sortea cada 24h\n"
        "• El ganador recibe el 90% del pool 🏆"
    ],
    "ayuda_general": [
        "❓ *¿Qué puedo hacer?*\n\n"
        "⛏️ Minar — créditos gratis\n💵 Invertir — gana 2% diario\n"
        "📤 Retirar — convierte a USDT\n🛒 Tienda — dropshipping\n"
        "🎰 Ruleta/Casino — apuestas\n🏆 Torneo — competencias\n👥 Referidos — invita y gana\n\n"
        "¿Sobre cuál quieres saber más? 😊"
    ],
    "recomendacion_producto": [
        "🛒 Visita la *🛒 Tienda* para ver todos los productos disponibles con sus links de compra."
    ],
    "estrategia": [
        "💡 *Estrategia para crecer:*\n\n"
        "1. ⛏️ Mina las 24 veces diarias\n"
        "2. 👥 Invita amigos (+500 por referido)\n"
        "3. 💵 Invierte para ganar 2% diario\n"
        "4. 🎮 Apuesta con moderación\n"
        "5. 🏆 Participa en torneos\n\n"
        "La constancia es la clave. ⚡"
    ],
    "agradecimiento": ["¡De nada! 😊","¡Con gusto! ¿Algo más?","¡Para eso estoy! 🤖"],
    "quien_eres": [
        "Soy *UltraIA*, la inteligencia artificial de SkansinoBot PRO. 🤖\n"
        "Puedo ayudarte con el bot, escribir código, responder preguntas y mucho más.\n"
        "¿En qué te puedo ayudar hoy?"
    ],
    "codigo": [],
    "desconocido": [
        "Hmm, no entendí del todo. ¿Puedes explicarme con más detalle?",
        "No estoy seguro de entender. ¿Me das más contexto?",
        "Puedo ayudarte con el bot, código, preguntas generales y más. ¿Qué necesitas?",
    ],
}

# ===================== CLASE PRINCIPAL =====================
class UltraIA:

    def __init__(self):
        self.nombre  = "UltraIA"
        self.version = "3.0"
        self._lock   = threading.Lock()

        self.memoria      = _load(MEMORIA_FILE, {})
        self.ordenes      = _load(ORDENES_FILE, {})
        self.reglas       = _load(REGLAS_FILE, {})
        self.personalidad = _load(PERSONAL_FILE, {"curiosidad": 7, "seriedad": 3, "humor": 7})
        self.perfil       = _load(PERFIL_FILE, {"nombre_ia": "UltraIA", "nombre_usuario": "amigo"})
        self.aprendizaje  = _load(APREND_FILE, [])

        self.usar_openai  = bool(OPENAI_KEY)
        self.openai_key   = OPENAI_KEY
        self.openai_model = OPENAI_MODEL

        nombre_ia = self.perfil.get("nombre_ia", "UltraIA")
        self.ordenes.setdefault("como te llamas", f"responde: Me llamo {nombre_ia}. Soy la IA de SkansinoBot PRO.")
        self.ordenes.setdefault("quien eres",     f"responde: Soy {nombre_ia}, la inteligencia artificial de SkansinoBot. ¿En qué te ayudo?")
        self.ordenes.setdefault("hola",            "responde: ¡Hola! ¿Cómo estás? ¿En qué te puedo ayudar?")
        self.ordenes.setdefault("adios",           "responde: ¡Hasta luego! Que te vaya bien 👋")
        self.ordenes.setdefault("gracias",         "responde: ¡De nada! Aquí estoy cuando me necesites.")
        _save(ORDENES_FILE, self.ordenes)

        estado_ai = "✅ GPT activo" if self.usar_openai else "⚡ Modo reglas"
        print(f"🧠 {self.nombre} v{self.version} iniciado — {estado_ai}")
        print(f"   Órdenes cargadas: {len(self.ordenes)}")
        print(f"   Personalidad: curiosidad={self.personalidad.get('curiosidad')}, humor={self.personalidad.get('humor')}")

    # --------- MEMORIA ---------
    def _agregar_memoria(self, uid: str, rol: str, contenido: str):
        with self._lock:
            if uid not in self.memoria:
                self.memoria[uid] = []
            self.memoria[uid].append({
                "rol": rol,
                "contenido": contenido,
                "ts": datetime.now().isoformat()
            })
            if len(self.memoria[uid]) > MAX_HISTORIAL:
                self.memoria[uid] = self.memoria[uid][-MAX_HISTORIAL:]
            _save(MEMORIA_FILE, self.memoria)

    def _historial(self, uid: str) -> list:
        return self.memoria.get(uid, [])

    def limpiar_memoria_usuario(self, uid: str):
        if uid in self.memoria:
            del self.memoria[uid]
            _save(MEMORIA_FILE, self.memoria)

    # --------- APRENDIZAJE ---------
    def aprender(self, pregunta: str, respuesta_correcta: str, uid: str = "default"):
        entrada = {"pregunta": pregunta, "respuesta": respuesta_correcta,
                   "uid": uid, "ts": datetime.now().isoformat()}
        self.aprendizaje.append(entrada)
        _save(APREND_FILE, self.aprendizaje)
        clave = limpiar(pregunta)
        self.ordenes[clave] = f"responde: {respuesta_correcta}"
        _save(ORDENES_FILE, self.ordenes)
        print(f"[UltraIA] Aprendí: '{pregunta}' → '{respuesta_correcta[:60]}'")

    # --------- INTENCIÓN ---------
    def _detectar_intencion(self, texto: str) -> str:
        t = limpiar(texto)
        for intencion, claves in INTENCIONES.items():
            for c in claves:
                if c in t:
                    return intencion
        return "desconocido"

    # --------- CÓDIGO ---------
    def _respuesta_codigo(self, texto: str) -> str:
        t = limpiar(texto)
        lenguajes = {"python": "python", "javascript": "javascript", "js": "javascript",
                     "bash": "bash", "html": "html", "css": "css", "sql": "sql"}
        lang = "python"
        for k, v in lenguajes.items():
            if k in t:
                lang = v; break

        if any(x in t for x in ["suma", "sumar", "addition"]):
            if lang == "python":
                return ("Aquí tienes una función para sumar en Python:\n\n"
                        "```python\ndef sumar(a, b):\n    return a + b\n\nresultado = sumar(5, 3)\nprint(resultado)  # 8\n```")
        if any(x in t for x in ["hola mundo", "hello world", "primer programa"]):
            examples = {
                "python": "```python\nprint('Hola Mundo')\n```",
                "javascript": "```javascript\nconsole.log('Hola Mundo');\n```",
                "bash": "```bash\necho 'Hola Mundo'\n```",
                "html": "```html\n<!DOCTYPE html>\n<html><body>\n  <h1>Hola Mundo</h1>\n</body></html>\n```",
            }
            code = examples.get(lang, examples["python"])
            return f"¡El clásico 'Hola Mundo' en {lang}! 🖥️\n\n{code}"

        if any(x in t for x in ["lista", "array", "arreglo"]):
            if lang == "python":
                return ("Aquí tienes un ejemplo de listas en Python:\n\n"
                        "```python\n# Crear una lista\nfrutas = ['manzana', 'banana', 'naranja']\n\n"
                        "# Agregar elemento\nfrutas.append('uva')\n\n"
                        "# Recorrer la lista\nfor fruta in frutas:\n    print(fruta)\n```")
        if any(x in t for x in ["bucle","for","while","ciclo","loop"]):
            if lang == "python":
                return ("Bucles en Python:\n\n"
                        "```python\n# Bucle for\nfor i in range(5):\n    print(f'Vuelta {i}')\n\n"
                        "# Bucle while\ncontador = 0\nwhile contador < 5:\n    print(contador)\n    contador += 1\n```")
        if any(x in t for x in ["funcion","función","def","function"]):
            if lang == "python":
                return ("Cómo crear funciones en Python:\n\n"
                        "```python\ndef saludar(nombre):\n    \"\"\"Función que saluda a alguien\"\"\"\n"
                        "    return f'¡Hola {nombre}!'\n\n"
                        "# Llamar la función\nmensaje = saludar('Alian')\nprint(mensaje)\n```")
        if any(x in t for x in ["clase","class","objeto","poo","orientado a objetos"]):
            if lang == "python":
                return ("Programación orientada a objetos en Python:\n\n"
                        "```python\nclass Persona:\n    def __init__(self, nombre, edad):\n"
                        "        self.nombre = nombre\n        self.edad = edad\n\n"
                        "    def saludar(self):\n        return f'Hola, soy {self.nombre}'\n\n"
                        "persona = Persona('Alian', 25)\nprint(persona.saludar())\n```")
        if any(x in t for x in ["api","request","peticion","http","get","post"]):
            if lang == "python":
                return ("Cómo hacer peticiones HTTP en Python:\n\n"
                        "```python\nimport requests\n\n"
                        "# Petición GET\nresponse = requests.get('https://api.ejemplo.com/datos')\ndata = response.json()\nprint(data)\n\n"
                        "# Petición POST\npayload = {'nombre': 'Alian', 'edad': 25}\nresp = requests.post('https://api.ejemplo.com/crear', json=payload)\nprint(resp.status_code)\n```")
        if any(x in t for x in ["bot telegram","telegram bot","python-telegram-bot"]):
            return ("Estructura básica de un bot de Telegram en Python:\n\n"
                    "```python\nfrom telegram.ext import Application, CommandHandler\n\n"
                    "async def start(update, context):\n    await update.message.reply_text('¡Hola!')\n\n"
                    "app = Application.builder().token('TU_TOKEN').build()\n"
                    "app.add_handler(CommandHandler('start', start))\napp.run_polling()\n```")

        return (f"Claro, puedo escribir código en {lang}. 💻\n"
                f"Dime qué función o programa específico necesitas y te lo creo al instante.\n\n"
                f"Por ejemplo:\n• 'escribe código para sumar dos números'\n"
                f"• 'crea una función que calcule el factorial'\n• 'haz un bucle for en python'")

    # --------- OPENAI ---------
    def _llamar_openai(self, uid: str, mensaje: str) -> str:
        historial = self._historial(uid)
        mensajes_api = [
            {"role": "system", "content": (
                "Eres UltraIA, una IA integrada en SkansinoBot PRO, un bot de Telegram para "
                "minería de créditos, inversiones, casino y dropshipping. "
                "Respondes en español de forma natural, amigable y directa. "
                "Si te preguntan sobre código, explicas y escribes código real con ejemplos. "
                "No eres demasiado formal. Usas emojis con moderación."
            )}
        ]
        for h in historial[-10:]:
            rol = "user" if h["rol"] == "usuario" else "assistant"
            mensajes_api.append({"role": rol, "content": h["contenido"]})
        mensajes_api.append({"role": "user", "content": mensaje})

        try:
            resp = requests.post(
                f"{OPENAI_BASE}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openai_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://t.me/Skansinobot",
                    "X-Title": "SkansinoBot UltraIA",
                },
                json={"model": self.openai_model, "messages": mensajes_api, "max_tokens": 800, "temperature": 0.8},
                timeout=20
            )
            if resp.status_code == 200:
                return resp.json()["choices"][0]["message"]["content"].strip()
            else:
                print(f"[UltraIA] OpenAI error {resp.status_code}: {resp.text[:200]}")
                return None
        except Exception as e:
            print(f"[UltraIA] OpenAI error: {e}")
            return None

    # --------- BUSCAR EN ÓRDENES ---------
    def _buscar_orden(self, texto: str) -> str | None:
        t = limpiar(texto)
        if t in self.ordenes:
            valor = self.ordenes[t]
            if valor.startswith("responde:"):
                return valor[9:].strip()
            return valor
        for clave, valor in self.ordenes.items():
            if clave in t or t in clave:
                if valor.startswith("responde:"):
                    return valor[9:].strip()
                return valor
        return None

    # --------- RESPONDER PRINCIPAL ---------
    def responder(self, texto: str, uid: str = "default") -> str:
        if not texto or not texto.strip():
            return "No recibí ningún mensaje. ¿En qué puedo ayudarte?"

        texto_corr = corregir_texto(texto)
        texto_limpio = limpiar(texto_corr)

        contexto_match = re.match(r'^\[(.+?)\]\s*(.+)$', texto_corr, re.DOTALL)
        contexto_info  = ""
        pregunta_real  = texto_corr
        if contexto_match:
            contexto_info = contexto_match.group(1)
            pregunta_real = contexto_match.group(2)

        self._agregar_memoria(uid, "usuario", pregunta_real)

        orden_resp = self._buscar_orden(pregunta_real)
        if orden_resp:
            self._agregar_memoria(uid, "ia", orden_resp)
            return orden_resp

        if self.usar_openai and self.openai_key:
            respuesta = self._llamar_openai(uid, pregunta_real)
            if respuesta:
                self._agregar_memoria(uid, "ia", respuesta)
                return respuesta

        intencion = self._detectar_intencion(pregunta_real)

        if intencion == "codigo":
            respuesta = self._respuesta_codigo(pregunta_real)
        else:
            opciones = RESPUESTAS_BASE.get(intencion, RESPUESTAS_BASE["desconocido"])
            if not opciones:
                opciones = RESPUESTAS_BASE["desconocido"]
            respuesta = random.choice(opciones)
            respuesta = self._personalizar(respuesta, contexto_info, intencion)

        self._agregar_memoria(uid, "ia", respuesta)
        return respuesta

    # --------- PERSONALIZACIÓN ---------
    def _personalizar(self, respuesta: str, contexto: str, intencion: str) -> str:
        creditos_match = re.search(r'(\d+) creditos', contexto)
        creditos = int(creditos_match.group(1)) if creditos_match else None

        if intencion == "recomendacion_producto" and creditos is not None:
            if creditos < 5000:
                return (f"Con {creditos:,} créditos, sigue minando (24 veces/día) e invitando amigos. "
                        f"En unos días tendrás suficiente para ver los mejores productos en la tienda. ⛏️")
            return f"Con {creditos:,} créditos ya puedes explorar la tienda. Ve a 🛒 *Tienda* para ver los links. 📦"

        if intencion == "estrategia" and creditos is not None and creditos < 5000:
            return (f"Con {creditos:,} créditos, enfócate en:\n"
                    f"1. ⛏️ Minar las 24 veces diarias\n"
                    f"2. 👥 Invitar 2-3 amigos (+1,500 créditos)\n"
                    f"3. 🎮 Evitar el casino hasta tener más base\n"
                    f"¡En una semana tendrás una buena base! 💪")
        return respuesta

    # --------- ESTADÍSTICAS ---------
    def obtener_estadisticas(self) -> dict:
        total_msgs = sum(len(v) for v in self.memoria.values())
        return {
            "version":    self.version,
            "usuarios":   len(self.memoria),
            "mensajes":   total_msgs,
            "ordenes":    len(self.ordenes),
            "openai":     self.usar_openai,
            "modelo":     self.openai_model if self.usar_openai else "reglas"
        }

    def activar_openai(self, key: str, model: str = "gpt-4o-mini"):
        self.openai_key   = key
        self.openai_model = model
        self.usar_openai  = True
        os.environ["OPENAI_API_KEY"] = key
        print(f"[UltraIA] OpenAI activado — modelo: {model}")


if __name__ == "__main__":
    ia = UltraIA()
    print("=" * 50)
    print("🤖 UltraIA v3.0 — Modo consola")
    print("Escribe 'salir' para terminar")
    print("=" * 50)
    while True:
        try:
            entrada = input("\nTú: ").strip()
            if entrada.lower() in ["salir", "exit", "quit"]:
                print("👋 ¡Hasta luego!"); break
            if not entrada:
                continue
            print(f"\n🤖 IA: {ia.responder(entrada, 'consola')}")
        except KeyboardInterrupt:
            print("\n👋 ¡Hasta luego!"); break
