from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()

CURRENCY = 'ج.م'


@register.filter
def money(value):
    """418.3 -> '418.30 ج.م', 1298 -> '1,298.00 ج.م' (western digits, comma thousands)."""
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return value
    return f'{amount:,.2f} {CURRENCY}'


@register.filter
def money_plain(value):
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return value
    return f'{amount:,.2f}'
