from django.db import models

# Create your models here.
class Status(models.Model):
    name = models.TextField(max_length=100)

    class Meta:
        managed = True
        db_table = "Status"  

class Task(models.Model):
    user = models.TextField(max_length=50)
    send_date = models.DateTimeField()

    class Meta:
        managed = True
        db_table = "Task"  

class Item(models.Model):
    email = models.TextField(max_length=150)
    document_number = models.TextField(max_length=50)
    dogovor_number = models.TextField(max_length=50)
    document_date = models.DateField()
    reason = models.TextField(max_length=200)
    status = models.ForeignKey(Status, null=True, on_delete=models.SET_NULL)
    class Meta:
        managed = True
        db_table = "Item"      

class ItemTask(models.Model):
    id_item = models.ForeignKey(Item, on_delete=models.CASCADE)  
    id_task = models.ForeignKey(Task, on_delete=models.CASCADE)  

    class Meta:
        managed = True
        db_table = "ItemTask"  