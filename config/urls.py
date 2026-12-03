from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("", include("viasos.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler403 = "viasos.views.error_403"
handler404 = "viasos.views.error_404"
handler500 = "viasos.views.error_500"
