# Requisitos do projeto

## Objetivo
Bot que varre sites de vagas periodicamente e avisa no Telegram quando
aparece uma vaga nova que combina com as palavras-chave configuradas.

## Status atual (MVP)
- [x] Scraper funcional para o Indeed (`src/scrapers/bs4_spiders/indeed_scraper.py`)
- [x] Controle de vagas já notificadas, sem duplicar aviso (`src/services/job_checker.py`)
- [x] Notificação via Telegram (`src/services/telegram_bot.py`)
- [x] Loop principal configurável por `.env` (`main.py`)
- [x] Empacotado em Docker (`Dockerfile` + `docker-compose.yml`)

## Backlog / próximos passos
- [ ] Scrapers para os demais sites listados em `src/frontend_kivy/assets/sites.csv`
      (LinkedIn, Gupy, Catho, Vagas.com, etc.) — cada um tem HTML e proteções
      anti-bot diferentes, então é um scraper por vez.
- [ ] Filtro de relevância (regex / NLP) em `src/nlp_engine` para pontuar vagas
      por stack de tecnologia antes de notificar.
- [ ] Persistência em banco (`src/database/mongo`) em vez do JSON local, se o
      volume de vagas crescer.
- [ ] API/painel em Django (`src/backend_django`) para configurar palavras-chave
      sem precisar editar o `.env`.
- [ ] App Kivy (`src/frontend_kivy`) como interface alternativa ao Telegram.

## Requisitos técnicos
- Python 3.12+
- Dependências em `requirements.txt`
- Variáveis de ambiente em `.env` (copie de `.env.example`)
- Opcional: Chrome/Chromedriver se quiser que o fallback do Selenium funcione
  localmente sem Docker.
