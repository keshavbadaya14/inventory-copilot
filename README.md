# Inventory Copilot

Inventory Copilot is a web application for managing products, warehouses, stock, and inventory activity. Its AI Copilot lets a business user ask questions about the data in the application, such as which items are low on stock or what inventory risks need attention.

## What the application does

- **Dashboard:** View inventory KPIs, health indicators, alerts, warehouse summaries, and recent activity.
- **Products and warehouses:** Maintain the product catalog and warehouse locations.
- **Inventory:** Track stock by product and warehouse, including available and reserved quantities.
- **Transactions:** Review inventory movements such as purchases, sales, returns, adjustments, and transfers.
- **Analytics:** Explore purchase and sales trends and product, warehouse, and category performance.
- **AI Copilot:** Ask questions about current inventory, stock risks, products, warehouses, transactions, and analytics. The Copilot can also handle ordinary conversation and basic arithmetic. Conversations are saved so they can be reopened later.

The Copilot uses application tools to answer questions about business data rather than relying on general knowledge for live inventory facts.

## Technology

- **Frontend:** Next.js, React, TypeScript, and Tailwind CSS
- **Backend:** FastAPI, SQLAlchemy, and Alembic
- **Database:** PostgreSQL
- **AI:** LangGraph and LangChain with a Groq-hosted language model

## Prerequisites

- Python 3.10 or later
- Node.js 20.9 or later and npm
- PostgreSQL
- A Groq API key for natural-language Copilot responses

## Run locally

### 1. Get the code

```bash
git clone https://github.com/keshavbadaya14/inventory-copilot.git
cd inventory-copilot
```

### 2. Create a PostgreSQL database

Create a database named `inventory_copilot` (or choose another name and use it in the connection URL below).

For example, from `psql`:

```sql
CREATE DATABASE inventory_copilot;
```

### 3. Configure and start the backend

Create a virtual environment and install the backend dependencies:

```bash
cd backend
python -m venv .venv
```

Activate it:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS or Linux
source .venv/bin/activate
```

Then install dependencies:

```bash
python -m pip install -r requirements.txt
```

Copy `backend/.env.example` to `backend/.env` and set the required values:

```powershell
# Windows PowerShell, from the backend directory
Copy-Item .env.example .env
```

```bash
# macOS or Linux, from the backend directory
cp .env.example .env
```

Create a JWT secret with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Example configuration (replace the placeholders with your own values):

```dotenv
APP_NAME=Inventory Copilot
DEBUG=True
DATABASE_URL=postgresql+psycopg://<user>:<password>@localhost:5432/inventory_copilot
GROQ_API_KEY=<your-groq-api-key>
JWT_SECRET_KEY=<generated-secret>
```

Apply the database migrations and start the API:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`. Interactive API documentation is at `http://localhost:8000/docs`, and the health endpoint is `http://localhost:8000/health`.

### 4. Configure and start the frontend

Open a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

The frontend uses `http://localhost:8000` as its default API URL. To use a different backend URL, create `frontend/.env.local` with:

```dotenv
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Open `http://localhost:3000` in your browser.

## Run with Docker Compose

Docker Compose starts PostgreSQL, the FastAPI backend, and the Next.js frontend.
Install and start Docker Desktop first.

1. Copy the root `.env.example` to `.env`. Set `POSTGRES_PASSWORD` to a long,
   URL-safe random value. `FRONTEND_ORIGIN` should be the exact origin from
   which the browser opens the frontend.
2. Ensure `backend/.env` exists and has `GROQ_API_KEY` and `JWT_SECRET_KEY`.
   If it does not exist, copy `backend/.env.example` to create it. Do not
   overwrite an existing `.env` file. The Compose setup supplies the database
   connection, disables debug mode, and restricts CORS to `FRONTEND_ORIGIN`.
3. From the repository root, run:

   ```powershell
   docker compose --profile email-test up --build -d
   ```

   Alembic migrations run before the API starts. Before registering any
   accounts, provision the owner account and assign it any existing unowned
   records:

   ```powershell
   docker compose exec api python -m app.cli provision-owner --email you@example.com
   ```

   The command prompts for the password and confirms the legacy-record
   assignment. Run it once for the designated owner.
4. Open `http://localhost:3000` and sign in with the owner account. New users
   can register at `/register`. Verification emails are captured locally by
   Mailpit at `http://localhost:8025` and are not sent to real addresses.
   Password recovery is available from the sign-in page. The API health check
   is at `http://localhost:8000/health`.

Stop the containers and keep the database volume with
`docker compose down`. To delete the local database data as well, run
`docker compose down --volumes`.

This Compose setup is for local validation; it does not by itself provide
production HTTPS, backups, or a protected AWS network configuration. Do not
reuse its local database password for a public deployment.
For public registration, replace the local `SMTP_HOST` and SMTP settings with
credentials from a real email provider; the same provider sends verification
and password-reset links. AWS SES production email requires a verified sending
domain and appropriate DNS records. Do not expose the Mailpit interface
publicly.

## Checks

Run backend tests from the `backend` directory:

```bash
python -m pytest -q
```

Run the frontend linter from the `frontend` directory:

```bash
npm run lint
```

## Accounts and Copilot conversation storage

Inventory records and Copilot conversations are scoped to the signed-in account.
Conversation history is also associated with a browser ID kept in local storage,
so clearing that browser's site data may hide that browser's saved-chat list.

## Configuration and security

- Keep `backend/.env` and `frontend/.env.local` private; do not commit API keys, database passwords, or generated secrets.
- Use a dedicated PostgreSQL database for local development.
- For deployment, configure the backend and frontend URLs, database credentials, allowed origins, SMTP settings, and secrets for your environment. Do not use development secrets in production.
