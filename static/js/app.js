/**
 * Sistema Generador de Códigos QR Permanentes
 * Lógica del Frontend - Soporte PNG y SVG
 */

let currentType = 'url';
let currentQRImage = null;
let currentQRSvg = null;

const typeBtns = document.querySelectorAll('.type-btn');
const formGroups = document.querySelectorAll('.form-group');
const generateBtn = document.getElementById('generate-btn');
const downloadPngBtn = document.getElementById('download-png-btn');
const downloadSvgBtn = document.getElementById('download-svg-btn');
const saveBtn = document.getElementById('save-btn');
const qrPreview = document.getElementById('qr-preview');
const qrInfo = document.getElementById('qr-info');
const actionButtons = document.getElementById('action-buttons');
const encodedContent = document.getElementById('encoded-content');
const boxSizeInput = document.getElementById('box-size');
const sizeValue = document.getElementById('size-value');

document.addEventListener('DOMContentLoaded', init);

function init() {
    setupTypeButtons();
    setupRangeInput();
    setupGenerateButton();
    setupActionButtons();
}

function setupTypeButtons() {
    typeBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            typeBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentType = btn.dataset.type;
            formGroups.forEach(form => form.classList.remove('active'));
            document.getElementById(`form-${currentType}`).classList.add('active');
        });
    });
}

function setupRangeInput() {
    boxSizeInput.addEventListener('input', () => {
        sizeValue.textContent = boxSizeInput.value;
    });
}

function setupGenerateButton() {
    generateBtn.addEventListener('click', generateQR);
}

function setupActionButtons() {
    downloadPngBtn.addEventListener('click', () => downloadQR('png'));
    downloadSvgBtn.addEventListener('click', () => downloadQR('svg'));
    saveBtn.addEventListener('click', saveQR);
}

function getFormData() {
    const data = { type: currentType };
    data.fillColor = document.getElementById('fill-color').value;
    data.backColor = document.getElementById('back-color').value;
    data.boxSize = document.getElementById('box-size').value;
    data.border = 4;
    data.errorCorrection = document.querySelector('input[name="error-correction"]:checked').value;

    switch (currentType) {
        case 'url':
            data.url = document.getElementById('url-input').value;
            break;
        case 'whatsapp':
            data.phone = document.getElementById('wa-phone').value;
            data.message = document.getElementById('wa-message').value;
            break;
        case 'wifi':
            data.ssid = document.getElementById('wifi-ssid').value;
            data.password = document.getElementById('wifi-password').value;
            data.security = document.getElementById('wifi-security').value;
            data.hidden = document.getElementById('wifi-hidden').checked;
            break;
        case 'text':
            data.text = document.getElementById('text-input').value;
            break;
        case 'email':
            data.email = document.getElementById('email-address').value;
            data.subject = document.getElementById('email-subject').value;
            data.body = document.getElementById('email-body').value;
            break;
        case 'sms':
            data.phone = document.getElementById('sms-phone').value;
            data.message = document.getElementById('sms-message').value;
            break;
        case 'vcard':
            data.name = document.getElementById('vcard-name').value;
            data.phone = document.getElementById('vcard-phone').value;
            data.email = document.getElementById('vcard-email').value;
            data.company = document.getElementById('vcard-company').value;
            data.title = document.getElementById('vcard-title').value;
            data.website = document.getElementById('vcard-website').value;
            break;
    }
    return data;
}

async function generateQR() {
    const data = getFormData();
    generateBtn.classList.add('loading');
    generateBtn.innerHTML = '<i class="fas fa-spinner"></i> Generando...';

    try {
        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();

        if (result.success) {
            currentQRImage = result.image;
            currentQRSvg = result.svg;
            qrPreview.innerHTML = `<img src="${result.image}" alt="Código QR generado">`;
            qrPreview.classList.add('has-qr');
            encodedContent.textContent = result.content;
            qrInfo.style.display = 'block';
            actionButtons.style.display = 'flex';
            showToast('¡QR generado en PNG y SVG! Ambos formatos son permanentes.', 'success');
        } else {
            showToast(result.error || 'Error al generar el QR', 'error');
        }
    } catch (error) {
        showToast('Error de conexión con el servidor', 'error');
    } finally {
        generateBtn.classList.remove('loading');
        generateBtn.innerHTML = '<i class="fas fa-magic"></i> Generar QR';
    }
}

async function downloadQR(format) {
    if (!currentQRImage || !currentQRSvg) {
        showToast('Primero genera un código QR', 'error');
        return;
    }

    try {
        showToast(`Preparando ${format.toUpperCase()}...`, 'info');
        
        // Obtener datos del QR actual
        const imageData = format === 'png' ? currentQRImage : currentQRSvg;
        const timestamp = new Date().toISOString().slice(0,19).replace(/[-:T]/g, '').slice(0,14);
        const filename = `QR_${currentType}_${timestamp}.${format}`;
        
        // Convertir base64 a blob con tipo MIME correcto
        const base64Data = imageData.split(',')[1];
        const byteCharacters = atob(base64Data);
        const byteNumbers = new Array(byteCharacters.length);
        for (let i = 0; i < byteCharacters.length; i++) {
            byteNumbers[i] = byteCharacters.charCodeAt(i);
        }
        const byteArray = new Uint8Array(byteNumbers);
        
        // Tipo MIME explícito
        const mimeType = format === 'png' ? 'image/png' : 'image/svg+xml';
        const blob = new Blob([byteArray], { type: mimeType });
        
        // Crear File object con nombre explícito (más compatible que Blob)
        const file = new File([blob], filename, { type: mimeType });
        
        // Crear URL del objeto
        const url = URL.createObjectURL(file);
        
        // Crear enlace de descarga
        const link = document.createElement('a');
        link.href = url;
        link.download = filename;
        link.setAttribute('download', filename);  // Doble seguridad
        link.type = mimeType;
        link.style.cssText = 'display:none;position:absolute;left:-9999px;';
        
        document.body.appendChild(link);
        link.click();
        
        // Limpiar después de un momento
        setTimeout(() => {
            document.body.removeChild(link);
            URL.revokeObjectURL(url);
        }, 500);
        
        // Guardar copia en servidor también
        fetch(`/api/prepare-download/${format}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                image: currentQRImage,
                svg: currentQRSvg,
                filename: `QR_${currentType}`
            })
        });
        
        showToast(`✅ ${filename}`, 'success');
        
    } catch (error) {
        console.error('Error en descarga:', error);
        showToast('Error al descargar el archivo', 'error');
    }
}

async function saveQR() {
    if (!currentQRImage || !currentQRSvg) return;
    try {
        const response = await fetch('/api/save', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                image: currentQRImage,
                svg: currentQRSvg,
                filename: `qr_${currentType}`
            })
        });
        const result = await response.json();
        if (result.success) {
            showToast(`✅ Guardado: ${result.files.length} archivos en servidor`, 'success');
        } else {
            showToast(result.error || 'Error al guardar', 'error');
        }
    } catch (error) {
        showToast('Error al guardar el QR', 'error');
    }
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    const icons = { success: 'fa-check-circle', error: 'fa-times-circle', info: 'fa-info-circle' };
    toast.innerHTML = `<i class="fas ${icons[type]}"></i><span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}
