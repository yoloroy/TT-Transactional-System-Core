from django.urls import path

from config.dependencies import transactions_repo
from .views import TransferView

urlpatterns = [
    path('transfer/', TransferView.as_view(repository=transactions_repo))
]
