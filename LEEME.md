# Finanzas — cómo ponerla en marcha (gratis)

1. Crea una cuenta en github.com (si no tienes) y un repositorio nuevo, por ejemplo `finanzas`.
   Puede ser **privado** (los precios se actualizan igual; GitHub Pages en privado requiere plan de pago,
   así que si quieres la app gratis en el móvil, ponlo **público**: solo contiene el código y los precios,
   nunca tus datos, que se guardan en tu móvil).
2. Sube todos los archivos de este zip, **incluida la carpeta `.github`** (en la web: "Add file → Upload files",
   arrastra el contenido descomprimido).
3. Settings → Pages → Source: "Deploy from a branch", rama `main`, carpeta `/ (root)` → Save.
4. Actions → "Actualizar precios" → "Run workflow" para descargar los precios la primera vez.
   Después se ejecuta solo cada mañana.
5. Abre la dirección que te da Pages (https://TU-USUARIO.github.io/finanzas/) en el móvil
   → menú del navegador → "Añadir a pantalla de inicio".

Los precios vienen de EODHD (plan gratuito). La clave va en Settings → Secrets and variables → Actions,
con el nombre `EODHD_KEY`.

Para añadir o cambiar un fondo: añádelo en `activos.json` con su código de EODHD
(fondos: `ISIN.EUFUND`) y pon el mismo ISIN en la app, en Ajustes.
