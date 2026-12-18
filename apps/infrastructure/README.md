# Infrastructure App Testing Guide

This README explains how to write and run focused unit tests for the `apps/infrastructure/` app. It includes a practical test plan and ready-to-copy snippets you can paste into `apps/infrastructure/tests.py`.

The goal is to unit test only our functions/classes without touching external systems. Tests should directly call model methods, serializer methods, and management command `handle()` implementations using Django utilities.

---

## Quick Start

- **Create/activate venv** (optional but recommended)
- **Install dependencies** (from the project root):
```bash
pip install -r requirements.txt
```
- **Run migrations** (from the project root):
```bash
python manage.py migrate
```
- **Run tests for this app only**:
```bash
python manage.py test apps.infrastructure -v 2
```
- **Optional: Run with coverage**:
```bash
coverage run manage.py test apps.infrastructure -v 2
coverage report -m
```

---

## Scope and Principles

- **Unit-level only**: call functions/methods on models, serializers, and command classes. No network calls.
- **Pure Django**: use `django.test.TestCase`, `call_command`, and in-memory operations.
- **Deterministic**: avoid time-based flakiness or external dependencies.

---

## What To Cover (Test Matrix)

- **Models** (`apps/infrastructure/models.py`):
  - **Workspace**: creation, defaults, `unique_together` (`user`, `name`), `__str__()`.
  - **CloudOperation**: choices, defaults, `__str__()`, simple JSON field round-trips.
  - **WorkflowDefinition**: creation, defaults, `status` choices, `__str__()`.
  - **IaCTemplate**: creation, `format` choices, required fields.
  - Note: The file contains many fields; keep tests focused on behavior (defaults/choices/str/index/constraints) rather than duplicating schema.

- **Management Commands** (`apps/infrastructure/management/commands/`):
  - `cleanup_failed_operations`: deletes records with `status='FAILED'`.
  - Others are present; if they follow a similar `handle()` pattern, prefer testing the command logic by preparing DB state and verifying results after `call_command()`.

- **Serializers** (`apps/infrastructure/serializers/`):
  - If serializers include validation or transformation, add unit tests that instantiate the serializer with minimal data and assert `is_valid()` and `validated_data`.
  - This repo has multiple serializer modules. Start with basic existence/validation tests if applicable.

---

## Test Data Setup

These models depend on `apps.users`:
- `User`
- `Organization`
- `InstaNodeBox`

Use Django utilities to create minimal instances. Example factories are embedded in the test snippets below.

---

## Copy-Paste Test Snippets

Paste these into `apps/infrastructure/tests.py`. You can run them as-is, and extend as needed.

```python
from django.test import TestCase
from django.core.management import call_command
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.users.models import Organization, InstaNodeBox
from apps.infrastructure.models import (
    Workspace,
    CloudOperation,
    WorkflowDefinition,
    IaCTemplate,
)


class BaseInfraTestCase(TestCase):
    def create_user_org(self):
        User = get_user_model()
        user = User.objects.create_user(
            email="user@vxcloud.io",
            password="pass12345",
        )
        org = Organization.objects.create(
            name="Acme", description="Test Org"
        )
        node = InstaNodeBox.objects.create(
            name="node-1", description="Test Node"
        )
        return user, org, node


class WorkspaceModelTests(BaseInfraTestCase):
    def test_workspace_creation_defaults_and_str(self):
        user, org, node = self.create_user_org()
        ws = Workspace.objects.create(
            name="DefaultWS",
            user=user,
            organization=org,
            insta_node=node,
            configuration={"k": "v"},
        )
        self.assertTrue(ws.is_active)
        self.assertTrue(ws.is_default_workspace)
        self.assertIsNotNone(ws.session_id)
        self.assertEqual(str(ws), f"{ws.name} - {ws.user.email}")

    def test_workspace_unique_together_user_name(self):
        user, org, node = self.create_user_org()
        Workspace.objects.create(name="DupWS", user=user, organization=org, insta_node=node)
        with self.assertRaises(Exception):
            # Rely on DB constraint raising on save; different org with same user+name should still violate
            Workspace.objects.create(name="DupWS", user=user, organization=org, insta_node=node)


class CloudOperationModelTests(BaseInfraTestCase):
    def test_cloud_operation_defaults_and_str(self):
        user, org, node = self.create_user_org()
        ws = Workspace.objects.create(name="W1", user=user, organization=org, insta_node=node)
        op = CloudOperation.objects.create(
            workspace=ws,
            resource_type="bucket",
            resource_name="assets",
            configuration={"tier": "standard"},
        )
        # Defaults
        self.assertEqual(op.operation_type, "PROVISION")
        self.assertEqual(op.status, "PENDING")
        self.assertEqual(op.environment, "PRODUCTION")
        # __str__
        self.assertIn("PROVISION", str(op))
        self.assertIn("bucket", str(op))
        self.assertIn("assets", str(op))

    def test_cloud_operation_json_fields_round_trip(self):
        user, org, node = self.create_user_org()
        ws = Workspace.objects.create(name="W2", user=user, organization=org, insta_node=node)
        state = {"ok": True, "at": timezone.now().isoformat()}
        op = CloudOperation.objects.create(
            workspace=ws,
            resource_type="vm",
            resource_name="vm-1",
            state_facts=state,
        )
        op.refresh_from_db()
        self.assertEqual(op.state_facts["ok"], True)


class WorkflowDefinitionModelTests(BaseInfraTestCase):
    def test_workflow_creation_defaults_and_str(self):
        user, org, _ = self.create_user_org()
        wf = WorkflowDefinition.objects.create(
            name="DeployPipeline",
            description="Demo",
            user=user,
        )
        self.assertEqual(wf.status, "PENDING")
        self.assertTrue(wf.is_active)
        self.assertEqual(str(wf), "DeployPipeline")


class IaCTemplateModelTests(BaseInfraTestCase):
    def test_iac_template_creation_and_choices(self):
        tpl = IaCTemplate.objects.create(
            name="vpc",
            description="VPC stack",
            format="terraform",
            source_code="terraform {}",
            version="1.0.0",
        )
        self.assertEqual(tpl.format, "terraform")
        self.assertTrue(tpl.is_active)


class ManagementCommandTests(BaseInfraTestCase):
    def test_cleanup_failed_operations_command(self):
        user, org, node = self.create_user_org()
        ws = Workspace.objects.create(name="W3", user=user, organization=org, insta_node=node)
        CloudOperation.objects.create(
            workspace=ws,
            resource_type="bucket",
            resource_name="b1",
            status="FAILED",
        )
        CloudOperation.objects.create(
            workspace=ws,
            resource_type="bucket",
            resource_name="b2",
            status="COMPLETED",
        )
        self.assertEqual(CloudOperation.objects.filter(status="FAILED").count(), 1)

        # Exercise: run the command under test
        call_command("cleanup_failed_operations")

        self.assertEqual(CloudOperation.objects.filter(status="FAILED").count(), 0)
        self.assertEqual(CloudOperation.objects.filter(status="COMPLETED").count(), 1)
```

---

## Adding Tests for Serializers (Optional)

If you want to extend coverage to serializers under `apps/infrastructure/serializers/`, add minimal instantiation and validation tests. For example:

```python
# Example pattern (adapt to actual serializer class and fields)
# from apps.infrastructure.serializers.workspace_serializers import WorkspaceSerializer
# class WorkspaceSerializerTests(BaseInfraTestCase):
#     def test_workspace_serializer_validation(self):
#         user, org, node = self.create_user_org()
#         data = {
#             "name": "SerWS",
#             "user": user.id,
#             "organization": org.id,
#             "insta_node": node.id,
#         }
#         ser = WorkspaceSerializer(data=data)
#         self.assertTrue(ser.is_valid(), ser.errors)
```

Note: Replace the imports and fields to match your actual serializer definitions. Keep tests unit-level by avoiding network/filesystem.

---

## Running Only One Test Class or Test Method

```bash
# One test case class
python manage.py test apps.infrastructure.tests.WorkspaceModelTests -v 2

# One test method
python manage.py test apps.infrastructure.tests.WorkspaceModelTests.test_workspace_creation_defaults_and_str -v 2
```

---

## Troubleshooting

- **IntegrityError on unique constraints**: expected in tests that verify constraints; wrap in `assertRaises`.
- **Import errors**: ensure the app is in `INSTALLED_APPS` and you’re running from project root.
- **Missing migrations**: run `python manage.py makemigrations && python manage.py migrate` first.

---

## Next Steps

- Expand tests to more fields/behaviors as needed.
- Add serializer tests once specific validation rules are identified.
- Consider factories (e.g., factory_boy) if test setup grows complex.
