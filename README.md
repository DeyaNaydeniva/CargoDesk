# CargoDesk

SaaS платформа за дигитализация на документооборота в транспортни фирми. Всеки
транспортен курс се управлява като отделен обект с пълно дигитално досие —
документи, PDF нареждания за шофьори, автоматично фактуриране с ДДС и аналитика.

- **Backend:** Django 6 + Django REST Framework + SimpleJWT
- **Frontend:** React 19 + Vite + React Router + TanStack Query
- **PDF:** ReportLab (фактури и нареждания, с кирилица)
- **БД:** SQLite (dev) / PostgreSQL (production)

## Функционалности

| Модул | Описание |
|---|---|
| Автентикация | JWT login/refresh, роли (Админ, Диспечер, Счетоводител, Шофьор) |
| Курсове | Пълен CRUD, авто-номериране, жизнен цикъл по статуси, филтри, пагинация |
| Клиенти / Шофьори / ПС | CRUD управление |
| Документи | Качване на CMR, фактури, кантарни бележки, снимки (PDF/JPG/PNG/TIFF, до 20 MB) |
| Нареждания (Orders) | Брандиран PDF за шофьора + изпращане по имейл |
| Фактури | Автоматично ДДС (20%), последователна номерация, PDF + имейл до клиента |
| Dashboard | KPI статистики, разпределение по статус, приходи |

## Жизнен цикъл на курс

`Нов → В процес → Изпълнен → Фактуриран → Приключен`

Фактура се генерира само от курс със статус **Изпълнен** (после става **Фактуриран**).

## Бърз старт (development)

### Backend

```bash
cd CargoDesk
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo            # демо данни (потребители: admin/dispatcher/accountant, парола demo1234)
python manage.py createsuperuser      # по избор, за /admin
python manage.py runserver            # http://127.0.0.1:8000
```

### Frontend

```bash
cd CargoDesk/frontend
npm install
npm run dev                           # http://localhost:5173
```

Влез с `dispatcher` / `demo1234` (създаден от `seed_demo`).

## API (база `/api/v1/`)

| Метод | Endpoint | Описание |
|---|---|---|
| POST | `/auth/login/` | JWT токени |
| POST | `/auth/refresh/` | Обнови access token |
| GET | `/auth/me/` | Текущ потребител |
| GET/POST | `/courses/` | Списък (пагиниран, `?status=`) / създаване |
| GET/PATCH/DELETE | `/courses/{id}/` | Детайли / редакция / триене |
| POST | `/courses/{id}/change_status/` | Смяна на статус |
| GET | `/courses/{id}/order_pdf/` | PDF нареждане за шофьора |
| POST | `/courses/{id}/email_order/` | Изпрати нареждането до шофьора |
| GET/POST | `/customers/`, `/drivers/`, `/vehicles/` | CRUD |
| GET/POST/DELETE | `/documents/` (`?course=`) | Документи към курс |
| GET | `/invoices/` | Списък фактури |
| POST | `/invoices/generate/` | Генерирай фактура за курс (`course_id`) |
| GET | `/invoices/{id}/pdf/` | PDF фактура |
| POST | `/invoices/{id}/email/` | Изпрати фактура до клиента |
| GET | `/dashboard/stats/` | KPI за dashboard |

## Тестове

```bash
python manage.py test          # 34 теста (auth, courses, orders, invoices, documents, dashboard)
```

## Деплой за production

1. Копирай `.env.example` → `.env` и попълни (виж файла за всички променливи):
   - `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`
   - `DATABASE_URL` за PostgreSQL (разкоментирай `psycopg[binary]` в `requirements.txt`)
   - `CORS_ALLOWED_ORIGINS`, SMTP настройки, данни на издателя
2. Статични файлове и БД:
   ```bash
   python manage.py collectstatic --noinput
   python manage.py migrate
   ```
3. Стартирай с Gunicorn (статиката се сервира от WhiteNoise):
   ```bash
   gunicorn cargodesk.wsgi:application --bind 0.0.0.0:8000
   ```
4. Frontend: задай `VITE_API_URL` (виж `frontend/.env.example`), после:
   ```bash
   cd frontend && npm run build      # резултат в frontend/dist/ — сервирай зад Nginx/CDN
   ```
5. Препоръчително: Nginx reverse proxy + TLS (Let's Encrypt) пред Gunicorn.

Когато `DJANGO_DEBUG=False`, автоматично се активират HSTS, secure cookies,
SSL redirect и `X-Frame-Options: DENY`. Провери готовността с:

```bash
python manage.py check --deploy
```
