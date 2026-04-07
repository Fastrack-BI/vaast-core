# VAAST — Visibility as a Service Technology

VAAST is a composable reporting and visibility platform. The core package (`vaast-core`) is a self-contained Django project. Domain apps (`vaast-demo`, `vaast-finance`, etc.) install into the same environment and self-register via Python entry points — no manual configuration required beyond a `.env` file.

---

## Prerequisites

- Python 3.11+
- MariaDB 10.6+ (or MySQL 8+)
- Grafana 10+ (already installed and running)
- nginx (production only)

---

## 1. Database Setup

Run the following SQL on your MariaDB/MySQL server. Replace the passwords with strong values before using in production.

```sql
-- Create databases
CREATE DATABASE vaast_app  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE vaast_data CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- App database user (used by Django — models, sessions, admin, ingestor config)
CREATE USER 'vaast'@'%' IDENTIFIED BY 'your_app_password';
GRANT ALL PRIVILEGES ON vaast_app.* TO 'vaast'@'%';

-- Data database user (used by Django writes AND read directly by Grafana)
CREATE USER 'vaast_data'@'%' IDENTIFIED BY 'your_data_password';
GRANT ALL PRIVILEGES ON vaast_data.* TO 'vaast_data'@'%';

FLUSH PRIVILEGES;
```

> **Host pattern:** `'%'` allows connections from any host. For production, restrict this to the application server's IP, e.g. `'vaast'@'10.10.0.%'`. If you do this, ensure MariaDB has `skip_name_resolve = ON` in `my.cnf` to avoid hostname-resolution mismatches.

---

## 2. Python Environment & Installation

```bash
# Create the build/install directory
mkdir /opt/vaast
cd /opt/vaast

# Create virtualenv
python3 -m venv vaast-env
source vaast-env/bin/activate   # Windows: vaast-env\Scripts\activate

# Install packages
pip install vaast-core vaast-demo

# Copy and edit the environment file
cp $(python -c "import vaast_core, os; print(os.path.dirname(vaast_core.__file__))")/.env.example .env
nano .env   # fill in real credentials — see section 3 and 4 below
```

For **development** with editable installs, see [Development Setup](#6-development-setup).

---

## 3. Configure `.env`

All configuration lives in `.env` in the working directory (`/opt/vaast/` in production, `vaast-build/` in development).

```ini
# Django
DJANGO_SECRET_KEY=<generate with: python -c "import secrets; print(secrets.token_urlsafe(50))">
DJANGO_DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# VAAST
VAAST_BASE_URL=https://yourdomain.com

# App database
DB_APP_NAME=vaast_app
DB_APP_USER=vaast
DB_APP_PASSWORD=your_app_password
DB_APP_HOST=127.0.0.1
DB_APP_PORT=3306

# Data database
DB_DATA_NAME=vaast_data
DB_DATA_USER=vaast_data
DB_DATA_PASSWORD=your_data_password
DB_DATA_HOST=127.0.0.1
DB_DATA_PORT=3306

# Grafana (fill in after completing section 4)
GRAFANA_URL=http://127.0.0.1:3000
GRAFANA_SERVICE_ACCOUNT_TOKEN=<token from section 4>
GRAFANA_DATASOURCE_UID=vaast-data
```

---

## 4. Grafana Setup

### 4.1 Configure `grafana.ini`

Edit Grafana's configuration file (typically `/etc/grafana/grafana.ini` on Linux):

```ini
[server]
# Bind only to localhost — nginx handles public exposure
http_addr = 127.0.0.1
http_port = 3000

# Set to your public domain
domain = yourdomain.com

# Required for serving Grafana under /grafana/ subpath
root_url = %(protocol)s://%(domain)s/grafana/
serve_from_sub_path = true

[auth.proxy]
# Allow nginx to pass the authenticated Django user to Grafana
enabled = true
header_name = X-WEBAUTH-USER
header_property = username
auto_sign_up = true

# Only trust the proxy header from localhost (nginx)
whitelist = 127.0.0.1
```

Restart Grafana after editing:

```bash
sudo systemctl restart grafana-server
```

### 4.2 Create a Service Account Token

VAAST uses a Grafana Service Account token to provision datasources and dashboards via the API.

1. Open Grafana in your browser (during setup you can access it directly at `http://localhost:3000`)
2. Log in as admin
3. Go to **Administration → Service Accounts**
4. Click **Add service account**
   - Name: `vaast`
   - Role: **Admin** (required to create datasources and dashboards)
5. Click the new service account, then **Add service account token**
6. Give the token a name (e.g. `vaast-api`) and click **Generate**
7. **Copy the token immediately** — it won't be shown again
8. Paste it into `.env` as `GRAFANA_SERVICE_ACCOUNT_TOKEN`

### 4.3 Provision Datasource and Dashboards

Once `.env` is configured and Django migrations have run:

```bash
cd /opt/vaast
vaast-manage provision_grafana
```

This is idempotent — safe to re-run after installing new plugin packages.

To provision a specific app only:

```bash
vaast-manage provision_grafana --app vaast_demo
```

---

## 5. Initialise Django

```bash
cd /opt/vaast

# Run migrations (app database — Django models, users, sessions)
vaast-manage migrate

# Run migrations (data database — domain app data)
vaast-manage migrate --database=data

# Create an admin user
vaast-manage createsuperuser

# Load the Bootstrap theme for Django admin
vaast-manage loaddata admin_interface_theme_bootstrap.json

# Provision Grafana
vaast-manage provision_grafana

# (Optional) Seed demo data if vaast-demo is installed
vaast-manage seed_demo
```

---

## 6. Development Setup

Use a `vaast-build/` directory that mirrors the production layout, with editable installs pointing at your local source trees.

```bash
# One-time setup
mkdir ~/dev/vaast-build
cd ~/dev/vaast-build
python -m venv vaast-env
source vaast-env/bin/activate   # Windows: vaast-env\Scripts\activate

# Install source repos in editable mode
pip install -e ../vaast-core
pip install -e ../vaast-demo

# Configure environment
cp ../vaast-core/.env.example .env
# Edit .env with dev credentials

# Initialise
vaast-manage migrate
vaast-manage migrate --database=data
vaast-manage createsuperuser
vaast-manage loaddata admin_interface_theme_bootstrap.json
vaast-manage provision_grafana
vaast-manage seed_demo

# Run the dev server (always run from vaast-build/ so .env is found)
vaast-manage runserver
```

> **Important:** Always run `vaast-manage` from the `vaast-build/` directory. The CLI locates `.env` by walking up from the current working directory.

---

## 7. nginx Configuration (Production)

nginx acts as a reverse proxy in front of both Django (gunicorn) and Grafana, and handles Grafana authentication by verifying Django sessions.

Install the example config:

```bash
cp /opt/vaast/vaast-env/lib/python*/site-packages/nginx/vaast.conf.example \
   /etc/nginx/sites-available/vaast
# Edit the server_name line, then:
ln -s /etc/nginx/sites-available/vaast /etc/nginx/sites-enabled/vaast
nginx -t && systemctl reload nginx
```

Key configuration blocks (see `nginx/vaast.conf.example` for the full file):

```nginx
# Internal auth check endpoint — Django verifies the session
location /auth/verify/ {
    internal;
    proxy_pass http://127.0.0.1:8000/auth/verify/;
    proxy_pass_request_body off;
    proxy_set_header Content-Length "";
    proxy_set_header Cookie $http_cookie;
}

# Grafana — protected by Django session auth
location /grafana/ {
    auth_request /auth/verify/;
    auth_request_set $grafana_user $upstream_http_x_auth_user;
    proxy_set_header X-WEBAUTH-USER $grafana_user;
    proxy_set_header Authorization "";
    proxy_pass http://127.0.0.1:3000;
}

# Redirect unauthenticated Grafana requests to the Django login page
error_page 401 = @error401;
location @error401 {
    return 302 /accounts/login/?next=$request_uri;
}
```

---

## 8. systemd Services (Production)

### Gunicorn (Django application server)

```ini
# /etc/systemd/system/vaast.service
[Unit]
Description=VAAST Platform
After=network.target mysql.service

[Service]
Type=simple
User=vaast
WorkingDirectory=/opt/vaast
ExecStart=/opt/vaast/vaast-env/bin/gunicorn vaast_core.wsgi \
    --bind 127.0.0.1:8000 \
    --workers 3 \
    --timeout 60
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

### Ingestor Scheduler (runs due ingestors every minute)

```ini
# /etc/systemd/system/vaast-ingestors.service
[Unit]
Description=VAAST Run Due Ingestors

[Service]
Type=oneshot
User=vaast
WorkingDirectory=/opt/vaast
ExecStart=/opt/vaast/vaast-env/bin/vaast-manage run_due_ingestors

# /etc/systemd/system/vaast-ingestors.timer
[Unit]
Description=VAAST Ingestor Scheduler

[Timer]
OnBootSec=1min
OnUnitActiveSec=1min

[Install]
WantedBy=timers.target
```

Enable and start:

```bash
systemctl daemon-reload
systemctl enable --now vaast.service
systemctl enable --now vaast-ingestors.timer
```

Alternatively, use cron:

```
* * * * * cd /opt/vaast && /opt/vaast/vaast-env/bin/vaast-manage run_due_ingestors
```

---

## 9. Adding a New Plugin Package

```bash
cd /opt/vaast
source vaast-env/bin/activate
pip install vaast-finance          # or editable: pip install -e ../vaast-finance

vaast-manage migrate               # if the plugin adds models to the app DB
vaast-manage migrate --database=data  # if the plugin adds models to the data DB
vaast-manage provision_grafana --app vaast_finance
```

No other configuration is needed — the plugin self-registers via its `vaast.plugins` entry point.

---

## 10. Troubleshooting

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| `Access denied` connecting to MariaDB | Host pattern mismatch (hostname resolution) | Add `skip_name_resolve = ON` to `my.cnf`, or use `'%'` as the user host |
| `find_dotenv` doesn't load `.env` | Running `vaast-manage` from the wrong directory | Always run from `vaast-build/` (dev) or `/opt/vaast/` (production) |
| Grafana iframe shows login page | `auth.proxy` not enabled, or `whitelist` doesn't include `127.0.0.1` | Check `grafana.ini` `[auth.proxy]` section |
| `provision_grafana` 401 error | Service account token missing or expired | Create a new token in Grafana → Administration → Service Accounts |
| Django admin looks unstyled | Bootstrap theme not loaded | Run `vaast-manage loaddata admin_interface_theme_bootstrap.json` |
| `RuntimeWarning: Accessing the database during app initialization` | Expected — from `AppConfig.ready()` creating default ingestor config | Harmless; the call is wrapped in try/except and skips safely if the DB isn't ready |
