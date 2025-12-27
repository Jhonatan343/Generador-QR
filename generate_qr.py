"""
Generador de Códigos QR Permanentes - Script Independiente
Uso: python generate_qr.py

Los códigos QR generados NO CADUCAN - son permanentes.
"""

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image
import os
from datetime import datetime


def generate_whatsapp_qr(phone_number, message="", filename=None):
    """
    Genera un QR para WhatsApp.
    phone_number: Número con código de país (ej: 593983627658)
    """
    phone_number = ''.join(filter(str.isdigit, phone_number))
    url = f"https://wa.me/{phone_number}"
    if message:
        from urllib.parse import quote
        url += f"?text={quote(message)}"
    
    return generate_qr(url, filename or f"whatsapp_qr_{phone_number}.png")


def generate_url_qr(url, filename=None):
    """Genera un QR para una URL."""
    return generate_qr(url, filename or "url_qr.png")


def generate_wifi_qr(ssid, password, security="WPA", hidden=False, filename=None):
    """
    Genera un QR para conectarse a WiFi.
    security: WPA, WEP o nopass
    """
    hidden_str = "true" if hidden else "false"
    wifi_string = f"WIFI:T:{security};S:{ssid};P:{password};H:{hidden_str};;"
    return generate_qr(wifi_string, filename or f"wifi_{ssid}.png")


def generate_text_qr(text, filename=None):
    """Genera un QR con texto plano."""
    return generate_qr(text, filename or "text_qr.png")


def generate_email_qr(email, subject="", body="", filename=None):
    """Genera un QR para enviar email."""
    from urllib.parse import quote
    url = f"mailto:{email}"
    params = []
    if subject:
        params.append(f"subject={quote(subject)}")
    if body:
        params.append(f"body={quote(body)}")
    if params:
        url += "?" + "&".join(params)
    return generate_qr(url, filename or f"email_{email.split('@')[0]}.png")


def generate_sms_qr(phone, message="", filename=None):
    """Genera un QR para SMS."""
    phone = ''.join(filter(str.isdigit, phone))
    url = f"sms:{phone}"
    if message:
        from urllib.parse import quote
        url += f"?body={quote(message)}"
    return generate_qr(url, filename or f"sms_{phone}.png")


def generate_vcard_qr(name, phone="", email="", company="", title="", website="", filename=None):
    """Genera un QR con tarjeta de contacto (vCard)."""
    vcard = f"""BEGIN:VCARD
VERSION:3.0
N:{name}
FN:{name}
"""
    if phone:
        vcard += f"TEL:{phone}\n"
    if email:
        vcard += f"EMAIL:{email}\n"
    if company:
        vcard += f"ORG:{company}\n"
    if title:
        vcard += f"TITLE:{title}\n"
    if website:
        vcard += f"URL:{website}\n"
    vcard += "END:VCARD"
    return generate_qr(vcard, filename or f"contact_{name.replace(' ', '_')}.png")


def generate_qr(data, filename, fill_color="black", back_color="white", box_size=20, border=4):
    """
    Función base para generar códigos QR.
    Los QR generados son PERMANENTES y no caducan.
    
    Args:
        data: Contenido a codificar
        filename: Nombre del archivo de salida
        fill_color: Color del QR (default: negro)
        back_color: Color de fondo (default: blanco)
        box_size: Tamaño de cada módulo en píxeles
        border: Tamaño del borde blanco
    """
    # Crear directorio si no existe
    output_dir = "generated_qrs"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Crear objeto QR con alta corrección de errores
    qr = qrcode.QRCode(
        version=1,
        error_correction=ERROR_CORRECT_H,  # 30% de recuperación
        box_size=box_size,
        border=border,
    )
    
    qr.add_data(data)
    qr.make(fit=True)
    
    # Generar imagen
    img = qr.make_image(fill_color=fill_color, back_color=back_color)
    
    # Guardar archivo
    filepath = os.path.join(output_dir, filename)
    img.save(filepath)
    
    print(f"✅ QR generado exitosamente: {filepath}")
    print(f"📝 Contenido codificado: {data[:100]}{'...' if len(data) > 100 else ''}")
    print(f"♾️  Este código QR es PERMANENTE y no caduca")
    
    return filepath


def main():
    """Menú interactivo para generar códigos QR."""
    print("=" * 60)
    print("🔲 GENERADOR DE CÓDIGOS QR PERMANENTES 🔲")
    print("=" * 60)
    print("Los códigos QR generados NO CADUCAN")
    print("=" * 60)
    
    while True:
        print("\n📋 Selecciona el tipo de QR a generar:")
        print("1. URL / Enlace web")
        print("2. WhatsApp")
        print("3. WiFi")
        print("4. Texto libre")
        print("5. Email")
        print("6. SMS")
        print("7. Tarjeta de contacto (vCard)")
        print("0. Salir")
        
        choice = input("\n👉 Opción: ").strip()
        
        if choice == "0":
            print("\n¡Hasta luego! 👋")
            break
        elif choice == "1":
            url = input("Ingresa la URL: ").strip()
            generate_url_qr(url)
        elif choice == "2":
            phone = input("Número de teléfono (con código de país, ej: 593983627658): ").strip()
            message = input("Mensaje predeterminado (opcional, Enter para omitir): ").strip()
            generate_whatsapp_qr(phone, message)
        elif choice == "3":
            ssid = input("Nombre de la red (SSID): ").strip()
            password = input("Contraseña: ").strip()
            security = input("Tipo de seguridad (WPA/WEP/nopass) [WPA]: ").strip() or "WPA"
            hidden = input("¿Red oculta? (s/n) [n]: ").strip().lower() == "s"
            generate_wifi_qr(ssid, password, security, hidden)
        elif choice == "4":
            text = input("Ingresa el texto: ").strip()
            generate_text_qr(text)
        elif choice == "5":
            email = input("Dirección de email: ").strip()
            subject = input("Asunto (opcional): ").strip()
            body = input("Cuerpo del mensaje (opcional): ").strip()
            generate_email_qr(email, subject, body)
        elif choice == "6":
            phone = input("Número de teléfono: ").strip()
            message = input("Mensaje (opcional): ").strip()
            generate_sms_qr(phone, message)
        elif choice == "7":
            name = input("Nombre completo: ").strip()
            phone = input("Teléfono (opcional): ").strip()
            email = input("Email (opcional): ").strip()
            company = input("Empresa (opcional): ").strip()
            title = input("Cargo (opcional): ").strip()
            website = input("Sitio web (opcional): ").strip()
            generate_vcard_qr(name, phone, email, company, title, website)
        else:
            print("❌ Opción no válida")


if __name__ == "__main__":
    main()
