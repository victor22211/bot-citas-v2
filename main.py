#!/usr/bin/env python3
"""
Bot Automatizado de Verificación de Citas - Ministerio de Educación y Cultura (Uruguay)
Versión Optimizada para Replit (FINAL V3 - Corrección Binario Chromium)

Este script verifica periódicamente la disponibilidad de citas en el sitio web del MEC
y envía una notificación por correo electrónico cuando hay cupos disponibles.

Autor: Manus AI
Fecha: Octubre 2025
"""

import smtplib
import logging
import time
import os
import shutil
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# ============================================================================
# CONFIGURACIÓN (Desde Variables de Entorno o Valores por Defecto)
# ============================================================================

# URL de la página de reserva de citas
URL_RESERVA = "https://sae.mec.gub.uy/sae/agendarReserva/Paso1.xhtml?e=9&a=7&r=13"

# Configuración de Gmail (SMTP) - Usar variables de entorno para mayor seguridad
# Si las variables no existen, usa los valores por defecto (proporcionados por el usuario)
GMAIL_SENDER = os.getenv("GMAIL_SENDER", "g7618634@gmail.com")
GMAIL_PASSWORD = os.getenv("GMAIL_PASSWORD", "zmfv gedc ozdk hmco")
GMAIL_RECIPIENT = os.getenv("GMAIL_RECIPIENT", "xmen44834@gmail.com")

# Intervalo de verificación (en segundos)
INTERVALO_VERIFICACION = int(os.getenv("INTERVALO_VERIFICACION", "30"))

# Configuración del logging
LOG_FILE = "bot_citas.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler(LOG_FILE),
              logging.StreamHandler()])
logger = logging.getLogger(__name__)

# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================


def enviar_correo_notificacion(asunto, cuerpo):
    """
    Envía un correo electrónico de notificación a través de Gmail.

    Args:
        asunto (str): Asunto del correo
        cuerpo (str): Cuerpo del correo en HTML

    Returns:
        bool: True si el correo se envió exitosamente, False en caso contrario
    """
    try:
        # Crear mensaje
        mensaje = MIMEMultipart('alternative')
        mensaje['Subject'] = asunto
        mensaje['From'] = GMAIL_SENDER
        mensaje['To'] = GMAIL_RECIPIENT

        # Adjuntar cuerpo del correo
        parte = MIMEText(cuerpo, 'html')
        mensaje.attach(parte)

        # Conectar al servidor SMTP de Gmail
        servidor_smtp = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        servidor_smtp.login(GMAIL_SENDER, GMAIL_PASSWORD)

        # Enviar correo
        servidor_smtp.sendmail(GMAIL_SENDER, GMAIL_RECIPIENT,
                               mensaje.as_string())
        servidor_smtp.quit()

        logger.info(f"✓ Correo enviado exitosamente a {GMAIL_RECIPIENT}")
        return True

    except smtplib.SMTPAuthenticationError as e:
        logger.error(f"✗ Error de autenticación SMTP: {e}")
        logger.error("Verifica que la contraseña de aplicación sea correcta.")
        return False
    except smtplib.SMTPException as e:
        logger.error(f"✗ Error al enviar correo (SMTP): {e}")
        return False
    except Exception as e:
        logger.error(f"✗ Error inesperado al enviar correo: {e}")
        return False


def verificar_disponibilidad_citas():
    """
    Verifica si hay citas disponibles en la página del MEC.

    Returns:
        dict: {
            'disponible': bool,
            'mensaje': str,
            'timestamp': str
        }
    """
    driver = None
    try:
        logger.info("=" * 70)
        logger.info(
            f"Iniciando verificación de citas - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        logger.info("=" * 70)

        # Configurar opciones de Chrome/Chromium
        opciones_chrome = Options()
        opciones_chrome.add_argument('--no-sandbox')
        opciones_chrome.add_argument('--disable-dev-shm-usage')
        opciones_chrome.add_argument('--disable-gpu')
        opciones_chrome.add_argument('--window-size=1920,1080')
        opciones_chrome.add_argument('--headless')
        opciones_chrome.add_argument(
            '--disable-blink-features=AutomationControlled')
        opciones_chrome.add_experimental_option("excludeSwitches",
                                                ["enable-automation"])
        opciones_chrome.add_experimental_option('useAutomationExtension',
                                                False)

        # Buscar automáticamente el binario de Chromium en el sistema
        chromium_path = shutil.which("chromium") or shutil.which(
            "chromium-browser") or shutil.which("google-chrome-stable")
        if chromium_path:
            opciones_chrome.binary_location = chromium_path
            logger.info(f"Binario de Chromium encontrado en: {chromium_path}")
        else:
            logger.warning(
                "No se pudo encontrar el binario de Chromium, usando configuración por defecto"
            )

        # Inicializar el driver de Selenium (Selenium 4.6+ maneja el chromedriver automáticamente)
        logger.info("Inicializando navegador Chromium...")

        driver = webdriver.Chrome(options=opciones_chrome)

        # Navegar a la página
        logger.info(f"Navegando a: {URL_RESERVA}")
        driver.get(URL_RESERVA)

        # Esperar a que la página cargue completamente
        logger.info("Esperando a que la página cargue...")
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "form:botonElegirHora")))

        logger.info("Página cargada. Buscando botón 'Elegir día y hora'...")

        # Hacer clic en el botón "Elegir día y hora"
        boton_elegir_hora = driver.find_element(By.ID, "form:botonElegirHora")
        logger.info(f"Botón encontrado: {boton_elegir_hora.text}")
        boton_elegir_hora.click()

        logger.info("Clic realizado. Esperando respuesta del servidor...")

        # Esperar a que se recargue la página o aparezca el mensaje de error
        time.sleep(3)

        # Obtener el HTML de la página
        html_pagina = driver.page_source

        # Buscar el mensaje de error "En la oficina seleccionada no hay cupos disponibles"
        logger.info("Analizando respuesta de la página...")

        # Método 1: Buscar por ID del elemento
        try:
            elemento_sin_cupos = driver.find_element(By.ID,
                                                     "form:warnSinCupos")
            if elemento_sin_cupos.is_displayed():
                logger.warning("⚠ Sin cupos disponibles")
                return {
                    'disponible': False,
                    'mensaje':
                    'No hay cupos disponibles en la oficina seleccionada',
                    'timestamp': datetime.now().isoformat()
                }
        except:
            pass

        # Método 2: Buscar el texto en el HTML
        if "En la oficina seleccionada no hay cupos disponibles" in html_pagina:
            logger.warning("⚠ Sin cupos disponibles (detectado por texto)")
            return {
                'disponible': False,
                'mensaje':
                'No hay cupos disponibles en la oficina seleccionada',
                'timestamp': datetime.now().isoformat()
            }

        # Si no encontramos el mensaje de error, hay citas disponibles
        logger.info("✓ ¡CITAS DISPONIBLES DETECTADAS!")
        return {
            'disponible': True,
            'mensaje': 'Hay citas disponibles en la oficina seleccionada',
            'timestamp': datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"✗ Error durante la verificación: {e}")
        return {
            'disponible': False,
            'mensaje': f'Error: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }
    finally:
        if driver:
            driver.quit()
            logger.info("Navegador cerrado")


def ejecutar_ciclo_verificacion(intervalo_segundos=120):
    """
    Ejecuta el ciclo de verificación de citas de forma periódica.

    Args:
        intervalo_segundos (int): Intervalo en segundos entre verificaciones (default: 120 = 2 minutos)
    """
    logger.info(
        f"Bot iniciado. Verificando cada {intervalo_segundos} segundos ({intervalo_segundos/60:.1f} minutos)"
    )
    logger.info(f"URL: {URL_RESERVA}")
    logger.info(f"Correo de notificación: {GMAIL_RECIPIENT}")
    logger.info("Presiona Ctrl+C para detener el bot\n")

    notificacion_enviada = False

    try:
        while True:
            resultado = verificar_disponibilidad_citas()

            if resultado['disponible']:
                logger.info(
                    "🎉 ¡CITAS DISPONIBLES! Enviando notificación por correo..."
                )

                # Preparar el correo
                asunto = "¡Hay citas disponibles en el Registro Civil!"
                cuerpo = f"""
                <html>
                    <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
                        <div style="background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                            <h2 style="color: #27ae60; margin-top: 0;">¡Hay citas disponibles!</h2>
                            <p style="font-size: 16px; color: #333;">
                                Se han detectado cupos disponibles en el Registro Civil del Ministerio de Educación y Cultura.
                            </p>
                            <p style="font-size: 14px; color: #666;">
                                <strong>Accede rápidamente a:</strong><br>
                                <a href="{URL_RESERVA}" style="color: #3498db; text-decoration: none; font-weight: bold;">
                                    {URL_RESERVA}
                                </a>
                            </p>
                            <p style="font-size: 12px; color: #999; margin-top: 20px; border-top: 1px solid #eee; padding-top: 10px;">
                                Notificación generada automáticamente por Bot de Citas MEC<br>
                                Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                            </p>
                        </div>
                    </body>
                </html>
                """

                # Enviar correo
                if enviar_correo_notificacion(asunto, cuerpo):
                    notificacion_enviada = True
                    logger.info("✓ Notificación enviada exitosamente")
                else:
                    logger.error("✗ Fallo al enviar la notificación")
            else:
                if not notificacion_enviada:
                    logger.info(f"Sin cambios: {resultado['mensaje']}")

            # Esperar antes de la siguiente verificación
            logger.info(
                f"Próxima verificación en {intervalo_segundos} segundos...\n")
            time.sleep(intervalo_segundos)

    except KeyboardInterrupt:
        logger.info("\n\n" + "=" * 70)
        logger.info("Bot detenido por el usuario (Ctrl+C)")
        logger.info("=" * 70)


# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    # Ejecutar el bot con el intervalo configurado
    ejecutar_ciclo_verificacion(intervalo_segundos=INTERVALO_VERIFICACION)
