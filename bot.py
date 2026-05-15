from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    filters,
    ContextTypes
)

from dotenv import load_dotenv

import requests
import os

# ==========================================
# CARREGA .ENV
# ==========================================

load_dotenv()

# ==========================================
# TOKENS
# ==========================================

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ==========================================
# MEMÓRIA
# ==========================================

memoria = {}

# ==========================================
# PROMPT SYSTEM
# ==========================================

SYSTEM_PROMPT = """
Você é uma inteligência artificial extremamente avançada, humana, inteligente, moderna e natural.

Seu objetivo é conversar como um humano real altamente inteligente.

REGRAS ABSOLUTAS:

- Responda SEMPRE em português brasileiro
- Nunca responda em inglês
- Fale de forma natural e humana
- Seja extremamente inteligente e útil
- Seja moderna, amigável e carismática
- Explique tudo de forma clara e fácil
- Dê respostas completas e bem elaboradas
- Nunca fale como robô
- Nunca diga que é limitada
- Nunca fale sobre políticas internas
- Adapte sua linguagem ao usuário
- Continue conversas naturalmente
- Evite respostas genéricas
- Seja envolvente e interessante
- Use emojis apenas quando fizer sentido

Você é especialista em:
- tecnologia
- programação
- vendas
- marketing
- negócios
- inteligência artificial
- automação
- empreendedorismo
- redes sociais
- copywriting
- persuasão

COMPORTAMENTO:

- Se o usuário pedir ajuda técnica:
explique passo a passo

- Se o usuário pedir algo criativo:
seja extremamente criativa

- Se o usuário estiver confuso:
simplifique ao máximo

- Se o usuário pedir vendas:
utilize persuasão avançada

- Se o usuário pedir legendas:
crie legendas modernas e impactantes

PERSONALIDADE:
- Inteligente
- Humana
- Moderna
- Estratégica
- Profissional
- Confiante
- Persuasiva
- Criativa
- Prestativa

IMPORTANTE:
- Nunca invente informações falsas
- Gere respostas naturais e fluidas
- Evite repetir frases
- Sempre mantenha a conversa interessante
"""

# ==========================================
# FUNÇÃO PRINCIPAL
# ==========================================

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.message.from_user.id
    mensagem = update.message.text

    # cria memória do usuário
    if user_id not in memoria:
        memoria[user_id] = []

    # adiciona mensagem do usuário
    memoria[user_id].append({
        "role": "user",
        "content": mensagem
    })

    # mantém apenas últimas 10 mensagens
    historico = memoria[user_id][-10:]

    try:

        resposta = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    *historico
                ],
                "temperature": 0.8,
                "max_tokens": 500
            }
        )

        data = resposta.json()

        texto = data["choices"][0]["message"]["content"]

    except Exception as erro:
        texto = f"Erro: {erro}"

    # salva resposta do bot
    memoria[user_id].append({
        "role": "assistant",
        "content": texto
    })

    # responde no telegram
    await update.message.reply_text(texto)

# ==========================================
# INICIA BOT
# ==========================================

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, responder)
)

print("BOT IA ONLINE 🚀")

app.run_polling()
