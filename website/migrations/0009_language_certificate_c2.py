from django.db import migrations

FIELDS = ('title', 'title_fa', 'level', 'level_fa')


def c1_to_c2(apps, schema_editor):
    """The language certificate was re-graded from C1 to C2."""
    LanguageCertificate = apps.get_model('website', 'LanguageCertificate')
    for cert in LanguageCertificate.objects.all():
        changed = []
        for field in FIELDS:
            value = getattr(cert, field) or ''
            if 'C1' in value:
                setattr(cert, field, value.replace('C1', 'C2'))
                changed.append(field)
        if changed:
            cert.save(update_fields=changed)


def c2_to_c1(apps, schema_editor):
    LanguageCertificate = apps.get_model('website', 'LanguageCertificate')
    for cert in LanguageCertificate.objects.all():
        changed = []
        for field in FIELDS:
            value = getattr(cert, field) or ''
            if 'C2' in value:
                setattr(cert, field, value.replace('C2', 'C1'))
                changed.append(field)
        if changed:
            cert.save(update_fields=changed)


class Migration(migrations.Migration):

    dependencies = [
        ('website', '0008_languagecertificate_logo'),
    ]

    operations = [
        migrations.RunPython(c1_to_c2, c2_to_c1),
    ]