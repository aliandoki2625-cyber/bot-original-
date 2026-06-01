"""
SkansinoBot PRO v4.0
✅ Minería idle de créditos (10 CR/hora, reclamar cada 6-12h)
✅ Ruleta Gratuita (1/día) + Ruleta Premium (Ticket Dorado)
✅ Pozo Comunitario de USDT transparente (reparto mensual)
✅ Tienda Interna (Tickets, Multiplicadores)
✅ Sistema de Cashback por compras en tienda de afiliado
✅ Misiones Diarias con racha
✅ IA con límite diario + Premium + Batallas PVP
✅ Referidos mejorados
✅ Multi-idioma (ES/EN/PT/FR/ZH)
✅ Torneos controlados por admin
✅ Dropshipping con links de afiliado
"""

import json, logging, os, random, re, time, uuid
import requests
from datetime import datetime, timedelta
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes, MessageHandler, filters

try:
    from ultraia import UltraIA
    ia = UltraIA()
    IA_DISPONIBLE = True
except Exception:
    IA_DISPONIBLE = False
    ia = None

logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== CONFIG ====================
TOKEN = (
    os.environ.get("BOT_TOKEN") or
    os.environ.get("Bot_token") or
    "7973659933:AAGpO5d7lQjxCRL__7aOvFoscE6OT3YoY_g"
)
ADMIN_ID = int(
    os.environ.get("ADMIN_ID") or
    os.environ.get("Admin_id") or
    "6369622794"
)
BOT_USERNAME   = "Skansinobot"
CONTACTO_ADMIN = (
    os.environ.get("CONTACTO_ADMIN") or
    os.environ.get("Contacto_admin") or
    "@SkansAdmin"
)
WALLET_TRC20 = (
    os.environ.get("WALLET_TRC20") or
    os.environ.get("Wallet_trc20") or
    "TXm1EEsSR9YbT1Y5k294VXmFFRo4bcHqh"
)
WALLET_BEP20 = (
    os.environ.get("WALLET_BEP20") or
    os.environ.get("Wallet_bep20") or
    "0xef03f2C4877e5f78375Ff04567D4dC9085428455"
)
LINK_AFILIADO  = os.environ.get("LINK_AFILIADO", "https://s.click.aliexpress.com/e/_skansino")

# ==================== ECONOMIA ====================
CR_POR_HORA          = 10       # Créditos base por hora de minería
CR_MAX_DIA           = 240      # Límite diario
HORAS_ENTRE_RECLAMOS = 6        # Horas mínimas entre reclamos
MIN_USDT_RETIRO      = 2.0      # Mínimo para retirar del Pozo
PRECIO_TICKET        = 0.50     # USDT por 1 Ticket Dorado
PRECIO_PACK5         = 2.00     # USDT por 5 Tickets Dorados
PRECIO_MULT_X2_24H   = 1.00     # USDT
PRECIO_MULT_X5_1H    = 0.50     # USDT
POZO_PCT_COMPRAS     = 0.20     # 20% de recargas va al Pozo
CR_POR_CUPON         = 5000     # CR para generar un cupón de $5
IA_LIMITE_DIARIO     = 5        # Consultas IA gratuitas por día
IA_PREMIUM_USDT      = 2.00     # Precio suscripción IA Premium mensual
BATALLA_APUESTA_CR   = 20       # CR apostados en batalla PVP
BATALLA_COMISION_PCT = 0.10     # 10% al Pozo de las batallas

# ==================== IDIOMAS ====================
LANGS = {
    "ES": {"flag": "🇪🇸", "nombre": "Español"},
    "EN": {"flag": "🇺🇸", "nombre": "English"},
    "PT": {"flag": "🇧🇷", "nombre": "Português"},
    "FR": {"flag": "🇫🇷", "nombre": "Français"},
    "ZH": {"flag": "🇨🇳", "nombre": "中文"},
}

TRADUCCIONES = {
    "ES": {
        "bienvenida": "🚀 *¡Bienvenido a SkansinoBot PRO!*\nel ecosistema donde minas, juegas y ganas.\n\n⛏️ Activa tu minero y empieza a generar Créditos.\n🎰 Gira la ruleta y llévate premios reales (productos gratis, USDT y más)\n🧠 Desafía a la IA en batallas PVP.\n👥 Invita amigos y multiplica tus recompensas.\n\n💰 Los usuarios activos este mes ya están acumulando para el reparto del *Pozo de USDT*. ¿Entras?\n\n🎁 *Tu bono de entrada: 100 Créditos + 1 Ticket Dorado*\n\n🔗 Tu link de referido:\n`https://t.me/{bot}?start={uid}`",
        "elegir_idioma": "🌍 *Elige tu idioma / Choose your language:*",
        "idioma_ok": "✅ Idioma cambiado a {lang}",
        "ayuda_txt": "❓ *Comandos disponibles:*\n\n/start — Inicio\n/balance — Ver tu saldo\n/minar — Reclamar créditos\n/ruleta — Ruleta gratuita (1/día)\n/ruletap — Ruleta premium (Ticket Dorado)\n/pozo — Ver Pozo Comunitario\n/tiendainterna — Comprar Tickets y Multiplicadores\n/misiones — Ver misiones del día\n/ia — Hablar con la IA\n/batalla @user tema — Batallar PVP\n/retirar — Retirar USDT del Pozo\n/idioma — Cambiar idioma\n\n📞 *¿Dudas?* Contacta: {admin}",
        "ayuda_admin": "\n\n🔐 *Admin:*\n/addpozo [monto] — Añadir USDT al Pozo\n/verificarcompra [uid] [order] — Liberar cashback $5\n/darsaldo [uid] [usdt] — Dar USDT a usuario\n/estado — Estadísticas globales\n/panel — Lista de usuarios\n/pedido [ID] [estado] — Actualizar pedido\n/torneo_iniciar — Iniciar torneo\n/torneo_terminar — Cerrar torneo\n/lista_productos — Ver productos\n/add_producto — Agregar producto\n/editar_producto [id] [campo] [valor] — Editar producto",
    },
    "EN": {
        "bienvenida": "🚀 *Welcome to SkansinoBot PRO!*\nThe ecosystem where you mine, play and win.\n\n⛏️ Activate your miner and start earning Credits.\n🎰 Spin the roulette and win real prizes (free products, USDT and more)\n🧠 Challenge the AI in PVP battles.\n👥 Invite friends and multiply your rewards.\n\n💰 Active users this month are already accumulating for the *USDT Pool* payout. Are you in?\n\n🎁 *Your welcome bonus: 100 Credits + 1 Golden Ticket*\n\n🔗 Your referral link:\n`https://t.me/{bot}?start={uid}`",
        "elegir_idioma": "🌍 *Choose your language / Elige tu idioma:*",
        "idioma_ok": "✅ Language changed to {lang}",
        "ayuda_txt": "❓ *Commands:*\n\n/start — Start\n/balance — Your balance\n/minar — Claim credits\n/ruleta — Free roulette (1/day)\n/ruletap — Premium roulette (Golden Ticket)\n/pozo — Community USDT Pool\n/tiendainterna — Buy Tickets & Multipliers\n/misiones — Daily missions\n/ia — Chat with AI\n/batalla @user topic — PVP battle\n/retirar — Withdraw USDT\n/idioma — Change language\n\n📞 *Questions?* Contact: {admin}",
        "ayuda_admin": "\n\n🔐 *Admin:*\n/addpozo [amount] — Add USDT to Pool\n/verificarcompra [uid] [order] — Release $5 cashback\n/darsaldo [uid] [usdt] — Give USDT to user\n/estado — Global stats\n/panel — User list",
    },
    "PT": {
        "bienvenida": "🚀 *Bem-vindo ao SkansinoBot PRO!*\nO ecossistema onde você minera, joga e ganha.\n\n⛏️ Ative seu minerador e comece a ganhar Créditos.\n🎰 Gire a roleta e ganhe prêmios reais (produtos grátis, USDT e mais)\n🧠 Desafie a IA em batalhas PVP.\n👥 Convide amigos e multiplique suas recompensas.\n\n💰 Os usuários ativos deste mês já estão acumulando para o sorteio do *Poço de USDT*. Você entra?\n\n🎁 *Seu bônus de entrada: 100 Créditos + 1 Ticket Dourado*\n\n🔗 Seu link de indicação:\n`https://t.me/{bot}?start={uid}`",
        "elegir_idioma": "🌍 *Escolha seu idioma / Choose your language:*",
        "idioma_ok": "✅ Idioma alterado para {lang}",
        "ayuda_txt": "❓ *Comandos:*\n\n/start — Início\n/balance — Seu saldo\n/minar — Coletar créditos\n/ruleta — Roleta grátis (1/dia)\n/ruletap — Roleta premium (Ticket Dourado)\n/pozo — Poço Comunitário\n/tiendainterna — Comprar Tickets e Multiplicadores\n/misiones — Missões do dia\n/ia — Falar com a IA\n/retirar — Sacar USDT\n/idioma — Mudar idioma\n\n📞 *Dúvidas?* Contato: {admin}",
        "ayuda_admin": "\n\n🔐 *Admin:*\n/addpozo [valor] — Adicionar USDT ao Poço\n/verificarcompra [uid] [order] — Liberar cashback $5\n/darsaldo [uid] [usdt] — Dar USDT a usuário\n/estado — Estatísticas\n/panel — Lista de usuários",
    },
    "FR": {
        "bienvenida": "🚀 *Bienvenue sur SkansinoBot PRO !*\nL'écosystème où vous minez, jouez et gagnez.\n\n⛏️ Activez votre mineur et commencez à gagner des Crédits.\n🎰 Faites tourner la roulette et gagnez de vrais prix (produits gratuits, USDT et plus)\n🧠 Défiez l'IA en batailles PVP.\n👥 Invitez des amis et multipliez vos récompenses.\n\n💰 Les utilisateurs actifs ce mois-ci accumulent déjà pour le partage du *Pot USDT*. Vous êtes partant ?\n\n🎁 *Votre bonus d'entrée : 100 Crédits + 1 Ticket Doré*\n\n🔗 Votre lien de parrainage :\n`https://t.me/{bot}?start={uid}`",
        "elegir_idioma": "🌍 *Choisissez votre langue / Choose your language:*",
        "idioma_ok": "✅ Langue changée en {lang}",
        "ayuda_txt": "❓ *Commandes:*\n\n/start — Début\n/balance — Votre solde\n/minar — Récolter des crédits\n/ruleta — Roulette gratuite (1/jour)\n/ruletap — Roulette premium (Ticket Doré)\n/pozo — Pot Communautaire\n/tiendainterna — Acheter Tickets et Multiplicateurs\n/misiones — Missions du jour\n/ia — Parler avec l'IA\n/retirar — Retirer USDT\n/idioma — Changer de langue\n\n📞 *Questions ?* Contact : {admin}",
        "ayuda_admin": "\n\n🔐 *Admin:*\n/addpozo [montant] — Ajouter USDT au Pot\n/verificarcompra [uid] [order] — Libérer cashback $5\n/darsaldo [uid] [usdt] — Donner USDT à un utilisateur\n/estado — Statistiques\n/panel — Liste d'utilisateurs",
    },
    "ZH": {
        "bienvenida": "🚀 *欢迎来到 SkansinoBot PRO！*\n这是一个挖矿、游戏和赚钱的生态系统。\n\n⛏️ 激活您的矿工，开始赚取积分。\n🎰 旋转轮盘，赢取真实奖励（免费产品、USDT等）\n🧠 在PVP对战中挑战AI。\n👥 邀请朋友，成倍增加您的奖励。\n\n💰 本月活跃用户已经在为 *USDT奖池* 分配积累。您要加入吗？\n\n🎁 *您的入场奖励：100 积分 + 1 黄金票券*\n\n🔗 您的推荐链接：\n`https://t.me/{bot}?start={uid}`",
        "elegir_idioma": "🌍 *选择您的语言 / Choose your language:*",
        "idioma_ok": "✅ 语言已更改为 {lang}",
        "ayuda_txt": "❓ *可用命令：*\n\n/start — 开始\n/balance — 查看余额\n/minar — 领取积分\n/ruleta — 免费轮盘（每日1次）\n/ruletap — 高级轮盘（金券）\n/pozo — 社区奖池\n/tiendainterna — 购买票券和加速器\n/misiones — 每日任务\n/ia — 与AI对话\n/retirar — 提取USDT\n/idioma — 更改语言\n\n📞 *问题？* 联系：{admin}",
        "ayuda_admin": "\n\n🔐 *管理员:*\n/addpozo [金额] — 向奖池添加USDT\n/verificarcompra [uid] [order] — 释放$5返现\n/darsaldo [uid] [usdt] — 给用户USDT\n/estado — 统计\n/panel — 用户列表",
    },
}

def T(key, uid=None, lang=None, **kwargs):
    if lang is None:
        lang = data.get(uid, {}).get("idioma", "ES") if uid else "ES"
    txt = TRADUCCIONES.get(lang, TRADUCCIONES["ES"]).get(key) or TRADUCCIONES["ES"].get(key, key)
    if kwargs:
        try: txt = txt.format(**kwargs)
        except: pass
    return txt

# ==================== DATOS ====================
DATA_FILE      = "users.json"
STATS_FILE     = "stats.json"
PEDIDOS_FILE   = "pedidos.json"
TORNEO_FILE    = "torneo_activo.json"
BATALLAS_FILE  = "batallas.json"

def load_json(f, d):
    if os.path.exists(f):
        try:
            with open(f, "r", encoding="utf-8") as fp: return json.load(fp)
        except: pass
    return d

def save_json(f, obj):
    with open(f, "w", encoding="utf-8") as fp: json.dump(fp=fp, obj=obj, indent=2, ensure_ascii=False)

def save_json(f, obj):
    with open(f, "w", encoding="utf-8") as fp:
        json.dump(obj, fp, indent=2, ensure_ascii=False)

data     = load_json(DATA_FILE, {})
STATS    = load_json(STATS_FILE, {
    "total_usuarios": 0,
    "pozo_usdt": 0.0,
    "cr_totales_mes": 0,
    "mes_pozo": datetime.now().strftime("%Y-%m"),
    "total_pedidos": 0,
    "bot_profit_usdt": 0.0,
})
pedidos  = load_json(PEDIDOS_FILE, {})
torneo   = load_json(TORNEO_FILE, {"activo": False, "pool": 0, "players": {}, "inicio": None, "fin": None, "nombre": ""})
batallas = load_json(BATALLAS_FILE, {})

def guardar():
    save_json(DATA_FILE, data)
    save_json(STATS_FILE, STATS)
    save_json(PEDIDOS_FILE, pedidos)
    save_json(TORNEO_FILE, torneo)
    save_json(BATALLAS_FILE, batallas)

def hoy_str():
    return datetime.now().strftime("%Y-%m-%d")

def mes_str():
    return datetime.now().strftime("%Y-%m")

def usuario(uid, nombre=None):
    if uid not in data:
        data[uid] = {
            "credits": 100,
            "saldo_usdt": 0.0,
            "tickets_dorados": 1,
            "multiplicador": 1,
            "mult_expira": None,
            "ultimo_reclamo": None,
            "cr_minados_hoy": 0,
            "cr_fecha_hoy": "",
            "cr_minados_mes": 0,
            "mes_minado": mes_str(),
            "giro_gratis_fecha": "",
            "misiones": {},
            "misiones_fecha": "",
            "racha_dias": 0,
            "racha_ultima": "",
            "ia_consultas_hoy": 0,
            "ia_fecha": "",
            "ia_premium": False,
            "ia_premium_expira": None,
            "referrals": [],
            "ref_by": None,
            "ref_100cr_pagados": [],
            "games_played": 0,
            "games_won": 0,
            "pedidos_drop": [],
            "retiros_pendientes": [],
            "cupones": [],
            "registro": datetime.now().isoformat(),
            "nombre": nombre or "Sin nombre",
            "idioma": "ES",
            "mine_count": 0,
            "total_retirado_usdt": 0.0,
        }
        STATS["total_usuarios"] += 1
    else:
        if nombre and data[uid].get("nombre", "Sin nombre") == "Sin nombre":
            data[uid]["nombre"] = nombre
    uu = data[uid]
    for campo, default in [
        ("saldo_usdt", 0.0), ("tickets_dorados", 0), ("multiplicador", 1),
        ("mult_expira", None), ("ultimo_reclamo", None), ("cr_minados_hoy", 0),
        ("cr_fecha_hoy", ""), ("cr_minados_mes", 0), ("mes_minado", mes_str()),
        ("giro_gratis_fecha", ""), ("misiones", {}), ("misiones_fecha", ""),
        ("racha_dias", 0), ("racha_ultima", ""), ("ia_consultas_hoy", 0),
        ("ia_fecha", ""), ("ia_premium", False), ("ia_premium_expira", None),
        ("referrals", []), ("ref_by", None), ("ref_100cr_pagados", []),
        ("cupones", []), ("mine_count", 0), ("total_retirado_usdt", 0.0),
        ("idioma", "ES"), ("games_played", 0), ("games_won", 0),
        ("pedidos_drop", []), ("retiros_pendientes", []),
    ]:
        if campo not in uu:
            uu[campo] = default
    return uu

def mult_activo(uu):
    if uu["multiplicador"] <= 1 or not uu["mult_expira"]:
        return 1
    if datetime.now() >= datetime.fromisoformat(uu["mult_expira"]):
        uu["multiplicador"] = 1
        uu["mult_expira"] = None
        return 1
    return uu["multiplicador"]

def reset_mes_si_necesario(uu):
    mes_actual = mes_str()
    if uu.get("mes_minado", "") != mes_actual:
        uu["cr_minados_mes"] = 0
        uu["mes_minado"] = mes_actual

def reset_dia_si_necesario(uu):
    hoy = hoy_str()
    if uu.get("cr_fecha_hoy", "") != hoy:
        uu["cr_minados_hoy"] = 0
        uu["cr_fecha_hoy"] = hoy

def reset_misiones_si_necesario(uu):
    hoy = hoy_str()
    if uu.get("misiones_fecha", "") != hoy:
        uu["misiones"] = {}
        uu["misiones_fecha"] = hoy

def reset_ia_si_necesario(uu):
    hoy = hoy_str()
    if uu.get("ia_fecha", "") != hoy:
        uu["ia_consultas_hoy"] = 0
        uu["ia_fecha"] = hoy

# ==================== MENU ====================
def menu():
    return ReplyKeyboardMarkup([
        ["💰 Balance", "⛏️ Minar", "🎰 Ruleta Gratis"],
        ["🎟️ Ruleta Premium", "🎲 Casino", "🏆 Torneo"],
        ["🛒 Tienda", "🏪 Tienda Interna", "👥 Referidos"],
        ["🤖 IA", "📋 Misiones", "💧 Pozo", "❓ Ayuda"],
    ], resize_keyboard=True)

# ==================== START ====================
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    uid = str(u.id)
    nombre = u.first_name or "Sin nombre"
    es_nuevo = uid not in data
    uu = usuario(uid, nombre=nombre)

    if ctx.args:
        ref = ctx.args[0]
        if ref != uid and ref in data and not uu["ref_by"]:
            uu["ref_by"] = ref
            if uid not in data[ref]["referrals"]:
                data[ref]["referrals"].append(uid)
            try:
                await ctx.bot.send_message(int(ref),
                    f"🎉 *Nuevo referido registrado!*\n👤 {u.first_name} se unió al ecosistema.\n"
                    f"💡 Recibirás *200 CR* cuando mine sus primeros 100 créditos.",
                    parse_mode="Markdown")
            except: pass
    guardar()

    if es_nuevo:
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🇪🇸 Español",   callback_data="lang_ES"),
             InlineKeyboardButton("🇺🇸 English",   callback_data="lang_EN")],
            [InlineKeyboardButton("🇧🇷 Português", callback_data="lang_PT"),
             InlineKeyboardButton("🇫🇷 Français",  callback_data="lang_FR")],
            [InlineKeyboardButton("🇨🇳 中文",       callback_data="lang_ZH")],
        ])
        await update.message.reply_text(
            "🌍 *Choose your language / Elige tu idioma:*",
            parse_mode="Markdown", reply_markup=kb)
    else:
        lang = data.get(uid, {}).get("idioma", "ES")
        bienvenida = T("bienvenida", lang=lang, bot=BOT_USERNAME, uid=uid)
        await update.message.reply_text(bienvenida, parse_mode="Markdown", reply_markup=menu())

async def cmd_idioma(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    usuario(uid)
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🇪🇸 Español",   callback_data="lang_ES"),
         InlineKeyboardButton("🇺🇸 English",   callback_data="lang_EN")],
        [InlineKeyboardButton("🇧🇷 Português", callback_data="lang_PT"),
         InlineKeyboardButton("🇫🇷 Français",  callback_data="lang_FR")],
        [InlineKeyboardButton("🇨🇳 中文",       callback_data="lang_ZH")],
    ])
    await update.message.reply_text(T("elegir_idioma", uid=uid), parse_mode="Markdown", reply_markup=kb)

async def lang_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q   = update.callback_query
    uid = str(q.from_user.id)
    uu  = usuario(uid)
    await q.answer()
    lang_code = q.data.replace("lang_", "")
    if lang_code not in LANGS: return
    uu["idioma"] = lang_code
    guardar()
    lang_info = LANGS[lang_code]
    ok_msg = T("idioma_ok", uid=uid, lang=f"{lang_info['flag']} {lang_info['nombre']}")
    await q.edit_message_text(ok_msg, parse_mode="Markdown")
    bienvenida = T("bienvenida", lang=lang_code, bot=BOT_USERNAME, uid=uid)
    await ctx.bot.send_message(q.from_user.id, bienvenida, parse_mode="Markdown", reply_markup=menu())

# ==================== BALANCE ====================
async def cmd_balance(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)
    reset_mes_si_necesario(uu)
    m = mult_activo(uu)
    mult_txt = ""
    if m > 1 and uu["mult_expira"]:
        mins_rest = int((datetime.fromisoformat(uu["mult_expira"]) - datetime.now()).total_seconds() / 60)
        mult_txt = f"\n⚡ Multiplicador x{m} activo — {mins_rest} min restantes"

    cr_mes = uu.get("cr_minados_mes", 0)
    total_mes = STATS.get("cr_totales_mes", 1) or 1
    pct = round(cr_mes / total_mes * 100, 2) if total_mes > 0 else 0

    await update.message.reply_text(
        f"💰 *Tu Balance*\n\n"
        f"🪙 Créditos (CR): `{uu['credits']:,}`\n"
        f"💵 Saldo USDT (retirable): `{uu['saldo_usdt']:.4f}` USDT\n"
        f"🎟️ Tickets Dorados: `{uu['tickets_dorados']}`{mult_txt}\n\n"
        f"📊 *Este mes:*\n"
        f"⛏️ CR minados: `{cr_mes:,}` ({pct}% del total)\n"
        f"🌊 Pozo actual: `{STATS.get('pozo_usdt', 0.0):.4f}` USDT\n\n"
        f"👥 Referidos: {len(uu['referrals'])}\n"
        f"📤 Total retirado: `{uu['total_retirado_usdt']:.4f}` USDT",
        parse_mode="Markdown", reply_markup=menu())

# ==================== MINERÍA IDLE ====================
async def cmd_minar(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)
    reset_dia_si_necesario(uu)
    reset_mes_si_necesario(uu)

    ahora = datetime.now()
    ultimo = None
    if uu["ultimo_reclamo"]:
        try:
            ultimo = datetime.fromisoformat(uu["ultimo_reclamo"])
        except: pass

    if uu["cr_minados_hoy"] >= CR_MAX_DIA:
        await update.message.reply_text(
            f"⛏️ Ya alcanzaste el límite diario de *{CR_MAX_DIA} CR*.\n"
            f"Vuelve mañana para seguir minando. ⏰",
            parse_mode="Markdown", reply_markup=menu())
        return

    if ultimo:
        horas_transcurridas = (ahora - ultimo).total_seconds() / 3600
        if horas_transcurridas < HORAS_ENTRE_RECLAMOS:
            horas_falta = HORAS_ENTRE_RECLAMOS - horas_transcurridas
            mins = int(horas_falta * 60)
            horas = mins // 60
            mins_r = mins % 60
            tiempo_txt = f"{horas}h {mins_r}m" if horas > 0 else f"{mins_r}m"

            cr_acumulados = int(horas_transcurridas * CR_POR_HORA * mult_activo(uu))
            cr_acumulados = min(cr_acumulados, CR_MAX_DIA - uu["cr_minados_hoy"])

            await update.message.reply_text(
                f"⛏️ *Minero en progreso...*\n\n"
                f"⏳ Próximo reclamo en: *{tiempo_txt}*\n"
                f"💎 CR acumulando: ~{cr_acumulados:,} CR\n"
                f"📊 Minados hoy: {uu['cr_minados_hoy']}/{CR_MAX_DIA}\n\n"
                f"💡 Puedes reclamar cada {HORAS_ENTRE_RECLAMOS} horas.",
                parse_mode="Markdown", reply_markup=menu())
            return

    if ultimo:
        horas = min((ahora - ultimo).total_seconds() / 3600, 12)
    else:
        horas = 1

    m = mult_activo(uu)
    ganancia = int(horas * CR_POR_HORA * m)
    espacio_restante = CR_MAX_DIA - uu["cr_minados_hoy"]
    ganancia = min(ganancia, espacio_restante)

    if ganancia <= 0:
        await update.message.reply_text("⛏️ Ya alcanzaste el límite de CR de hoy. Vuelve mañana. ⏰", reply_markup=menu())
        return

    uu["credits"]        += ganancia
    uu["cr_minados_hoy"] += ganancia
    uu["cr_minados_mes"] += ganancia
    uu["mine_count"]     += 1
    uu["ultimo_reclamo"]  = ahora.isoformat()
    STATS["cr_totales_mes"] = STATS.get("cr_totales_mes", 0) + ganancia

    reset_misiones_si_necesario(uu)
    if "minar_1h" not in uu["misiones"] and horas >= 1:
        uu["misiones"]["minar_1h"] = True
        uu["credits"] += 50
        ganancia += 50

    await verificar_racha_referidos(uid, ctx)
    guardar()

    restante = CR_MAX_DIA - uu["cr_minados_hoy"]
    mult_txt = f"⚡ Multiplicador: x{m}\n" if m > 1 else ""
    await update.message.reply_text(
        f"⛏️ *¡Créditos reclamados!*\n\n"
        f"💎 Ganaste: *+{ganancia:,} CR*\n"
        f"🪙 Balance: {uu['credits']:,} CR\n"
        f"{mult_txt}"
        f"📊 Minados hoy: {uu['cr_minados_hoy']}/{CR_MAX_DIA}\n"
        f"⏰ Próximo reclamo en {HORAS_ENTRE_RECLAMOS}h",
        parse_mode="Markdown", reply_markup=menu())

async def verificar_racha_referidos(uid, ctx):
    uu = data.get(uid, {})
    if not uu: return
    ref_by = uu.get("ref_by")
    if not ref_by or ref_by not in data: return
    total_minado = uu.get("cr_minados_mes", 0) + uu.get("mine_count", 0) * 10
    cr_total = uu.get("mine_count", 0) * 10
    if cr_total >= 100 and uid not in data[ref_by].get("ref_100cr_pagados", []):
        data[ref_by]["credits"] = data[ref_by].get("credits", 0) + 200
        data[ref_by].setdefault("ref_100cr_pagados", []).append(uid)
        try:
            await ctx.bot.send_message(int(ref_by),
                f"🎉 *¡Recompensa de referido!*\n\n"
                f"Tu referido minó sus primeros 100 créditos.\n"
                f"✅ +200 CR añadidos a tu cuenta.",
                parse_mode="Markdown")
        except: pass

# ==================== RULETA GRATUITA ====================
RULETA_GRATIS_PREMIOS = [
    ("💎 +50 CR",           "cr50",     0.35),
    ("🌟 +100 CR",          "cr100",    0.25),
    ("🎟️ Ticket Dorado",    "ticket",   0.10),
    ("⚡ Multiplicador x2/1h","mult2",  0.15),
    ("❌ Sin premio",        "nada",     0.15),
]

async def cmd_ruleta_gratis(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)

    if uu["giro_gratis_fecha"] == hoy_str():
        await update.message.reply_text(
            f"🎰 Ya usaste tu giro gratis de hoy.\n"
            f"Vuelve mañana o usa la *🎟️ Ruleta Premium* con un Ticket Dorado.",
            parse_mode="Markdown", reply_markup=menu())
        return

    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🎰 ¡Girar gratis!", callback_data="rg_spin"),
        InlineKeyboardButton("❌ Cancelar",        callback_data="rg_cancel"),
    ]])
    await update.message.reply_text(
        f"🎰 *Ruleta Gratuita*\n\n"
        f"1 giro gratis al día. Premios posibles:\n"
        f"💎 +50 CR\n"
        f"🌟 +100 CR\n"
        f"🎟️ Ticket Dorado\n"
        f"⚡ Multiplicador x2 por 1 hora\n"
        f"❌ Sin premio (puede pasar)\n\n"
        f"¿Girar ahora?",
        parse_mode="Markdown", reply_markup=kb)

async def ruleta_gratis_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q   = update.callback_query
    uid = str(q.from_user.id)
    uu  = usuario(uid)
    await q.answer()

    if q.data == "rg_cancel":
        await q.edit_message_text("❌ Cancelado."); return

    if uu["giro_gratis_fecha"] == hoy_str():
        await q.edit_message_text("⚠️ Ya usaste el giro gratis de hoy."); return

    uu["giro_gratis_fecha"] = hoy_str()

    pesos   = [p[2] for p in RULETA_GRATIS_PREMIOS]
    ganado  = random.choices(RULETA_GRATIS_PREMIOS, weights=pesos, k=1)[0]
    nombre_premio, tipo, _ = ganado

    resultado_txt = ""
    if tipo == "cr50":
        uu["credits"] += 50
        resultado_txt = "💎 ¡Ganaste *+50 CR*!"
    elif tipo == "cr100":
        uu["credits"] += 100
        resultado_txt = "🌟 ¡Ganaste *+100 CR*!"
    elif tipo == "ticket":
        uu["tickets_dorados"] += 1
        resultado_txt = "🎟️ ¡Ganaste un *Ticket Dorado*!"
    elif tipo == "mult2":
        uu["multiplicador"] = 2
        uu["mult_expira"] = (datetime.now() + timedelta(hours=1)).isoformat()
        resultado_txt = "⚡ ¡Multiplicador *x2 por 1 hora* activado!"
    else:
        resultado_txt = "❌ Sin suerte esta vez. ¡Prueba mañana!"

    reset_misiones_si_necesario(uu)
    uu["misiones"]["ruleta"] = True
    guardar()

    carrusel = " | ".join(random.choices(["💎","🌟","🎟️","⚡","❌","🍒","🌈"], k=5))
    await q.edit_message_text(
        f"🎰 [ {carrusel} ]\n\n"
        f"🎉 *Resultado:* {nombre_premio}\n\n"
        f"{resultado_txt}\n\n"
        f"🪙 Balance: {uu['credits']:,} CR | 🎟️ Tickets: {uu['tickets_dorados']}",
        parse_mode="Markdown")

# ==================== RULETA PREMIUM ====================
RULETA_PREMIUM_PREMIOS = [
    ("🎁 Producto Gratis",      "producto",  0.05),
    ("💵 0.50 USDT",            "usdt050",   0.10),
    ("💵 1 USDT",               "usdt1",     0.05),
    ("💵 2 USDT",               "usdt2",     0.03),
    ("⚡ Multiplicador x2/24h", "mult2_24",  0.20),
    ("🪙 500 CR",               "cr500",     0.42),
    ("🏷️ Cupón 10% tienda",    "cupon10",   0.15),
]

async def cmd_ruleta_premium(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)

    if uu["tickets_dorados"] < 1:
        await update.message.reply_text(
            f"🎟️ No tienes Tickets Dorados.\n\n"
            f"Consíguelos en:\n"
            f"• 🎰 Ruleta Gratuita diaria\n"
            f"• 🏪 Tienda Interna (0.50 USDT cada uno)\n"
            f"• 📋 Racha de misiones 7 días",
            parse_mode="Markdown", reply_markup=menu())
        return

    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🎟️ Usar Ticket y Girar", callback_data="rp_spin"),
        InlineKeyboardButton("❌ Cancelar",             callback_data="rp_cancel"),
    ]])
    await update.message.reply_text(
        f"🎟️ *Ruleta Premium*\n\n"
        f"Tickets disponibles: *{uu['tickets_dorados']}*\n\n"
        f"Premios posibles:\n"
        f"🎁 Producto Gratis de la tienda\n"
        f"💵 0.50 / 1 / 2 USDT al saldo\n"
        f"⚡ Multiplicador x2 por 24h\n"
        f"🪙 500 CR\n"
        f"🏷️ Cupón 10% descuento tienda\n\n"
        f"Se usará 1 Ticket Dorado.",
        parse_mode="Markdown", reply_markup=kb)

async def ruleta_premium_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q   = update.callback_query
    uid = str(q.from_user.id)
    uu  = usuario(uid)
    await q.answer()

    if q.data == "rp_cancel":
        await q.edit_message_text("❌ Cancelado."); return

    if uu["tickets_dorados"] < 1:
        await q.edit_message_text("❌ No tienes Tickets Dorados."); return

    uu["tickets_dorados"] -= 1

    pesos  = [p[2] for p in RULETA_PREMIUM_PREMIOS]
    ganado = random.choices(RULETA_PREMIUM_PREMIOS, weights=pesos, k=1)[0]
    nombre_premio, tipo, _ = ganado

    resultado_txt = ""
    if tipo == "producto":
        resultado_txt = "🎁 ¡Ganaste un *Producto Gratis*!\nEl admin te contactará para enviártelo."
        try:
            await ctx.bot.send_message(ADMIN_ID,
                f"🎁 *PRODUCTO GRATIS — Ruleta Premium*\n👤 UID: `{uid}` ({uu.get('nombre','')})\n"
                f"Envía un producto de la tienda al usuario.", parse_mode="Markdown")
        except: pass
    elif tipo == "usdt050":
        if STATS.get("pozo_usdt", 0) >= 0.50:
            uu["saldo_usdt"] += 0.50
            STATS["pozo_usdt"] -= 0.50
            resultado_txt = "💵 ¡Ganaste *+0.50 USDT* al saldo!"
        else:
            uu["credits"] += 200
            resultado_txt = "💵 Pozo sin fondos — cambiado por *+200 CR*!"
    elif tipo == "usdt1":
        if STATS.get("pozo_usdt", 0) >= 1.0:
            uu["saldo_usdt"] += 1.0
            STATS["pozo_usdt"] -= 1.0
            resultado_txt = "💵 ¡Ganaste *+1 USDT* al saldo!"
        else:
            uu["credits"] += 500
            resultado_txt = "💵 Pozo sin fondos — cambiado por *+500 CR*!"
    elif tipo == "usdt2":
        if STATS.get("pozo_usdt", 0) >= 2.0:
            uu["saldo_usdt"] += 2.0
            STATS["pozo_usdt"] -= 2.0
            resultado_txt = "💵 ¡Ganaste *+2 USDT* al saldo!"
        else:
            uu["credits"] += 1000
            resultado_txt = "💵 Pozo sin fondos — cambiado por *+1,000 CR*!"
    elif tipo == "mult2_24":
        uu["multiplicador"] = 2
        uu["mult_expira"]   = (datetime.now() + timedelta(hours=24)).isoformat()
        resultado_txt = "⚡ ¡Multiplicador *x2 por 24 horas* activado!"
    elif tipo == "cr500":
        uu["credits"] += 500
        resultado_txt = "🪙 ¡Ganaste *+500 CR*!"
    elif tipo == "cupon10":
        codigo = f"SKNS10-{uid[-4:]}-{random.randint(1000,9999)}"
        uu.setdefault("cupones", []).append({"codigo": codigo, "tipo": "10%", "usado": False})
        resultado_txt = f"🏷️ ¡Cupón de *10% descuento* generado!\nCódigo: `{codigo}`"

    guardar()

    carrusel = " | ".join(random.choices(["🎁","💵","⚡","🪙","🏷️","🌟","💎"], k=5))
    await q.edit_message_text(
        f"🎟️ [ {carrusel} ]\n\n"
        f"🎉 *Resultado:* {nombre_premio}\n\n"
        f"{resultado_txt}\n\n"
        f"🪙 Balance: {uu['credits']:,} CR\n"
        f"💵 Saldo USDT: {uu['saldo_usdt']:.4f}\n"
        f"🎟️ Tickets restantes: {uu['tickets_dorados']}",
        parse_mode="Markdown")

# ==================== POZO COMUNITARIO ====================
async def cmd_pozo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)
    reset_mes_si_necesario(uu)

    total_mes  = STATS.get("cr_totales_mes", 0) or 1
    cr_usuario = uu.get("cr_minados_mes", 0)
    pozo       = STATS.get("pozo_usdt", 0.0)

    if total_mes > 0 and cr_usuario > 0:
        parte = round(cr_usuario / total_mes * pozo, 4)
    else:
        parte = 0.0

    dia_reparto = 30
    hoy_dia = datetime.now().day
    dias_restantes = max(0, dia_reparto - hoy_dia)

    await update.message.reply_text(
        f"💧 *Pozo Comunitario de USDT*\n\n"
        f"💰 Total acumulado: *{pozo:.4f} USDT*\n"
        f"📅 Reparto: día {dia_reparto} de cada mes\n"
        f"⏳ Días restantes: {dias_restantes}\n\n"
        f"📊 *Tu participación este mes:*\n"
        f"⛏️ CR minados: {cr_usuario:,}\n"
        f"🌍 CR totales del mes: {total_mes:,}\n"
        f"💵 Parte estimada: ~{parte:.4f} USDT\n\n"
        f"💡 *¿Cómo se llena el Pozo?*\n"
        f"• 20% de las recargas de Tickets/Multiplicadores\n"
        f"• 20% de comisiones del admin\n\n"
        f"📌 Mínimo para recibir: {MIN_USDT_RETIRO} USDT\n"
        f"Si no llegas, se acumula al siguiente mes.",
        parse_mode="Markdown", reply_markup=menu())

async def cmd_addpozo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Solo admin."); return
    if not ctx.args:
        await update.message.reply_text("Uso: /addpozo <usdt>"); return
    try:
        monto = float(ctx.args[0])
    except:
        await update.message.reply_text("❌ Cantidad inválida."); return
    STATS["pozo_usdt"] = STATS.get("pozo_usdt", 0.0) + monto
    guardar()
    await update.message.reply_text(
        f"✅ *+{monto} USDT añadidos al Pozo*\n"
        f"💧 Total actual: {STATS['pozo_usdt']:.4f} USDT", parse_mode="Markdown")

async def repartir_pozo(ctx):
    pozo = STATS.get("pozo_usdt", 0.0)
    if pozo <= 0:
        logger.info("Pozo vacío, no hay reparto.")
        return
    total_cr = STATS.get("cr_totales_mes", 0)
    if total_cr == 0:
        logger.info("No hay CR minados este mes, sin reparto.")
        return

    repartido = 0.0
    notificados = 0
    for uid, uu in data.items():
        cr_u = uu.get("cr_minados_mes", 0)
        if cr_u <= 0: continue
        parte = round(cr_u / total_cr * pozo, 4)
        if parte < MIN_USDT_RETIRO:
            uu["saldo_usdt"] = uu.get("saldo_usdt", 0.0) + parte
            msg_extra = f"(Se acumuló — no llegaste al mínimo de {MIN_USDT_RETIRO} USDT)"
        else:
            uu["saldo_usdt"] = uu.get("saldo_usdt", 0.0) + parte
            msg_extra = f"✅ Puedes retirar con /retirar"
        repartido += parte
        try:
            await ctx.bot.send_message(int(uid),
                f"💧 *¡Reparto mensual del Pozo!*\n\n"
                f"💵 Tu parte: *{parte:.4f} USDT*\n"
                f"⛏️ Basado en tus {cr_u:,} CR minados\n"
                f"{msg_extra}", parse_mode="Markdown")
            notificados += 1
        except: pass
        uu["cr_minados_mes"] = 0
        uu["mes_minado"] = mes_str()

    STATS["pozo_usdt"] = round(pozo - repartido, 4)
    STATS["cr_totales_mes"] = 0
    STATS["mes_pozo"] = mes_str()
    guardar()
    logger.info(f"Pozo repartido: {repartido:.4f} USDT entre {notificados} usuarios.")

# ==================== TIENDA INTERNA ====================
async def cmd_tienda_interna(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)

    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(f"🎟️ 1 Ticket Dorado — {PRECIO_TICKET} USDT",    callback_data="ti_ticket1")],
        [InlineKeyboardButton(f"🎟️ Pack 5 Tickets — {PRECIO_PACK5} USDT",       callback_data="ti_ticket5")],
        [InlineKeyboardButton(f"⚡ Multiplicador x2/24h — {PRECIO_MULT_X2_24H} USDT", callback_data="ti_mult2")],
        [InlineKeyboardButton(f"🚀 Multiplicador x5/1h — {PRECIO_MULT_X5_1H} USDT",  callback_data="ti_mult5")],
        [InlineKeyboardButton(f"🏷️ Cupón $5 Cashback — {CR_POR_CUPON:,} CR",    callback_data="ti_cupon5")],
        [InlineKeyboardButton("❌ Cerrar", callback_data="ti_cancel")],
    ])
    await update.message.reply_text(
        f"🏪 *Tienda Interna*\n\n"
        f"🪙 Tus CR: `{uu['credits']:,}`\n"
        f"💵 Saldo USDT: `{uu['saldo_usdt']:.4f}`\n"
        f"🎟️ Tickets: `{uu['tickets_dorados']}`\n\n"
        f"Para comprar con USDT recarga tu saldo:\n"
        f"🔴 TRC20: `{WALLET_TRC20}`\n"
        f"🟡 BEP20: `{WALLET_BEP20}`\n"
        f"Luego notifica al admin: {CONTACTO_ADMIN}\n\n"
        f"*El 20% de cada recarga va al Pozo Comunitario.*",
        parse_mode="Markdown", reply_markup=kb)

async def tienda_interna_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q   = update.callback_query
    uid = str(q.from_user.id)
    uu  = usuario(uid)
    await q.answer()

    if q.data == "ti_cancel":
        await q.edit_message_text("🏪 Tienda cerrada."); return

    if q.data == "ti_cupon5":
        if uu["credits"] < CR_POR_CUPON:
            await q.edit_message_text(
                f"❌ Necesitas {CR_POR_CUPON:,} CR.\nTienes: {uu['credits']:,} CR."); return
        codigo = f"CASH5-{uid[-4:]}-{random.randint(1000,9999)}"
        uu["credits"] -= CR_POR_CUPON
        uu.setdefault("cupones", []).append({"codigo": codigo, "tipo": "cashback5", "usado": False})
        guardar()
        await q.edit_message_text(
            f"🏷️ *Cupón de Cashback generado!*\n\n"
            f"Código: `{codigo}`\n\n"
            f"1. Compra en la tienda usando *tu link de afiliado*:\n{LINK_AFILIADO}\n\n"
            f"2. Envía el número de orden al admin: {CONTACTO_ADMIN}\n"
            f"3. El admin libera $5 USDT a tu saldo.\n\n"
            f"🪙 CR restantes: {uu['credits']:,}",
            parse_mode="Markdown"); return

    precios = {
        "ti_ticket1": (PRECIO_TICKET, "ticket1"),
        "ti_ticket5": (PRECIO_PACK5,  "ticket5"),
        "ti_mult2":   (PRECIO_MULT_X2_24H, "mult2"),
        "ti_mult5":   (PRECIO_MULT_X5_1H,  "mult5"),
    }
    if q.data not in precios:
        await q.edit_message_text("❌ Opción no reconocida."); return

    precio, tipo = precios[q.data]
    nombres = {
        "ticket1": "1 Ticket Dorado",
        "ticket5": "Pack 5 Tickets Dorados",
        "mult2":   "Multiplicador x2 por 24h",
        "mult5":   "Multiplicador x5 por 1h",
    }

    if uu["saldo_usdt"] < precio:
        await q.edit_message_text(
            f"❌ Saldo USDT insuficiente.\n\n"
            f"Necesitas: {precio} USDT\n"
            f"Tienes: {uu['saldo_usdt']:.4f} USDT\n\n"
            f"Recarga enviando USDT a:\n"
            f"🔴 TRC20: `{WALLET_TRC20}`\n"
            f"Luego avisa al admin: {CONTACTO_ADMIN}",
            parse_mode="Markdown"); return

    uu["saldo_usdt"] -= precio
    al_pozo = round(precio * POZO_PCT_COMPRAS, 4)
    STATS["pozo_usdt"] = STATS.get("pozo_usdt", 0.0) + al_pozo

    if tipo == "ticket1":
        uu["tickets_dorados"] += 1
        extra = "🎟️ +1 Ticket Dorado"
    elif tipo == "ticket5":
        uu["tickets_dorados"] += 5
        extra = "🎟️ +5 Tickets Dorados"
    elif tipo == "mult2":
        uu["multiplicador"] = 2
        uu["mult_expira"]   = (datetime.now() + timedelta(hours=24)).isoformat()
        extra = "⚡ Multiplicador x2 activo por 24h"
    elif tipo == "mult5":
        uu["multiplicador"] = 5
        uu["mult_expira"]   = (datetime.now() + timedelta(hours=1)).isoformat()
        extra = "🚀 Multiplicador x5 activo por 1h"

    if uu.get("ref_by") and uu["ref_by"] in data:
        bonus_ref = int(precio * 10)
        data[uu["ref_by"]]["credits"] = data[uu["ref_by"]].get("credits", 0) + bonus_ref
        try:
            await ctx.bot.send_message(int(uu["ref_by"]),
                f"💎 *Comisión de referido!*\n\n"
                f"Tu referido recargó {precio} USDT.\n"
                f"✅ +{bonus_ref} CR (10% en créditos)", parse_mode="Markdown")
        except: pass

    guardar()
    await q.edit_message_text(
        f"✅ *Compra exitosa!*\n\n"
        f"🛒 {nombres[tipo]}\n"
        f"💵 -{precio} USDT\n"
        f"💧 {al_pozo:.4f} USDT → Pozo Comunitario\n\n"
        f"{extra}\n\n"
        f"💵 Saldo USDT: {uu['saldo_usdt']:.4f}\n"
        f"🎟️ Tickets: {uu['tickets_dorados']}",
        parse_mode="Markdown")

# ==================== RETIRAR ====================
async def cmd_retirar(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)

    if not ctx.args or len(ctx.args) < 2:
        await update.message.reply_text(
            f"📤 *Retirar USDT*\n\n"
            f"💵 Saldo disponible: `{uu['saldo_usdt']:.4f}` USDT\n\n"
            f"⚠️ Mínimo de retiro: *{MIN_USDT_RETIRO} USDT*\n\n"
            f"Uso: `/retirar <usdt> <wallet>`\n"
            f"Ej: `/retirar 5 TXxxxxx`\n\n"
            f"Solo puedes retirar el *saldo USDT* acumulado del Pozo.",
            parse_mode="Markdown", reply_markup=menu())
        return

    try: cant = float(ctx.args[0])
    except:
        await update.message.reply_text("❌ Cantidad inválida."); return

    wallet = ctx.args[1]

    if cant < MIN_USDT_RETIRO:
        await update.message.reply_text(f"❌ Mínimo: {MIN_USDT_RETIRO} USDT"); return

    if uu["saldo_usdt"] < cant:
        await update.message.reply_text(
            f"❌ Saldo insuficiente.\n"
            f"Tienes: `{uu['saldo_usdt']:.4f}` USDT", parse_mode="Markdown"); return

    uu["saldo_usdt"]       -= cant
    uu["total_retirado_usdt"] += cant
    uu.setdefault("retiros_pendientes", []).append({
        "usdt": cant, "wallet": wallet,
        "fecha": datetime.now().isoformat(), "estado": "pendiente",
    })
    STATS["bot_profit_usdt"] = STATS.get("bot_profit_usdt", 0.0)
    guardar()

    await update.message.reply_text(
        f"📤 *Retiro solicitado*\n\n"
        f"💵 Monto: {cant} USDT\n"
        f"📍 Wallet: `{wallet}`\n"
        f"⏳ Procesamiento: 1-3 días hábiles\n\n"
        f"💵 Saldo restante: `{uu['saldo_usdt']:.4f}` USDT",
        parse_mode="Markdown", reply_markup=menu())

    try:
        await ctx.bot.send_message(ADMIN_ID,
            f"📤 *RETIRO SOLICITADO*\n👤 `{uid}` ({uu.get('nombre','')})\n"
            f"💰 {cant} USDT\n📍 `{wallet}`", parse_mode="Markdown")
    except: pass

# ==================== CASINO ====================
async def cmd_casino(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)
    bal = uu["credits"]

    if bal < 100:
        await update.message.reply_text(f"❌ Mínimo 100 CR. Tienes {bal}.", reply_markup=menu()); return

    opciones = [InlineKeyboardButton(f"🎯 {m:,}", callback_data=f"casino_{m}")
                for m in [100, 500, 1000, 5000] if bal >= m]
    filas = [opciones[i:i+2] for i in range(0, len(opciones), 2)]
    filas.append([InlineKeyboardButton("❌ Cancelar", callback_data="casino_cancel")])
    await update.message.reply_text(
        f"🎲 *Casino Skansino*\n\nBalance: {bal:,} CR\nPremio: x1.7 — Probabilidad real: 45%\n\nElige apuesta:",
        parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(filas))

async def casino_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q   = update.callback_query
    uid = str(q.from_user.id)
    uu  = usuario(uid)
    await q.answer()

    if q.data == "casino_cancel":
        await q.edit_message_text("❌ Cancelado."); return

    apuesta = int(q.data.split("_")[1])
    if uu["credits"] < apuesta:
        await q.edit_message_text("❌ CR insuficientes."); return

    uu["credits"]      -= apuesta
    uu["games_played"] += 1
    gana = random.random() < 0.45

    if gana:
        premio = int(apuesta * 1.7)
        uu["credits"]  += premio
        uu["games_won"] += 1
        msg = f"🎲 *GANASTE!*\n\nApuesta: {apuesta:,} CR\nPremio: +{premio:,} CR\n💰 Balance: {uu['credits']:,}"
    else:
        msg = f"🎲 *PERDISTE*\n\nApuesta: {apuesta:,} CR\n💰 Balance: {uu['credits']:,}"

    guardar()
    await q.edit_message_text(msg, parse_mode="Markdown")

# ==================== TIENDA DROPSHIPPING ====================
PRODUCTOS_FILE    = "productos.json"
PRODUCTOS_DEFAULT = [
    {"id": "p1",  "nombre": "Soporte para móvil",         "creditos": 2500,  "emoji": "📱", "link": LINK_AFILIADO, "descripcion": "Soporte ajustable universal para todo tipo de móviles."},
    {"id": "p2",  "nombre": "Funda Antigolpes Premium",   "creditos": 3000,  "emoji": "🛡️", "link": LINK_AFILIADO, "descripcion": "Funda resistente a golpes y caídas."},
    {"id": "p3",  "nombre": "Cable USB-C 2m Trenzado",    "creditos": 4000,  "emoji": "🔌", "link": LINK_AFILIADO, "descripcion": "Cable USB-C nylon trenzado, carga rápida 60W."},
    {"id": "p4",  "nombre": "Cargador Inalámbrico 15W",   "creditos": 8000,  "emoji": "⚡", "link": LINK_AFILIADO, "descripcion": "Carga rápida inalámbrica Qi 15W."},
    {"id": "p5",  "nombre": "Lámpara LED Escritorio RGB", "creditos": 10000, "emoji": "💡", "link": LINK_AFILIADO, "descripcion": "Lámpara LED RGB, control táctil, USB."},
    {"id": "p6",  "nombre": "Altavoz Bluetooth Portátil", "creditos": 12000, "emoji": "🔊", "link": LINK_AFILIADO, "descripcion": "IPX5, 10h batería, sonido 360°."},
    {"id": "p7",  "nombre": "Auriculares BT Pro Noise",   "creditos": 15000, "emoji": "🎧", "link": LINK_AFILIADO, "descripcion": "Cancelación de ruido, 30h autonomía."},
    {"id": "p8",  "nombre": "Mouse Gaming Ergonómico",    "creditos": 18000, "emoji": "🖱️", "link": LINK_AFILIADO, "descripcion": "6400 DPI, 7 botones programables, RGB."},
    {"id": "p9",  "nombre": "Teclado Mecánico Compacto",  "creditos": 20000, "emoji": "⌨️", "link": LINK_AFILIADO, "descripcion": "Mecánico 60%, switches rojos, RGB."},
    {"id": "p10", "nombre": "Smartwatch Fitness Pro",     "creditos": 25000, "emoji": "⌚", "link": LINK_AFILIADO, "descripcion": "GPS, monitor cardiaco, SpO2, 5ATM."},
    {"id": "p11", "nombre": "Anillo de Luz para Selfies", "creditos": 5000,  "emoji": "💫", "link": LINK_AFILIADO, "descripcion": "Ring light 26cm con trípode, 3 modos de color."},
    {"id": "p12", "nombre": "Webcam Full HD 1080p",       "creditos": 14000, "emoji": "📷", "link": LINK_AFILIADO, "descripcion": "1080p, micrófono integrado, autofoco."},
    {"id": "p13", "nombre": "Silla Gamer Ergonómica",     "creditos": 45000, "emoji": "🪑", "link": LINK_AFILIADO, "descripcion": "Soporte lumbar, reclinable 150°."},
    {"id": "p14", "nombre": "Mini PC Portátil",           "creditos": 80000, "emoji": "💻", "link": LINK_AFILIADO, "descripcion": "Intel, 8GB RAM, 256GB SSD, Windows 11."},
    {"id": "p15", "nombre": "Controlador Gamepad",        "creditos": 9000,  "emoji": "🎮", "link": LINK_AFILIADO, "descripcion": "Inalámbrico, PC/Android/iOS/Smart TV."},
]

def cargar_productos():
    if os.path.exists(PRODUCTOS_FILE):
        try:
            with open(PRODUCTOS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except: pass
    guardar_productos(PRODUCTOS_DEFAULT)
    return PRODUCTOS_DEFAULT

def guardar_productos(prods):
    with open(PRODUCTOS_FILE, "w", encoding="utf-8") as f:
        json.dump(prods, f, indent=2, ensure_ascii=False)

async def cmd_tienda(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid  = str(update.effective_user.id)
    uu   = usuario(uid)
    bal  = uu["credits"]
    prods = cargar_productos()

    reset_misiones_si_necesario(uu)
    if "visitar_tienda" not in uu["misiones"]:
        uu["misiones"]["visitar_tienda"] = True
        uu["credits"] += 20
        bal += 20
    guardar()

    botones = []
    for p in prods:
        estado = "✅" if bal >= p["creditos"] else "🔒"
        botones.append([InlineKeyboardButton(
            f"{estado} {p['emoji']} {p['nombre']} — {p['creditos']:,} CR",
            callback_data=f"comprar_{p['id']}")])
    botones.append([InlineKeyboardButton("🏷️ Mis Cupones", callback_data="mis_cupones")])
    botones.append([InlineKeyboardButton("📦 Mis Pedidos", callback_data="mis_pedidos")])

    await update.message.reply_text(
        f"🛒 *Tienda SkansinoBot — Dropshipping*\n\n"
        f"💡 Cada compra a través de nuestros links nos apoya.\n"
        f"🏷️ ¿Tienes un cupón de cashback? Aplícalo al comprar.\n\n"
        f"+20 CR por visitar la tienda hoy ✅",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(botones))

async def tienda_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q   = update.callback_query
    uid = str(q.from_user.id)
    uu  = usuario(uid)
    await q.answer()
    prods = cargar_productos()

    if q.data == "mis_pedidos":
        ped = uu.get("pedidos_drop", [])
        if not ped:
            await q.edit_message_text("📦 No tienes pedidos aún."); return
        txt = "📦 *Tus pedidos:*\n\n"
        for p in ped[-5:]:
            txt += f"🆔 `{p['id']}` — {p['producto']}\n📅 {p['fecha'][:10]} — *{p['estado']}*\n\n"
        await q.edit_message_text(txt, parse_mode="Markdown"); return

    if q.data == "mis_cupones":
        cupones = uu.get("cupones", [])
        if not cupones:
            await q.edit_message_text(
                f"🏷️ No tienes cupones.\n\n"
                f"Genera uno en 🏪 Tienda Interna por {CR_POR_CUPON:,} CR.");return
        txt = "🏷️ *Tus cupones:*\n\n"
        for c in cupones:
            estado = "✅ Activo" if not c.get("usado") else "❌ Usado"
            txt += f"`{c['codigo']}` — {c['tipo']} — {estado}\n"
        await q.edit_message_text(txt, parse_mode="Markdown"); return

    if q.data.startswith("tienda_back"):
        await cmd_tienda(q, ctx); return

    if q.data.startswith("cancel_compra"):
        await q.edit_message_text("❌ Cancelado."); return

    if q.data.startswith("comprar_"):
        pid = q.data.split("_")[1]
        prod = next((p for p in prods if p["id"] == pid), None)
        if not prod:
            await q.edit_message_text("❌ Producto no encontrado."); return
        link = prod.get("link", LINK_AFILIADO)
        kb = []
        if link and link.startswith("http"):
            kb.append([InlineKeyboardButton("🛒 Ir a la tienda a comprarlo", url=link)])
        kb.append([InlineKeyboardButton("⬅️ Volver", callback_data="tienda_back")])
        await q.edit_message_text(
            f"{prod['emoji']} *{prod['nombre']}*\n\n"
            f"📝 {prod.get('descripcion', prod['nombre'])}\n\n"
            f"💡 Compra usando el link de abajo para apoyarnos.\n"
            f"🏷️ ¿Tienes cupón de $5? Avisa al admin: {CONTACTO_ADMIN}",
            parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))

# ==================== REFERIDOS ====================
async def cmd_referidos(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)
    refs = len(uu["referrals"])
    pagados = len(uu.get("ref_100cr_pagados", []))
    await update.message.reply_text(
        f"👥 *Tu Sistema de Referidos*\n\n"
        f"🔗 Tu link:\n`https://t.me/{BOT_USERNAME}?start={uid}`\n\n"
        f"✅ Referidos totales: {refs}\n"
        f"💎 Referidos activos (minaron 100 CR): {pagados}\n"
        f"💰 CR ganados por referidos: {pagados * 200:,}\n\n"
        f"*¿Cómo funciona?*\n"
        f"• +200 CR cuando tu referido mine sus primeros 100 CR\n"
        f"• +10% en CR cuando tu referido recargue USDT en la tienda interna",
        parse_mode="Markdown", reply_markup=menu())

# ==================== MISIONES ====================
MISIONES_DEFINICION = [
    ("visitar_tienda", "🛒 Visitar la tienda",         "+20 CR",  20,  "cr"),
    ("ruleta",         "🎰 Usar la ruleta",             "+30 CR",  30,  "cr"),
    ("minar_1h",       "⛏️ Minar al menos 1 hora",     "+50 CR",  50,  "cr"),
    ("batalla_pvp",    "🧠 Participar en batalla PVP",  "+40 CR",  40,  "cr"),
    ("compartir",      "📤 Compartir producto (manual)","[admin verificado]", 0, "manual"),
]

async def cmd_misiones(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)
    reset_misiones_si_necesario(uu)

    completadas = uu.get("misiones", {})
    total_comp = len([k for k in completadas if completadas[k]])

    txt = f"📋 *Misiones del Día*\n\n"
    for mid, nombre, premio, cr, tipo in MISIONES_DEFINICION:
        hecho = "✅" if completadas.get(mid) else "⬜"
        txt += f"{hecho} {nombre} — {premio}\n"

    txt += f"\n🔥 Completadas: {total_comp}/{len(MISIONES_DEFINICION)}\n"

    racha = uu.get("racha_dias", 0)
    txt += f"📅 Racha actual: {racha} días\n"
    if racha >= 7:
        txt += f"🎟️ ¡Racha de 7 días! Ganas 1 Ticket Dorado cada semana."
    else:
        txt += f"💡 Completa 2+ misiones 7 días seguidos → 1 Ticket Dorado"

    await update.message.reply_text(txt, parse_mode="Markdown", reply_markup=menu())

async def job_check_misiones_racha(ctx: ContextTypes.DEFAULT_TYPE):
    hoy = hoy_str()
    ayer = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    for uid, uu in data.items():
        if uu.get("misiones_fecha", "") != ayer:
            continue
        completadas = uu.get("misiones", {})
        total = sum(1 for v in completadas.values() if v)
        if total < 2:
            uu["racha_dias"] = 0
            continue
        ultima_racha = uu.get("racha_ultima", "")
        if ultima_racha == ayer:
            continue
        uu["racha_dias"] = uu.get("racha_dias", 0) + 1
        uu["racha_ultima"] = ayer
        if uu["racha_dias"] % 7 == 0:
            uu["tickets_dorados"] = uu.get("tickets_dorados", 0) + 1
            try:
                await ctx.bot.send_message(int(uid),
                    f"🏅 *¡Racha de 7 días completada!*\n\n"
                    f"🎟️ +1 Ticket Dorado por tu dedicación.\n"
                    f"Racha actual: {uu['racha_dias']} días", parse_mode="Markdown")
            except: pass
    guardar()

# ==================== IA ====================
MODO_IA = {}
BATALLAS_ACTIVAS = {}

MENU_BOTONES = {
    "💰 Balance", "⛏️ Minar", "🎰 Ruleta Gratis", "🎟️ Ruleta Premium",
    "🎲 Casino", "🏆 Torneo", "🛒 Tienda", "🏪 Tienda Interna",
    "👥 Referidos", "🤖 IA", "📋 Misiones", "💧 Pozo", "❓ Ayuda",
}

async def cmd_ia(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)
    reset_ia_si_necesario(uu)

    if not IA_DISPONIBLE:
        await update.message.reply_text("❌ IA no disponible ahora.", reply_markup=menu()); return

    es_premium = uu.get("ia_premium", False)
    if uu.get("ia_premium_expira"):
        try:
            if datetime.now() >= datetime.fromisoformat(uu["ia_premium_expira"]):
                uu["ia_premium"] = False
                es_premium = False
        except: pass

    if not es_premium and uu.get("ia_consultas_hoy", 0) >= IA_LIMITE_DIARIO:
        await update.message.reply_text(
            f"🤖 Has usado tus {IA_LIMITE_DIARIO} consultas gratuitas de hoy.\n\n"
            f"🌟 *IA Premium — {IA_PREMIUM_USDT} USDT/mes*\n"
            f"• Consultas ilimitadas\n"
            f"• Recomendaciones personalizadas de productos\n\n"
            f"Activa Premium: avisa al admin {CONTACTO_ADMIN}",
            parse_mode="Markdown", reply_markup=menu()); return

    MODO_IA[uid] = True
    restantes = "∞" if es_premium else str(IA_LIMITE_DIARIO - uu.get("ia_consultas_hoy", 0))
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Salir de la IA", callback_data="salir_ia")]])
    await update.message.reply_text(
        f"🤖 *UltraIA v3.0 activada*\n\n"
        f"{'🌟 Modo Premium — consultas ilimitadas' if es_premium else f'Consultas restantes hoy: {restantes}'}\n\n"
        f"Puedo ayudarte con:\n"
        f"• Estrategias de minería y ruleta\n"
        f"• Recomendaciones de productos\n"
        f"• Cualquier duda del bot\n\n"
        f"Escribe tu pregunta:",
        parse_mode="Markdown", reply_markup=kb)

async def ia_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q   = update.callback_query
    uid = str(q.from_user.id)
    await q.answer()
    MODO_IA.pop(uid, None)
    await q.edit_message_text("🤖 IA desactivada. Usa el menú principal.")

async def manejar_ia(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = str(update.effective_user.id)
    if not MODO_IA.get(uid): return False
    if not IA_DISPONIBLE: return False

    texto = update.message.text
    if texto in MENU_BOTONES: return False

    uu = usuario(uid)
    reset_ia_si_necesario(uu)

    es_premium = uu.get("ia_premium", False)
    if not es_premium and uu.get("ia_consultas_hoy", 0) >= IA_LIMITE_DIARIO:
        MODO_IA.pop(uid, None)
        await update.message.reply_text(
            f"⚠️ Límite de {IA_LIMITE_DIARIO} consultas diarias alcanzado.\nVuelve mañana o activa *IA Premium*.",
            parse_mode="Markdown", reply_markup=menu())
        return True

    lang = uu.get("idioma", "ES")
    cr_mes = uu.get("cr_minados_mes", 0)
    contexto = (
        f"[Idioma: {lang}. Responde SIEMPRE en {lang}. "
        f"Usuario: CR={uu['credits']}, USDT={uu['saldo_usdt']:.2f}, "
        f"Tickets={uu['tickets_dorados']}, CR minados mes={cr_mes}, "
        f"Multiplicador={mult_activo(uu)}x] "
        f"{texto}"
    )
    respuesta = ia.responder(contexto, uid=uid)

    if not es_premium:
        uu["ia_consultas_hoy"] = uu.get("ia_consultas_hoy", 0) + 1
    guardar()

    kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Salir de la IA", callback_data="salir_ia")]])
    await update.message.reply_text(f"🤖 *UltraIA:*\n\n{respuesta}", parse_mode="Markdown", reply_markup=kb)
    return True

# ==================== BATALLA PVP ====================
async def cmd_batalla(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid  = str(update.effective_user.id)
    uu   = usuario(uid)

    if not IA_DISPONIBLE:
        await update.message.reply_text("❌ IA no disponible para batallas."); return

    if not ctx.args or len(ctx.args) < 2:
        await update.message.reply_text(
            f"🧠 *Batalla PVP de IA*\n\n"
            f"Reta a otro usuario y que la comunidad vote.\n\n"
            f"Uso: `/batalla @username tema`\n"
            f"Ej: `/batalla @amigo tecnologia`\n\n"
            f"⚔️ Apuesta: {BATALLA_APUESTA_CR} CR cada uno\n"
            f"🏆 Premio: {int(BATALLA_APUESTA_CR * 2 * (1 - BATALLA_COMISION_PCT))} CR\n"
            f"💧 {int(BATALLA_APUESTA_CR * 2 * BATALLA_COMISION_PCT)} CR → Pozo Comunitario",
            parse_mode="Markdown"); return

    if uu["credits"] < BATALLA_APUESTA_CR:
        await update.message.reply_text(f"❌ Necesitas {BATALLA_APUESTA_CR} CR para batallar."); return

    tema = " ".join(ctx.args[1:])
    rival_username = ctx.args[0].replace("@", "")

    rival_uid = None
    for ruid, ruu in data.items():
        if ruu.get("nombre", "").lower() == rival_username.lower():
            rival_uid = ruid
            break

    if not rival_uid:
        await update.message.reply_text(
            f"❌ No encontré al usuario @{rival_username} en el bot.\n"
            f"Deben haberse registrado primero."); return

    if rival_uid == uid:
        await update.message.reply_text("❌ No puedes retarte a ti mismo."); return

    bid = f"BT{uid[-4:]}{int(time.time())}"
    batallas[bid] = {
        "uid1": uid, "uid2": rival_uid,
        "tema": tema, "estado": "esperando",
        "inicio": datetime.now().isoformat(),
        "votos1": 0, "votos2": 0,
        "votantes": [],
    }
    guardar()

    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Aceptar batalla", callback_data=f"batalla_aceptar_{bid}"),
        InlineKeyboardButton("❌ Rechazar",         callback_data=f"batalla_rechazar_{bid}"),
    ]])
    try:
        await ctx.bot.send_message(int(rival_uid),
            f"⚔️ *¡Te han retado a una Batalla PVP!*\n\n"
            f"👤 Retador: {update.effective_user.first_name}\n"
            f"📚 Tema: *{tema}*\n"
            f"💰 Apuesta: {BATALLA_APUESTA_CR} CR cada uno\n\n"
            f"¿Aceptas el desafío?",
            parse_mode="Markdown", reply_markup=kb)
        await update.message.reply_text(
            f"⚔️ Reto enviado a @{rival_username}!\nTema: *{tema}*\nEsperando respuesta...",
            parse_mode="Markdown")
    except:
        del batallas[bid]
        guardar()
        await update.message.reply_text("❌ No pude contactar al usuario rival.")

async def batalla_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q   = update.callback_query
    uid = str(q.from_user.id)
    await q.answer()

    if q.data.startswith("batalla_rechazar_"):
        bid = q.data.replace("batalla_rechazar_", "")
        if bid in batallas:
            b = batallas[bid]
            try:
                await ctx.bot.send_message(int(b["uid1"]), f"❌ Tu reto fue rechazado.")
            except: pass
            del batallas[bid]
            guardar()
        await q.edit_message_text("❌ Rechazaste el reto."); return

    if q.data.startswith("batalla_aceptar_"):
        bid = q.data.replace("batalla_aceptar_", "")
        if bid not in batallas:
            await q.edit_message_text("❌ Batalla no encontrada."); return
        b = batallas[bid]
        if b["uid2"] != uid:
            await q.answer("❌ No eres el retado."); return

        uu1 = usuario(b["uid1"])
        uu2 = usuario(b["uid2"])
        if uu1["credits"] < BATALLA_APUESTA_CR or uu2["credits"] < BATALLA_APUESTA_CR:
            await q.edit_message_text("❌ Alguno no tiene CR suficientes."); return

        uu1["credits"] -= BATALLA_APUESTA_CR
        uu2["credits"] -= BATALLA_APUESTA_CR
        b["estado"] = "activa"
        b["fin"] = (datetime.now() + timedelta(minutes=5)).isoformat()

        texto1 = ia.responder(f"Escribe un argumento breve y persuasivo sobre: {b['tema']}", uid=b["uid1"])
        texto2 = ia.responder(f"Escribe un argumento breve y persuasivo sobre: {b['tema']}", uid=b["uid2"])
        b["texto1"] = texto1
        b["texto2"] = texto2
        guardar()

        kb_votos = InlineKeyboardMarkup([[
            InlineKeyboardButton("👍 Argumento A", callback_data=f"voto_{bid}_1"),
            InlineKeyboardButton("👍 Argumento B", callback_data=f"voto_{bid}_2"),
        ]])

        msg_batalla = (
            f"⚔️ *BATALLA PVP — {b['tema']}*\n\n"
            f"*Argumento A:*\n{texto1}\n\n"
            f"*Argumento B:*\n{texto2}\n\n"
            f"🗳️ Vota por el mejor argumento! (5 minutos)"
        )

        for tuid in [b["uid1"], b["uid2"]]:
            try:
                await ctx.bot.send_message(int(tuid), msg_batalla, parse_mode="Markdown", reply_markup=kb_votos)
            except: pass

        await q.edit_message_text(
            f"✅ Batalla aceptada! Tema: *{b['tema']}*\nVota en los mensajes de arriba.",
            parse_mode="Markdown"); return

    if q.data.startswith("voto_"):
        parts = q.data.split("_")
        bid, voto = parts[1], int(parts[2])
        if bid not in batallas:
            await q.answer("❌ Batalla expirada."); return
        b = batallas[bid]
        if uid in b.get("votantes", []):
            await q.answer("Ya votaste."); return
        if uid in [b["uid1"], b["uid2"]]:
            await q.answer("❌ No puedes votar en tu propia batalla."); return
        b["votantes"].append(uid)
        if voto == 1:
            b["votos1"] = b.get("votos1", 0) + 1
        else:
            b["votos2"] = b.get("votos2", 0) + 1
        guardar()
        await q.answer(f"✅ Voto registrado por Argumento {'A' if voto==1 else 'B'}!")

async def job_cerrar_batallas(ctx: ContextTypes.DEFAULT_TYPE):
    ahora = datetime.now()
    for bid in list(batallas.keys()):
        b = batallas[bid]
        if b.get("estado") != "activa": continue
        if not b.get("fin"): continue
        try:
            fin = datetime.fromisoformat(b["fin"])
        except: continue
        if ahora < fin: continue

        v1 = b.get("votos1", 0)
        v2 = b.get("votos2", 0)
        premio_total = BATALLA_APUESTA_CR * 2
        al_pozo      = int(premio_total * BATALLA_COMISION_PCT)
        premio_ganador = premio_total - al_pozo
        STATS["pozo_usdt"] = STATS.get("pozo_usdt", 0.0) + al_pozo * 0.001

        if v1 > v2:
            ganador = b["uid1"]; perdedor = b["uid2"]
        elif v2 > v1:
            ganador = b["uid2"]; perdedor = b["uid1"]
        else:
            for tuid in [b["uid1"], b["uid2"]]:
                if tuid in data:
                    data[tuid]["credits"] += BATALLA_APUESTA_CR
            try:
                await ctx.bot.send_message(int(b["uid1"]), f"🤝 *Batalla empatada!* Créditos devueltos.", parse_mode="Markdown")
                await ctx.bot.send_message(int(b["uid2"]), f"🤝 *Batalla empatada!* Créditos devueltos.", parse_mode="Markdown")
            except: pass
            batallas[bid]["estado"] = "cerrada"
            guardar()
            continue

        if ganador in data:
            data[ganador]["credits"] += premio_ganador
            reset_misiones_si_necesario(data[ganador])
            data[ganador].setdefault("misiones", {})["batalla_pvp"] = True

        try:
            await ctx.bot.send_message(int(ganador),
                f"🏆 *¡Ganaste la batalla PVP!*\n\n"
                f"🗳️ Votos: {v1 if ganador==b['uid1'] else v2} vs {v2 if ganador==b['uid1'] else v1}\n"
                f"💰 Premio: +{premio_ganador} CR", parse_mode="Markdown")
            await ctx.bot.send_message(int(perdedor),
                f"😔 *Perdiste la batalla PVP.*\n\n"
                f"Votos: {v2 if perdedor==b['uid1'] else v1} vs {v1 if perdedor==b['uid1'] else v2}\n"
                f"Sigue intentando!", parse_mode="Markdown")
        except: pass

        batallas[bid]["estado"] = "cerrada"
        guardar()

# ==================== TORNEO ====================
async def cmd_torneo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    uu  = usuario(uid)

    if not torneo["activo"]:
        await update.message.reply_text(
            "🏆 No hay torneo activo ahora.\nEspera al próximo o contacta al admin.",
            reply_markup=menu()); return

    rank = sorted(torneo["players"].items(), key=lambda x: x[1], reverse=True)
    pos  = next((i+1 for i, (u,_) in enumerate(rank) if u == uid), None)
    pts  = torneo["players"].get(uid, 0)
    top3 = ""
    for i, (u, p) in enumerate(rank[:3]):
        emoji = ["🥇","🥈","🥉"][i]
        nom = data.get(u, {}).get("nombre", u[:6])
        top3 += f"{emoji} {nom} — {p} pts\n"

    fin_txt = ""
    if torneo.get("fin"):
        try:
            fin = datetime.fromisoformat(torneo["fin"])
            rest = fin - datetime.now()
            if rest.total_seconds() > 0:
                h = int(rest.total_seconds() // 3600)
                m = int((rest.total_seconds() % 3600) // 60)
                fin_txt = f"\n⏰ Termina en: {h}h {m}m"
        except: pass

    await update.message.reply_text(
        f"🏆 *{torneo['nombre'] or 'Torneo Activo'}*\n\n"
        f"💰 Pool: {torneo['pool']:,} CR\n"
        f"👥 Participantes: {len(torneo['players'])}\n"
        f"{fin_txt}\n\n"
        f"🎯 Top 3:\n{top3 or 'Sin participantes aún'}\n"
        f"Tu posición: {'#' + str(pos) if pos else 'No participas'} — {pts} pts",
        parse_mode="Markdown", reply_markup=menu())

async def cmd_torneo_iniciar(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID: return
    nombre = " ".join(ctx.args) if ctx.args else "Torneo Semanal"
    torneo.update({
        "activo": True, "pool": 0, "players": {},
        "nombre": nombre, "inicio": datetime.now().isoformat(),
        "fin": (datetime.now() + timedelta(hours=24)).isoformat(),
    })
    guardar()
    await update.message.reply_text(f"✅ Torneo '{nombre}' iniciado por 24h.")

async def cmd_torneo_terminar(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID: return
    await _cerrar_torneo(ctx)
    await update.message.reply_text("✅ Torneo cerrado.")

async def _cerrar_torneo(ctx):
    if not torneo["activo"] or not torneo["players"]:
        torneo["activo"] = False; guardar(); return
    ganador_uid = max(torneo["players"], key=torneo["players"].get)
    premio = int(torneo["pool"] * 0.9)
    if ganador_uid in data:
        data[ganador_uid]["credits"] += premio
    torneo["activo"] = False; guardar()
    try:
        await ctx.bot.send_message(int(ganador_uid),
            f"🏆 *Ganaste el Torneo!*\n\n🥇 Premio: +{premio:,} CR\n¡Felicidades! 🎉",
            parse_mode="Markdown")
    except: pass

async def job_check_torneo(ctx: ContextTypes.DEFAULT_TYPE):
    if not torneo["activo"] or not torneo["fin"]: return
    try:
        if datetime.now() >= datetime.fromisoformat(torneo["fin"]):
            await _cerrar_torneo(ctx)
    except: pass

# ==================== ADMIN ====================
async def cmd_panel(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Solo admin."); return

    cr_total = sum(u.get("credits", 0) for u in data.values())
    usdt_total = sum(u.get("saldo_usdt", 0.0) for u in data.values())
    cr_mes = STATS.get("cr_totales_mes", 0)

    msg = (
        f"📊 *PANEL — {STATS['total_usuarios']} usuarios*\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🪙 CR totales: {cr_total:,}\n"
        f"💵 USDT saldos: {usdt_total:.4f}\n"
        f"💧 Pozo: {STATS['pozo_usdt']:.4f} USDT\n"
        f"⛏️ CR minados este mes: {cr_mes:,}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    for i, (uid, u) in enumerate(list(data.items())):
        nom   = u.get("nombre", "Sin nombre")
        cred  = u.get("credits", 0)
        usdt  = u.get("saldo_usdt", 0.0)
        tick  = u.get("tickets_dorados", 0)
        refs  = len(u.get("referrals", []))
        mine  = u.get("mine_count", 0)
        cr_m  = u.get("cr_minados_mes", 0)
        reg   = u.get("registro", "")[:10]
        msg += (
            f"*{i+1}. {nom}* (`{uid}`)\n"
            f"   🪙 {cred:,} CR | 💵 {usdt:.4f} USDT | 🎟️ {tick}\n"
            f"   ⛏️ {mine} minadas | CR mes: {cr_m} | 👥 {refs} refs\n"
            f"   📅 {reg}\n\n"
        )
        if len(msg) > 3800:
            await update.message.reply_text(msg, parse_mode="Markdown")
            msg = ""
    if msg:
        await update.message.reply_text(msg, parse_mode="Markdown")

async def cmd_estado(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Solo admin."); return
    hoy = hoy_str()
    activos_hoy = sum(1 for u in data.values() if u.get("cr_fecha_hoy", "") == hoy)
    cr_hoy = sum(u.get("cr_minados_hoy", 0) for u in data.values())
    retiros_pend = sum(len(u.get("retiros_pendientes", [])) for u in data.values())
    await update.message.reply_text(
        f"📊 *Estado del Bot*\n\n"
        f"👥 Total usuarios: {STATS['total_usuarios']}\n"
        f"⛏️ Activos hoy: {activos_hoy}\n"
        f"🪙 CR minados hoy: {cr_hoy:,}\n"
        f"🪙 CR totales este mes: {STATS.get('cr_totales_mes',0):,}\n"
        f"💧 Pozo USDT: {STATS.get('pozo_usdt',0.0):.4f}\n"
        f"📤 Retiros pendientes: {retiros_pend}\n"
        f"💰 Bot profit: {STATS.get('bot_profit_usdt',0.0):.4f} USDT",
        parse_mode="Markdown")

async def cmd_darsaldo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Solo admin."); return
    if not ctx.args or len(ctx.args) < 2:
        await update.message.reply_text("Uso: /darsaldo <uid> <usdt>"); return
    tuid, cant_str = ctx.args[0], ctx.args[1]
    try: cant = float(cant_str)
    except:
        await update.message.reply_text("❌ Cantidad inválida."); return
    uu = usuario(tuid)
    uu["saldo_usdt"] = uu.get("saldo_usdt", 0.0) + cant
    guardar()
    await update.message.reply_text(f"✅ +{cant} USDT → usuario {tuid}\nSaldo nuevo: {uu['saldo_usdt']:.4f} USDT")
    try:
        await ctx.bot.send_message(int(tuid),
            f"💵 *¡Saldo USDT recibido!*\n\n+{cant} USDT\nSaldo: {uu['saldo_usdt']:.4f} USDT",
            parse_mode="Markdown")
    except: pass

async def cmd_verificarcompra(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Solo admin."); return
    if not ctx.args or len(ctx.args) < 2:
        await update.message.reply_text("Uso: /verificarcompra <uid> <order_id>"); return
    tuid, order_id = ctx.args[0], ctx.args[1]
    uu = usuario(tuid)
    cashback = 5.0
    uu["saldo_usdt"] = uu.get("saldo_usdt", 0.0) + cashback
    guardar()
    await update.message.reply_text(
        f"✅ Cashback liberado: +{cashback} USDT → {tuid}\n"
        f"Orden verificada: {order_id}")
    try:
        await ctx.bot.send_message(int(tuid),
            f"🎉 *¡Cashback liberado!*\n\n"
            f"✅ +{cashback} USDT por tu compra verificada.\n"
            f"Orden: `{order_id}`\n"
            f"Saldo USDT: {uu['saldo_usdt']:.4f}",
            parse_mode="Markdown")
    except: pass

async def cmd_admin(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ No tienes permisos."); return
    kb = [
        [InlineKeyboardButton("📊 Estado",     callback_data="adm_stats"),
         InlineKeyboardButton("👥 Usuarios",   callback_data="adm_usuarios")],
        [InlineKeyboardButton("💧 Pozo",       callback_data="adm_pozo"),
         InlineKeyboardButton("📤 Retiros",    callback_data="adm_retiros")],
        [InlineKeyboardButton("🛒 Pedidos",    callback_data="adm_pedidos"),
         InlineKeyboardButton("⚔️ Batallas",   callback_data="adm_batallas")],
    ]
    await update.message.reply_text(
        f"🔐 *Panel de Administración*\n\n"
        f"👥 Usuarios: {STATS['total_usuarios']}\n"
        f"💧 Pozo: {STATS.get('pozo_usdt',0):.4f} USDT\n"
        f"⛏️ CR mes: {STATS.get('cr_totales_mes',0):,}\n"
        f"💰 Profit bot: {STATS.get('bot_profit_usdt',0):.4f}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(kb))

async def admin_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if q.from_user.id != ADMIN_ID:
        await q.answer("❌ No autorizado"); return
    await q.answer()
    back = [[InlineKeyboardButton("⬅️ Volver", callback_data="adm_menu")]]

    if q.data == "adm_stats":
        hoy = hoy_str()
        activos = sum(1 for u in data.values() if u.get("cr_fecha_hoy","") == hoy)
        msg = (
            f"📊 *Estadísticas*\n\n"
            f"👥 Usuarios: {STATS['total_usuarios']}\n"
            f"⛏️ Activos hoy: {activos}\n"
            f"🪙 CR este mes: {STATS.get('cr_totales_mes',0):,}\n"
            f"💧 Pozo: {STATS.get('pozo_usdt',0):.4f} USDT\n"
            f"💰 Profit: {STATS.get('bot_profit_usdt',0):.4f} USDT"
        )
        await q.edit_message_text(msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(back))

    elif q.data == "adm_usuarios":
        msg = f"👥 *Últimos usuarios:*\n\n"
        for uid, u in list(data.items())[-10:]:
            nom  = u.get("nombre", "?")
            cred = u.get("credits", 0)
            usdt = u.get("saldo_usdt", 0.0)
            msg += f"👤 *{nom}* (`{uid}`)\n   🪙 {cred:,} CR | 💵 {usdt:.4f} USDT\n\n"
        await q.edit_message_text(msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(back))

    elif q.data == "adm_pozo":
        total_cr = STATS.get("cr_totales_mes", 0)
        msg = (
            f"💧 *Pozo Comunitario*\n\n"
            f"Total: {STATS.get('pozo_usdt',0):.4f} USDT\n"
            f"CR minados mes: {total_cr:,}\n"
            f"Mes: {STATS.get('mes_pozo','')}\n\n"
            f"Añadir: /addpozo <usdt>"
        )
        await q.edit_message_text(msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(back))

    elif q.data == "adm_retiros":
        retiros = []
        for uid, u in data.items():
            for r in u.get("retiros_pendientes", []):
                if r.get("estado") == "pendiente":
                    retiros.append((uid, u.get("nombre",""), r))
        msg = f"📤 *Retiros pendientes: {len(retiros)}*\n\n"
        for uid, nom, r in retiros[-5:]:
            msg += f"👤 {nom} (`{uid}`)\n💵 {r['usdt']} USDT → `{r['wallet']}`\n📅 {r['fecha'][:10]}\n\n"
        if not retiros:
            msg += "Sin retiros pendientes."
        await q.edit_message_text(msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(back))

    elif q.data == "adm_pedidos":
        pend = {k: v for k, v in pedidos.items() if v.get("estado") == "pendiente"}
        msg = f"🛒 *Pedidos pendientes: {len(pend)}*\n\n"
        for pid, p in list(pend.items())[-5:]:
            msg += f"🆔 `{pid}` — {p.get('producto','')} — `{p.get('uid','')}`\n"
        if not pend:
            msg += "Sin pedidos pendientes."
        await q.edit_message_text(msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(back))

    elif q.data == "adm_batallas":
        activas = [(bid, b) for bid, b in batallas.items() if b.get("estado") == "activa"]
        msg = f"⚔️ *Batallas activas: {len(activas)}*\n\n"
        for bid, b in activas[:5]:
            msg += f"🆔 `{bid}` — {b.get('tema','')}\n🗳️ {b.get('votos1',0)} vs {b.get('votos2',0)}\n\n"
        if not activas:
            msg += "Sin batallas activas."
        await q.edit_message_text(msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(back))

    elif q.data == "adm_menu":
        kb2 = [
            [InlineKeyboardButton("📊 Estado",  callback_data="adm_stats"),
             InlineKeyboardButton("👥 Usuarios",callback_data="adm_usuarios")],
            [InlineKeyboardButton("💧 Pozo",    callback_data="adm_pozo"),
             InlineKeyboardButton("📤 Retiros", callback_data="adm_retiros")],
            [InlineKeyboardButton("🛒 Pedidos", callback_data="adm_pedidos"),
             InlineKeyboardButton("⚔️ Batallas",callback_data="adm_batallas")],
        ]
        await q.edit_message_text("📊 *Panel Admin*", parse_mode="Markdown",
                                   reply_markup=InlineKeyboardMarkup(kb2))

# ==================== ADMIN TIENDA ====================
async def cmd_lista_productos(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Solo admin."); return
    prods = cargar_productos()
    txt = "🛒 *Productos:*\n\n"
    for p in prods:
        txt += f"`{p['id']}` {p['emoji']} *{p['nombre']}* — {p['creditos']:,} CR\n🔗 {p.get('link','')}\n\n"
    txt += "✏️ `/editar_producto <id> <campo> <valor>`"
    await update.message.reply_text(txt, parse_mode="Markdown")

async def cmd_add_producto(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Solo admin."); return
    if not ctx.args or len(ctx.args) < 4:
        await update.message.reply_text("Uso: /add_producto <nombre_sin_espacios> <creditos> <emoji> <link> [desc]"); return
    prods = cargar_productos()
    nuevo_id = f"p{len(prods)+1}"
    nombre = ctx.args[0].replace("_", " ")
    try: creditos = int(ctx.args[1])
    except:
        await update.message.reply_text("❌ Los créditos deben ser número."); return
    emoji = ctx.args[2]; link = ctx.args[3]
    desc  = " ".join(ctx.args[4:]) if len(ctx.args) > 4 else nombre
    prods.append({"id": nuevo_id, "nombre": nombre, "creditos": creditos, "emoji": emoji, "link": link, "descripcion": desc})
    guardar_productos(prods)
    await update.message.reply_text(f"✅ Producto agregado: {emoji} *{nombre}* — {creditos:,} CR\n🆔 `{nuevo_id}`", parse_mode="Markdown")

async def cmd_editar_producto(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Solo admin."); return
    if not ctx.args or len(ctx.args) < 3:
        await update.message.reply_text("Uso: /editar_producto <id> <campo> <valor>\nCampos: nombre creditos emoji link descripcion"); return
    pid = ctx.args[0]; campo = ctx.args[1].lower(); valor = " ".join(ctx.args[2:]).replace("_", " ")
    if campo not in {"nombre","creditos","emoji","link","descripcion"}:
        await update.message.reply_text(f"❌ Campo inválido: {campo}"); return
    prods = cargar_productos()
    prod  = next((p for p in prods if p["id"] == pid), None)
    if not prod:
        await update.message.reply_text(f"❌ Producto {pid} no encontrado."); return
    if campo == "creditos":
        try: valor = int(valor)
        except:
            await update.message.reply_text("❌ Número inválido."); return
    prod[campo] = valor; guardar_productos(prods)
    await update.message.reply_text(f"✅ Actualizado: `{pid}` → {campo} = `{valor}`", parse_mode="Markdown")

async def cmd_link_producto(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Solo admin."); return
    if not ctx.args or len(ctx.args) < 2:
        await update.message.reply_text("Uso: /link_producto <id> <url>"); return
    pid, url = ctx.args[0], ctx.args[1]
    prods = cargar_productos()
    prod = next((p for p in prods if p["id"] == pid), None)
    if not prod:
        await update.message.reply_text(f"❌ Producto {pid} no encontrado."); return
    prod["link"] = url; guardar_productos(prods)
    await update.message.reply_text(f"✅ Link actualizado: {prod['emoji']} *{prod['nombre']}*\n🔗 {url}", parse_mode="Markdown")

async def cmd_pedido(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID: return
    if not ctx.args or len(ctx.args) < 2:
        await update.message.reply_text("Uso: /pedido <ID> <estado>"); return
    pid, estado = ctx.args[0], " ".join(ctx.args[1:])
    if pid not in pedidos:
        await update.message.reply_text(f"❌ Pedido {pid} no encontrado."); return
    pedidos[pid]["estado"] = estado
    tuid = pedidos[pid]["uid"]
    if tuid in data:
        for p in data[tuid].get("pedidos_drop", []):
            if p["id"] == pid: p["estado"] = estado
    guardar()
    await update.message.reply_text(f"✅ Pedido `{pid}` → {estado}", parse_mode="Markdown")
    try:
        await ctx.bot.send_message(int(tuid),
            f"📦 *Pedido actualizado*\n🆔 `{pid}`\nEstado: *{estado}*", parse_mode="Markdown")
    except: pass

# ==================== AYUDA ====================
async def cmd_ayuda(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid  = str(update.effective_user.id)
    admin = update.effective_user.id == ADMIN_ID
    txt  = T("ayuda_txt", uid=uid, admin=CONTACTO_ADMIN)
    if admin:
        txt += T("ayuda_admin", uid=uid)
    try:
        await update.message.reply_text(txt, parse_mode="Markdown", reply_markup=menu())
    except:
        await update.message.reply_text(txt.replace("*","").replace("`",""), reply_markup=menu())

# ==================== JOBS ====================
async def job_check_reparto_pozo(ctx: ContextTypes.DEFAULT_TYPE):
    if datetime.now().day == 30:
        if STATS.get("mes_pozo", "") != mes_str():
            await repartir_pozo(ctx)

PING_CHAT_ID = os.environ.get("PING_CHAT_ID", "")

async def job_ping_mensaje(ctx: ContextTypes.DEFAULT_TYPE):
    if not PING_CHAT_ID: return
    try:
        await ctx.bot.send_message(
            chat_id=int(PING_CHAT_ID),
            text=(
                "⛏️ *SkansinoBot PRO* sigue activo!\n\n"
                "Mina créditos gratis y acumula para el reparto del *Pozo de USDT*.\n"
                "➡️ Únete ahora!"
            ), parse_mode="Markdown")
    except: pass

# ==================== BOTONES (TEXTO) ====================
async def botones(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid   = str(update.effective_user.id)
    texto = update.message.text
    usuario(uid)

    if await manejar_ia(update, ctx): return

    mapa = {
        "💰 Balance":       cmd_balance,
        "⛏️ Minar":          cmd_minar,
        "🎰 Ruleta Gratis": cmd_ruleta_gratis,
        "🎟️ Ruleta Premium":cmd_ruleta_premium,
        "🎲 Casino":        cmd_casino,
        "🏆 Torneo":        cmd_torneo,
        "🛒 Tienda":        cmd_tienda,
        "🏪 Tienda Interna":cmd_tienda_interna,
        "👥 Referidos":     cmd_referidos,
        "🤖 IA":            cmd_ia,
        "📋 Misiones":      cmd_misiones,
        "💧 Pozo":          cmd_pozo,
        "❓ Ayuda":         cmd_ayuda,
    }
    if texto in mapa:
        await mapa[texto](update, ctx)
    else:
        await update.message.reply_text("❓ Usa el menú. Si quieres hablar con la IA pulsa *🤖 IA*.", parse_mode="Markdown", reply_markup=menu())

# ==================== MAIN ====================
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start",             start))
    app.add_handler(CommandHandler("balance",           cmd_balance))
    app.add_handler(CommandHandler("minar",             cmd_minar))
    app.add_handler(CommandHandler("ruleta",            cmd_ruleta_gratis))
    app.add_handler(CommandHandler("ruletap",           cmd_ruleta_premium))
    app.add_handler(CommandHandler("pozo",              cmd_pozo))
    app.add_handler(CommandHandler("tiendainterna",     cmd_tienda_interna))
    app.add_handler(CommandHandler("tienda",            cmd_tienda))
    app.add_handler(CommandHandler("retirar",           cmd_retirar))
    app.add_handler(CommandHandler("referidos",         cmd_referidos))
    app.add_handler(CommandHandler("misiones",          cmd_misiones))
    app.add_handler(CommandHandler("ia",                cmd_ia))
    app.add_handler(CommandHandler("batalla",           cmd_batalla))
    app.add_handler(CommandHandler("ayuda",             cmd_ayuda))
    app.add_handler(CommandHandler("idioma",            cmd_idioma))

    app.add_handler(CommandHandler("admin",             cmd_admin))
    app.add_handler(CommandHandler("panel",             cmd_panel))
    app.add_handler(CommandHandler("estado",            cmd_estado))
    app.add_handler(CommandHandler("addpozo",           cmd_addpozo))
    app.add_handler(CommandHandler("darsaldo",          cmd_darsaldo))
    app.add_handler(CommandHandler("verificarcompra",   cmd_verificarcompra))
    app.add_handler(CommandHandler("pedido",            cmd_pedido))
    app.add_handler(CommandHandler("torneo_iniciar",    cmd_torneo_iniciar))
    app.add_handler(CommandHandler("torneo_terminar",   cmd_torneo_terminar))
    app.add_handler(CommandHandler("lista_productos",   cmd_lista_productos))
    app.add_handler(CommandHandler("add_producto",      cmd_add_producto))
    app.add_handler(CommandHandler("editar_producto",   cmd_editar_producto))
    app.add_handler(CommandHandler("link_producto",     cmd_link_producto))

    app.add_handler(CallbackQueryHandler(lang_callback,            pattern=r"^lang_"))
    app.add_handler(CallbackQueryHandler(ruleta_gratis_callback,   pattern=r"^rg_"))
    app.add_handler(CallbackQueryHandler(ruleta_premium_callback,  pattern=r"^rp_"))
    app.add_handler(CallbackQueryHandler(tienda_interna_callback,  pattern=r"^ti_"))
    app.add_handler(CallbackQueryHandler(tienda_callback,          pattern=r"^(comprar_|tienda_|mis_pedidos|mis_cupones|cancel_compra)"))
    app.add_handler(CallbackQueryHandler(casino_callback,          pattern=r"^casino_"))
    app.add_handler(CallbackQueryHandler(admin_callback,           pattern=r"^adm_"))
    app.add_handler(CallbackQueryHandler(ia_callback,              pattern=r"^salir_ia$"))
    app.add_handler(CallbackQueryHandler(batalla_callback,         pattern=r"^batalla_"))
    app.add_handler(CallbackQueryHandler(batalla_callback,         pattern=r"^voto_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, botones))

    jq = app.job_queue
    jq.run_repeating(job_check_torneo,          interval=3600,  first=300)
    jq.run_repeating(job_cerrar_batallas,       interval=60,    first=30)
    jq.run_repeating(job_check_misiones_racha,  interval=86400, first=3600)
    jq.run_repeating(job_check_reparto_pozo,    interval=3600,  first=600)
    jq.run_repeating(job_ping_mensaje,          interval=300,   first=10)

    logger.info("🤖 SkansinoBot PRO v4.0 iniciado")
    print("🤖 SkansinoBot PRO v4.0 corriendo...")
    app.run_polling(drop_pending_updates=True)

async def job_cerrar_batallas(ctx: ContextTypes.DEFAULT_TYPE):
    await job_cerrar_batallas_impl(ctx)

async def job_cerrar_batallas_impl(ctx):
    ahora = datetime.now()
    for bid in list(batallas.keys()):
        b = batallas[bid]
        if b.get("estado") != "activa": continue
        if not b.get("fin"): continue
        try:
            fin = datetime.fromisoformat(b["fin"])
        except: continue
        if ahora < fin: continue

        v1 = b.get("votos1", 0); v2 = b.get("votos2", 0)
        premio_total = BATALLA_APUESTA_CR * 2
        al_pozo_cr   = int(premio_total * BATALLA_COMISION_PCT)
        premio_ganador = premio_total - al_pozo_cr
        STATS["pozo_usdt"] = STATS.get("pozo_usdt", 0.0) + al_pozo_cr * 0.001

        if v1 == v2:
            for tuid in [b["uid1"], b["uid2"]]:
                if tuid in data: data[tuid]["credits"] += BATALLA_APUESTA_CR
            try:
                await ctx.bot.send_message(int(b["uid1"]), "🤝 *Batalla empatada!* CR devueltos.", parse_mode="Markdown")
                await ctx.bot.send_message(int(b["uid2"]), "🤝 *Batalla empatada!* CR devueltos.", parse_mode="Markdown")
            except: pass
        else:
            ganador  = b["uid1"] if v1 > v2 else b["uid2"]
            perdedor = b["uid2"] if v1 > v2 else b["uid1"]
            if ganador in data:
                data[ganador]["credits"] += premio_ganador
                reset_misiones_si_necesario(data[ganador])
                data[ganador].setdefault("misiones", {})["batalla_pvp"] = True
            try:
                votos_g = v1 if ganador == b["uid1"] else v2
                votos_p = v2 if ganador == b["uid1"] else v1
                await ctx.bot.send_message(int(ganador),
                    f"🏆 *¡Ganaste la batalla PVP!*\n\n🗳️ {votos_g} vs {votos_p}\n💰 +{premio_ganador} CR",
                    parse_mode="Markdown")
                await ctx.bot.send_message(int(perdedor),
                    f"😔 *Perdiste la batalla PVP.*\n\n🗳️ {votos_p} vs {votos_g}", parse_mode="Markdown")
            except: pass

        batallas[bid]["estado"] = "cerrada"
        guardar()

# ==================== SERVIDOR WEB ====================
from flask import Flask
from threading import Thread

app_web = Flask(__name__)
PORT = int(os.environ.get("PORT", 8080))

@app_web.route('/')
def home():
    return "✅ SkansinoBot PRO v4.0 activo!"

@app_web.route('/ping')
def ping():
    return "pong"

def run_web():
    app_web.run(host='0.0.0.0', port=PORT)

def auto_ping():
    dominios = os.environ.get("REPLIT_DOMAINS", "")
    url = f"https://{dominios.split(',')[0].strip()}/ping" if dominios else f"http://localhost:{PORT}/ping"
    while True:
        time.sleep(280)
        try:
            requests.get(url, timeout=10)
        except: pass

if __name__ == "__main__":
    Thread(target=run_web, daemon=True).start()
    print(f"🌐 Servidor web en puerto {PORT}")
    Thread(target=auto_ping, daemon=True).start()
    print("🔄 AutoPing activo")
    main()
