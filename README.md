# Generador de Códigos QR Permanentes

Sistema web para generar códigos QR permanentes en formatos PNG (alta resolución) y SVG (vectorial).

## 🚀 Características

- **Múltiples tipos de QR**: URL, WhatsApp, WiFi, Email, Teléfono, SMS, Texto, vCard, Ubicación, Evento
- **Formatos de descarga**: PNG (alta resolución) y SVG (vectorial)
- **Personalización**: Colores, tamaño y nivel de corrección de errores
- **Códigos permanentes**: Los QR generados no caducan
- **Interfaz moderna**: Diseño glassmorphism con animaciones

## 📋 Requisitos

- Python 3.8+
- Flask
- qrcode
- Pillow

## 🔧 Instalación

1. Clonar el repositorio:

```bash
git clone https://github.com/tu-usuario/QR-Generator.git
cd QR-Generator
```

2. Crear entorno virtual (opcional pero recomendado):

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

3. Instalar dependencias:

```bash
pip install -r requirements.txt
```

4. Ejecutar la aplicación:

```bash
python app.py
```

5. Abrir en el navegador: http://localhost:5000

## 📁 Estructura del Proyecto

```
QR/
├── app.py              # Servidor Flask principal
├── generate_qr.py      # Funciones de generación de QR
├── requirements.txt    # Dependencias Python
├── templates/
│   └── index.html      # Plantilla HTML principal
├── static/
│   ├── css/
│   │   └── styles.css  # Estilos CSS
│   └── js/
│       └── app.js      # Lógica JavaScript
└── generated_qrs/      # QRs generados (ignorado en git)
```

## 🎨 Tipos de QR Soportados

| Tipo      | Descripción                         |
| --------- | ----------------------------------- |
| URL       | Enlaces web                         |
| WhatsApp  | Abrir chat con número específico    |
| WiFi      | Conectar a red WiFi automáticamente |
| Email     | Enviar correo electrónico           |
| Teléfono  | Llamar a número telefónico          |
| SMS       | Enviar mensaje de texto             |
| Texto     | Texto libre                         |
| vCard     | Tarjeta de contacto                 |
| Ubicación | Coordenadas GPS                     |
| Evento    | Eventos de calendario               |

## 🛠️ API Endpoints

- `GET /` - Página principal
- `POST /api/generate` - Generar QR
- `POST /api/prepare-download/<format>` - Preparar descarga
- `GET /descargar/<filename>` - Descargar archivo
- `POST /api/save` - Guardar en servidor

## 📜 Licencia

MIT License - Uso libre para proyectos personales y comerciales.

## 👤 Autor

Desarrollado con ❤️ usando Flask y Python
