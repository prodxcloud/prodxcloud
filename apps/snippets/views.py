from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.parsers import JSONParser
from apps.snippets.models import Snippet, Sales, LowCodeApp, InfrastructureWorkflow
from apps.snippets.serializers import SnippetSerializer, SalesSerializer, LowCodeAppSerializer, InfrastructureWorkflowSerializer
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework import viewsets
from django.shortcuts import get_object_or_404
import math
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
import json
import subprocess
import os
import tempfile


@csrf_exempt
def snippet_list(request, format=None):
    """
    List all code snippets, or create a new snippet.
    """
    if request.method == 'GET':
        snippets = Snippet.objects.all()
        serializer = SnippetSerializer(snippets, many=True)
        return JsonResponse(serializer.data, safe=False)

    elif request.method == 'POST':
        data = JSONParser().parse(request)
        serializer = SnippetSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data, status=201)
        return JsonResponse(serializer.errors, status=400)

@csrf_exempt
def snippet_detail(request, pk, format=None):
    """
    Retrieve, update or delete a code snippet.
    """
    try:
        snippet = Snippet.objects.get(pk=pk)
    except Snippet.DoesNotExist:
        return HttpResponse(status=404)

    if request.method == 'GET':
        serializer = SnippetSerializer(snippet)
        return JsonResponse(serializer.data)

    elif request.method == 'PUT':
        data = JSONParser().parse(request)
        serializer = SnippetSerializer(snippet, data=data)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=400)

    elif request.method == 'DELETE':
        snippet.delete()
        return HttpResponse(status=204)


@csrf_exempt
def sales_list(request, format=None):
    """
    List all code snippets, or create a new snippet.
    """
    if request.method == 'GET':
        sales = Sales.objects.all()
        serializer = SalesSerializer(sales, many=True)
        return JsonResponse(serializer.data, safe=False)

    elif request.method == 'POST':
        data = JSONParser().parse(request)
        serializer = SalesSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data, status=201)
        return JsonResponse(serializer.errors, status=400)


class Snippets(generics.GenericAPIView):
    serializer_class = SnippetSerializer
    queryset = Snippet.objects.all()

    def get(self, request):
        page_num = int(request.GET.get("page", 1))
        limit_num = int(request.GET.get("limit", 10))
        start_num = (page_num - 1) * limit_num
        end_num = limit_num * page_num
        search_param = request.GET.get("search")
        notes = Snippet.objects.all()
        total_notes = notes.count()
        if search_param:
            notes = notes.filter(title__icontains=search_param)
        serializer = self.serializer_class(notes[start_num:end_num], many=True)
        return Response({
            "status": "success",
            "total": total_notes,
            "page": page_num,
            "last_page": math.ceil(total_notes / limit_num),
            "notes": serializer.data
        })

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"status": "success", "data": {"note": serializer.data}}, status=status.HTTP_201_CREATED)
        else:
            return Response({"status": "fail", "message": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        

class SnippetsViewSet(viewsets.ViewSet):
    """
    A simple ViewSet for listing or retrieving notes.
    """
    def list(self, request):
        queryset = Snippets.objects.all()
        serializer = SnippetSerializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        queryset =Snippets.objects.all()
        notes = get_object_or_404(queryset, pk=pk)
        serializer = SnippetSerializer(notes)
        return Response(serializer.data)

class LowCodeAppViewSet(viewsets.ModelViewSet):
    queryset = LowCodeApp.objects.all()
    serializer_class = LowCodeAppSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LowCodeApp.objects.filter(created_by=self.request.user)

    @action(detail=False, methods=['post'])
    def save(self, request):
        try:
            data = {
                'name': request.data.get('name', 'Untitled App'),
                'description': request.data.get('description', ''),
                'components': request.data.get('components', []),
                'html': request.data.get('html', ''),
                'css': request.data.get('css', ''),
                'js': request.data.get('js', ''),
            }
            
            serializer = self.get_serializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def preview(self, request, pk=None):
        try:
            app = self.get_object()
            preview_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>{app.name} - Preview</title>
                <style>{app.css}</style>
            </head>
            <body>
                {app.html}
                <script>{app.js}</script>
            </body>
            </html>
            """
            return Response({'preview_html': preview_html}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class InfrastructureWorkflowViewSet(viewsets.ModelViewSet):
    queryset = InfrastructureWorkflow.objects.all()
    serializer_class = InfrastructureWorkflowSerializer

    def get_queryset(self):
        return InfrastructureWorkflow.objects.filter(created_by=self.request.user)

    def create_terraform_config(self, workflow):
        config = {
            "terraform": {
                "required_providers": {
                    "aws": {
                        "source": "hashicorp/aws",
                        "version": "~> 4.0"
                    }
                }
            },
            "provider": {
                "aws": {
                    "region": workflow.config.get('region', 'us-west-2')
                }
            }
        }

        if workflow.resource_type == 'eks':
            config["resource"] = {
                "aws_eks_cluster": {
                    "main": {
                        "name": workflow.config.get('clusterName'),
                        "role_arn": "${aws_iam_role.eks_cluster.arn}",
                        "vpc_config": {
                            "subnet_ids": ["${aws_subnet.main[0].id}", "${aws_subnet.main[1].id}"]
                        }
                    }
                }
            }
        elif workflow.resource_type == 'ec2':
            config["resource"] = {
                "aws_instance": {
                    "main": {
                        "ami": workflow.config.get('amiId'),
                        "instance_type": workflow.config.get('instanceType'),
                        "tags": {
                            "Name": workflow.config.get('instanceName')
                        }
                    }
                }
            }

        return config

    @action(detail=True, methods=['post'])
    def deploy(self, request, pk=None):
        workflow = self.get_object()
        
        # Create temporary directory for Terraform files
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create main.tf
            config = self.create_terraform_config(workflow)
            with open(os.path.join(temp_dir, 'main.tf'), 'w') as f:
                json.dump(config, f, indent=2)

            try:
                # Initialize Terraform
                subprocess.run(['terraform', 'init'], cwd=temp_dir, check=True)
                
                # Run Terraform plan
                plan_process = subprocess.run(
                    ['terraform', 'plan', '-out=tfplan'],
                    cwd=temp_dir,
                    capture_output=True,
                    text=True,
                    check=True
                )
                
                # Update workflow status and logs
                workflow.status = 'running'
                workflow.logs = plan_process.stdout
                workflow.save()

                # Run Terraform apply
                apply_process = subprocess.run(
                    ['terraform', 'apply', 'tfplan'],
                    cwd=temp_dir,
                    capture_output=True,
                    text=True,
                    check=True
                )

                # Update workflow status and logs
                workflow.status = 'completed'
                workflow.logs += "\n" + apply_process.stdout
                workflow.save()

                return Response({
                    'status': 'success',
                    'message': 'Infrastructure deployed successfully',
                    'logs': workflow.logs
                })

            except subprocess.CalledProcessError as e:
                workflow.status = 'failed'
                workflow.logs += f"\nError: {e.stdout}\n{e.stderr}"
                workflow.save()
                return Response({
                    'status': 'error',
                    'message': 'Infrastructure deployment failed',
                    'logs': workflow.logs
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['post'])
    def destroy_infrastructure(self, request, pk=None):
        workflow = self.get_object()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            config = self.create_terraform_config(workflow)
            with open(os.path.join(temp_dir, 'main.tf'), 'w') as f:
                json.dump(config, f, indent=2)

            try:
                # Initialize Terraform
                subprocess.run(['terraform', 'init'], cwd=temp_dir, check=True)
                
                # Run Terraform destroy
                destroy_process = subprocess.run(
                    ['terraform', 'destroy', '-auto-approve'],
                    cwd=temp_dir,
                    capture_output=True,
                    text=True,
                    check=True
                )

                workflow.status = 'completed'
                workflow.logs += "\n" + destroy_process.stdout
                workflow.save()

                return Response({
                    'status': 'success',
                    'message': 'Infrastructure destroyed successfully',
                    'logs': workflow.logs
                })

            except subprocess.CalledProcessError as e:
                workflow.status = 'failed'
                workflow.logs += f"\nError: {e.stdout}\n{e.stderr}"
                workflow.save()
                return Response({
                    'status': 'error',
                    'message': 'Infrastructure destruction failed',
                    'logs': workflow.logs
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)