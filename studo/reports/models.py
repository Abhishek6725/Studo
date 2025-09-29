from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Student(models.Model):
    GRADE_CHOICES = [
        ('1', 'Grade 1'),
        ('2', 'Grade 2'),
        ('3', 'Grade 3'),
        ('4', 'Grade 4'),
        ('5', 'Grade 5'),
        ('6', 'Grade 6'),
        ('7', 'Grade 7'),
        ('8', 'Grade 8'),
        ('9', 'Grade 9'),
        ('10', 'Grade 10'),
        ('11', 'Grade 11'),
        ('12', 'Grade 12'),
    ]
    
    student_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES)
    parent_name = models.CharField(max_length=200)
    parent_email = models.EmailField()
    parent_phone = models.CharField(max_length=15)
    address = models.TextField()
    photo = models.ImageField(upload_to='student_photos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['grade', 'last_name', 'first_name']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} (Grade {self.grade})"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

class AcademicRecord(models.Model):
    TERM_CHOICES = [
        (1, 'Term 1'),
        (2, 'Term 2'),
        (3, 'Term 3'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='academic_records')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    term = models.IntegerField(choices=TERM_CHOICES)
    year = models.IntegerField()
    marks = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(100)])
    grade = models.CharField(max_length=2, blank=True)
    comments = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['student', 'subject', 'term', 'year']
        ordering = ['year', 'term', 'subject']
    
    def save(self, *args, **kwargs):
        # Auto-calculate grade based on marks
        if self.marks >= 90:
            self.grade = 'A+'
        elif self.marks >= 80:
            self.grade = 'A'
        elif self.marks >= 70:
            self.grade = 'B'
        elif self.marks >= 60:
            self.grade = 'C'
        elif self.marks >= 50:
            self.grade = 'D'
        else:
            self.grade = 'F'
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.student} - {self.subject} (Term {self.term}, {self.year})"

class BehaviorRecord(models.Model):
    BEHAVIOR_CHOICES = [
        ('E', 'Excellent'),
        ('G', 'Good'),
        ('S', 'Satisfactory'),
        ('N', 'Needs Improvement'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='behavior_records')
    term = models.IntegerField(choices=AcademicRecord.TERM_CHOICES)
    year = models.IntegerField()
    punctuality = models.CharField(max_length=1, choices=BEHAVIOR_CHOICES)
    discipline = models.CharField(max_length=1, choices=BEHAVIOR_CHOICES)
    cooperation = models.CharField(max_length=1, choices=BEHAVIOR_CHOICES)
    homework = models.CharField(max_length=1, choices=BEHAVIOR_CHOICES)
    overall_behavior = models.CharField(max_length=1, choices=BEHAVIOR_CHOICES)
    teacher_comments = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['student', 'term', 'year']
    
    def __str__(self):
        return f"Behavior Record - {self.student} (Term {self.term}, {self.year})"

class ReportCard(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='report_cards')
    term = models.IntegerField(choices=AcademicRecord.TERM_CHOICES)
    year = models.IntegerField()
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    pdf_file = models.FileField(upload_to='report_cards/', blank=True, null=True)
    is_published = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['student', 'term', 'year']
    
    def __str__(self):
        return f"Report Card - {self.student} (Term {self.term}, {self.year})"
    
    @property
    def average_marks(self):
        records = AcademicRecord.objects.filter(student=self.student, term=self.term, year=self.year)
        if records.exists():
            return sum(record.marks for record in records) / records.count()
        return 0
    
    @property
    def overall_grade(self):
        avg = self.average_marks
        if avg >= 90:
            return 'A+'
        elif avg >= 80:
            return 'A'
        elif avg >= 70:
            return 'B'
        elif avg >= 60:
            return 'C'
        elif avg >= 50:
            return 'D'
        else:
            return 'F'