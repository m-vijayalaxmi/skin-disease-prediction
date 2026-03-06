from django.shortcuts import render

def index(request):
    return render(request, 'home/index.html')

from django.shortcuts import render

import csv
import os
from django.conf import settings
from django.shortcuts import render

def symptom_form(request):
    prediction = None
    if request.method == 'POST':
        s1 = request.POST.get('symptom1', '').lower()
        s2 = request.POST.get('symptom2', '').lower()
        s3 = request.POST.get('symptom3', '').lower()
        age = request.POST.get('age', '').lower()
        gender = request.POST.get('gender', '').lower()
        body = request.POST.get('body_part', '').lower()

        csv_path = os.path.join(settings.BASE_DIR, 'skin_disease_data.csv')
        with open(csv_path, newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if (s1 in row['symptom_1'].lower() and
                    s2 in row['symptom_2'].lower() and
                    s3 in row['symptom_3'].lower() and
                    (age in row['age_group'].lower() or row['age_group'].lower() == 'any') and
                    (gender in row['gender'].lower() or row['gender'].lower() == 'any') and
                    (body in row['body_part'].lower() or row['body_part'].lower() == 'any')):
                    prediction = row['disease']
                    break
            if not prediction:
                prediction = "No matching disease found. Try different symptoms or body part."

    return render(request, 'home/symptom_form.html', {'prediction': prediction})


import os
import cv2
import numpy as np
import tensorflow as tf
import pickle
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.shortcuts import render

# Load model and label encoder from models/ folder
model_path = os.path.join(settings.BASE_DIR, 'models/vitiligo_model.h5')
encoder_path = os.path.join(settings.BASE_DIR, 'models/label_encoder.pkl')

model = tf.keras.models.load_model(model_path)
with open(encoder_path, 'rb') as f:
    le = pickle.load(f)

IMG_SIZE = 128

def upload_image(request):
    prediction = None
    image_url = None

    if request.method == 'POST' and request.FILES.get('image'):
        image = request.FILES['image']
        fs = FileSystemStorage()
        filename = fs.save(image.name, image)
        image_url = fs.url(filename)

        img_path = os.path.join(settings.MEDIA_ROOT, filename)
        img = cv2.imread(img_path)
        img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
        img = img / 255.0
        img = np.expand_dims(img, axis=0)

        pred = model.predict(img)[0][0]
        prediction = le.inverse_transform([1 if pred > 0.5 else 0])[0]

    return render(request, 'home/upload_image.html', {
        'prediction': prediction,
        'image_url': image_url
    })

def webcam_capture(request):
    return render(request, 'home/webcam_capture.html')

import os
import cv2
import numpy as np
import tensorflow as tf
import pickle
from django.conf import settings
from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from django.views.decorators.csrf import csrf_exempt

model_path = os.path.join(settings.BASE_DIR, 'models/vitiligo_model.h5')
encoder_path = os.path.join(settings.BASE_DIR, 'models/label_encoder.pkl')
model = tf.keras.models.load_model(model_path)
with open(encoder_path, 'rb') as f:
    le = pickle.load(f)

IMG_SIZE = 128

@csrf_exempt
def webcam_capture(request):
    prediction = None
    image_url = None

    if request.method == 'POST' and request.FILES.get('webcam_image'):
        image = request.FILES['webcam_image']
        fs = FileSystemStorage()
        filename = fs.save(image.name, image)
        image_url = fs.url(filename)
        img_path = os.path.join(settings.MEDIA_ROOT, filename)
        img = cv2.imread(img_path)
        img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
        img = img / 255.0
        img = np.expand_dims(img, axis=0)
        pred = model.predict(img)[0][0]
        prediction = le.inverse_transform([1 if pred > 0.5 else 0])[0]

    return render(request, 'home/webcam_capture.html', {
        'prediction': prediction,
        'image_url': image_url
    })
