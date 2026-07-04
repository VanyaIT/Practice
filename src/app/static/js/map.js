let myMap = null;
let markers = [];
let routeLine = null;
let currentRoutePoints = [];

function initMap() {
    ymaps.ready(() => {
        myMap = new ymaps.Map('map', {
            center: [55.7558, 37.6173],
            zoom: 5,
            controls: ['zoomControl', 'typeSelector']
        });
    });
}

function clearMap() {
    markers.forEach(m => myMap.geoObjects.remove(m));
    markers = [];
    
    if (routeLine) {
        myMap.geoObjects.remove(routeLine);
        routeLine = null;
    }
}

function showRoute(points) {
    clearMap();
    currentRoutePoints = points;
    
    const bounds = [];
    
    points.forEach((point, index) => {
        const lat = parseFloat(point.lat);
        const lon = parseFloat(point.lon);
        
        const numberColor = point.is_start ? '#4caf50' : '#667eea';
        
        const marker = new ymaps.Placemark([lat, lon], {
            balloonContent: `<b>${index + 1}.</b> ${point.address}${point.is_start ? ' (Старт)' : ''}`,
            iconContent: String(index + 1)
        }, {
            preset: 'islands#circleIcon',
            iconColor: numberColor
        });
        
        myMap.geoObjects.add(marker);
        markers.push(marker);
        bounds.push([lat, lon]);
    });
    
    if (points.length > 1) {
        routeLine = new ymaps.Polyline(bounds, {}, {
            strokeColor: '#667eea',
            strokeWidth: 4,
            strokeOpacity: 0.8
        });
        myMap.geoObjects.add(routeLine);
        myMap.setBounds(bounds, { checkZoomRange: true, zoomMargin: 50 });
    } else if (points.length === 1) {
        myMap.setCenter(bounds[0], 12);
    }
}

function showError(message) {
    const errorEl = document.getElementById('error-message');
    errorEl.textContent = message;
    errorEl.style.display = 'block';
    setTimeout(() => {
        errorEl.style.display = 'none';
    }, 5000);
}

function hideError() {
    document.getElementById('error-message').style.display = 'none';
}

function showRouteList(route) {
    const routeSection = document.getElementById('route-section');
    const routeList = document.getElementById('route-list');
    const totalPoints = document.getElementById('total-points');
    
    routeList.innerHTML = '';
    
    route.forEach((point, index) => {
        const item = document.createElement('div');
        item.className = 'route-item';
        item.innerHTML = `
            <div class="route-number">${index + 1}</div>
            <div class="route-address">${point.address}</div>
        `;
        routeList.appendChild(item);
    });
    
    totalPoints.textContent = `Точек: ${route.length}`;
    routeSection.style.display = 'block';
}

function showPerformanceMetrics(metrics, mode) {
    const metricsSection = document.getElementById('performance-metrics');
    const modeBadge = document.getElementById('optimization-mode-badge');
    
    // Отображаем бейдж режима
    if (mode === 'gpu') {
        modeBadge.textContent = '🚀 GPU режим';
        modeBadge.className = 'mode-badge mode-gpu';
    } else {
        modeBadge.textContent = '☁️ Облачный режим';
        modeBadge.className = 'mode-badge mode-cloud';
    }
    
    // Заполняем метрики
    document.getElementById('metric-distance').textContent = metrics.total_distance || '-';
    document.getElementById('metric-time').textContent = `${metrics.execution_time_seconds} сек`;
    document.getElementById('metric-device').textContent = metrics.device || '-';
    document.getElementById('metric-method').textContent = metrics.method || '-';
    
    metricsSection.style.display = 'block';
}

function setLoading(isLoading) {
    const btn = document.getElementById('optimize-btn');
    const btnText = btn.querySelector('.btn-text');
    const btnLoader = btn.querySelector('.btn-loader');
    
    btn.disabled = isLoading;
    btnText.style.display = isLoading ? 'none' : 'inline';
    btnLoader.style.display = isLoading ? 'inline' : 'none';
}

async function optimizeRoute() {
    hideError();
    
    const yandexKey = document.getElementById('yandex-key').value.trim();
    const yandexFolder = document.getElementById('yandex-folder').value.trim();
    const geocodeKey = document.getElementById('geocode-key').value.trim();
    const startPoint = document.getElementById('start-point').value.trim();
    const addressesText = document.getElementById('addresses').value.trim();
    
    // Получаем выбранный режим оптимизации
    const optimizationMode = document.querySelector('input[name="optimization-mode"]:checked').value;
    
    if (optimizationMode === 'cloud') {
        if (!yandexKey) {
            showError('Введите API-ключ Яндекс');
            return;
        }
        
        if (!yandexFolder) {
            showError('Введите Folder ID');
            return;
        }
        
        localStorage.setItem('yandex_api_key', yandexKey);
        localStorage.setItem('yandex_folder', yandexFolder);
        localStorage.setItem('geocode_key', geocodeKey);
    }
    
    const addresses = addressesText
        .split('\n')
        .map(a => a.trim())
        .filter(a => a.length > 0);
    
    if (addresses.length < 2) {
        showError('Введите минимум 2 адреса');
        return;
    }
    
    setLoading(true);
    
    try {
        const requestBody = {
            optimization_mode: optimizationMode,
            start_point: startPoint,
            addresses: addresses
        };
        
        // Добавляем ключи только для облачного режима
        if (optimizationMode === 'cloud') {
            requestBody.yandex_key = yandexKey;
            requestBody.yandex_folder = yandexFolder;
            requestBody.geocode_key = geocodeKey;
        }
        
        const response = await fetch('/api/optimize', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestBody)
        });
        
        const data = await response.json();
        
        if (!response.ok || data.error) {
            showError(data.message || 'Ошибка оптимизации');
            setLoading(false);
            return;
        }
        
        showRoute(data.points);
        showRouteList(data.route);
        updateYandexLink();
        
        // Отображаем метрики производительности если есть
        if (data.metrics) {
            showPerformanceMetrics(data.metrics, data.mode);
        }
        
    } catch (error) {
        showError('Ошибка соединения с сервером');
    }
    
    setLoading(false);
}

function clearForm() {
    document.getElementById('yandex-key').value = '';
    document.getElementById('yandex-folder').value = '';
    document.getElementById('geocode-key').value = '';
    document.getElementById('start-point').value = '';
    document.getElementById('addresses').value = '';
    document.getElementById('route-section').style.display = 'none';
    currentRoutePoints = [];
    clearMap();
    hideError();
    if (myMap) {
        myMap.setCenter([55.7558, 37.6173], 5);
    }
}

function openInYandexMaps() {
    if (!currentRoutePoints || currentRoutePoints.length < 2) {
        return;
    }
    
    const url = generateYandexMapsUrl();
    window.open(url, '_blank');
}

function generateYandexMapsUrl() {
    if (!currentRoutePoints || currentRoutePoints.length < 2) {
        return '';
    }
    
    const coords = currentRoutePoints.map(p => `${p.lat},${p.lon}`);
    const rtext = coords.join('~');
    
    return `https://yandex.ru/maps/?rtext=${rtext}`;
}

function updateYandexLink() {
    const linkInput = document.getElementById('yandex-link');
    const url = generateYandexMapsUrl();
    linkInput.value = url;
}

function copyLink() {
    const linkInput = document.getElementById('yandex-link');
    const copyBtn = document.getElementById('copy-link-btn');
    
    if (!linkInput.value) {
        return;
    }
    
    linkInput.select();
    document.execCommand('copy');
    
    copyBtn.textContent = 'Скопировано!';
    copyBtn.classList.add('copied');
    
    setTimeout(() => {
        copyBtn.textContent = 'Копировать';
        copyBtn.classList.remove('copied');
    }, 2000);
}

document.addEventListener('DOMContentLoaded', () => {
    initMap();
    initSettingsToggle();
    initExcelHandlers();
    checkGPUStatus();
    
    const savedKey = localStorage.getItem('yandex_api_key');
    if (savedKey) {
        document.getElementById('yandex-key').value = savedKey;
    }
    
    const savedFolder = localStorage.getItem('yandex_folder');
    if (savedFolder) {
        document.getElementById('yandex-folder').value = savedFolder;
    }
    
    const savedGeocodeKey = localStorage.getItem('geocode_key');
    if (savedGeocodeKey) {
        document.getElementById('geocode-key').value = savedGeocodeKey;
    }
    
    document.getElementById('optimize-btn').addEventListener('click', optimizeRoute);
    document.getElementById('clear-btn').addEventListener('click', clearForm);
});

function initExcelHandlers() {
    document.getElementById('excel-file').addEventListener('change', handleExcelUpload);
    document.getElementById('download-template-btn').addEventListener('click', downloadTemplate);
}

function handleExcelUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    fetch('/api/upload-excel', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            showError(data.error);
        } else {
            const textarea = document.getElementById('addresses');
            const currentAddresses = textarea.value.trim();
            const newAddresses = data.addresses.join('\n');
            textarea.value = currentAddresses ? currentAddresses + '\n' + newAddresses : newAddresses;
        }
        event.target.value = '';
    })
    .catch(() => {
        showError('Ошибка загрузки файла');
        event.target.value = '';
    });
}

function downloadTemplate() {
    window.location.href = '/api/download-template';
}

function initSettingsToggle() {
    const toggle = document.getElementById('settings-toggle');
    const content = document.getElementById('settings-content');
    const arrow = toggle.querySelector('.settings-arrow');
    
    toggle.addEventListener('click', () => {
        content.classList.toggle('open');
        arrow.classList.toggle('open');
    });
}

async function checkGPUStatus() {
    const gpuStatusEl = document.getElementById('gpu-status');
    const statusIndicator = gpuStatusEl.querySelector('.status-indicator');
    const statusText = gpuStatusEl.querySelector('.status-text');
    
    try {
        const response = await fetch('/api/gpu-info');
        const data = await response.json();
        
        gpuStatusEl.style.display = 'flex';
        
        if (data.gpu_available) {
            statusIndicator.className = 'status-indicator status-available';
            const deviceName = data.device_info.devices && data.device_info.devices.length > 0 
                ? data.device_info.devices[0].name 
                : 'GPU';
            statusText.textContent = `✓ ${deviceName} доступен`;
        } else {
            statusIndicator.className = 'status-indicator status-unavailable';
            statusText.textContent = '⚠ GPU недоступен (используется CPU)';
        }
    } catch (error) {
        gpuStatusEl.style.display = 'flex';
        statusIndicator.className = 'status-indicator status-error';
        statusText.textContent = '✗ Не удалось проверить GPU';
    }
}
