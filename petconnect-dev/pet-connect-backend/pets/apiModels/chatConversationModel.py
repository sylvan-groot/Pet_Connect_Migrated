from django.db import models
from django.contrib.auth.models import User

from pets.apiModels.models import AdoptionCenter


class ChatConversation(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    shelter = models.ForeignKey(AdoptionCenter, on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'conversations'