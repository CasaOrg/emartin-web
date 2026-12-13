# emartin-web

Sitio estático personal (GitHub Pages cuando publiques). WIP.

<!-- Dominio previsto en producción: emartin.com.ar (CNAME en repo; sin deploy Pages hasta que Esteban lo pida). -->

## Ejes

| Ruta | Tema |
| --- | --- |
| `/` | Hub |
| `/cocina/` | Cocinero |
| `/qa/` | QA |
| `/dev/` | Desarrollador — grid de proyectos y ficha técnica Proyecto QA (`#proyecto-qa`) |
| `/neuro/` | Neurodivergente |

## Local

```bash
./tool/serve.sh
```

Abre http://127.0.0.1:8765

## CI (GitHub Actions)

En PR: **CI** (`static_check` + `CNAME`). En push a ramas de trabajo con PR abierto: **Police Preflight** y **Police Docs** (perfil **web**, ver `.cursor/proyecto-qa.json`).

Actualizar kit: `packages/proyecto-qa/update.sh web .` desde un clone de [CasaOrg/proyecto-qa](https://github.com/CasaOrg/proyecto-qa) (privado).

Si ves el check rojo **Workers Builds: emartin-web**, no viene de este repo: es la [GitHub App de Cloudflare](https://github.com/apps/cloudflare-workers-and-pages) con un Worker inexistente. Pasos para quitarlo: [`docs/deployment.md`](docs/deployment.md).

## GitHub Pages (futuro)

Mismo patrón que `proyecto-orden-web`: rama `main`, `.nojekyll`, carpeta raíz o `docs/` según settings.

## Marca

Ver [`docs/brand-palette.md`](docs/brand-palette.md). Afinar con *Guía de Marca* (Drive).
