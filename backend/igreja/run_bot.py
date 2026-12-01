# igreja/telegram_bot_polling.py

import asyncio
import datetime
from geopy.distance import geodesic
from django.conf import settings
import django
import os

# Inicializa Django quando rodando standalone
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "horariodemissa.settings")  # ajuste aqui
django.setup()

from igreja.models import Igreja, TipoCelebracao
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# ===========================
# Funções auxiliares
# ===========================
def obter_dia_hoje():
    dias_semana = {
        0: "segunda", 1: "terca", 2: "quarta",
        3: "quinta", 4: "sexta", 5: "sabado", 6: "domingo"
    }
    return dias_semana[datetime.datetime.now().weekday()]

def gerar_botoes_igreja(igreja):
    botoes = []
    if igreja.maps:
        botoes.append([InlineKeyboardButton("🗺 Como chegar", url=igreja.maps)])
    if igreja.link_whatsapp:
        botoes.append([InlineKeyboardButton("💬 WhatsApp", url=igreja.link_whatsapp)])
    if igreja.link_instagram:
        botoes.append([InlineKeyboardButton("📷 Instagram", url=igreja.link_instagram)])
    if igreja.site:
        botoes.append([InlineKeyboardButton("🌐 Site", url=igreja.site)])
    return InlineKeyboardMarkup(botoes) if botoes else None

async def listar_igrejas_proximas(lat_user, lon_user, raio_km=5):
    ponto_usuario = (lat_user, lon_user)
    igrejas_proximas = []

    for igreja in Igreja.objects.filter(latitude__isnull=False, longitude__isnull=False, aberta_ao_publico=True):
        distancia = geodesic(ponto_usuario, (igreja.latitude, igreja.longitude)).kilometers
        if distancia <= raio_km:
            igrejas_proximas.append({"igreja": igreja, "distancia": distancia})

    igrejas_proximas.sort(key=lambda x: x["distancia"])
    return igrejas_proximas[:3]

async def formatar_missas_do_dia(igreja):
    dia_hoje = obter_dia_hoje()
    missas = []

    for c in igreja.tipos_celebracao.filter(ativo=True, exibir_no_site=True):
        incluir = False
        now = datetime.date.today()

        if c.recorrencia == "semanal" and c.dia == dia_hoje:
            incluir = True
        elif c.recorrencia == "mensal_dia_fixo" and c.dia_mes == now.day:
            incluir = True
        elif c.recorrencia == "mensal_dia_semana" and c.dia == dia_hoje and c.semana_do_mes:
            semana_atual = (now.day - 1) // 7 + 1
            if c.semana_do_mes == semana_atual or c.semana_do_mes == -1:
                incluir = True
        elif c.recorrencia == "data_especifica" and c.data_especifica == now:
            incluir = True

        if incluir:
            hora = c.horario_inicio.strftime("%H:%M") if c.horario_inicio else "Horário não informado"
            missas.append(f"• {c.nome} - {hora}")

    return "\n".join(missas) if missas else "<i>Sem missas cadastradas para hoje.</i>"

# ===========================
# Handlers
# ===========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    botao_localizacao = KeyboardButton(text="📍 Compartilhar Localização", request_location=True)
    teclado = ReplyKeyboardMarkup([[botao_localizacao]], resize_keyboard=True)
    mensagem = f"""
🙏 <b>Bem-vindo ao Missa em Teresina</b>

Olá, {update.effective_user.first_name}!

Encontre rapidamente os horários de missas e as igrejas mais próximas da sua localização.

📍 Clique no botão abaixo para compartilhar sua localização.
"""
    await update.message.reply_html(mensagem, reply_markup=teclado)

async def receber_localizacao(update: Update, context: ContextTypes.DEFAULT_TYPE):
    loc = update.message.location
    igrejas = await listar_igrejas_proximas(loc.latitude, loc.longitude)
    if not igrejas:
        await update.message.reply_text("😔 Não encontrei igrejas cadastradas em um raio de 5 km.")
        return

    await update.message.reply_text("⛪ Encontrei estas igrejas próximas de você:")

    for item in igrejas:
        igreja = item["igreja"]
        distancia = item["distancia"]
        missas = await formatar_missas_do_dia(igreja)
        texto = f"""
<b>⛪ {igreja.nome}</b>
📍 <b>Bairro:</b> {igreja.bairro or "Não informado"}
📏 <b>Distância:</b> {distancia:.1f} km
{missas}
"""
        markup = gerar_botoes_igreja(igreja)
        await update.message.reply_html(texto, reply_markup=markup)
        await update.message.reply_location(latitude=igreja.latitude, longitude=igreja.longitude)

async def ajuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mensagem = """
Comandos disponíveis:
/start - Início e menu principal
/ajuda - Esta mensagem
"""
    await update.message.reply_text(mensagem)

# ===========================
# Inicialização do bot com polling
# ===========================
async def main():
    app = ApplicationBuilder().token(settings.TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ajuda", ajuda))
    app.add_handler(MessageHandler(filters.LOCATION, receber_localizacao))

    print("Bot rodando em polling...")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())