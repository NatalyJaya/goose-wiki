# Goose Wiki

Educational wiki in Spanish about Goose, built with Wiki.js 3.10 and PostgreSQL 18. The project lets you start the wiki as a reproducible Docker Compose stack and deploy it automatically from GitHub Actions.

## Architecture

```mermaid
flowchart LR
    A["Browser / API client"] -->|"HTTPS"| B["Caddy"]
    B --> C["Wiki.js"]
    C --> D["PostgreSQL"]
    D --> E[("Persistent volume")]
```

Each service uses its own official image. PostgreSQL keeps users, pages and settings in the `db-data` volume. The database server port stays inside the Docker network.

## Local setup

Requirements: Docker, Docker Compose, Python 3, curl and OpenSSL.

In a fresh copy of the repository, generate local credentials once. If `.env` already exists, its values are kept.

```bash
if [ ! -e .env ]; then
  (
    umask 077
    printf 'WIKI_ADMIN_EMAIL=admin@wiki-goose.local\nWIKI_ADMIN_PASSWORD=%s\nWIKI_DB_PASSWORD=%s\n' \
      "$(openssl rand -hex 24)" "$(openssl rand -hex 32)" > .env
  )
fi
docker compose up -d --wait
bash scripts/check-api.sh
docker compose run --rm --build sync
```

- Local wiki: http://127.0.0.1:8080/
- REST API documentation: http://127.0.0.1:8080/_api
- The administrator email and password are in your local `.env` file.

## Adding content

Create or edit Markdown files inside `contenido/` and make a commit. The `sync` service generates the HTML and publishes the pages automatically during CI/CD.

| File | Wiki.js page |
|---|---|
| `contenido/README.md` | `/home` (home page) |
| `contenido/instalacion/README.md` | `/instalacion` |
| `contenido/guias/terminal.md` | `/guias/terminal` |

The first `# Title` line sets the page title. Markdown changes update the matching pages; unchanged files keep their version. Pages you edit directly in Wiki.js that are also represented in Git will get the repository content back on the next sync. Deleting a file from Git does not automatically delete the published page.

Locally, run `docker compose run --rm --build sync` to apply changes without waiting for CI/CD.

`docker compose stop` stops the services and keeps the data. `docker compose up -d` starts them again.

## CI/CD with GitHub Actions

The [Wiki Goose CI/CD](.github/workflows/wiki.yml) workflow runs on every pull request to `main`, on every push to `main`, and manually from the Actions tab.

**Continuous integration (CI)**

1. Validates both Compose configurations.
2. Pulls and starts Wiki.js and PostgreSQL in a temporary environment.
3. Checks that the REST API responds.
4. Publishes all Markdown pages, verifies public access to them, and repeats the sync to check that it produces no unnecessary changes.
5. Removes the containers and volumes of the test environment.

**Continuous deployment (CD)**

Deployment is prepared for a Linux server with Docker, Python 3, curl and SSH access. Enable it once you have the server.

1. Prepare a deployment user with Docker permissions and the authorized SSH key. Open ports 80 and 443 and restrict SSH access.
2. Point the public domain's DNS at the server. Caddy will request and renew the HTTPS certificates.
3. On the server, create `~/goose-wiki/.env` following [.env.example](.env.example). Use new, random passwords without quotes, and a valid administrator email. Protect the file with `chmod 600`.
4. In GitHub, create the `production` environment and configure these variables and secrets.

| Type | Name | Content |
|---|---|---|
| Repository variable | `DEPLOY_ENABLED` | `true` when the server is ready |
| Variable | `DEPLOY_HOST` | Server IP or hostname |
| Variable | `DEPLOY_USER` | SSH user |
| Variable | `WIKI_PUBLIC_URL` | HTTPS URL of the public domain, without a trailing slash |
| Secret | `DEPLOY_SSH_KEY` | Private deployment key |
| Secret | `DEPLOY_KNOWN_HOSTS` | Record of the server's public SSH key, verified with its provider |

Connection variables and secrets can be stored in the `production` environment. `DEPLOY_ENABLED` must be in the repository variables.

The CD job copies the configuration files to the server, updates the containers, syncs the Markdown documentation, and verifies the API response both locally and publicly. The PostgreSQL and Caddy volumes are kept between deployments. Before updating a production image, back up PostgreSQL.

## Provisional deployment on Render

The [Blueprint](render.yaml) defines a free web service and a free PostgreSQL 18 database in Frankfurt. It uses [Dockerfile.render](Dockerfile.render) to run Wiki.js and sync `contenido/` on every start. The provisional wiki is available at [goose-wiki.onrender.com](https://goose-wiki.onrender.com/) over HTTPS.

1. In Render, create a Blueprint from this repository and select the branch that contains `render.yaml`.
2. Enter the email and a new administrator password in the requested fields. Render stores them as environment variables.
3. Check that both plans are Free and deploy. Once the service is available, open its URL and the API at `/_api`.

Documentation changes trigger a new deployment on Render. The free service can take a while to wake up after a period without visits, and its free database expires after 30 days. The content stays versioned in Git, ready to deploy on OVHcloud as well.

## Public API

Once deployed, the OpenAPI documentation will be available at `https://<domain>/_api`.

```bash
curl -fsS https://<domain>/_api/sites/current
```

Guests can read the wiki and its published pages. Write operations require suitable permissions and user authentication. To use API keys, see the [official Wiki.js 3 documentation](https://docs.js.wiki/dev/api).

The Goose home page is versioned in [contenido/README.md](contenido/README.md).
