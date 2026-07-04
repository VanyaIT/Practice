"""
Скрипт для проверки доступности GPU и тестирования оптимизатора
"""
import sys
import torch
import numpy as np

def check_python_version():
    """Проверка версии Python"""
    print("=" * 60)
    print("🐍 Проверка версии Python")
    print("=" * 60)
    version = sys.version
    print(f"Версия: {version}")
    
    if sys.version_info < (3, 10):
        print("❌ Требуется Python 3.10 или выше!")
        return False
    else:
        print("✅ Версия Python подходит")
        return True

def check_pytorch():
    """Проверка установки PyTorch"""
    print("\n" + "=" * 60)
    print("🔥 Проверка PyTorch")
    print("=" * 60)
    
    try:
        print(f"Версия PyTorch: {torch.__version__}")
        print("✅ PyTorch установлен")
        return True
    except ImportError:
        print("❌ PyTorch не установлен!")
        print("Установите: pip install torch>=2.0.0")
        return False

def check_cuda():
    """Проверка доступности CUDA"""
    print("\n" + "=" * 60)
    print("🎮 Проверка CUDA/GPU")
    print("=" * 60)
    
    cuda_available = torch.cuda.is_available()
    
    if cuda_available:
        print("✅ CUDA доступна!")
        print(f"Версия CUDA: {torch.version.cuda}")
        print(f"Количество GPU: {torch.cuda.device_count()}")
        
        for i in range(torch.cuda.device_count()):
            print(f"\nGPU {i}:")
            print(f"  Название: {torch.cuda.get_device_name(i)}")
            props = torch.cuda.get_device_properties(i)
            print(f"  Память: {props.total_mem / 1e9:.2f} GB")
            print(f"  Compute Capability: {props.major}.{props.minor}")
        
        # Тестовое вычисление на GPU
        print("\n🧪 Тестовое вычисление на GPU...")
        try:
            x = torch.randn(1000, 1000).cuda()
            y = torch.randn(1000, 1000).cuda()
            z = torch.mm(x, y)
            print("✅ Вычисления на GPU работают корректно!")
            return True
        except Exception as e:
            print(f"❌ Ошибка вычислений на GPU: {e}")
            return False
    else:
        print("⚠️  CUDA недоступна")
        print("\nВозможные причины:")
        print("  - Нет NVIDIA GPU")
        print("  - Не установлены драйверы NVIDIA")
        print("  - Не установлен CUDA Toolkit")
        print("  - Неправильная версия PyTorch")
        print("\nПриложение будет работать на CPU (медленнее)")
        return False

def check_dependencies():
    """Проверка остальных зависимостей"""
    print("\n" + "=" * 60)
    print("📦 Проверка зависимостей")
    print("=" * 60)
    
    dependencies = {
        'numpy': 'NumPy',
        'scipy': 'SciPy',
        'psutil': 'PSUtil',
        'flask': 'Flask',
        'requests': 'Requests',
        'openpyxl': 'OpenPyXL'
    }
    
    all_installed = True
    
    for package, name in dependencies.items():
        try:
            __import__(package)
            print(f"✅ {name} установлен")
        except ImportError:
            print(f"❌ {name} НЕ установлен")
            all_installed = False
    
    return all_installed

def test_gpu_optimizer():
    """Тестирование GPU оптимизатора"""
    print("\n" + "=" * 60)
    print("🚀 Тестирование GPU TSP оптимизатора")
    print("=" * 60)
    
    try:
        from app.services.gpu_optimizer import GPUTSPOptimizer
        
        # Создание тестовых точек
        print("\n📊 Создание тестовых данных...")
        test_points = [
            {'address': f'Точка {i}', 'lat': 55.7558 + i * 0.01, 'lon': 37.6173 + i * 0.01}
            for i in range(20)
        ]
        
        # Инициализация оптимизатора
        print("⚙️  Инициализация оптимизатора...")
        optimizer = GPUTSPOptimizer(use_gpu=True)
        
        print(f"   Устройство: {optimizer.device}")
        
        # Запуск оптимизации
        print("\n🔄 Запуск оптимизации...")
        result = optimizer.optimize(test_points, method='hybrid', max_iterations=10)
        
        print("\n✅ Оптимизация завершена успешно!")
        print(f"   Метод: {result['metrics']['method']}")
        print(f"   Время: {result['metrics']['execution_time_seconds']} сек")
        print(f"   Расстояние: {result['metrics']['total_distance']}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Ошибка тестирования: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Главная функция проверки"""
    print("\n" + "=" * 60)
    print("🔍 ПРОВЕРКА СИСТЕМЫ ДЛЯ GPU ОПТИМИЗАТОРА")
    print("=" * 60 + "\n")
    
    results = []
    
    # Проверки
    results.append(("Python", check_python_version()))
    results.append(("PyTorch", check_pytorch()))
    results.append(("CUDA/GPU", check_cuda()))
    results.append(("Зависимости", check_dependencies()))
    
    # Итоговый отчёт
    print("\n" + "=" * 60)
    print("📋 ИТОГОВЫЙ ОТЧЁТ")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {name}")
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("\n🎉 Все проверки пройдены! Система готова к работе.")
        
        # Спрашиваем о тестировании
        test_now = input("\nЗапустить тестирование оптимизатора? (y/n): ")
        if test_now.lower() == 'y':
            test_gpu_optimizer()
    else:
        print("\n⚠️  Некоторые проверки не пройдены.")
        print("Следуйте инструкциям выше для устранения проблем.")
    
    print("\n" + "=" * 60 + "\n")

if __name__ == '__main__':
    main()
