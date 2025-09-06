from django.urls import path
from .views import RootRedirectView

urlpatterns = [
    path('', RootRedirectView.as_view(), name='root'),
]
