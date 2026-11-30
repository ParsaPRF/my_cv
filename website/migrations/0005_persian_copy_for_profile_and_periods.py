"""Fill the Persian copy that 0004 introduced.

Kept as data (not as fixtures) so the tracked db.sqlite3 and any fresh
checkout render a fully Persian /fa/ page.
"""
from django.db import migrations

PROFILE_FA = {
    "name_fa": "امیر پارسا فتح‌اللهی",
    "location_fa": "ایران، تهران",
}

PERIOD_FA = {
    "Education": {"2021 - Present": "۲۰۲۱ - اکنون"},
    "Experience": {
        "2023 - Present": "۲۰۲۳ - اکنون",
        "2022 - Present": "۲۰۲۲ - اکنون",
    },
}


def forwards(apps, schema_editor):
    Profile = apps.get_model("website", "Profile")
    Education = apps.get_model("website", "Education")
    Experience = apps.get_model("website", "Experience")

    for profile in Profile.objects.all():
        for field, value in PROFILE_FA.items():
            if not getattr(profile, field):
                setattr(profile, field, value)
        profile.save()

    for education in Education.objects.all():
        if not education.period_fa:
            education.period_fa = PERIOD_FA["Education"].get(
                education.period, education.period
            )
            education.save()

    for experience in Experience.objects.all():
        if not experience.period_fa:
            experience.period_fa = PERIOD_FA["Experience"].get(
                experience.period, experience.period
            )
            experience.save()


def backwards(apps, schema_editor):
    Profile = apps.get_model("website", "Profile")
    Education = apps.get_model("website", "Education")
    Experience = apps.get_model("website", "Experience")
    Profile.objects.update(name_fa="", location_fa="")
    Education.objects.update(period_fa="")
    Experience.objects.update(period_fa="")


class Migration(migrations.Migration):
    dependencies = [
        ("website", "0004_education_period_fa_experience_period_fa_and_more"),
    ]

    operations = [migrations.RunPython(forwards, backwards)]