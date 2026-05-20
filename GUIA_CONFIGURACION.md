# Guía de Configuración — Bot de Instagram
## Rojas & Carballo Soluciones Jurídicas

---

## ¿Qué hace este bot?

Todos los días a la hora que configures:
1. Busca las noticias legales más importantes de Argentina y Córdoba usando Claude AI
2. Genera una imagen de 1080x1080 con el diseño del estudio (logo RC + titular + descripción + fuente)
3. La publica automáticamente en @estudiojuridicorojascarballo

---

## PASO 1 — Obtener la Anthropic API Key

1. Entrá a https://console.anthropic.com/settings/keys
2. Hacé clic en "Create Key"
3. Copiá la clave (empieza con `sk-ant-`)
4. Pegala en el archivo `.env` como `ANTHROPIC_API_KEY`

**Costo estimado:** Menos de USD 1 por mes (el bot hace 1 llamada diaria).

---

## PASO 2 — Obtener el Meta Access Token

### 2.1 Requisitos previos
- Tener una Página de Facebook asociada al estudio
- Convertir el perfil de Instagram en "Cuenta Profesional" (si no lo está)
- Vincular la cuenta de Instagram a la Página de Facebook

### 2.2 Crear la App de Meta
1. Ir a https://developers.facebook.com
2. Clic en "Mis Apps" → "Crear App"
3. Tipo: **Empresa** (Business)
4. Nombre: "RC Instagram Bot" (o cualquier nombre)
5. En el dashboard de la app, ir a **Agregar productos** → **Instagram Graph API** → Configurar

### 2.3 Obtener permisos
En "Permisos y funciones" solicitar:
- `instagram_basic`
- `instagram_content_publish`
- `pages_read_engagement`

Para una cuenta propia (no una app pública) podés usar directamente el **Explorador de la API Graph**:
1. Ir a https://developers.facebook.com/tools/explorer/
2. Seleccionar tu app
3. Seleccionar tu página de Facebook
4. Agregar los permisos: `instagram_basic`, `instagram_content_publish`
5. Hacer clic en "Generar Token de Acceso"
6. Copiar el token

### 2.4 Convertir a token de larga duración (60 días)
```
GET https://graph.facebook.com/v19.0/oauth/access_token
  ?grant_type=fb_exchange_token
  &client_id={APP_ID}
  &client_secret={APP_SECRET}
  &fb_exchange_token={TOKEN_CORTO}
```
Podés hacerlo desde el navegador o con curl.

### 2.5 Obtener el Instagram Business Account ID
```
GET https://graph.facebook.com/v19.0/me/accounts?access_token={TOKEN}
```
Luego:
```
GET https://graph.facebook.com/v19.0/{PAGE_ID}?fields=instagram_business_account&access_token={TOKEN}
```
El campo `instagram_business_account.id` es el valor que necesitás.

---

## PASO 3 — Crear cuenta gratuita en Cloudinary

Meta requiere que la imagen esté en una URL pública para publicarla.
Cloudinary lo hace gratis (25 GB incluidos).

1. Ir a https://cloudinary.com → "Sign Up Free"
2. En el Dashboard copiar:
   - Cloud name
   - API Key
   - API Secret
3. Pegarlo en el `.env`

---

## PASO 4 — Configurar el archivo .env

```bash
cp .env.example .env
```

Completar todos los valores en `.env`.

---

## PASO 5 — Deploy en Railway (gratis)

Railway ofrece USD 5 de crédito gratis por mes, suficiente para este bot.

1. Crear cuenta en https://railway.app (con GitHub)
2. Subir el proyecto a GitHub (sin el `.env`):
   ```bash
   git init
   git add .
   git commit -m "Bot RC Instagram v1"
   git remote add origin https://github.com/TU_USUARIO/rc-instagram-bot.git
   git push -u origin main
   ```
3. En Railway: "New Project" → "Deploy from GitHub repo"
4. Seleccionar el repositorio
5. Ir a **Variables** → agregar todas las variables del `.env`
6. El bot se desplegará automáticamente

### Alternativa: Render.com
1. Crear cuenta en https://render.com
2. "New" → "Background Worker"
3. Conectar el repo de GitHub
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `python main.py`
6. Agregar las variables de entorno en el panel

---

## PASO 6 — Probar localmente

```bash
# Instalar dependencias
pip install -r requirements.txt

# Copiar y completar .env
cp .env.example .env

# Probar solo la búsqueda
python -c "from news_searcher import buscar_noticia_del_dia; import json; print(json.dumps(buscar_noticia_del_dia(), ensure_ascii=False, indent=2))"

# Probar generación de imagen
python -c "
from news_searcher import buscar_noticia_del_dia
from post_generator import generar_imagen_post
n = buscar_noticia_del_dia()
ruta = generar_imagen_post(n)
print('Imagen generada:', ruta)
"

# Ejecutar ciclo completo una vez
EJECUTAR_AL_INICIAR=true python main.py
```

---

## Renovar el Access Token (cada 60 días)

Los tokens de larga duración vencen a los 60 días.
Opciones:
- Renovarlo manualmente cada 2 meses en el Explorador de Graph API
- Implementar renovación automática (contactar para el código)

---

## Preguntas frecuentes

**¿Cuánto cuesta?**
- Anthropic: ~USD 0.50/mes (1 llamada diaria con claude-sonnet)
- Cloudinary: gratis (plan free)
- Railway: gratis (USD 5 de crédito/mes)
- Meta/Instagram: gratis

**¿Puedo cambiar el horario?**
Sí, modificá `HORA_PUBLICACION=09:00` en el `.env` o en Railway.

**¿Puedo publicar más de una vez por día?**
Sí, modificá `main.py` para agregar más llamadas a `schedule.every().day.at(...)`.

**¿Qué pasa si no hay noticias relevantes?**
El bot usa una noticia de fallback. Podés personalizar el prompt en `news_searcher.py`.

---

Soporte: modificar el código o consultar por WhatsApp.
