# 🤖 Bot Automatizado de Citas - Ministerio de Educación y Cultura (Uruguay)

Bot que verifica automáticamente la disponibilidad de citas en el Registro Civil del MEC y envía notificaciones por correo electrónico.

## ✨ Características

- ✅ Verificación automática cada 2 minutos
- ✅ Notificaciones por email cuando hay citas disponibles
- ✅ Compatible con Render.com (despliegue 24/7 gratuito)
- ✅ Interfaz headless (sin ventana de navegador)

## 🚀 Despliegue en Render.com (24/7 GRATIS)

**Lee las instrucciones completas en:** `INSTRUCCIONES_RENDER.md`

### Resumen rápido:

1. Sube este código a GitHub
2. Conecta tu repositorio a Render.com
3. Selecciona plan **FREE**
4. Agrega las variables de entorno (correo y contraseña)
5. Despliega y listo

## 📧 Configuración

El bot necesita estas variables de entorno:

- `GMAIL_SENDER`: Correo que enviará las notificaciones
- `GMAIL_PASSWORD`: Contraseña de aplicación de Gmail
- `GMAIL_RECIPIENT`: Correo que recibirá las notificaciones
- `INTERVALO_VERIFICACION`: Segundos entre verificaciones (default: 120)

## 📝 Archivos Importantes

- `main.py` - Código principal del bot
- `Dockerfile` - Configuración para Render.com
- `requirements.txt` - Dependencias Python
- `render.yaml` - Configuración automática de Render
- `INSTRUCCIONES_RENDER.md` - Guía paso a paso completa

## 🛠️ Tecnologías

- Python 3.11
- Selenium WebDriver
- Google Chrome (headless)
- Docker

## 📞 Soporte

Para problemas o dudas, revisa los logs en Render.com o el archivo `bot_citas.log`

---

**Desarrollado para funcionar 24/7 en Render.com sin costo**
