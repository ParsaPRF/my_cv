from django.db import models

# فیلدهای _fa اختیاری هستند؛ اگر خالی بمانند نسخه انگلیسی نمایش داده می‌شود.
# فیلد order هم ترتیب نمایش را تعیین می‌کند (عدد کمتر = بالاتر).


class Profile(models.Model):
    name = models.CharField(max_length=255)
    name_fa = models.CharField(max_length=255, blank=True, default='')
    title = models.CharField(max_length=255)
    title_fa = models.CharField(max_length=255, blank=True, default='')
    bio = models.TextField()
    bio_fa = models.TextField(blank=True, default='')
    age = models.PositiveIntegerField()
    location = models.CharField(max_length=255)
    location_fa = models.CharField(max_length=255, blank=True, default='')
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    linkedin = models.URLField(blank=True)
    github = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    photo = models.ImageField(upload_to='profile/', blank=True)
    cv_file = models.FileField(upload_to='cv/', blank=True)

    def __str__(self):
        return self.name


class SkillCategory(models.Model):
    name = models.CharField(max_length=100)
    name_fa = models.CharField(max_length=100, blank=True, default='')
    icon = models.CharField(
        max_length=50, blank=True, default='fa-code',
        help_text='Font Awesome 4 icon class for this category, e.g. fa-desktop',
    )

    class Meta:
        verbose_name_plural = 'Skill Categories'

    def __str__(self):
        return self.name


class Skill(models.Model):
    category = models.ForeignKey(SkillCategory, on_delete=models.CASCADE, related_name='skills')
    name = models.CharField(max_length=100)
    name_fa = models.CharField(max_length=100, blank=True, default='')
    description = models.TextField()
    description_fa = models.TextField(blank=True, default='')

    def __str__(self):
        return self.name


class Education(models.Model):
    title = models.CharField(max_length=255)
    title_fa = models.CharField(max_length=255, blank=True, default='')
    institution = models.CharField(max_length=255)
    institution_fa = models.CharField(max_length=255, blank=True, default='')
    period = models.CharField(max_length=100)
    period_fa = models.CharField(max_length=100, blank=True, default='')
    description = models.TextField()
    description_fa = models.TextField(blank=True, default='')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title


class Experience(models.Model):
    title = models.CharField(max_length=255)
    title_fa = models.CharField(max_length=255, blank=True, default='')
    period = models.CharField(max_length=100)
    period_fa = models.CharField(max_length=100, blank=True, default='')
    description = models.TextField()
    description_fa = models.TextField(blank=True, default='')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title


class ProjectCategory(models.Model):
    name = models.CharField(max_length=100)
    name_fa = models.CharField(max_length=100, blank=True, default='')

    class Meta:
        verbose_name_plural = 'Project Categories'

    def __str__(self):
        return self.name


class Project(models.Model):
    title = models.CharField(max_length=255)
    title_fa = models.CharField(max_length=255, blank=True, default='')
    category = models.ForeignKey(ProjectCategory, on_delete=models.CASCADE, related_name='projects')
    technologies = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    description_fa = models.TextField(blank=True, default='')
    image = models.ImageField(upload_to='projects/', blank=True)
    github_url = models.URLField(blank=True)
    demo_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title


class ProgrammingLanguage(models.Model):
    name = models.CharField(max_length=100)
    name_fa = models.CharField(max_length=100, blank=True, default='')
    technologies = models.CharField(max_length=255)
    technologies_fa = models.CharField(max_length=255, blank=True, default='')
    percentage = models.PositiveIntegerField(default=0)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name_plural = 'Programming Languages'

    def __str__(self):
        return self.name


class LanguageCertificate(models.Model):
    title = models.CharField(max_length=255)
    title_fa = models.CharField(max_length=255, blank=True, default='')
    institution = models.CharField(max_length=255)
    institution_fa = models.CharField(max_length=255, blank=True, default='')
    level = models.CharField(max_length=50)
    level_fa = models.CharField(max_length=50, blank=True, default='')
    logo = models.CharField(
        max_length=50, blank=True, default='',
        help_text="Optional brand mark shown instead of the generic certificate "
                  "icon. Supported values: empty (default certificate icon), "
                  "'ili' (Iran Language Institute / کانون زبان ایران logo).",
    )

    def __str__(self):
        return self.title


class Contact(models.Model):
    name = models.CharField(max_length=255, blank=True)
    email = models.EmailField()
    subject = models.CharField(max_length=255, null=True, blank=True)
    message = models.TextField()
    created_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_date']

    def __str__(self):
        return f"{self.name}"


class Newsletter(models.Model):
    email = models.EmailField()

    def __str__(self):
        return self.email
