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

## Checks

Run backend tests from the `backend` directory:

```bash
python -m pytest -q
```

Run the frontend linter from the `frontend` directory:

```bash
npm run lint
```

## Copilot conversation storage

Conversation history is stored in PostgreSQL and associated with an anonymous ID kept in the current browser's local storage. This lets the same browser profile reopen chats after navigating away or reloading. The application does not currently have user accounts, so history is not shared across browsers or devices; clearing the browser's site data also removes the ID used to find those conversations.

## Configuration and security

- Keep `backend/.env` and `frontend/.env.local` private; do not commit API keys, database passwords, or generated secrets.
- Use a dedicated PostgreSQL database for local development.
- For deployment, configure the backend and frontend URLs, database credentials, allowed origins, and secrets for your environment. Do not use development secrets in production.
