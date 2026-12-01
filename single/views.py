from django.shortcuts import render
from django.shortcuts import render
from .models import Profile

# TODO: این اپ قدیمی است، استفاده نمیشود
# home() is not in urls either, resume_view is the only thing wired up


def home(request):
    return render(request, "single/home.html")


def resume_view(request):
    # profile data is hardcoded here for now, no db
    profile = {
        'full_name': 'امیر پارسا فتح الهی',
        'job_title': 'توسعه‌دهنده وب',
        'email': 'parsatf98@gmail.com',
        'phone': '+98 919 213 6163',
        'birthday': '۲۱ آبان ۱۳۸۳',
        'address': 'تهران، ایران',
        'bio': 'من یک توسعه‌دهنده وب با سابقه کار روی پروژه‌های مختلف هستم. به زبان پایتون و فریم‌ورک جنگو تسلط دارم و علاقه‌مند به یادگیری تکنولوژی‌های جدید هستم.',
        'facebook': 'https://facebook.com',
        'twitter': 'https://twitter.com',
        'instagram': 'https://instagram.com',
    }

    context = {'profile': profile}
    return render(request, 'single/home.html', context)
