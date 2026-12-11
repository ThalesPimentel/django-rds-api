from django.db import models


class Item(models.Model):
    nome = models.CharField(max_length=120)
    descricao = models.TextField(blank=True, default="")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "itens_rds"
        ordering = ["-criado_em"]

    def __str__(self):
        return self.nome