import os.path

from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import logout
from .models import Traducao, AmostraLibras, LetraLibras
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.models import User
from .forms import UploadFileForm
from .utils import extrair_texto_pdf
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
import joblib
import numpy as np
import json
import cv2
import mediapipe as mp
import base64
import base64
import os
from django.conf import settings


def login_view(request):
    error_message = None

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            error_message = "Nome de usuário ou senha inválidos."

    return render(request, 'core/login.html', {'error_message': error_message})
# Fim da mensagem de erro


def index(request):
    return render(request, 'core/index.html')

def gestos(request):
    return render(request, 'core/gestos.html')

def pagHome(request):
    return render(request, 'core/home.html')

# Inicio tualização de erro de senhas
def registrar(request):
    # Backup
    # if request.method == 'POST':
    #     form = UserCreationForm(request.POST)
    #     if form.is_valid():
    #         form.save()
    #         return redirect('login')
    # else:
    #     form = UserCreationForm()
    # return render(request, 'core/registrar.html', {'form': form})

    error_message = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            error_message = "As senhas não correspondem."
        else:
            try:
                validate_password(password1)
                user = User.objects.create_user(username=username, password=password1)
                user.save()
                return redirect('login')
            except ValidationError as e:
                error_translations = {
                    "This password is too short. It must contain at least 8 characters.":
                        "Esta senha é muito curta. Ela deve conter pelo menos 8 caracteres.",
                }
                translated_errors = [
                    error_translations.get(msg, msg) for msg in e.messages
                ]
                error_message = " ".join(translated_errors)
                # error_message = error_translations.get(e.messages[0], "Erro na validação da senha.")

    return render(request, 'core/registrar.html', {'error_message': error_message})
# fim

def sair(request):
    logout(request)
    return redirect('home')

@login_required
def salvar_traducao(request):
    if request.method == 'POST':
        texto = request.POST.get('texto')
        if texto and request.user.is_authenticated:
            Traducao.objects.create(
                usuario=request.user,
                texto=texto,
                data=timezone.now()
            )
            return JsonResponse({'status': 'sucesso'})
        else:
            return JsonResponse({'status': 'erro', 'mensagem': 'Texto vazio ou usuário não autenticado'})
    return JsonResponse({'status': 'erro', 'mensagem': 'Método inválido'})

@login_required
def historico(request):
    traducoes = Traducao.objects.filter(usuario=request.user).order_by('-data')
    return render(request, 'core/historico.html', {'traducoes': traducoes})

def portifolio(request):
    return render(request, 'core/portifolio.html')

def upload_pdf(request):
    form = UploadFileForm()
    return render(request, 'core/upload_pdf.html', {'form': form})

def processar_pdf(request):
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            arquivo_pdf = request.FILES['arquivo']
            texto_extraido = extrair_texto_pdf(arquivo_pdf)
            # Caso o texto extraído seja vazio, pode adicionar mensagem
            if not texto_extraido.strip():
                texto_extraido = "Nenhum texto extraído do PDF."
            return render(request, 'core/exibir_texto.html', {'texto': texto_extraido})
        else:
            # Form inválido, retorne o form para upload novamente
            return render(request, 'core/upload_pdf.html', {'form': form})
    else:
        form = UploadFileForm()
        return render(request, 'core/upload_pdf.html', {'form': form})

@login_required
def deletar_traducao(request, traducao_id):
    if request.method == 'POST':
        traducao = get_object_or_404(Traducao, id=traducao_id, usuario=request.user)
        traducao.delete()
    return redirect('historico')


@csrf_exempt
def reconhecer_letra(request):
    if request.method == "POST":
        try:
            dados = json.loads(request.body)
            imagem_base64 = dados.get("imagem")
            if not imagem_base64:
                return JsonResponse({"erro": "Nenhuma imagem enviada"}, status=400)

            imagem_base64 = imagem_base64.split(",")[1]
            img_bytes = base64.b64decode(imagem_base64)
            np_arr = np.frombuffer(img_bytes, np.uint8)
            img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            mp_hands = mp.solutions.hands
            with mp_hands.Hands(static_image_mode=True, max_num_hands=1) as hands:
                results = hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
                if not results.multi_hand_landmarks:
                    return JsonResponse({"erro": "Nenhuma mão detectada"}, status=400)

                pontos_capturados = []
                x_min, y_min, x_max, y_max =1, 1, 0, 0
                for lm in results.multi_hand_landmarks[0].landmark:
                    pontos_capturados.extend([lm.x, lm.y, lm.z])
                    x_min = min(x_min, lm.x)
                    y_min = min(y_min, lm.y)
                    x_max = max(x_max, lm.x)
                    y_max = max(y_max, lm.y)


            pontos_capturados_np = np.array(pontos_capturados)
            todas_amostras = AmostraLibras.objects.all()
            menor_dist = float('inf')
            letra_mais_proxima = None

            for amostra in todas_amostras:
                pontos_amostra = np.array(amostra.pontos).flatten()
                dist = np.linalg.norm(pontos_capturados_np - pontos_amostra)
                if dist < menor_dist:
                    menor_dist = dist
                    letra_mais_proxima = amostra.letra.label

            if letra_mais_proxima:
                return JsonResponse({"letra": letra_mais_proxima})
            else:
                return JsonResponse({"erro": "Nenhuma amostra no banco"}, status=400)

        except Exception as e:
            return JsonResponse({"erro": str(e)}, status=400)
    return render(request,'core/reconhecer_letra.html')