import requests
import json
import re

YANDEX_GPT_URL = 'https://llm.api.cloud.yandex.net/foundationModels/v1/completion'
YANDEX_TIMEOUT = 60

def optimize_route(folder_id, api_key, points, start_point=None):
    try:
        print(f"Optimizing {len(points)} points with YandexGPT...")
        if start_point:
            print(f"Start point: {start_point['address']}")
        
        points_info = []
        for i, p in enumerate(points):
            points_info.append(f"{i+1}. {p['address']} (координаты: {p['lat']}, {p['lon']})")
        
        if start_point:
            prompt = f"""Ты - оптимизатор маршрутов. Твоя задача - определить оптимальный порядок посещения точек для минимизации общего расстояния.

Точка старта (с неё начинается маршрут, НЕ включай её в результат):
{start_point['address']} (координаты: {start_point['lat']}, {start_point['lon']})

Список точек для посещения ({len(points)} штук):
{chr(10).join(points_info)}

Найди оптимальный порядок посещения точек, начиная от точки старта.
Верни ТОЛЬКО JSON-массив с порядковыми номерами точек в оптимальной последовательности от 1 до {len(points)}.
Каждый номер должен быть уникальным.
Пример для 3 точек: [2, 1, 3]
Пример для 4 точек: [3, 1, 4, 2]

Верни только JSON-массив чисел от 1 до {len(points)}, без объяснений."""
        else:
            prompt = f"""Ты - оптимизатор маршрутов. Твоя задача - определить оптимальный порядок посещения точек для минимизации общего расстояния.

Список точек ({len(points)} штук):
{chr(10).join(points_info)}

Верни ТОЛЬКО JSON-массив с порядковыми номерами точек в оптимальной последовательности от 1 до {len(points)}.
Каждый номер должен быть уникальным.
Пример для 3 точек: [2, 1, 3]
Пример для 4 точек: [3, 1, 4, 2]

Верни только JSON-массив чисел от 1 до {len(points)}, без объяснений."""

        headers = {
            'Authorization': f'Api-Key {api_key}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'modelUri': f'gpt://{folder_id}/yandexgpt/latest',
            'completionOptions': {
                'stream': False,
                'temperature': 0.3,
                'maxTokens': 500
            },
            'messages': [
                {
                    'role': 'system',
                    'text': 'Ты - оптимизатор маршрутов. Отвечай только JSON-массивами.'
                },
                {
                    'role': 'user',
                    'text': prompt
                }
            ]
        }
        
        print(f"Sending request to YandexGPT (folder: {folder_id})...")
        response = requests.post(
            YANDEX_GPT_URL,
            headers=headers,
            json=data,
            timeout=YANDEX_TIMEOUT
        )
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 401:
            return {'error': 'Неверный API-ключ Яндекс'}
        
        if response.status_code == 403:
            return {'error': 'Нет доступа к YandexGPT. Проверьте Folder ID'}
        
        if response.status_code == 429:
            return {'error': 'Превышен лимит запросов к Яндекс'}
        
        if response.status_code != 200:
            try:
                err_data = response.json()
                err_msg = err_data.get('error', {}).get('message', response.text)
            except:
                err_msg = response.text
            return {'error': f'Ошибка API ({response.status_code}): {err_msg}'}
        
        result = response.json()
        
        if 'error' in result:
            return {'error': result['error'].get('message', 'Ошибка YandexGPT')}
        
        content = result['result']['alternatives'][0]['message']['text']
        print(f"YandexGPT Response: {content}")
        
        json_match = re.search(r'\[.*?\]', content, re.DOTALL)
        if json_match:
            order = json.loads(json_match.group())
            print(f"Parsed order: {order}")
        else:
            print("No JSON array found in response")
            return {'error': 'Не удалось распарсить ответ AI'}
        
        if not isinstance(order, list):
            return {'error': 'Некорректный формат ответа'}
        
        order_set = set(order)
        expected_set = set(range(1, len(points) + 1))
        
        if order_set != expected_set:
            print(f"Invalid order: expected {expected_set}, got {order_set}")
            order = list(range(1, len(points) + 1))
            print(f"Using default order: {order}")
        
        reordered_points = []
        route_info = []
        
        if start_point:
            reordered_points.append(start_point)
            route_info.append({
                'number': 1,
                'address': start_point['address'],
                'lat': start_point['lat'],
                'lon': start_point['lon'],
                'is_start': True
            })
        
        for idx in order:
            if 1 <= idx <= len(points):
                point = points[idx - 1]
                reordered_points.append(point)
                route_info.append({
                    'number': len(route_info) + 1,
                    'address': point['address'],
                    'lat': point['lat'],
                    'lon': point['lon']
                })
        
        return {
            'route': route_info,
            'points': reordered_points
        }
        
    except requests.Timeout:
        return {'error': 'Таймаут запроса к YandexGPT'}
    except json.JSONDecodeError:
        return {'error': 'Ошибка разбора ответа AI'}
    except Exception as e:
        print(f"Exception: {type(e).__name__}: {e}")
        return {'error': f'Ошибка оптимизации: {str(e)}'}
