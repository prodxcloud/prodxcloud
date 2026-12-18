"""
Sync AI models from InfinityAI model_registry into AIModelRegistry table.
Run: python manage.py sync_ai_models
"""
from django.core.management.base import BaseCommand
from apps.infrastructure.models import AIModelRegistry


def get_models_from_infinity():
    """
    Attempt to load model registry from InfinityAI.
    Returns list of dicts with model_id, name, provider, etc.
    Falls back to minimal defaults if InfinityAI not available.
    """
    try:
        import sys
        infinity_path = None
        for p in sys.path:
            if 'InfinityAI' in p or 'infinityai' in p.lower():
                infinity_path = p
                break
        if not infinity_path:
            # Try sibling path
            from pathlib import Path
            base = Path(__file__).resolve().parent
            for _ in range(6):
                base = base.parent
                inf = base / 'InfinityAI' / 'app' / 'core' / 'model_registry.py'
                if inf.exists():
                    import importlib.util
                    spec = importlib.util.spec_from_file_location('model_registry', inf)
                    mod = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(mod)
                    models = []
                    for m in getattr(mod, 'ALL_MODELS', []):
                        models.append({
                            'model_id': m.id,
                            'name': m.name,
                            'provider': m.provider,
                            'model_type': m.model_type.value if hasattr(m.model_type, 'value') else str(m.model_type),
                            'capabilities': [c.value if hasattr(c, 'value') else str(c) for c in getattr(m, 'capabilities', [])],
                            'max_context_tokens': getattr(m, 'max_context_tokens', None),
                            'max_output_tokens': getattr(m, 'max_output_tokens', None),
                            'cost_per_1k_input': getattr(m, 'cost_per_1k_input', None),
                            'cost_per_1k_output': getattr(m, 'cost_per_1k_output', None),
                            'api_base_url': getattr(m, 'api_base_url', None),
                            'supports_streaming': getattr(m, 'supports_streaming', False),
                        })
                    return models
        # Direct import
        from app.core.model_registry import ALL_MODELS
        models = []
        for m in ALL_MODELS:
            models.append({
                'model_id': m.id,
                'name': m.name,
                'provider': m.provider,
                'model_type': m.model_type.value if hasattr(m.model_type, 'value') else str(m.model_type),
                'capabilities': [c.value if hasattr(c, 'value') else str(c) for c in getattr(m, 'capabilities', [])],
                'max_context_tokens': getattr(m, 'max_context_tokens', None),
                'max_output_tokens': getattr(m, 'max_output_tokens', None),
                'cost_per_1k_input': getattr(m, 'cost_per_1k_input', None),
                'cost_per_1k_output': getattr(m, 'cost_per_1k_output', None),
                'api_base_url': getattr(m, 'api_base_url', None),
                'supports_streaming': getattr(m, 'supports_streaming', False),
            })
        return models
    except Exception:
        pass

    # Fallback defaults
    return [
        {'model_id': 'gpt-4o-mini', 'name': 'GPT-4o Mini', 'provider': 'openai', 'model_type': 'llm',
         'capabilities': ['text_generation', 'chat', 'streaming'], 'max_context_tokens': 128000,
         'max_output_tokens': 16384, 'cost_per_1k_input': 0.00015, 'cost_per_1k_output': 0.0006,
         'api_base_url': None, 'supports_streaming': True},
        {'model_id': 'gemini-3-flash', 'name': 'Gemini 3 Flash', 'provider': 'gemini', 'model_type': 'llm',
         'capabilities': ['text_generation', 'chat', 'streaming'], 'max_context_tokens': 1000000,
         'max_output_tokens': 16384, 'cost_per_1k_input': 0.0001, 'cost_per_1k_output': 0.0004,
         'api_base_url': None, 'supports_streaming': True},
        {'model_id': 'qwen3-omni', 'name': 'Qwen3-Omni', 'provider': 'qwen', 'model_type': 'omni',
         'capabilities': ['speech_to_speech', 'streaming'], 'max_context_tokens': 32768,
         'max_output_tokens': 8192, 'cost_per_1k_input': 0.002, 'cost_per_1k_output': 0.006,
         'api_base_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1', 'supports_streaming': True},
    ]


class Command(BaseCommand):
    help = 'Sync AI models from InfinityAI model_registry into AIModelRegistry'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='Show what would be synced without writing')

    def handle(self, *args, **options):
        dry_run = options.get('dry_run', False)
        models_data = get_models_from_infinity()
        created = updated = 0

        for data in models_data:
            model_id = data['model_id']
            defaults = {
                'name': data['name'],
                'provider': data['provider'],
                'model_type': data['model_type'],
                'capabilities': data.get('capabilities', []),
                'max_context_tokens': data.get('max_context_tokens'),
                'max_output_tokens': data.get('max_output_tokens'),
                'cost_per_1k_input': data.get('cost_per_1k_input'),
                'cost_per_1k_output': data.get('cost_per_1k_output'),
                'api_base_url': data.get('api_base_url'),
                'supports_streaming': data.get('supports_streaming', False),
                'is_active': True,
            }
            if dry_run:
                self.stdout.write(f'Would upsert: {model_id} ({data["name"]})')
                created += 1
                continue
            obj, created_flag = AIModelRegistry.objects.update_or_create(
                model_id=model_id,
                defaults=defaults,
            )
            if created_flag:
                created += 1
            else:
                updated += 1

        if dry_run:
            self.stdout.write(self.style.SUCCESS(f'Dry run: would sync {len(models_data)} models'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Synced: {created} created, {updated} updated'))
