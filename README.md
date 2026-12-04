# bot-de-procurar-vaga

Bot que procura vagas de emprego automaticamente e manda um alerta no
Telegram quando acha uma vaga nova. Hoje ele busca no Indeed; a lista de
outros sites candidatos (LinkedIn, Gupy, Catho, Vagas.com, etc.) está em
`src/frontend_kivy/assets/sites.csv` como roadmap.

## Como funciona

1. `main.py` roda em loop, a cada `CHECK_INTERVAL_SECONDS`.
2. `src/scrapers/bs4_spiders/indeed_scraper.py` busca vagas no Indeed para
   as palavras-chave/local configurados (tenta `requests` primeiro, cai
   para Selenium se o Indeed bloquear).
3. `src/services/job_checker.py` compara com o que já foi visto
   (`data/seen_jobs.json`) e filtra só as vagas novas.
4. `src/services/telegram_bot.py` manda uma mensagem por vaga nova pro
   chat do Telegram configurado.

## Como rodar

### 1. Configurar

```bash
cp .env.example .env
```

Edite o `.env`:
- `TELEGRAM_BOT_TOKEN`: crie um bot com o [@BotFather](https://t.me/BotFather)
  e cole o token aqui.
- `TELEGRAM_CHAT_ID`: fale com o [@userinfobot](https://t.me/userinfobot) (ou
  mande uma mensagem pro seu bot e use a API `getUpdates`) pra achar seu
  chat id.
- `JOB_KEYWORDS` / `JOB_LOCATION`: o que você quer procurar.
- `CHECK_INTERVAL_SECONDS`: intervalo entre checagens (padrão: 3600s = 1h).

### 2. Rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

### 3. Rodar com Docker

```bash
docker compose up -d --build
```

### Testar só o scraper (sem Telegram, sem loop)

```bash
python -m src.scrapers.bs4_spiders.indeed_scraper
```

## Estrutura

```
main.py                              # loop principal
src/
  scrapers/bs4_spiders/
    indeed_scraper.py                # scraper do Indeed (requests + fallback Selenium)
    login_utils.py                   # helper de login via Selenium (não usado por padrão)
  services/
    job_checker.py                   # dedupe de vagas já notificadas
    telegram_bot.py                  # envio de notificações no Telegram
  frontend_kivy/assets/sites.csv     # lista de sites de vaga candidatos a scraper
  backend_django/, database/,        # pastas reservadas para evolução futura
  nlp_engine/                        # (ver REQUIREMENTS.md)
```

Status detalhado e próximos passos: ver [REQUIREMENTS.md](REQUIREMENTS.md).
