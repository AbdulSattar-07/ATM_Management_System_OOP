from django.urls import path
from core_agent.views import generate_code_view

urlpatterns = [
    path('generate-code/', generate_code_view, name='generate_code'),
]
