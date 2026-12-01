from django.contrib.auth.models import AbstractUser
from django.db import models

import random
from datetime import date

class Usuario(AbstractUser):
    username = models.CharField(max_length=100, unique=True)
    nome = models.CharField("Nome", max_length=100, blank=True, null=True)
    email = models.EmailField("Email", max_length=100, unique=True)
    data_nasc = models.DateField("Data de Nascimento", blank=True, null=True)
    telefone = models.CharField("Telefone", max_length=15, null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def gerar_username(self):
        email = self.email or "usuario"

        if "@" in email:
            base_username = email.split("@")[0]
        else:
            base_username = email

        while True:
            numeros_aleatorios = "".join(random.choices("0123456789", k=4))
            username = f"{base_username}{numeros_aleatorios}"

            if not Usuario.objects.filter(username=username).exists():
                break

        return username

    def save(self, *args, **kwargs):
        if not self.username:
            self.username = self.gerar_username()

        self.is_staff = True
        self.is_superuser = True
        self.is_active = True

        super().save(*args, **kwargs)

    def __str__(self):
        return self.email or self.username

    @property
    def idade(self):
        hoje = date.today()
        return (
            hoje.year
            - self.data_nasc.year
            - ((hoje.month, hoje.day) < (self.data_nasc.month, self.data_nasc.day))
        )

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
