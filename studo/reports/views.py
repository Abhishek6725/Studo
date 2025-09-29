from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.db.models import Avg, Count, Q
from django.core.paginator import Paginator
from .models import Student, AcademicRecord, BehaviorRecord, ReportCard, Subject
from .forms import StudentForm, AcademicRecordForm, BehaviorRecordForm, SubjectForm, CustomUserCreationForm, ReportFilterForm
from .utils.pdf_generator import generate_report_card_pdf
import json

def home(request):
    return render(request, 'reports/home.html')

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'reports/register.html', {'form': form})

@login_required
def dashboard(request):
    total_students = Student.objects.count()
    total_subjects = Subject.objects.count()
    recent_reports = ReportCard.objects.filter(is_published=True).order_by('-generated_at')[:5]
    
    # Grade distribution
    grade_distribution = Student.objects.values('grade').annotate(count=Count('id'))
    
    context = {
        'total_students': total_students,
        'total_subjects': total_subjects,
        'recent_reports': recent_reports,
        'grade_distribution': grade_distribution,
    }
    return render(request, 'reports/dashboard.html', context)

@login_required
def student_list(request):
    students = Student.objects.all()
    
    # Filtering
    grade = request.GET.get('grade')
    if grade:
        students = students.filter(grade=grade)
    
    search = request.GET.get('search')
    if search:
        students = students.filter(
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(student_id__icontains=search)
        )
    
    paginator = Paginator(students, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    form = ReportFilterForm(request.GET or None)
    
    context = {
        'page_obj': page_obj,
        'form': form,
    }
    return render(request, 'reports/student_list.html', context)

@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    academic_records = AcademicRecord.objects.filter(student=student)
    behavior_records = BehaviorRecord.objects.filter(student=student)
    report_cards = ReportCard.objects.filter(student=student, is_published=True)
    
    # Calculate average marks per term
    term_averages = academic_records.values('term', 'year').annotate(
        avg_marks=Avg('marks')
    ).order_by('-year', 'term')
    
    context = {
        'student': student,
        'academic_records': academic_records,
        'behavior_records': behavior_records,
        'report_cards': report_cards,
        'term_averages': term_averages,
    }
    return render(request, 'reports/student_detail.html', context)

@login_required
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student {student.full_name} created successfully!')
            return redirect('student_list')
    else:
        form = StudentForm()
    return render(request, 'reports/student_form.html', {'form': form, 'title': 'Add Student'})

@login_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, f'Student {student.full_name} updated successfully!')
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentForm(instance=student)
    return render(request, 'reports/student_form.html', {'form': form, 'title': 'Edit Student'})

@login_required
def academic_record_create(request, student_pk):
    student = get_object_or_404(Student, pk=student_pk)
    if request.method == 'POST':
        form = AcademicRecordForm(request.POST)
        if form.is_valid():
            academic_record = form.save(commit=False)
            academic_record.student = student
            academic_record.save()
            messages.success(request, 'Academic record added successfully!')
            return redirect('student_detail', pk=student.pk)
    else:
        form = AcademicRecordForm(initial={'student': student})
    return render(request, 'reports/academic_record_form.html', {'form': form, 'student': student})

@login_required
def behavior_record_create(request, student_pk):
    student = get_object_or_404(Student, pk=student_pk)
    if request.method == 'POST':
        form = BehaviorRecordForm(request.POST)
        if form.is_valid():
            behavior_record = form.save(commit=False)
            behavior_record.student = student
            behavior_record.save()
            messages.success(request, 'Behavior record added successfully!')
            return redirect('student_detail', pk=student.pk)
    else:
        form = BehaviorRecordForm(initial={'student': student})
    return render(request, 'reports/behavior_record_form.html', {'form': form, 'student': student})

@login_required
def generate_report_card(request, student_pk, term, year):
    student = get_object_or_404(Student, pk=student_pk)
    
    # Check if report card already exists
    report_card, created = ReportCard.objects.get_or_create(
        student=student,
        term=term,
        year=year,
        defaults={'generated_by': request.user}
    )
    
    if not created:
        report_card.generated_by = request.user
        report_card.save()
    
    # Generate PDF
    pdf_content = generate_report_card_pdf(report_card)
    
    # Save PDF to file (optional)
    from django.core.files.base import ContentFile
    filename = f"report_card_{student.student_id}_term{term}_{year}.pdf"
    report_card.pdf_file.save(filename, ContentFile(pdf_content))
    report_card.is_published = True
    report_card.save()
    
    # Return PDF as response
    response = HttpResponse(pdf_content, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    messages.success(request, f'Report card generated successfully for {student.full_name}!')
    return response

@login_required
def report_card_list(request):
    report_cards = ReportCard.objects.filter(is_published=True)
    
    # Filtering
    grade = request.GET.get('grade')
    term = request.GET.get('term')
    year = request.GET.get('year')
    
    if grade:
        report_cards = report_cards.filter(student__grade=grade)
    if term:
        report_cards = report_cards.filter(term=term)
    if year:
        report_cards = report_cards.filter(year=year)
    
    paginator = Paginator(report_cards, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    form = ReportFilterForm(request.GET or None)
    
    context = {
        'page_obj': page_obj,
        'form': form,
    }
    return render(request, 'reports/report_card_list.html', context)

@login_required
def analytics_dashboard(request):
    # Overall statistics
    total_students = Student.objects.count()
    total_subjects = Subject.objects.count()
    total_report_cards = ReportCard.objects.filter(is_published=True).count()
    
    # Grade-wise performance
    grade_performance = []
    for grade in Student.GRADE_CHOICES:
        students_in_grade = Student.objects.filter(grade=grade[0])
        avg_marks = AcademicRecord.objects.filter(
            student__in=students_in_grade
        ).aggregate(avg=Avg('marks'))['avg'] or 0
        grade_performance.append({
            'grade': grade[1],
            'average_marks': round(avg_marks, 2),
            'student_count': students_in_grade.count()
        })
    
    # Subject performance
    subject_performance = AcademicRecord.objects.values(
        'subject__name'
    ).annotate(
        avg_marks=Avg('marks'),
        record_count=Count('id')
    ).order_by('-avg_marks')
    
    context = {
        'total_students': total_students,
        'total_subjects': total_subjects,
        'total_report_cards': total_report_cards,
        'grade_performance': grade_performance,
        'subject_performance': subject_performance,
    }
    return render(request, 'reports/analytics.html', context)

@login_required
def bulk_operations(request):
    if request.method == 'POST' and request.FILES.get('students_file'):
        # Handle bulk student upload (CSV format)
        # This is a simplified version - you might want to use pandas for more complex CSV handling
        import csv
        from io import TextIOWrapper
        
        csv_file = TextIOWrapper(request.FILES['students_file'].file, encoding=request.encoding)
        reader = csv.DictReader(csv_file)
        
        created_count = 0
        for row in reader:
            try:
                Student.objects.create(
                    student_id=row['student_id'],
                    first_name=row['first_name'],
                    last_name=row['last_name'],
                    date_of_birth=row['date_of_birth'],
                    grade=row['grade'],
                    parent_name=row['parent_name'],
                    parent_email=row['parent_email'],
                    parent_phone=row['parent_phone'],
                    address=row['address'],
                )
                created_count += 1
            except Exception as e:
                messages.error(request, f"Error creating student {row['student_id']}: {str(e)}")
        
        messages.success(request, f'Successfully created {created_count} students!')
        return redirect('student_list')
    
    return render(request, 'reports/bulk_operations.html')