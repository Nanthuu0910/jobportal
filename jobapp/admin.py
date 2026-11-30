from django.contrib import admin
from jobapp.models import *
# from unfold.admin import ModelAdmin

# class CustomUserAdmin(ModelAdmin):
#     list_display=['username','password','first_name']
# admin.site.register(CustomUser,CustomUserAdmin)
admin.site.register(CustomUser)
admin.site.register(Jobseeker)
admin.site.register(Education)
admin.site.register(Recruiter)
admin.site.register(Job)

