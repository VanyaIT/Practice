from flask import Blueprint, render_template, request, jsonify, current_app, send_file
import traceback
import os
import io

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
YANDEX_KEY_FILE = os.path.join(BASE_DIR, 'yandex_key.txt')
YANDEX_FOLDER_FILE = os.path.join(BASE_DIR, 'yandex_folder.txt')
GEOCODE_KEY_FILE = os.path.join(BASE_DIR, 'geocode_key.txt')

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    yandex_key = ''
    yandex_folder = ''
    geocode_key = ''
    if os.path.exists(YANDEX_KEY_FILE):
        with open(YANDEX_KEY_FILE, 'r', encoding='utf-8') as f:
            yandex_key = f.read().strip()
    if os.path.exists(YANDEX_FOLDER_FILE):
        with open(YANDEX_FOLDER_FILE, 'r', encoding='utf-8') as f:
            yandex_folder = f.read().strip()
    if os.path.exists(GEOCODE_KEY_FILE):
        with open(GEOCODE_KEY_FILE, 'r', encoding='utf-8') as f:
            geocode_key = f.read().strip()
    return render_template('index.html', saved_yandex_key=yandex_key, saved_yandex_folder=yandex_folder, saved_geocode_key=geocode_key)

@bp.route('/api/optimize', methods=['POST'])
def optimize():
    print("=" * 50)
    print("OPTIMIZE REQUEST RECEIVED")
    print("=" * 50)
    try:
        data = request.get_json()
        print(f"Data received: {data}")
        
        yandex_key = data.get('yandex_key', '').strip()
        yandex_folder = data.get('yandex_folder', '').strip()
        geocode_key = data.get('geocode_key', '').strip()
        start_point = data.get('start_point', '').strip()
        addresses = data.get('addresses', [])
        optimization_mode = data.get('optimization_mode', 'cloud')  # 'cloud' or 'gpu'
        gpu_method = data.get('gpu_method', current_app.config.get('GPU_TSP_METHOD', 'hybrid'))
        
        print(f"Optimization mode: {optimization_mode}")
        print(f"Yandex key length: {len(yandex_key)}")
        print(f"Yandex folder: {yandex_folder}")
        print(f"Geocode key length: {len(geocode_key)}")
        print(f"Start point: {start_point}")
        print(f"Addresses count: {len(addresses)}")
        
        if yandex_key:
            with open(YANDEX_KEY_FILE, 'w', encoding='utf-8') as f:
                f.write(yandex_key)
        if yandex_folder:
            with open(YANDEX_FOLDER_FILE, 'w', encoding='utf-8') as f:
                f.write(yandex_folder)
        if geocode_key:
            with open(GEOCODE_KEY_FILE, 'w', encoding='utf-8') as f:
                f.write(geocode_key)
        
        if not addresses or len(addresses) < 2:
            return jsonify({'error': 'E002', 'message': 'Введите минимум 2 адреса'}), 400
        
        addresses = [a.strip() for a in addresses if a.strip()]
        
        print("Importing geocoder...")
        from app.services.geocoder_ai import geocode_addresses_ai
        print("Imports done")
        
        print("Starting geocoding...")
        geocoded = geocode_addresses_ai(addresses, geocode_key if geocode_key else yandex_key)
        print(f"Geocoded result:")
        for g in geocoded:
            if g.get('error'):
                print(f"  ERROR: {g['address']} - {g['error']}")
            else:
                print(f"  OK: {g['address']} -> ({g['lat']}, {g['lon']})")
        
        print("Checking for failed addresses...")
        failed = [g for g in geocoded if g.get('error')]
        if failed:
            print(f"Failed addresses: {failed}")
            return jsonify({
                'error': 'E003',
                'message': f'Не удалось найти адреса: {", ".join(g["address"] for g in failed)}'
            }), 400
        
        print("Filtering valid geocoded...")
        valid_geocoded = [g for g in geocoded if not g.get('error')]
        print(f"Valid geocoded count: {len(valid_geocoded)}")
        
        start_point_geo = None
        if start_point:
            print(f"Geocoding start point: {start_point}")
            start_geocoded = geocode_addresses_ai([start_point], geocode_key if geocode_key else yandex_key)
            if start_geocoded and not start_geocoded[0].get('error'):
                start_point_geo = start_geocoded[0]
                print(f"  Start point: {start_point_geo['address']} -> ({start_point_geo['lat']}, {start_point_geo['lon']})")
            else:
                print(f"  Start point geocoding failed")
                return jsonify({'error': 'E003', 'message': f'Не удалось найти точку старта: {start_point}'}), 400
        
        # Выбор режима оптимизации
        if optimization_mode == 'gpu':
            print("Using GPU optimization mode")
            from app.services.gpu_optimizer import GPUTSPOptimizer
            
            optimizer = GPUTSPOptimizer(use_gpu=True)
            
            # Добавляем точку старта в список если она есть
            points_to_optimize = valid_geocoded.copy()
            if start_point_geo:
                points_to_optimize.insert(0, start_point_geo)
            
            optimized = optimizer.optimize(
                points_to_optimize,
                method=gpu_method,
                max_iterations=current_app.config.get('GPU_MAX_ITERATIONS', 50),
                num_starts=current_app.config.get('GPU_NUM_STARTS', 4)
            )
            
            # Если была точка старта, помечаем её
            if start_point_geo:
                optimized['route'][0]['is_start'] = True
            
            print(f"GPU Optimized result metrics: {optimized['metrics']}")
            
            return jsonify({
                'success': True,
                'route': optimized['route'],
                'points': optimized['points'],
                'metrics': optimized['metrics'],
                'mode': 'gpu'
            })
        else:
            # Облачная оптимизация через YandexGPT (оригинальный код)
            print("Using cloud optimization mode (YandexGPT)")
            
            if not yandex_key:
                return jsonify({'error': 'E001', 'message': 'Введите API-ключ Яндекс'}), 400
            
            if not yandex_folder:
                return jsonify({'error': 'E001', 'message': 'Введите Folder ID'}), 400
            
            print("Importing ai_optimizer...")
            from app.services.ai_optimizer import optimize_route
            print("Calling optimize_route...")
            optimized = optimize_route(yandex_folder, yandex_key, valid_geocoded, start_point_geo)
            print(f"Optimized result: {optimized}")
            
            if optimized.get('error'):
                return jsonify({'error': 'E004', 'message': optimized['error']}), 400
            
            return jsonify({
                'success': True,
                'route': optimized['route'],
                'points': optimized['points'],
                'mode': 'cloud'
            })
        
    except Exception as e:
        traceback.print_exc()
        print(f"ERROR: {type(e).__name__}: {e}")
        return jsonify({'error': 'E005', 'message': f'Ошибка сервера: {str(e)}'}), 500

@bp.route('/api/download-template', methods=['GET'])
def download_template():
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Адреса"
        
        header_font = Font(bold=True, size=12)
        header_alignment = Alignment(horizontal='center')
        
        ws['A1'] = "Адрес"
        ws['A1'].font = header_font
        ws['A1'].alignment = header_alignment
        
        examples = [
            "г. Москва, ул. Тверская, д. 1",
            "г. Санкт-Петербург, Невский проспект, д. 28",
            "г. Казань, ул. Баумана, д. 1",
            "г. Новосибирск, Красный проспект, д. 1"
        ]
        
        for i, example in enumerate(examples, start=2):
            ws[f'A{i}'] = example
        
        ws.column_dimensions['A'].width = 50
        
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='addresses_template.xlsx'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/api/upload-excel', methods=['POST'])
def upload_excel():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Файл не выбран'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Файл не выбран'}), 400
        
        if not (file.filename.endswith('.xlsx') or file.filename.endswith('.xls')):
            return jsonify({'error': 'Поддерживаются только файлы .xlsx и .xls'}), 400
        
        from openpyxl import load_workbook
        
        wb = load_workbook(file)
        ws = wb.active
        
        addresses = []
        for row in ws.iter_rows(min_row=1, values_only=True):
            if row[0] and str(row[0]).strip():
                address = str(row[0]).strip()
                if address.lower() != 'адрес':
                    addresses.append(address)
        
        return jsonify({'addresses': addresses})
        
    except Exception as e:
        return jsonify({'error': f'Ошибка обработки файла: {str(e)}'}), 500

@bp.route('/api/gpu-info', methods=['GET'])
def gpu_info():
    """Получение информации о GPU и доступных устройствах"""
    try:
        from app.services.gpu_optimizer import GPUTSPOptimizer
        
        optimizer = GPUTSPOptimizer(use_gpu=True)
        info = optimizer.get_device_info()
        
        return jsonify({
            'success': True,
            'gpu_available': info['cuda_available'],
            'device_info': info
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'gpu_available': False
        }), 500
