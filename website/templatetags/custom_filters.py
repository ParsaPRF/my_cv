from django import template

register = template.Library()

# ارقام فارسی، به همون ترتیب ۰ تا ۹
PERSIAN_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


@register.filter(name='split')
def split_string(value, delimiter=','):
    if not value:
        return []
    return [item.strip() for item in value.split(delimiter) if item.strip()]


@register.filter(name='digits')
def digits(value, lang='en'):
    if value is None:
        return ''
    text = str(value)
    return text.translate(PERSIAN_DIGITS) if lang == 'fa' else text


@register.filter(name='percent')
def percent(value, lang='en'):
    text = digits(value, lang)
    return text + ('٪' if lang == 'fa' else '%')
