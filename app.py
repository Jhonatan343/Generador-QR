"""
Sistema Generador de Códigos QR Permanentes
Autor: Sistema QR Generator
Descripción: API Flask para generar códigos QR que no caducan
Formatos soportados: PNG (alta resolución) y SVG (vectorial)
"""

from flask import Flask, request, send_file, jsonify, render_template, make_response
from flask_cors import CORS
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from qrcode.image.svg import SvgPathImage
from PIL import Image
import io
import os
import base64
from datetime import datetime

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# Directorio para guardar QRs generados
QR_OUTPUT_DIR = 'generated_qrs'
if not os.path.exists(QR_OUTPUT_DIR):
    os.makedirs(QR_OUTPUT_DIR)

# Mapeo de niveles de corrección de error
ERROR_CORRECTION_LEVELS = {
    'L': ERROR_CORRECT_L,  # ~7% de recuperación
    'M': ERROR_CORRECT_M,  # ~15% de recuperación
    'Q': ERROR_CORRECT_Q,  # ~25% de recuperación
    'H': ERROR_CORRECT_H   # ~30% de recuperación (ideal para logos)
}

def generate_qr_image(data, fill_color='#000000', back_color='#FFFFFF', 
                      box_size=10, border=4, error_correction='H'):
    """
    Genera una imagen QR PNG con los parámetros especificados.
    Los códigos QR generados NO CADUCAN - son permanentes.
    Alta resolución para impresión nítida.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=ERROR_CORRECTION_LEVELS.get(error_correction, ERROR_CORRECT_H),
        box_size=box_size,
        border=border,
    )
    
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color=fill_color, back_color=back_color)
    return img.convert('RGB')


def generate_qr_svg(data, fill_color='#000000', back_color='#FFFFFF', 
                    box_size=10, border=4, error_correction='H'):
    """
    Genera un QR en formato SVG vectorial.
    SVG es ideal para impresión en cualquier tamaño sin pérdida de calidad.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=ERROR_CORRECTION_LEVELS.get(error_correction, ERROR_CORRECT_H),
        box_size=box_size,
        border=border,
    )
    
    qr.add_data(data)
    qr.make(fit=True)
    
    # Generar SVG con path para máxima nitidez
    img = qr.make_image(image_factory=SvgPathImage, 
                        fill_color=fill_color, 
                        back_color=back_color)
    
    # Convertir a string SVG
    buffer = io.BytesIO()
    img.save(buffer)
    buffer.seek(0)
    return buffer.getvalue().decode('utf-8')


def format_whatsapp_url(phone, message=''):
    """Formatea URL de WhatsApp"""
    phone = ''.join(filter(str.isdigit, phone))
    url = f"https://wa.me/{phone}"
    if message:
        from urllib.parse import quote
        url += f"?text={quote(message)}"
    return url


def format_wifi_string(ssid, password, security='WPA', hidden=False):
    """Formatea cadena WiFi para QR"""
    hidden_str = 'true' if hidden else 'false'
    return f"WIFI:T:{security};S:{ssid};P:{password};H:{hidden_str};;"


def format_email_string(email, subject='', body=''):
    """Formatea URL de email"""
    from urllib.parse import quote
    url = f"mailto:{email}"
    params = []
    if subject:
        params.append(f"subject={quote(subject)}")
    if body:
        params.append(f"body={quote(body)}")
    if params:
        url += '?' + '&'.join(params)
    return url


def format_sms_string(phone, message=''):
    """Formatea URL de SMS"""
    phone = ''.join(filter(str.isdigit, phone))
    url = f"sms:{phone}"
    if message:
        from urllib.parse import quote
        url += f"?body={quote(message)}"
    return url


def format_vcard(name, phone='', email='', company='', title='', website=''):
    """Formatea tarjeta de contacto vCard"""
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
    return vcard


@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')


@app.route('/api/generate', methods=['POST'])
def generate_qr():
    """
    API para generar códigos QR.
    Los QR generados son PERMANENTES y no caducan.
    """
    try:
        data = request.json
        qr_type = data.get('type', 'url')
        
        # Obtener parámetros de estilo
        fill_color = data.get('fillColor', '#000000')
        back_color = data.get('backColor', '#FFFFFF')
        box_size = int(data.get('boxSize', 10))
        border = int(data.get('border', 4))
        error_correction = data.get('errorCorrection', 'H')
        
        # Generar contenido según el tipo
        if qr_type == 'url':
            content = data.get('url', '')
        elif qr_type == 'whatsapp':
            phone = data.get('phone', '')
            message = data.get('message', '')
            content = format_whatsapp_url(phone, message)
        elif qr_type == 'wifi':
            ssid = data.get('ssid', '')
            password = data.get('password', '')
            security = data.get('security', 'WPA')
            hidden = data.get('hidden', False)
            content = format_wifi_string(ssid, password, security, hidden)
        elif qr_type == 'email':
            email = data.get('email', '')
            subject = data.get('subject', '')
            body = data.get('body', '')
            content = format_email_string(email, subject, body)
        elif qr_type == 'sms':
            phone = data.get('phone', '')
            message = data.get('message', '')
            content = format_sms_string(phone, message)
        elif qr_type == 'vcard':
            name = data.get('name', '')
            phone = data.get('phone', '')
            email = data.get('email', '')
            company = data.get('company', '')
            title = data.get('title', '')
            website = data.get('website', '')
            content = format_vcard(name, phone, email, company, title, website)
        elif qr_type == 'text':
            content = data.get('text', '')
        else:
            content = data.get('content', '')
        
        if not content:
            return jsonify({'error': 'No se proporcionó contenido para el QR'}), 400
        
        # Generar imagen QR PNG de alta resolución
        # Usar box_size mayor para mejor nitidez (mínimo 20 para impresión)
        high_res_box_size = max(int(box_size) * 2, 20)
        img = generate_qr_image(
            content, 
            fill_color=fill_color,
            back_color=back_color,
            box_size=high_res_box_size,
            border=border,
            error_correction=error_correction
        )
        
        # Convertir PNG a base64 con máxima calidad
        buffer = io.BytesIO()
        img.save(buffer, format='PNG', optimize=False)
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        # Generar SVG vectorial
        svg_content = generate_qr_svg(
            content,
            fill_color=fill_color,
            back_color=back_color,
            box_size=box_size,
            border=border,
            error_correction=error_correction
        )
        svg_base64 = base64.b64encode(svg_content.encode('utf-8')).decode('utf-8')
        
        return jsonify({
            'success': True,
            'image': f'data:image/png;base64,{img_base64}',
            'svg': f'data:image/svg+xml;base64,{svg_base64}',
            'svgRaw': svg_content,
            'content': content,
            'message': '¡Código QR generado exitosamente! Este QR es PERMANENTE y no caduca.'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/prepare-download/<format_type>', methods=['POST'])
def prepare_download(format_type):
    """
    Paso 1: Prepara el archivo para descarga y devuelve la URL.
    El frontend luego redirigirá a esa URL para descargar.
    Esta técnica es 100% compatible con todos los navegadores.
    """
    try:
        data = request.json
        filename_base = data.get('filename', 'QR_code')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format_type == 'png':
            img_data = data.get('image', '')
            if 'base64,' in img_data:
                img_data = img_data.split('base64,')[1]
            file_bytes = base64.b64decode(img_data)
            filename = f'{filename_base}_{timestamp}.png'
            
        elif format_type == 'svg':
            svg_data = data.get('svg', '')
            if 'base64,' in svg_data:
                svg_data = svg_data.split('base64,')[1]
            file_bytes = base64.b64decode(svg_data)
            filename = f'{filename_base}_{timestamp}.svg'
        else:
            return jsonify({'error': 'Formato no soportado'}), 400
        
        # Guardar archivo en el servidor
        save_path = os.path.join(QR_OUTPUT_DIR, filename)
        with open(save_path, 'wb') as f:
            f.write(file_bytes)
        
        # Devolver URL de descarga
        download_url = f'/descargar/{filename}'
        
        return jsonify({
            'success': True,
            'filename': filename,
            'downloadUrl': download_url
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/descargar/<filename>')
def direct_download(filename):
    """
    Paso 2: Endpoint de descarga directa.
    El navegador accede directamente a esta URL, lo cual garantiza
    que el Content-Disposition header sea respetado en TODOS los navegadores.
    """
    try:
        # Validar que el archivo existe
        file_path = os.path.join(QR_OUTPUT_DIR, filename)
        if not os.path.exists(file_path):
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        # Determinar mimetype
        if filename.endswith('.png'):
            mimetype = 'image/png'
        elif filename.endswith('.svg'):
            mimetype = 'image/svg+xml'
        else:
            mimetype = 'application/octet-stream'
        
        # send_file con as_attachment=True fuerza la descarga
        return send_file(
            os.path.abspath(file_path),
            mimetype=mimetype,
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/save', methods=['POST'])
def save_qr():
    """Guarda el QR en el servidor en formatos PNG y SVG"""
    try:
        data = request.json
        img_data = data.get('image', '')
        svg_data = data.get('svg', '')
        filename = data.get('filename', 'qr_code')
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        saved_files = []
        
        # Guardar PNG
        if img_data:
            if 'base64,' in img_data:
                img_data = img_data.split('base64,')[1]
            img_bytes = base64.b64decode(img_data)
            png_path = os.path.join(QR_OUTPUT_DIR, f'{filename}_{timestamp}.png')
            with open(png_path, 'wb') as f:
                f.write(img_bytes)
            saved_files.append(png_path)
        
        # Guardar SVG
        if svg_data:
            if 'base64,' in svg_data:
                svg_data = svg_data.split('base64,')[1]
            svg_bytes = base64.b64decode(svg_data)
            svg_path = os.path.join(QR_OUTPUT_DIR, f'{filename}_{timestamp}.svg')
            with open(svg_path, 'wb') as f:
                f.write(svg_bytes)
            saved_files.append(svg_path)
        
        return jsonify({
            'success': True,
            'files': saved_files,
            'message': f'QR guardado exitosamente en: {", ".join(saved_files)}'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/direct-download', methods=['POST'])
def direct_download_api():
    """
    Descarga directa: recibe datos por formulario y devuelve el archivo.
    Este metodo es compatible con TODOS los navegadores porque
    usa un form submit nativo, no JavaScript blobs.
    """
    try:
        format_type = request.form.get('format', 'png')
        qr_type = request.form.get('type', 'url')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'QR_{qr_type}_{timestamp}.{format_type}'

        if format_type == 'png':
            img_data = request.form.get('image', '')
            if 'base64,' in img_data:
                img_data = img_data.split('base64,')[1]
            file_bytes = base64.b64decode(img_data)
            content_type = 'image/png'
        elif format_type == 'svg':
            svg_data = request.form.get('svg', '')
            if 'base64,' in svg_data:
                svg_data = svg_data.split('base64,')[1]
            file_bytes = base64.b64decode(svg_data)
            content_type = 'image/svg+xml'
        else:
            return 'Formato no soportado', 400

        response = make_response(file_bytes)
        response.headers['Content-Type'] = content_type
        response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
        response.headers['Content-Length'] = len(file_bytes)
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        return response

    except Exception as e:
        return f'Error: {str(e)}', 500


if __name__ == '__main__':
    print("=" * 50)
    print(" SISTEMA GENERADOR DE CODIGOS QR PERMANENTES ")
    print("=" * 50)
    print("Los codigos QR generados NO CADUCAN")
    print("Servidor iniciado en: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)
