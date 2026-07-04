# Оптимизатор маршрутов с GPU ускорением

Web-приложение для оптимизации маршрутов с поддержкой **GPU-ускорения** на базе PyTorch и CUDA.

## 🚀 Новые возможности

### Режимы оптимизации

1. **Облачный режим (YandexGPT)** - использует API Яндекса для AI-оптимизации
2. **Локальный GPU режим** - использует PyTorch с CUDA для вычислений на вашем GPU

### Методы GPU оптимизации

- **Nearest Neighbor** - жадный алгоритм ближайшего соседа с GPU ускорением
- **2-opt** - улучшение маршрута методом 2-opt на GPU
- **Hybrid** - комбинация методов для лучшего результата (рекомендуется)
- **Parallel** - параллельный запуск с разных стартовых точек

## 📋 Требования

### Базовые требования
- Python 3.10+
- Windows/Linux/MacOS

### Для GPU режима (опционально)
- **NVIDIA GPU** с поддержкой CUDA
- **CUDA Toolkit** 11.7 или выше
- **cuDNN** библиотеки
- Минимум 4GB VRAM (рекомендуется 8GB+)

## 🔧 Установка

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd Оптимизатор/src
```

### 2. Создание виртуального окружения

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### 3. Установка зависимостей

#### Базовая установка (только CPU):
```bash
pip install -r requirements.txt
```

#### Установка с поддержкой GPU (CUDA):

**Вариант A: Автоматическая установка (PyTorch определит CUDA)**
```bash
pip install -r requirements.txt
```

**Вариант B: Ручная установка PyTorch с CUDA**

Для CUDA 11.8:
```bash
pip install torch>=2.0.0 --index-url https://download.pytorch.org/whl/cu118
pip install numpy>=1.24.0 scipy>=1.10.0 psutil>=5.9.0
```

Для CUDA 12.1:
```bash
pip install torch>=2.0.0 --index-url https://download.pytorch.org/whl/cu121
pip install numpy>=1.24.0 scipy>=1.10.0 psutil>=5.9.0
```

Проверка установки CUDA:
```python
import torch
print(torch.cuda.is_available())  # Должно вернуть True
print(torch.cuda.get_device_name(0))  # Название GPU
```

### 4. Запуск приложения

```bash
python run.py
```

Откройте браузер: http://127.0.0.1:5000

## ⚙️ Конфигурация

### Переменные окружения

Создайте файл `.env` в папке `src/`:

```env
# GPU Optimization Settings
GPU_OPTIMIZATION=True
GPU_TSP_METHOD=hybrid
GPU_MAX_ITERATIONS=50
GPU_NUM_STARTS=4

# Flask Settings
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here
```

### Параметры конфигурации

| Параметр | Описание | Значения | По умолчанию |
|----------|----------|----------|--------------|
| `GPU_OPTIMIZATION` | Включить GPU оптимизацию | True/False | True |
| `GPU_TSP_METHOD` | Метод оптимизации | nearest, 2opt, hybrid, parallel | hybrid |
| `GPU_MAX_ITERATIONS` | Максимум итераций для 2-opt | 10-200 | 50 |
| `GPU_NUM_STARTS` | Количество стартовых точек для parallel | 2-8 | 4 |

## 🎮 Использование

### 1. Выбор режима оптимизации

На главной странице выберите режим:
- ☁️ **Облачный (YandexGPT)** - требует API ключи Яндекса
- 🚀 **Локальный GPU** - работает без API ключей, использует ваш GPU

### 2. Облачный режим

1. Введите API-ключ Яндекс (сервисный аккаунт с ролью `ai.languageModels.user`)
2. Введите Folder ID каталога Yandex Cloud
3. (Опционально) Введите ключ Геокодера
4. Введите адреса
5. Нажмите "Оптимизировать маршрут"

### 3. Локальный GPU режим

1. Выберите режим "Локальный GPU"
2. Введите адреса (API ключи не требуются!)
3. Нажмите "Оптимизировать маршрут"
4. Система автоматически определит доступность GPU

### 4. Просмотр метрик производительности

После оптимизации отобразятся:
- Общее расстояние маршрута
- Время выполнения оптимизации
- Использованное устройство (GPU/CPU)
- Метод оптимизации

## 📊 Сравнение режимов

| Характеристика | Облачный (YandexGPT) | Локальный GPU |
|----------------|----------------------|---------------|
| Скорость | 10-30 сек | 0.1-2 сек |
| Требуется интернет | Да | Нет |
| Требуется API ключ | Да | Нет |
| Точность | Высокая (AI) | Хорошая (эвристика) |
| Стоимость | Платно (API) | Бесплатно |
| Масштабируемость | Зависит от API | Зависит от GPU |

## 🔍 Профилирование и мониторинг

### Проверка статуса GPU

GET запрос к `/api/gpu-info` вернёт:
```json
{
  "success": true,
  "gpu_available": true,
  "device_info": {
    "cuda_available": true,
    "cuda_version": "11.8",
    "device_count": 1,
    "devices": [
      {
        "name": "NVIDIA GeForce RTX 3080",
        "memory_total_gb": 10.737,
        "memory_allocated_mb": 0,
        "memory_reserved_mb": 0
      }
    ]
  }
}
```

### Логирование производительности

При GPU оптимизации в консоли отображается:
- Время вычисления матрицы расстояний
- Время оптимизации маршрута
- Использование памяти GPU
- Загрузка CPU

## 🛠️ Устранение неполадок

### GPU не обнаружен

**Проблема:** `torch.cuda.is_available()` возвращает `False`

**Решения:**
1. Убедитесь, что у вас NVIDIA GPU
2. Установите правильную версию CUDA Toolkit
3. Обновите драйверы NVIDIA
4. Переустановите PyTorch с правильной версией CUDA

```bash
# Проверка CUDA
nvidia-smi

# Проверка PyTorch
python -c "import torch; print(torch.cuda.is_available())"
```

### Ошибка памяти GPU

**Проблема:** `CUDA out of memory`

**Решения:**
1. Уменьшите количество точек (< 1000)
2. Закройте другие приложения использующие GPU
3. Уменьшите `GPU_MAX_ITERATIONS`

### Медленная работа на CPU

Если GPU недоступен, система автоматически переключится на CPU. Для ускорения:
- Уменьшите количество точек
- Используйте метод `nearest` вместо `hybrid`
- Уменьшите `GPU_MAX_ITERATIONS` до 20-30

## 📈 Бенчмарки

Тестирование на NVIDIA RTX 3080 (10GB):

| Количество точек | CPU (сек) | GPU (сек) | Ускорение |
|------------------|-----------|-----------|-----------|
| 10 | 0.05 | 0.02 | 2.5x |
| 50 | 0.8 | 0.08 | 10x |
| 100 | 3.2 | 0.15 | 21x |
| 500 | 85.0 | 0.8 | 106x |
| 1000 | 340.0 | 2.1 | 162x |

## 🏗️ Архитектура GPU оптимизатора

### Компоненты

1. **GPUTSPOptimizer** (`app/services/gpu_optimizer.py`)
   - Вычисление матрицы расстояний на GPU (PyTorch tensors)
   - Nearest Neighbor алгоритм с GPU ускорением
   - 2-opt улучшение с batch processing
   - Параллельные вычисления с разных стартовых точек

2. **Алгоритмы**
   - **Matrix Distance Calculation**: `torch.cdist()` для GPU вычислений
   - **Nearest Neighbor**: Поиск минимума через `torch.argmin()` на GPU
   - **2-opt**: Batch обработка пар рёбер для параллельного улучшения
   - **Memory Management**: Автоматическое управление памятью GPU

### Оптимизации

- **Batch Processing**: Обработка множества пар рёбер одновременно
- **GPU Tensors**: Все вычисления выполняются на GPU
- **Memory Profiling**: Мониторинг использования памяти
- **Fallback to CPU**: Автоматическое переключение если GPU недоступен

## 🔐 Безопасность

⚠️ **Важно:**
- API ключи сохраняются в текстовых файлах (не для production!)
- Для production используйте переменные окружения
- Не коммитьте файлы с ключами в Git

Рекомендации для production:
```bash
# Используйте .env файл
echo "YANDEX_API_KEY=your_key" > .env
echo "YANDEX_FOLDER_ID=your_folder" >> .env

# Добавьте в .gitignore
echo "*.txt" >> .gitignore
echo ".env" >> .gitignore
```

## 📝 API Endpoints

| Method | Endpoint | Описание |
|--------|----------|----------|
| GET | `/` | Главная страница |
| POST | `/api/optimize` | Оптимизация маршрута |
| POST | `/api/upload-excel` | Загрузка Excel файла |
| GET | `/api/download-template` | Скачивание шаблона |
| GET | `/api/gpu-info` | Информация о GPU |

### Пример запроса GPU оптимизации

```bash
curl -X POST http://localhost:5000/api/optimize \
  -H "Content-Type: application/json" \
  -d '{
    "optimization_mode": "gpu",
    "addresses": [
      "г. Москва, ул. Тверская, д. 1",
      "г. Москва, Красная площадь, 1",
      "г. Москва, Ленинградский проспект, 31"
    ],
    "gpu_method": "hybrid"
  }'
```

## 🤝 Вклад в проект

1. Fork репозиторий
2. Создайте ветку (`git checkout -b feature/amazing-feature`)
3. Commit изменения (`git commit -m 'Add amazing feature'`)
4. Push в ветку (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## 📄 Лицензия

MIT License

## 👥 Авторы

Разработано с использованием:
- Flask (Python Web Framework)
- PyTorch (Deep Learning Framework)
- YandexGPT (Cloud AI)
- Yandex Maps API

## 📞 Поддержка

При возникновении проблем:
1. Проверьте логи в консоли
2. Убедитесь, что все зависимости установлены
3. Проверьте доступность GPU: `python -c "import torch; print(torch.cuda.is_available())"`
4. Создайте Issue в репозитории

---

**Версия:** 2.0.0 (с GPU поддержкой)  
**Последнее обновление:** 2026
