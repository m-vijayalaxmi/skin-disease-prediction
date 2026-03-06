from django.urls import path
from .views import index, symptom_form, upload_image, webcam_capture

urlpatterns = [
    path('', index, name='index'),
    path('symptom-form/', symptom_form, name='symptom_form'),
    path('upload-image/', upload_image, name='upload_image'),
    path('webcam-capture/', webcam_capture, name='webcam_capture'),
]
