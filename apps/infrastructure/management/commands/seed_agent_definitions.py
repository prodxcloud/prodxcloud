"""
Seed AgentDefinition table with default agent types (cloud, coding, cost, etc.).
Run: python manage.py seed_agent_definitions
"""
from django.core.management.base import BaseCommand
from apps.infrastructure.models import AgentDefinition


DEFAULT_AGENTS = [
    {'agent_id': 'cloud', 'name': 'Cloud Agent', 'agent_type': 'infrastructure',
     'description': 'Infrastructure and cloud provisioning agent', 'default_model_id': 'gemini-3-flash',
     'endpoint_path': '/api/v3/ai/cloud-agent', 'capabilities': ['provision', 'terraform', 'aws', 'gcp', 'azure']},
    {'agent_id': 'coding', 'name': 'Coding Agent', 'agent_type': 'coding',
     'description': 'Code generation and refactoring agent', 'default_model_id': 'gpt-4o-mini',
     'endpoint_path': '/api/v3/ai/coding-agent', 'capabilities': ['code_gen', 'refactor', 'terraform']},
    {'agent_id': 'cost', 'name': 'Cost Agent', 'agent_type': 'analytics',
     'description': 'Cloud cost optimization and analysis agent', 'default_model_id': 'gemini-3-flash',
     'endpoint_path': '/api/v3/ai/cost-agent', 'capabilities': ['cost_analysis', 'optimization']},
    {'agent_id': 'kubernetes', 'name': 'Kubernetes Agent', 'agent_type': 'infrastructure',
     'description': 'Kubernetes deployment and management agent', 'default_model_id': 'gemini-3-flash',
     'endpoint_path': '/api/v3/ai/kubernetes-agent', 'capabilities': ['k8s', 'deploy', 'scale']},
    {'agent_id': 'networking', 'name': 'Networking Agent', 'agent_type': 'infrastructure',
     'description': 'Network configuration and security agent', 'default_model_id': 'gemini-3-flash',
     'endpoint_path': '/api/v3/ai/networking-agent', 'capabilities': ['network', 'security', 'dns']},
    {'agent_id': 'observability', 'name': 'Observability Agent', 'agent_type': 'analytics',
     'description': 'Monitoring, logs, and metrics analysis agent', 'default_model_id': 'gemini-3-flash',
     'endpoint_path': '/api/v3/ai/observability-agent', 'capabilities': ['metrics', 'logs', 'alerts']},
    {'agent_id': 'voice', 'name': 'Voice Agent', 'agent_type': 'voice',
     'description': 'Speech-to-speech voice assistant agent', 'default_model_id': 'qwen3-omni',
     'endpoint_path': '/api/v3/ai/voice-agent', 'capabilities': ['asr', 'tts', 'omni']},
    {'agent_id': 'sql', 'name': 'SQL Agent', 'agent_type': 'analytics',
     'description': 'Database query and schema agent', 'default_model_id': 'gpt-4o-mini',
     'endpoint_path': '/api/v3/ai/sql-agent', 'capabilities': ['sql', 'schema', 'reporting']},
    {'agent_id': 'marketing', 'name': 'Marketing Agent', 'agent_type': 'general',
     'description': 'Marketing content and campaigns agent', 'default_model_id': 'gemini-3-flash',
     'endpoint_path': '/api/v3/ai/marketing-agent', 'capabilities': ['content', 'campaigns']},
    {'agent_id': 'prompts', 'name': 'Prompts Agent', 'agent_type': 'general',
     'description': 'Prompt engineering and optimization agent', 'default_model_id': 'gpt-4o-mini',
     'endpoint_path': '/api/v3/ai/prompts-agent', 'capabilities': ['prompts', 'optimization']},
    {'agent_id': 'orchestrator', 'name': 'Orchestrator Agent', 'agent_type': 'infrastructure',
     'description': 'Multi-agent orchestration and routing', 'default_model_id': 'gemini-3-flash',
     'endpoint_path': '/api/v3/ai/orchestrator-agent', 'capabilities': ['orchestration', 'routing']},
]


class Command(BaseCommand):
    help = 'Seed AgentDefinition with default agent types'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='Show what would be seeded without writing')
        parser.add_argument('--reset', action='store_true', help='Deactivate existing agents before seeding')

    def handle(self, *args, **options):
        dry_run = options.get('dry_run', False)
        reset = options.get('reset', False)
        created = updated = 0

        if reset and not dry_run:
            AgentDefinition.objects.filter(is_system=True).update(is_active=False)
            self.stdout.write('Deactivated existing system agents')

        for data in DEFAULT_AGENTS:
            agent_id = data['agent_id']
            defaults = {
                'name': data['name'],
                'agent_type': data['agent_type'],
                'description': data.get('description', ''),
                'default_model_id': data.get('default_model_id'),
                'endpoint_path': data.get('endpoint_path'),
                'capabilities': data.get('capabilities', []),
                'mcp_servers': data.get('mcp_servers', []),
                'is_system': True,
                'is_active': True,
            }
            if dry_run:
                self.stdout.write(f'Would seed: {agent_id} ({data["name"]})')
                created += 1
                continue
            obj, created_flag = AgentDefinition.objects.update_or_create(
                agent_id=agent_id,
                defaults=defaults,
            )
            if created_flag:
                created += 1
            else:
                updated += 1

        if dry_run:
            self.stdout.write(self.style.SUCCESS(f'Dry run: would seed {len(DEFAULT_AGENTS)} agents'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Seeded: {created} created, {updated} updated'))
