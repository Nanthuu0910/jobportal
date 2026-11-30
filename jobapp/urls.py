from django.urls import path
from jobapp.views import *
from django.conf import settings
from django.conf.urls.static import static


urlpatterns=[
    path('',home,name='home'),
    path('register/',register,name='register'),
    # path('',,name=''),
    path('login/',user_login,name='login'),
    path('become_recruiter/',become_recruiter,name='become_recruiter'),
    path('admin_page/',admin_page,name='admin_page'),
    path('jobseeker_page',jobseeker_page,name='jobseeker_page'),
    path('recruiter_page',recruiter_page,name='recruiter_page'),
    path('approve/<int:id>/', approve, name='approve'),
    path('reject/<int:id>/', reject, name='reject'),
    path('logout/', user_logout, name='logout'),
    path('post_job/',post_job,name='post_job'),
    path('job_detail/<int:id>/',job_detail, name='job_detail'),
    path('search/',search_job,name='search_job'),
    path('apply_job/<int:id>',apply_job,name='apply_job'),
    path('status_info/', status_info, name='status_info'),
    path('update_status/<int:id>',update_status,name='update_status'),
    path('my_applications/',my_applications, name='my_applications'),
    path('view_application/',view_application, name='view_application'),
    path('jobseeker_profile/',jobseeker_profile, name='jobseeker_profile'),
    path('add_education/',add_education, name='add_education'),
    path('create_jobseeker_profile/',create_jobseeker_profile,name='create_jobseeker_profile'),
    path('edit_jobseeker_profile/',edit_jobseeker_profile, name='edit_jobseeker_profile' ),
    path( 'delete_jobseeker_profile/',delete_jobseeker_profile,name='delete_jobseeker_profile'),
    path('edit_education/<int:id>/',edit_education,name='edit_education'),
    path('delete_education/<int:id>/',delete_education,name='delete_education'),
    path('pending-recruiters/', pending_recruiters, name='pending_recruiters'),
    path('approved-recruiters/', approved_recruiters, name='approved_recruiters'),
    path('rejected-recruiters/', rejected_recruiters, name='rejected_recruiters'),
    path('reapplied_recruiters/', reapplied_recruiters, name='reapplied_recruiters'),
    path('view_recruiter/<int:id>/', view_recruiter, name='view_recruiter'),
    path( 'reapply_recruiter/', reapply_recruiter,  name='reapply_recruiter'),
    path('selected-candidates/', selected_candidates,name='selected_candidates'),
    path('rejected_candidate/<int:id>', rejected_candidate, name='rejected_candidate'),
     path('view_applicant_profile/<int:id>/',view_applicant_profile,name='view_applicant_profile'),
     path('delete_job/<int:id>/',delete_job, name='delete_job'),
     path('edit_job/<int:id>/', edit_job, name='edit_job'),
     path('toggle_job/<int:id>/', toggle_job, name='toggle_job'),
     path('recruiter_profile/', recruiter_profile, name='recruiter_profile'),
     path('rejected_candidates/', rejected_candidates, name='rejected_candidates'),

path('edit_recruiter_profile/', edit_recruiter_profile, name='edit_recruiter_profile'),
path('toggle-recruiter/<int:id>/', toggle_recruiter,name='toggle_recruiter'),
path('all-recruiters/', all_recruiters, name='all_recruiters'),
path('admin-all-jobs/',admin_all_jobs, name='admin_all_jobs'),
path('admin-toggle-job/<int:id>/',admin_toggle_job, name='admin_toggle_job'),
]
urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)