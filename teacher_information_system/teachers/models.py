from django.db import models


class Teacher(models.Model):
    teacher_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=80)
    middle_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=120)
    contact_number = models.CharField(max_length=30, blank=True)

    class Meta:
        ordering = ['teacher_id', 'pk']

    def __str__(self):
        full_name = ' '.join(part for part in (self.first_name, self.middle_name, self.last_name) if part)
        return f'{self.teacher_id} — {full_name}'
