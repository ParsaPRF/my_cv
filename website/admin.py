from django.contrib import admin
from django_summernote.admin import SummernoteModelAdmin
from .models import (
    Profile, SkillCategory, Skill, Education, Experience,
    ProjectCategory, Project, ProgrammingLanguage,
    LanguageCertificate, Contact, Newsletter
)


@admin.register(Profile)
class ProfileAdmin(SummernoteModelAdmin):
    list_display = ('name', 'email', 'phone', 'photo')
    summernote_fields = ('bio', 'bio_fa')
    fieldsets = (
        ('Personal Info', {
            'fields': ('name', 'name_fa', 'title', 'title_fa', 'bio', 'bio_fa', 'age', 'location', 'location_fa', 'photo')
        }),
        ('Contact Info', {
            'fields': ('email', 'phone')
        }),
        ('Social Links', {
            'fields': ('linkedin', 'github', 'instagram')
        }),
        ('Files', {
            'fields': ('cv_file',)
        }),
    )


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'name_fa', 'icon')
    fields = ('name', 'name_fa', 'icon')
    help_texts = {
        'icon': 'Font Awesome 4 class shown next to the category title '
                '(e.g. fa-desktop, fa-server, fa-wrench, fa-database, '
                'fa-paint-brush, fa-lightbulb-o).',
    }


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'name_fa', 'category')
    list_filter = ('category',)


@admin.register(Education)
class EducationAdmin(SummernoteModelAdmin):
    list_display = ('title', 'title_fa', 'institution', 'period', 'period_fa', 'order')
    ordering = ('order',)
    summernote_fields = ('description', 'description_fa')


@admin.register(Experience)
class ExperienceAdmin(SummernoteModelAdmin):
    list_display = ('title', 'title_fa', 'period', 'period_fa', 'order')
    ordering = ('order',)
    summernote_fields = ('description', 'description_fa')


@admin.register(ProjectCategory)
class ProjectCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'name_fa')


@admin.register(Project)
class ProjectAdmin(SummernoteModelAdmin):
    list_display = ('title', 'title_fa', 'category', 'image', 'order')
    list_filter = ('category',)
    ordering = ('order',)
    summernote_fields = ('description', 'description_fa')
    fieldsets = (
        ('Project Info', {
            'fields': ('title', 'title_fa', 'category', 'technologies', 'description', 'description_fa')
        }),
        ('Media', {
            'fields': ('image',)
        }),
        ('Links', {
            'fields': ('github_url', 'demo_url', 'live_url')
        }),
        ('Ordering', {
            'fields': ('order',)
        }),
    )


@admin.register(ProgrammingLanguage)
class ProgrammingLanguageAdmin(admin.ModelAdmin):
    list_display = ('name', 'name_fa', 'percentage', 'order')
    ordering = ('order',)


@admin.register(LanguageCertificate)
class LanguageCertificateAdmin(admin.ModelAdmin):
    list_display = ('title', 'title_fa', 'institution', 'level', 'logo')
    fields = ('title', 'title_fa', 'institution', 'institution_fa',
              'level', 'level_fa', 'logo')


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_date')


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ('email',)
