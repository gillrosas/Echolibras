
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

# deixado como backup para inserir mensagem de erro
# urlpatterns = [
    # path('', views.index, name='index'),
    # path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    # path('registrar/', views.registrar, name='registrar'),
    # path('historico/', views.historico, name='historico'),
    # path('salvar_traducao/', views.salvar_traducao, name='salvar_traducao'),
    # path('logout/', views.sair, name='logout'),
    # path('home', views.pagHome, name='home'),
# ]

urlpatterns = [
    path('', views.pagHome, name='home'),
    path('login/', views.login_view, name='login'),
    path('registrar/', views.registrar, name='registrar'),
    path('home/', views.pagHome, name='home'),
    path('sair/', views.sair, name='sair'),
    path('historico/', views.historico, name='historico'),
    path('salvar-traducao/', views.salvar_traducao, name='salvar_traducao'),
    path('logout/', views.sair, name='logout'),
    path('home', views.pagHome, name='home'),
    path('portifolio/', views.portifolio, name='portifolio'),
    path('index/', views.index, name='index'),
    path('upload/', views.upload_pdf, name='upload_pdf'),
    path('processar/', views.processar_pdf, name='processar_pdf'),
    path('gestos/', views.gestos, name='gestos'),
    path('deletar-traducao/<int:traducao_id>/', views.deletar_traducao, name='deletar_traducao'),
    path('reconhecer-letra/', views.reconhecer_letra, name='reconhecer_letra'),
]

