"""Give every skill category its own icon and fix the Persian surname.

The category icon used to be hard-coded in the template (`fa fa-code` for
every card). It is now a model field, so the six categories shipped with the
site get a fitting Font Awesome icon here. Same migration also rewrites the
Persian family name to «فتح الهی» (the spelling the owner uses).
"""
from django.db import migrations

ICON_BY_NAME = {
    "Front-end": "fa-desktop",
    "Back-end": "fa-server",
    "Tools": "fa-wrench",
    "Database": "fa-database",
    "Design": "fa-paint-brush",
    "Other Skills": "fa-lightbulb-o",
}

ICON_BY_NAME_FA = {
    "فرانت\u200cاند": "fa-desktop",
    "بک\u200cاند": "fa-server",
    "ابزارها": "fa-wrench",
    "پایگاه داده": "fa-database",
    "طراحی": "fa-paint-brush",
    "مهارت\u200cهای دیگر": "fa-lightbulb-o",
}

OLD_SURNAME = "فتح\u200cاللهی"
NEW_SURNAME = "فتح الهی"


def forwards(apps, schema_editor):
    SkillCategory = apps.get_model("website", "SkillCategory")
    for category in SkillCategory.objects.all():
        icon = ICON_BY_NAME.get(category.name) or ICON_BY_NAME_FA.get(
            category.name_fa or ""
        )
        if icon and category.icon != icon:
            category.icon = icon
            category.save(update_fields=["icon"])

    Profile = apps.get_model("website", "Profile")
    for profile in Profile.objects.all():
        name = profile.name_fa or ""
        if OLD_SURNAME in name:
            profile.name_fa = name.replace(OLD_SURNAME, NEW_SURNAME)
            profile.save(update_fields=["name_fa"])


def backwards(apps, schema_editor):
    SkillCategory = apps.get_model("website", "SkillCategory")
    SkillCategory.objects.update(icon="fa-code")

    Profile = apps.get_model("website", "Profile")
    for profile in Profile.objects.all():
        name = profile.name_fa or ""
        if NEW_SURNAME in name:
            profile.name_fa = name.replace(NEW_SURNAME, OLD_SURNAME)
            profile.save(update_fields=["name_fa"])


class Migration(migrations.Migration):

    dependencies = [
        ("website", "0006_skillcategory_icon"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]