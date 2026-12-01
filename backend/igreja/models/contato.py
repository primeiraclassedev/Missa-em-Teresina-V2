from django.db import models
import uuid


class Contato(models.Model):
    uuid = models.UUIDField(
        default=uuid.uuid4, editable=False, unique=True, blank=True, null=True
    )
    nome = models.CharField("Nome", max_length=100, blank=True, null=True)
    email = models.EmailField("Email", max_length=100, blank=True, null=True)
    telefone = models.CharField("Telefone", max_length=15, null=True, blank=True)
    mensagem = models.TextField("Mensagem", blank=True, null=True)
    data = models.DateTimeField(auto_now_add=True)
    ip_contato = models.GenericIPAddressField("IP de Aceite", null=True, blank=True)

    def __str__(self):
        return self.nome or "Contato sem nome"

    class Meta:
        verbose_name = "Contato"
        verbose_name_plural = "Contatos"
