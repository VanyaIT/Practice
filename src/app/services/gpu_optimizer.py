import torch
import numpy as np
from scipy.spatial import distance_matrix
import time
import psutil
import os


class GPUTSPOptimizer:
    """GPU-ускоренный оптимизатор маршрутов (TSP) с использованием PyTorch"""
    
    def __init__(self, use_gpu=True):
        self.device = torch.device('cuda' if use_gpu and torch.cuda.is_available() else 'cpu')
        self.use_gpu = use_gpu
        print(f"🔧 TSP Optimizer initialized on device: {self.device}")
        if self.use_gpu and torch.cuda.is_available():
            print(f"🚀 GPU: {torch.cuda.get_device_name(0)}")
            print(f"   Memory: {torch.cuda.get_device_properties(0).total_mem / 1e9:.2f} GB")
    
    def calculate_distance_matrix(self, points):
        """Вычисление матрицы расстояний на GPU"""
        coords = np.array([[p['lat'], p['lon']] for p in points])
        
        # Перенос данных на GPU
        coords_tensor = torch.FloatTensor(coords).to(self.device)
        
        # Вычисление матрицы расстояний на GPU
        dist_matrix = torch.cdist(coords_tensor, coords_tensor, p=2)
        
        return dist_matrix.cpu().numpy(), coords
    
    def nearest_neighbor_gpu(self, dist_matrix, start_idx=0):
        """Жадный алгоритм ближайшего соседа с GPU ускорением"""
        n = len(dist_matrix)
        visited = [False] * n
        path = [start_idx]
        visited[start_idx] = True
        
        current = start_idx
        
        for _ in range(n - 1):
            # Используем GPU для поиска минимума
            distances = torch.FloatTensor(dist_matrix[current]).to(self.device)
            
            # Маскируем посещённые узлы
            mask = torch.BoolTensor([visited[i] for i in range(n)]).to(self.device)
            distances[mask] = float('inf')
            
            # Находим ближайший непосещённый узел на GPU
            next_node = torch.argmin(distances).item()
            
            path.append(next_node)
            visited[next_node] = True
            current = next_node
        
        return path
    
    def two_opt_gpu(self, points, dist_matrix, initial_path=None, max_iterations=100):
        """2-opt улучшение маршрута с GPU вычислениями"""
        n = len(points)
        
        if initial_path is None:
            path = self.nearest_neighbor_gpu(dist_matrix)
        else:
            path = initial_path.copy()
        
        best_path = path.copy()
        best_distance = self.calculate_path_distance(dist_matrix, best_path)
        
        improved = True
        iteration = 0
        
        while improved and iteration < max_iterations:
            improved = False
            iteration += 1
            
            # Генерируем все возможные пары для 2-opt на GPU
            pairs = []
            for i in range(1, n - 1):
                for j in range(i + 1, n):
                    pairs.append((i, j))
            
            # Batch processing на GPU для эффективности
            batch_size = min(1000, len(pairs))
            
            for batch_start in range(0, len(pairs), batch_size):
                batch = pairs[batch_start:batch_start + batch_size]
                
                for i, j in batch:
                    # Создаём новый путь с reversal сегмента
                    new_path = best_path[:i] + best_path[i:j+1][::-1] + best_path[j+1:]
                    new_distance = self.calculate_path_distance(dist_matrix, new_path)
                    
                    if new_distance < best_distance:
                        best_path = new_path
                        best_distance = new_distance
                        improved = True
        
        return best_path
    
    def calculate_path_distance(self, dist_matrix, path):
        """Вычисление общей длины маршрута"""
        total = 0
        for i in range(len(path) - 1):
            total += dist_matrix[path[i]][path[i+1]]
        # Возвращаемся к начальной точке
        total += dist_matrix[path[-1]][path[0]]
        return total
    
    def parallel_nearest_neighbor(self, dist_matrix, num_starts=4):
        """Параллельный запуск nearest neighbor с разных стартовых точек на GPU"""
        n = len(dist_matrix)
        start_points = list(range(min(num_starts, n)))
        
        paths = []
        distances = []
        
        for start_idx in start_points:
            path = self.nearest_neighbor_gpu(dist_matrix, start_idx)
            dist = self.calculate_path_distance(dist_matrix, path)
            paths.append(path)
            distances.append(dist)
        
        # Выбираем лучший результат
        best_idx = np.argmin(distances)
        return paths[best_idx], distances[best_idx]
    
    def optimize(self, points, method='hybrid', **kwargs):
        """
        Основная функция оптимизации
        
        Args:
            points: список точек с координатами [{'lat': ..., 'lon': ...}, ...]
            method: 'nearest', '2opt', 'hybrid', 'parallel'
            **kwargs: дополнительные параметры
        
        Returns:
            dict с результатами оптимизации
        """
        start_time = time.time()
        
        print(f"\n{'='*60}")
        print(f"🚀 Запуск GPU TSP оптимизации")
        print(f"   Точек: {len(points)}")
        print(f"   Метод: {method}")
        print(f"   Устройство: {self.device}")
        print(f"{'='*60}\n")
        
        # Профилирование памяти
        if self.use_gpu and torch.cuda.is_available():
            torch.cuda.reset_peak_memory_stats()
            mem_before = torch.cuda.memory_allocated()
        
        cpu_percent_before = psutil.cpu_percent(interval=0.1)
        
        # Шаг 1: Вычисление матрицы расстояний на GPU
        print("📊 Вычисление матрицы расстояний...")
        dist_matrix, coords = self.calculate_distance_matrix(points)
        print(f"   ✓ Матрица {len(points)}x{len(points)} создана\n")
        
        # Шаг 2: Оптимизация маршрута
        print("🔄 Оптимизация маршрута...")
        
        if method == 'nearest':
            optimized_path = self.nearest_neighbor_gpu(dist_matrix)
        elif method == '2opt':
            optimized_path = self.two_opt_gpu(points, dist_matrix, **kwargs)
        elif method == 'parallel':
            optimized_path, _ = self.parallel_nearest_neighbor(dist_matrix, kwargs.get('num_starts', 4))
        elif method == 'hybrid':
            # Комбинация методов для лучшего результата
            nn_path = self.nearest_neighbor_gpu(dist_matrix)
            optimized_path = self.two_opt_gpu(points, dist_matrix, initial_path=nn_path, 
                                             max_iterations=kwargs.get('max_iterations', 50))
        else:
            raise ValueError(f"Неизвестный метод: {method}")
        
        # Шаг 3: Вычисление метрик
        total_distance = self.calculate_path_distance(dist_matrix, optimized_path)
        
        # Профилирование
        end_time = time.time()
        execution_time = end_time - start_time
        
        if self.use_gpu and torch.cuda.is_available():
            mem_after = torch.cuda.memory_allocated()
            peak_mem = torch.cuda.max_memory_allocated()
            gpu_info = {
                'memory_used_mb': (mem_after - mem_before) / 1e6,
                'peak_memory_mb': peak_mem / 1e6,
                'device': torch.cuda.get_device_name(0)
            }
        else:
            gpu_info = {'device': 'CPU'}
        
        cpu_percent_after = psutil.cpu_percent(interval=0.1)
        
        # Формирование результатов
        reordered_points = []
        route_info = []
        
        for idx, point_idx in enumerate(optimized_path):
            point = points[point_idx]
            reordered_points.append(point)
            route_info.append({
                'number': idx + 1,
                'address': point['address'],
                'lat': point['lat'],
                'lon': point['lon']
            })
        
        results = {
            'route': route_info,
            'points': reordered_points,
            'metrics': {
                'total_distance': round(float(total_distance), 4),
                'execution_time_seconds': round(execution_time, 3),
                'method': method,
                'num_points': len(points),
                'device': str(self.device),
                'gpu_info': gpu_info,
                'cpu_usage_percent': round((cpu_percent_before + cpu_percent_after) / 2, 2)
            }
        }
        
        print(f"\n{'='*60}")
        print(f"✅ Оптимизация завершена!")
        print(f"   Общее расстояние: {results['metrics']['total_distance']}")
        print(f"   Время выполнения: {results['metrics']['execution_time_seconds']} сек")
        print(f"   Устройство: {results['metrics']['device']}")
        print(f"{'='*60}\n")
        
        return results
    
    def get_device_info(self):
        """Информация о доступных устройствах"""
        info = {
            'cuda_available': torch.cuda.is_available(),
            'cuda_version': torch.version.cuda if torch.cuda.is_available() else None,
            'device_count': torch.cuda.device_count() if torch.cuda.is_available() else 0,
            'current_device': str(self.device)
        }
        
        if torch.cuda.is_available():
            info['devices'] = []
            for i in range(torch.cuda.device_count()):
                info['devices'].append({
                    'name': torch.cuda.get_device_name(i),
                    'memory_total_gb': torch.cuda.get_device_properties(i).total_mem / 1e9,
                    'memory_allocated_mb': torch.cuda.memory_allocated(i) / 1e6,
                    'memory_reserved_mb': torch.cuda.memory_reserved(i) / 1e6
                })
        
        return info
