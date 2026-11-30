from django.shortcuts import render,redirect
from django.contrib.auth import authenticate,login,logout
from jobapp.models import *
from django.contrib import messages
from django.db.models import Q
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.shortcuts import render
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings


# def home(request):
#     job = Job.objects.all().order_by('id')
#     search = request.GET.get('search')
#     if search:
#         job = job.filter(job_name__icontains=search)
#     if request.user.is_authenticated and request.user.role=='job_seeker':
#         applied_job=Application.objects.filter(applicant=request.user).values_list('job_id',flat=True)
#         job=job.exclude(id__in=applied_job)
#     paginator = Paginator(job, 6)
#     page_number = request.GET.get('page')
#     job_s = paginator.get_page(page_number)
#     return render(request, 'home.html', {'job_s': job_s,'search': search})

def home(request):
    job = Job.objects.filter(is_active=True).order_by('id')
    search = request.GET.get('search')
    if search:
        job = job.filter(job_name__icontains=search)
    applied_job=[]
    if request.user.is_authenticated and request.user.role == 'jobseeker':
        print("User:", request.user)
        print("Role:", request.user.role)
        applied_job = Application.objects.filter( applicant=request.user).values_list('job_id', flat=True)
        # job = job.exclude(id__in=applied_job)
    paginator = Paginator(job, 8)
    page_number = request.GET.get('page')
    job_s = paginator.get_page(page_number)
    return render(request, 'home.html', { 'job_s': job_s,'search': search ,'applied_job':applied_job})


def job_detail(request, id):
    job = Job.objects.get(id=id)
    applied_job = False
    if request.user.is_authenticated:
        applied_job=Application.objects.filter(job=job,applicant=request.user).exists()  
    return render(request, 'job_detail.html', {'job': job,'applied_job':applied_job})


def login_email(user):
    send_mail(
        'Login Successful',
        f'Hello {user.username}, you have logged in successfully.',
        None,
        [user.email],
        fail_silently=True
    )

def search_job(request):
    query = request.GET.get('q','')
    jobs = Job.objects.all()
    print("Search query:", query)
    print("Total jobs:", jobs.count())
    if query:
        jobs = Job.objects.filter(
            Q(job_name__icontains=query) |
            Q(recruiter__company_name__icontains=query) |
            Q(recruiter__company_address__icontains=query))
        print("Matching jobs:", jobs.count())
    return render(request, 'jobseeker_page.html', {'jobs': jobs,'query': query})

def register(request):
    if request.method=='POST':
        username=request.POST['username']
        email=request.POST['email']
        password=request.POST['password']
        cpassword=request.POST['cpassword']
        if password!=cpassword:
            messages.error("Password dosen't match")
            return redirect('register')
        user=CustomUser.objects.create_user(username=username,email=email,password=password,role='jobseeker',status='approved')
        return redirect('login')
    
    return render(request,'register.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate( request, username=username, password=password )
        if user is not None:
            if user.role == 'admin':
                login(request, user)
                login_email(user)
                return redirect('admin_page')
            
            elif user.role == 'recruiter':
                recruiter = Recruiter.objects.filter(user=user).first()
                if recruiter and not recruiter.is_active:
                    return render(request, 'account_disabled.html')
                login(request, user)
                login_email(user)
                if user.status == 'approved':
                    return redirect('recruiter_page')
                else:
                    return redirect('status_info')
            else:
                login(request, user)
                login_email(user)
                return redirect('jobseeker_page')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    return render(request, 'login.html')

# def user_login(request):
#     if request.method=='POST':
#         username=request.POST['username']
#         password=request.POST['password']
#         user=authenticate(username=username,password=password)
#         if user is not None:
#             if user.role=='admin':
#                 login(request,user)
#                 return redirect('admin_page')
#             elif user.role=='recruiter' and user.status=="approved":
#                 login(request,user)
#                 return redirect('recruiter_page')
#             else:
#                 login(request,user)
#                 return redirect('home')
#     return render(request,'login.html')



def become_recruiter(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if Recruiter.objects.filter(user=request.user).exists():
        messages.error(request, "Recruiter details already exist")
        return redirect('status_info')
    if request.method == 'POST':
        email = request.POST['email']
        company_name = request.POST['company_name']
        phone = request.POST['phone']
        company_address = request.POST['company_address']
        company_website = request.POST['company_website']
        Recruiter.objects.create(user=request.user,email=email,company_name=company_name,phone=phone,company_address=company_address,company_website=company_website,status='pending')

        request.user.role = 'recruiter'
        request.user.status = 'pending'
        request.user.save()
        messages.success(request, "Registration submitted. Waiting for admin approval.")
        return redirect('status_info')
    return render(request, 'become_recruiter.html')
# def post_job(request):
#     if Recruiter.objects.filter(user=request.user).exists():
#         messages.error('User already exists')
#     if request.method=='POST':
#         username=request.POST['username']
#         company_name=request.POST['company_name']
#         phone=request.POST['phone']
#         company_address=request.POST['company_address']
#         company_website=request.POST['company_website']
#         Recruiter.objects.create(username=request.user,company_name=company_name,phone=phone,company_address=company_address,company_website=company_website)
#         return redirect('status_info')
#     return render(request,'post_job.html')

def admin_page(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    pending_count = Recruiter.objects.filter(  status='pending').count()
    approved_count = Recruiter.objects.filter(  status='approved').count()
    rejected_count = Recruiter.objects.filter(  status='rejected').count()
    reapplied_count = Recruiter.objects.filter(  status='reapplied' ).count()

    return render(request, 'admin_page.html', {
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
        'reapplied_count': reapplied_count,
    })
   

# def jobseeker_page(request):
#     if request.user.role != 'jobseeker':
#         return redirect('login')
# #check applied or not (if apply panna should not show orels show)
#     # jobs = Job.objects.all().order_by('id')
#     applied_job=Application.objects.filter(applicant=request.user).values_list('job_id',flat=True)
#     jobs=Job.objects.exclude(id__in=applied_job)

#     paginator = Paginator(jobs, 6)
#     page_number = request.GET.get('page')
#     page_obj = paginator.get_page(page_number)

#     return render(request, 'jobseeker_page.html', {'jobs': page_obj})


def jobseeker_page(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role != 'jobseeker':
        return redirect('login')

    # Get the latest application for each job
    applied_job = Application.objects.filter(
        applicant=request.user
    ).order_by('job_id', '-id')

    applied_job_ids = []

    for application in applied_job:
        if application.job_id not in applied_job_ids:
            if application.status != 'rejected':
                applied_job_ids.append(application.job_id)

    # Hide jobs with pending or approved applications
    jobs = Job.objects.filter(is_active=True).exclude(id__in=applied_job_ids).order_by('id')

    paginator = Paginator(jobs, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'jobseeker_page.html', {
        'jobs': page_obj
    })
# def disable_job(request, id):
#     if not request.user.is_authenticated:
#         return redirect('login')

#     if request.user.role != 'recruiter':
#         return redirect('home')

#     job = Job.objects.filter(id=id,recruiter=request.user.recruiter ).first()
#     if job and request.method == 'POST':
#         job.is_active = False
#         job.save()
#         messages.success(request, 'Job disabled successfully!')

#     return redirect('recruiter_page')


# def recruiter_page (request):
#     if request.user.role!='recruiter' and request.user.status!='approved':
#         return redirect('login')
#     job=Job.objects.filter(recruiter__user=request.user)
#     return render(request,'recruiter_page.html',{'job':job})


def recruiter_page(request):
    if request.user.role != 'recruiter':
        return redirect('login')
    recruiter = Recruiter.objects.get(user=request.user)
    job = Job.objects.filter(recruiter=recruiter).order_by('id')
    paginator = Paginator(job, 6)
    page_number = request.GET.get('page')
    job = paginator.get_page(page_number)
    return render(request, 'recruiter_page.html', {'job': job})


def view_application(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'recruiter':
        return redirect('login')
    recruiter = Recruiter.objects.get(user=request.user)
    jobs = Job.objects.filter(recruiter=recruiter)
    application = Application.objects.filter(job__recruiter=recruiter).select_related('job', 'applicant').order_by('-id')
    job_name = request.GET.get('job_name')
    if job_name:
        application = application.filter( job__job_name=job_name)
    return render(request, 'view_application.html', {'application': application,'jobs': jobs, 'selected_job': job_name,})
 
def update_status(request,id):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role!='recruiter':
        return redirect('login')
    recruiter=Recruiter.objects.filter(user=request.user).first()
    application=Application.objects.filter(job__recruiter=recruiter,id=id).first()
    if request.method=='POST':
        status=request.POST.get('status')
        if status in ['selected','rejected']:
            application.status=status
            application.save()
            messages.success(request,"Application status updated!!")
    return redirect('recruiter_page')

def selected_candidates(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'recruiter':
        return redirect('login')
    recruiter = Recruiter.objects.filter(user=request.user).first()
    application = Application.objects.filter(job__recruiter=recruiter,  status='selected').select_related('job', 'applicant')
    return render(request, 'selected_candidates.html', { 'application': application})

def rejected_candidate(request, id):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role != 'recruiter':
        return redirect('login')

    if request.method != 'POST':
        return redirect('recruiter_page')

    recruiter = Recruiter.objects.filter(user=request.user).first()
    application = Application.objects.filter( id=id,job__recruiter=recruiter).select_related('job', 'applicant').first()

    if not application:
        messages.error(request, 'Application not found.')
        return redirect('recruiter_page')

    application.status = 'rejected'
    application.save()

    candidate_email = application.applicant.email

    if not candidate_email:
        messages.error(request, 'Candidate email address is missing.')
        return redirect('recruiter_page')

    try:
        send_mail(
            subject='Application Status Update',
            message=f"""Hello {application.applicant.username},

Thank you for applying for the position of {application.job.job_name}.

We regret to inform you that your application has not been selected for this position.

We appreciate your interest and wish you success in your job search.

Regards,
{recruiter.company_name}""",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[candidate_email],
            fail_silently=False,
        )

        messages.success(request, 'Candidate rejected and email sent successfully!')

    except Exception as e:
        messages.error(request, f'Email sending failed: {e}')

    return redirect('recruiter_page')

def rejected_candidates(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'recruiter':
        return redirect('login')
    recruiter = Recruiter.objects.filter(user=request.user).first()
    application = Application.objects.filter(job__recruiter=recruiter, status='rejected').select_related('job', 'applicant')
    return render(request, 'rejected_candidates.html', { 'application': application })    

def my_applications(request):
    if not request.user.is_authenticated:
        return redirect('login')
    application = Application.objects.filter( applicant=request.user ).order_by('-id')
    return render(request, 'my_applications.html', {'application': application})

# def approve(request,id):
#     recruiter=Recruiter.objects.filter(id=id,status='pending').first()
#     if recruiter:
#         recruiter.status='approved'
#         recruiter.save()
#         recruiter.user.status='approved'
#         recruiter.user.save()
#     return redirect('admin_page')

def approve(request, id):
    if not request.user.is_authenticated:
       return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    if request.method == 'POST':
        recruiter = Recruiter.objects.filter( id=id, status='pending').first()
        if recruiter:
            recruiter.status = 'approved'
            recruiter.save()
            recruiter.user.status = 'approved'
            recruiter.user.save()
            messages.success(request, 'Recruiter approved successfully!')
    return redirect('pending_recruiters')

# def reject(request, id):
#     if not request.user.is_authenticated:
#         return redirect('login')
#     if request.user.role != 'admin':
#         return redirect('home')
#     if request.method == 'POST':
#         recruiter = Recruiter.objects.filter(id=id, status='pending').first()
#         if recruiter:
#             recruiter.status = 'rejected'
#             recruiter.save()
#             recruiter.user.status = 'rejected'
#             recruiter.user.save()
#             messages.success(request, 'Recruiter rejected successfully!')
#     return redirect('pending_recruiters')


# def reject(request, id):
#     if not request.user.is_authenticated:
#         return redirect('login')

#     if request.user.role != 'admin':
#         return redirect('home')

#     if request.method == 'POST':
#         recruiter = Recruiter.objects.filter(
#             id=id,
#             status='pending'
#         ).select_related('user').first()

#         if recruiter:
#             recruiter.status = 'rejected'
#             recruiter.save()

#             recruiter.user.status = 'rejected'
#             recruiter.user.save()

#             try:
#                 if not recruiter.email:
#                     messages.warning(
#                         request,
#                         'Recruiter rejected, but email address is missing.'
#                     )
#                     return redirect('pending_recruiters')

#                 send_mail(
#                     subject='Recruiter Registration Status',
#                     message=f"""Hello {recruiter.user.username},

# Thank you for registering on our job portal.

# We regret to inform you that your recruiter registration for
# {recruiter.company_name} has not been approved.

# Regards,
# Job Portal Admin""",
#                     from_email=settings.DEFAULT_FROM_EMAIL,
#                     recipient_list=[recruiter.email],
#                     fail_silently=False
#                 )

#                 messages.success(
#                     request,
#                     'Recruiter rejected and email sent successfully!'
#                 )

#             except Exception as e:
#                 messages.error(request, f'Email sending failed: {e}')

#     return redirect('pending_recruiters')

def reject(request, id):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role != 'admin':
        return redirect('home')

    if request.method == 'POST':
        recruiter = Recruiter.objects.filter(
            id=id, status='pending'
        ).first()

        if recruiter:
            reason = request.POST.get('rejection_reason', '').strip()

            recruiter.status = 'rejected'
            recruiter.rejection_reason = reason
            recruiter.save()

            recruiter.user.status = 'rejected'
            recruiter.user.save()

            if recruiter.email:
                send_mail(
                    subject='Recruiter Registration Rejected',
                    message=(
                        f"Hello {recruiter.user.username},\n\n"
                        "Your recruiter registration has been rejected.\n\n"
                        f"Reason: {reason or 'No reason provided.'}\n\n"
                        "Please review the reason before reapplying."
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[recruiter.email],
                    fail_silently=False,
                )

            messages.success(request, 'Recruiter rejected successfully!')

    return redirect('pending_recruiters')

def view_recruiter(request, id):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    recruiter = Recruiter.objects.filter(id=id).first()
    if recruiter is None:
        messages.error(request, 'Recruiter not found.')
        return redirect('pending_recruiters')
    return render(request, 'view_recruiter.html', { 'recruiter': recruiter})
# def approve(request,id):
#     recruiter=CustomUser.objects.filter(id=id,role='recruiter',status='pending')
#     if request.method=='POST':
#         username=request.POST['username']
#         status=request.POST['status']
#         CustomUser.objects.filter(username=username,status='pending',role='recruiter').update(status='approved')
#         return redirect('status_info')
#     return render(request,'approve.html',{'recruiter':recruiter})

# def reject(request, id):
#     recruiter = Recruiter.objects.filter(id=id, status='pending').first()
#     if recruiter:
#         recruiter.status = 'rejected'
#         recruiter.save()
#         recruiter.user.status = 'rejected'
#         recruiter.user.save()
#     return redirect('admin_page')

# Pending Recruiters
def pending_recruiters(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    application = Recruiter.objects.filter(status='pending')
    return render(request, 'pending_recruiters.html', { 'application': application})



def approved_recruiters(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    approved = Recruiter.objects.filter(status='approved')
    return render(request, 'approved_recruiters.html', { 'approved': approved})
def rejected_recruiters(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    rejected = Recruiter.objects.filter(status='rejected')
    return render(request, 'rejected_recruiters.html', {'rejected': rejected})


def reapply_recruiter(request):
    if not request.user.is_authenticated:
        return redirect('login')
    recruiter = Recruiter.objects.filter( user=request.user, status='rejected').first()
    if not recruiter:
        return redirect('home')
    if request.method == 'POST':
        recruiter.email = request.POST['email']
        recruiter.company_name = request.POST['company_name']
        recruiter.phone = request.POST['phone']
        recruiter.company_address = request.POST['company_address']
        recruiter.status = 'pending'
        recruiter.is_reapplied = True
        recruiter.save()
        request.user.email = request.POST['email']
        request.user.status = 'pending'
        request.user.save()
        messages.success( request,'Your application has been resubmitted successfully.' )
        return redirect('status_info')
    return render( request, 'reapply_recruiter.html', {'recruiter': recruiter})


def reapplied_recruiters(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    reapplied = Recruiter.objects.filter( status='pending', is_reapplied=True )
    return render( request,'reapplied_recruiters.html', {'reapplied': reapplied})
def admin_all_jobs(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    jobs = Job.objects.all().order_by('-date_posted')
    return render(request, 'admin_all_jobs.html', {'jobs': jobs})

def admin_toggle_job(request, id):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    if request.method == 'POST':
        job = Job.objects.filter(id=id).first()
        if not job:
            messages.error(request, 'Job not found.')
            return redirect('admin_page')
        job.is_active = not job.is_active
        job.save()
        messages.success(request, 'Job status updated successfully.' )
    return redirect('admin_page')

def toggle_recruiter(request, id):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    if request.method == 'POST':
        recruiter = Recruiter.objects.filter(id=id).first()
        if not recruiter:
            messages.error(request, 'Recruiter not found.')
            return redirect('admin_page')
        recruiter.is_active = not recruiter.is_active
        recruiter.save()
        if recruiter.is_active:
            messages.success(request, 'Recruiter enabled successfully.')
        else:
            messages.success(request, 'Recruiter disabled successfully.')
    return redirect('admin_page')

def all_recruiters(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'admin':
        return redirect('home')
    recruiters = Recruiter.objects.select_related('user').all()
    return render(request, 'all_recruiters.html', {'recruiters': recruiters })

# def post_job(request):
#     if request.method == 'POST':
#         current_recruiter = Recruiter.objects.get(user=request.user)
#         job_name = request.POST.get('job_name')
#         job_description = request.POST.get('job_description')
#         qualification = request.POST.get('qualification')
#         salary = request.POST.get('salary')
#         end_date = request.POST.get('end_date')
#         Job.objects.create(recruiter=current_recruiter,job_name=job_name,job_description=job_description,qualification=qualification,salary=salary,end_date=end_date)
#         return redirect('recruiter_page')   
    # return render(request, 'post_job.html')
def recruiter_profile(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role != 'recruiter':
        return redirect('home')

    recruiter = Recruiter.objects.filter(user=request.user).first()
    if not recruiter:
        messages.error(request, 'Recruiter profile not found.')
        return redirect('home')
    return render( request, 'recruiter_profile.html',{'recruiter': recruiter})

def edit_recruiter_profile(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'recruiter':
        return redirect('home')
    recruiter = Recruiter.objects.filter(user=request.user).first()
    if not recruiter:
        messages.error(request, 'Recruiter profile not found.')
        return redirect('home')
    if request.method == 'POST':
        recruiter.email = request.POST['email']
        recruiter.company_name = request.POST['company_name']
        recruiter.phone = request.POST['phone']
        recruiter.company_address = request.POST['company_address']
        recruiter.company_website = request.POST['company_website']
        recruiter.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('recruiter_profile')
    return render(request,'edit_recruiter_profile.html', {'recruiter': recruiter} )


def post_job(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'recruiter' or request.user.status != 'approved':
        return redirect('home')
    current_recruiter = Recruiter.objects.filter(  user=request.user, status='approved' ).first()
    if not current_recruiter:
        return redirect('home')
    if request.method == 'POST':
        job_name = request.POST.get('job_name')
        job_description = request.POST.get('job_description')
        qualification = request.POST.get('qualification')
        salary = request.POST.get('salary')
        end_date = request.POST.get('end_date')
        Job.objects.create( recruiter=current_recruiter,job_name=job_name, job_description=job_description,  qualification=qualification,  salary=salary, end_date=end_date )
        messages.success(request, 'Job posted successfully!')
        return redirect('recruiter_page')
    return render(request, 'post_job.html')

def edit_job(request, id):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role != 'recruiter' or request.user.status != 'approved':
        messages.error(request, 'You are not authorized to edit jobs.')
        return redirect('home')

    recruiter = Recruiter.objects.filter(
        user=request.user, status='approved'
    ).first()

    job = Job.objects.filter(id=id, recruiter=recruiter).first()

    if not job:
        messages.error(request, 'Job not found or you are not allowed to edit it.')
        return redirect('recruiter_page')

    if request.method == 'POST':
        job.job_name = request.POST['job_name']
        job.job_description = request.POST['job_description']
        job.qualification = request.POST['qualification']
        job.salary = request.POST['salary']
        job.end_date = request.POST['end_date']
        job.save()
        messages.success(request, 'Job updated successfully!')
        return redirect('recruiter_page')

    return render(request, 'edit_job.html', {'job': job})

def delete_job(request, id):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'recruiter' or request.user.status != 'approved':
        messages.error(request, 'You are not authorized to delete jobs.')
        return redirect('home')
    recruiter = Recruiter.objects.filter( user=request.user, status='approved').first()

    job = Job.objects.filter( id=id, recruiter=recruiter ).first()

    if not job:
        messages.error(request, 'Job not found or you are not allowed to delete it.')
        return redirect('recruiter_page')

    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted successfully!')
        return redirect('recruiter_page')

    messages.error(request, 'Invalid request.')
    return redirect('recruiter_page')

def toggle_job(request, id):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role != 'recruiter' or request.user.status != 'approved':
        messages.error(request, 'You are not authorized.')
        return redirect('home')

    job = Job.objects.filter(
        id=id,
        recruiter=request.user.recruiter
    ).first()

    if not job:
        messages.error(request, 'Job not found.')
        return redirect('recruiter_page')

    if request.method == 'POST':
        job.is_active = not job.is_active
        job.save()

        if job.is_active:
            messages.success(request, 'Job enabled successfully!')
        else:
            messages.success(request, 'Job disabled successfully!')

    return redirect('recruiter_page')

def apply_job(request,id):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role!='jobseeker':
        return redirect('login')
    profile = Jobseeker.objects.filter(user=request.user).first()
    if not profile:
        messages.error(request, 'Please create your profile')
        return redirect('jobseeker_profile')
    job=Job.objects.get(id=id)
    if not job:
        messages.error(request, 'Job not found')
        return redirect('jobseeker_page')
    already_applied = Application.objects.filter( job=job, applicant=request.user).order_by('-id').first()
    if already_applied and already_applied.status != 'rejected':
        messages.error(request, 'You have already applied for this job')
        return redirect('jobseeker_page')

    if request.method=='POST':
        resume = request.FILES.get('resume')
        cover_letter = request.POST.get('cover_letter', '')
        # candidate_type = request.POST.get('candidate_type')
        # graduation_degree = request.POST.get('graduation_degree')
        # graduation_year = request.POST.get('graduation_year')
        
        # print(candidate_type)
        Application.objects.create(job=job,applicant=request.user,resume=resume,cover_letter=cover_letter)
        messages.success(request, 'Your application submitted successfully!')
        return redirect('my_applications')
    return render(request,'apply_job.html', {'job':job})

def jobseeker_profile(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'jobseeker':
        return redirect('home')
    try:
        profile = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        profile = None
    education = Education.objects.filter(user=request.user)
    return render(request, 'jobseeker_profile.html', { 'profile': profile, 'education': education})

def create_jobseeker_profile(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'jobseeker':
        return redirect('home')
    try:
        profile = Jobseeker.objects.get(user=request.user)
        messages.info(request, 'Your profile already exists.')
        return redirect('jobseeker_profile')
    except Jobseeker.DoesNotExist:
        pass
    if request.method == 'POST':
        phone = request.POST.get('phone')
        skills = request.POST.get('skills')
        experience = request.POST.get('experience')
        profile_pic = request.FILES.get('profile_pic')
        resume = request.FILES.get('resume')
        Jobseeker.objects.create( user=request.user, phone=phone, skills=skills, experience=experience, profile_pic=profile_pic,  resume=resume )
        messages.success( request, 'Your profile was created successfully!' )
        return redirect('jobseeker_profile')
    return render(request, 'create_jobseeker_profile.html')

def view_applicant_profile(request, id):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'recruiter':
        return redirect('home')
    recruiter = Recruiter.objects.filter( user=request.user ).first()
    if not recruiter:
        return redirect('home')
    applicant = CustomUser.objects.filter( id=id,  role='jobseeker').first()
    if not applicant:
        messages.error(request, 'Jobseeker not found.')
        return redirect('view_application')
    application = Application.objects.filter( applicant=applicant, job__recruiter=recruiter).first()
    if not application:
        messages.error(request, 'Applicant profile not available.')
        return redirect('view_application')

    try:
        profile = Jobseeker.objects.get(user=applicant)
    except Jobseeker.DoesNotExist:
        profile = None
    education = Education.objects.filter(user=applicant)
    return render(request, 'view_applicant_profile.html', {  'applicant': applicant,'profile': profile, 'education': education, 'application': application,})


# def view_applicant(request,id):
#     if not request.user.is_authenticated:
#         return redirect('login')
#     if request.user.role!='recruiter':
#         return redirect('home')
#     recruiter=Recruiter.objects.filter(user=request.user).first()
#     if not recruiter:
#         return redirect('home')    
#     applicant=CustomUser.objects.filter(id=id ,role='jobseeker').first()
#     if not applicant:
#         return redirect('view_application')
#     application=Application.objects.filter(applicant=applicant,job__recruiter=recruiter)
#     if not application:
#         messages.error(request, 'Applicant profile not available.')
#         return redirect('view_application')
#     try:
#         profile=Jobseeker.objects.filter(applicant=request.user)
    

def add_education(request):
    if not request.user.is_authenticated:
        return redirect('login')
    education = Education.objects.filter(user=request.user)
    has_10th = education.filter(education='10th Standard').exists()
    has_12th = education.filter(education='12th Standard').exists()
    has_degree = education.exclude( education__in=['10th Standard', '12th Standard']).exists()
    if request.method == 'POST':
        qualifications = request.POST.getlist('education')
        institutions = request.POST.getlist('institution')
        years = request.POST.getlist('passing_year')
        percentages = request.POST.getlist('percentage')
        for i in range(len(qualifications)):
            Education.objects.create(
                user=request.user,
                education=qualifications[i],
                institution=institutions[i],
                passing_year=years[i] or None,
                percentage=percentages[i] or None
            )

        messages.success(request, 'Education details saved!')
        return redirect('jobseeker_profile')

    return render(request, 'jobseeker_education.html', {'has_10th': has_10th, 'has_12th': has_12th, 'has_degree': has_degree, })


def edit_jobseeker_profile(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'jobseeker':
        return redirect('home')
    try:
        profile = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return redirect('create_jobseeker_profile')
    if request.method == 'POST':
        profile.phone = request.POST.get('phone')
        profile.skills = request.POST.get('skills')
        profile.experience = request.POST.get('experience') or 'Fresher'

        if request.FILES.get('profile_pic'):
            profile.profile_pic = request.FILES.get('profile_pic')

        if request.FILES.get('resume'):
            profile.resume = request.FILES.get('resume')

        profile.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('jobseeker_profile')
    return render(request, 'edit_jobseeker_profile.html', { 'profile': profile })

def delete_jobseeker_profile(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'jobseeker':
        return redirect('home')
    if request.method == 'POST':
        try:
            profile = Jobseeker.objects.get(user=request.user)
            profile.delete()
            messages.success(request, 'Profile deleted successfully!')
        except Jobseeker.DoesNotExist:
            messages.error(request, 'Profile not found.')

    return redirect('jobseeker_profile')


def edit_education(request, id):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role != 'jobseeker':
        return redirect('home')
    try:
        item = Education.objects.get(id=id, user=request.user)
    except Education.DoesNotExist:
        messages.error(request, 'Education record not found.')
        return redirect('jobseeker_profile')

    if request.method == 'POST':
        item.education = request.POST.get('education')
        item.institution = request.POST.get('institution')
        item.passing_year = request.POST.get('passing_year') or None
        item.percentage = request.POST.get('percentage') or None

        item.save()
        messages.success(request, 'Education updated successfully!')
        return redirect('jobseeker_profile')

    return render(request, 'edit_education.html', {
        'item': item
    })


def delete_education(request, id):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role != 'jobseeker':
        return redirect('home')

    if request.method == 'POST':
        try:
            item = Education.objects.get(id=id, user=request.user)
            item.delete()
            messages.success(request, 'Education deleted successfully!')
        except Education.DoesNotExist:
            messages.error(request, 'Education record not found.')

    return redirect('jobseeker_profile')

def status_info(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role == 'recruiter':
        recruiter = Recruiter.objects.filter(user=request.user).first()
        if recruiter:
            return render(request, 'status_info.html', {'recruiter': recruiter })
    return redirect('home')

def user_logout(request):
    logout(request)
    return redirect('login')




# def update_status(request, id):
#     if not request.user.is_authenticated:
#         return redirect('login')

#     if request.user.role != 'recruiter':
#         return redirect('login')

#     if request.method != 'POST':
#         return redirect('view_application')

#     recruiter = Recruiter.objects.filter(
#         user=request.user,
#         status='approved'
#     ).first()

#     application = Application.objects.filter(
#         job__recruiter=recruiter,
#         id=id
#     ).select_related('job', 'applicant').first()

#     if not application:
#         messages.error(request, 'Application not found.')
#         return redirect('view_application')

#     status = request.POST.get('status')

#     if status not in ['selected', 'rejected']:
#         messages.error(request, 'Invalid application status.')
#         return redirect('view_application')

#     application.status = status
#     application.save()

#     if status == 'rejected':
#         candidate_email = application.applicant.email

#         if not candidate_email:
#             messages.warning(
#                 request,
#                 'Application rejected, but candidate email is missing.'
#             )
#             return redirect('view_application')

#         try:
#             send_mail(
#                 subject='Job Application Status Update',
#                 message=f"""Hello {application.applicant.username},

# Thank you for applying for the position of {application.job.job_name}.

# We regret to inform you that your application has not been selected.

# We appreciate your interest and wish you success in your job search.

# Regards,
# {recruiter.company_name}""",
#                 from_email=settings.DEFAULT_FROM_EMAIL,
#                 recipient_list=[candidate_email],
#                 fail_silently=False
#             )

#             messages.success(
#                 request,
#                 'Application rejected and email sent successfully!'
#             )

#         except Exception as e:
#             messages.error(request, f'Email sending failed: {e}')

#     else:
#         messages.success(request, 'Candidate selected successfully!')

#     return redirect('view_application')
