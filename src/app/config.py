import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Yandex API Configuration
    OPENROUTER_API_URL = 'https://openrouter.ai/api/v1/chat/completions'
    OPENROUTER_MODEL = 'anthropic/claude-3-haiku'
    OPENROUTER_TIMEOUT = 60
    
    NOMINATIM_API_URL = 'https://nominatim.openstreetmap.org/search'
    NOMINATIM_TIMEOUT = 10
    
    # GPU Optimization Settings
    GPU_OPTIMIZATION_ENABLED = os.environ.get('GPU_OPTIMIZATION', 'True').lower() == 'true'
    GPU_TSP_METHOD = os.environ.get('GPU_TSP_METHOD', 'hybrid')  # nearest, 2opt, hybrid, parallel
    GPU_MAX_ITERATIONS = int(os.environ.get('GPU_MAX_ITERATIONS', '50'))
    GPU_NUM_STARTS = int(os.environ.get('GPU_NUM_STARTS', '4'))
