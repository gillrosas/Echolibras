from django.db import models
from django.contrib.auth.models import User

class Traducao(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    texto = models.TextField()
    data = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario.username} - {self.texto[:30]}..."

class LetraLibras(models.Model):
    label = models.TextField(unique=True)

    def __str__(self):
        return self.label
class AmostraLibras(models.Model):
    letra = models.ForeignKey(LetraLibras, related_name='amostras', on_delete=models.CASCADE)
    pontos = models.JSONField()

    def __str__(self):
        return f"Amostra da letra {self.letra.label} (id{self.id})"