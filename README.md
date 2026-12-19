# Goose Wiki

Wiki educativa en español sobre Goose, construida con Wiki.js 3.10 y PostgreSQL 18. El proyecto permite arrancar la wiki como un conjunto Docker Compose reproducible y desplegarla automáticamente desde GitHub Actions.

## Arquitectura

```mermaid
flowchart LR
    A["Navegador / cliente API"] -->|"HTTPS"| B["Caddy"]
    B --> C["Wiki.js"]
    C --> D["PostgreSQL"]
    D --> E[("Volumen persistente")]
```

Cada servicio utiliza su propia imagen oficial. PostgreSQL conserva los usuarios, páginas y configuración en el volumen `db-data`. El puerto del servidor de la base de datos queda dentro de la red de Docker.

## Arranque local

Requisitos: Docker, Docker Compose, Python 3, curl y OpenSSL.

En una copia nueva del repositorio, genera credenciales locales una sola vez. Si ya existe `.env`, conserva sus valores.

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

- Wiki local: http://127.0.0.1:8080/
- Documentación de la API REST: http://127.0.0.1:8080/_api
- El correo y la contraseña de administrador están en tu archivo local `.env`.

## Añadir contenido

Crea o edita archivos Markdown dentro de `contenido/` y haz un commit. El servicio `sync` genera el HTML y publica las páginas automáticamente durante el CI/CD.

| Archivo | Página de Wiki.js |
|---|---|
| `contenido/README.md` | `/home` (portada) |
| `contenido/instalacion/README.md` | `/instalacion` |
| `contenido/guias/terminal.md` | `/guias/terminal` |

La primera línea `# Título` establece el título de la página. Los cambios en Markdown actualizan las páginas correspondientes; los archivos sin cambios mantienen su versión. Las páginas que edites directamente en Wiki.js y estén representadas en Git recuperarán el contenido del repositorio en la siguiente sincronización. Borrar un archivo de Git no borra automáticamente la página publicada.

En local, ejecuta `docker compose run --rm --build sync` para aplicar cambios sin esperar al CI/CD.

`docker compose stop` detiene los servicios conservando los datos. `docker compose up -d` los vuelve a iniciar.

## CI/CD con GitHub Actions

El flujo [Wiki Goose CI/CD](.github/workflows/wiki.yml) se ejecuta en cada pull request hacia `main`, en cada push a `main` y de forma manual desde la pestaña Actions.

**Integración continua (CI)**

1. Valida las dos configuraciones de Compose.
2. Descarga y arranca Wiki.js y PostgreSQL en un entorno temporal.
3. Comprueba que responde la API REST.
4. Publica todas las páginas Markdown, verifica su acceso público y repite la sincronización para comprobar que no genera cambios innecesarios.
5. Elimina los contenedores y volúmenes del entorno de prueba.

**Despliegue continuo (CD)**

El despliegue está preparado para un servidor Linux con Docker, Python 3, curl y acceso SSH. Se habilita una vez tengáis el servidor.

1. Preparad un usuario de despliegue con permisos de Docker y la clave SSH autorizada. Abrid los puertos 80 y 443 y limitad el acceso SSH.
2. Apuntad el DNS del dominio público al servidor. Caddy solicitará y renovará los certificados HTTPS.
3. En el servidor, cread `~/goose-wiki/.env` siguiendo [.env.example](.env.example). Usad contraseñas nuevas, aleatorias y sin comillas, y un correo de administrador válido. Proteged el archivo con `chmod 600`.
4. En GitHub, cread el entorno `production` y configurad estas variables y secretos.

| Tipo | Nombre | Contenido |
|---|---|---|
| Variable del repositorio | `DEPLOY_ENABLED` | `true` cuando el servidor esté preparado |
| Variable | `DEPLOY_HOST` | IP o hostname del servidor |
| Variable | `DEPLOY_USER` | Usuario SSH |
| Variable | `WIKI_PUBLIC_URL` | URL HTTPS del dominio público, sin barra final |
| Secreto | `DEPLOY_SSH_KEY` | Clave privada de despliegue |
| Secreto | `DEPLOY_KNOWN_HOSTS` | Registro de la clave pública SSH del servidor, verificada con su proveedor |

Las variables de conexión y los secretos pueden guardarse en el entorno `production`. `DEPLOY_ENABLED` debe estar en las variables del repositorio.

El trabajo de CD copia los archivos de configuración al servidor, actualiza los contenedores, sincroniza la documentación Markdown y verifica la respuesta de la API local y públicamente. Se mantienen los volúmenes de PostgreSQL y Caddy entre despliegues. Antes de actualizar una imagen de producción, guardad una copia de seguridad de PostgreSQL.


## Despliegue provisional en Render

El [Blueprint](render.yaml) define un servicio web gratuito y una base de datos PostgreSQL 18 gratuita en Frankfurt. Usa [Dockerfile.render](Dockerfile.render) para ejecutar Wiki.js y sincronizar `contenido/` durante cada arranque. La wiki provisional está disponible en [goose-wiki.onrender.com](https://goose-wiki.onrender.com/) con HTTPS.

1. En Render, crea un Blueprint desde este repositorio y selecciona la rama que contiene `render.yaml`.
2. Introduce el correo y una contraseña de administrador nueva en los campos solicitados. Render los guarda como variables de entorno.
3. Comprueba que ambos planes sean Free y despliega. Cuando el servicio esté disponible, abre su URL y la API en `/_api`.

Los cambios de documentación llevan a un nuevo despliegue en Render. El servicio gratuito puede tardar en reactivar tras un período sin visitas, y su base de datos gratuita expira a los 30 días. El contenido se mantiene versionado en Git, listo para desplegarlo también en OVHcloud.

## API pública

Cuando esté desplegada, la documentación OpenAPI estará disponible en `https://<dominio>/_api`.

```bash
curl -fsS https://<dominio>/_api/sites/current
```

Los invitados pueden consultar la wiki y sus páginas publicadas. Para las operaciones de escritura hacen falta permisos adecuados y autenticación de un usuario. Para usar las claves API, consultad la [documentación oficial de Wiki.js 3](https://docs.js.wiki/dev/api).

La portada de Goose está versionada en [contenido/README.md](contenido/README.md).
