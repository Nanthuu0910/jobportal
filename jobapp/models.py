from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    role_choices=(
         ('jobseeker', 'Job Seeker'),
        ('recruiter', 'Recruiter'),
        ('admin','Admin'),
    )
    status_choice=(
        ('pending','Pending'),
        ('approved','Approved'),
        ('rejected','Rejected')
    )
    role= models.CharField(max_length=20,choices=role_choices,default='jobseeker')
    status=models.CharField(max_length=20,choices=status_choice,default='pending')
    
class Education(models.Model):
    user=models.ForeignKey(CustomUser,on_delete=models.CASCADE)
    education=models.CharField(max_length=100)
    percentage=models.DecimalField(max_digits=5,decimal_places=2,null=True, blank=True)
    institution=models.CharField(max_length=100)
    passing_year = models.PositiveIntegerField(null=True, blank=True)
    

class Jobseeker(models.Model):
    user=models.OneToOneField(CustomUser,on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    profile_pic = models.ImageField(upload_to="candidateprofile/",blank=True,  null=True)
    resume = models.FileField(  upload_to="resumes/", blank=True, null=True)
    skills = models.CharField(max_length=100)
    experience = models.CharField(max_length=100, default="Fresher")
    def __str__(self):
        return self.user.username
    

class Recruiter(models.Model):
    status_choice=(
            ('pending','Pending'),
            ('approved','Approved'),
            ('rejected','Rejected')
        )
    user=models.OneToOneField(CustomUser,on_delete=models.CASCADE)
    phone=models.IntegerField(max_length=15,null=False,blank=False)
    email=models.EmailField(null=False,blank=False)
    company_name=models.CharField(max_length=100,null=False,blank=False)
    company_address=models.CharField(max_length=100,null=False,blank=False)
    company_website=models.URLField(blank=True)
    status=models.CharField(max_length=20,choices=status_choice,default='pending')
    is_reapplied = models.BooleanField(default=False)
    rejection_reason = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    def __str__(self):
        return self.user

class Job(models.Model):
    recruiter=models.ForeignKey(Recruiter,on_delete=models.CASCADE)
    job_name=models.CharField(max_length=100)
    job_description=models.TextField()
    qualification=models.CharField(max_length=100)
    salary=models.IntegerField(max_length=10)
    date_posted=models.DateTimeField(auto_now=True)
    end_date=models.DateField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.job_name

class Application(models.Model):
    status_choice=(
                ('pending','Pending'),
                ('approved','Approved'),
                ('rejected','Rejected')
            )
    candidate_type_choices = (
        ('fresher', 'Fresher'),
        ('experienced', 'Experienced')
    )
    applicant=models.ForeignKey(CustomUser,on_delete=models.CASCADE)
    job=models.ForeignKey(Job,on_delete=models.CASCADE)
    candidate_type = models.CharField(max_length=20,choices=candidate_type_choices )
    graduation_degree = models.CharField(max_length=100,default='')
  
    graduation_year = models.PositiveIntegerField( null=True,blank=True)
    resume=models.FileField(upload_to="resumes/")
    cover_letter=models.FileField(upload_to="coverletter/")
    applied_time=models.DateTimeField(auto_now_add=True)
    status=models.CharField(max_length=20,choices=status_choice,default='pending')
    candidate_type = models.CharField(max_length=20,default='Fresher')

    def __str__(self):
        return f'{self.applicant.user.username} applied to {self.job.job_name}'