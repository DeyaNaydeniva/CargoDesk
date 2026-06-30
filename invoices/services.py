"""Бизнес логика за фактуриране: генериране на фактура от курс и рендиране на PDF."""
import io
import os
from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings
from django.core.exceptions import ValidationError

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from courses.models import Course
from .models import Invoice

TWO_PLACES = Decimal('0.01')

# Бранд цветове (виж frontend/src/index.css).
ACCENT = HexColor('#00D4AA')
DARK = HexColor('#1A202C')
TEXT = HexColor('#1A202C')
MUTED = HexColor('#718096')
LINE = HexColor('#E2E8F0')

_FONTS_REGISTERED = False
FONT = 'DejaVuSans'
FONT_BOLD = 'DejaVuSans-Bold'


def _register_fonts():
    """Регистрира кирилските шрифтове веднъж (DejaVu поддържа кирилица)."""
    global _FONTS_REGISTERED
    if _FONTS_REGISTERED:
        return
    base = os.path.join(os.path.dirname(__file__), 'fonts')
    pdfmetrics.registerFont(TTFont(FONT, os.path.join(base, 'DejaVuSans.ttf')))
    pdfmetrics.registerFont(TTFont(FONT_BOLD, os.path.join(base, 'DejaVuSans-Bold.ttf')))
    _FONTS_REGISTERED = True


def _q(value):
    """Закръгля до 2 знака по търговския стандарт."""
    return Decimal(value).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def generate_invoice_for_course(course, user=None):
    """Създава фактура от изпълнен курс с коректно ДДС изчисление.

    Хвърля ValidationError ако курсът не е „Изпълнен" или вече е фактуриран.
    """
    if hasattr(course, 'invoice'):
        raise ValidationError('За този курс вече има издадена фактура.')
    if course.status != Course.Status.DONE:
        raise ValidationError(
            'Фактура може да се генерира само за курс със статус „Изпълнен".'
        )

    net = _q(course.price)
    vat_rate = Decimal('20.00')
    vat = _q(net * vat_rate / Decimal('100'))
    gross = _q(net + vat)

    invoice = Invoice.objects.create(
        course=course,
        buyer_name=course.customer.name,
        buyer_eik=course.customer.eik,
        buyer_vat=course.customer.vat_number,
        buyer_address=course.customer.address,
        description=f'Транспортна услуга по курс {course.number}',
        route_from=course.loading_address,
        route_to=course.unloading_address,
        net_amount=net,
        vat_rate=vat_rate,
        vat_amount=vat,
        gross_amount=gross,
        currency=course.currency,
        created_by=user,
    )

    course.status = Course.Status.INVOICED
    course.save(update_fields=['status', 'updated_at'])

    return invoice


def _money(value, currency):
    formatted = f'{value:,.2f}'.replace(',', ' ')
    return f'{formatted} {currency}'


def build_invoice_pdf(invoice):
    """Рендира фактурата като PDF (bytes) с ReportLab. Светъл фон, лого, акцентна линия."""
    _register_fonts()
    issuer = getattr(settings, 'INVOICE_ISSUER', {})

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    left = 20 * mm
    right = width - 20 * mm
    y = height - 22 * mm

    # --- Хедър: лого вляво, „ФАКТУРА" + номер вдясно ---
    c.setFont(FONT_BOLD, 22)
    c.setFillColor(TEXT)
    c.drawString(left, y, 'Cargo')
    cargo_w = c.stringWidth('Cargo', FONT_BOLD, 22)
    c.setFillColor(ACCENT)
    c.drawString(left + cargo_w, y, 'Desk')

    c.setFillColor(TEXT)
    c.setFont(FONT_BOLD, 18)
    c.drawRightString(right, y, 'ФАКТУРА')
    c.setFont(FONT, 11)
    c.setFillColor(MUTED)
    c.drawRightString(right, y - 7 * mm, f'№ {invoice.number}')
    c.drawRightString(right, y - 12 * mm, f'Дата: {invoice.issue_date.strftime("%d.%m.%Y")}')
    c.drawRightString(right, y - 17 * mm, f'Падеж: {invoice.due_date.strftime("%d.%m.%Y")}')

    # --- Акцентна линия под хедъра (по бранд гайда) ---
    y -= 24 * mm
    c.setStrokeColor(ACCENT)
    c.setLineWidth(2)
    c.line(left, y, right, y)

    # --- Издател / Получател ---
    y -= 10 * mm
    col2 = left + (right - left) / 2

    def block(x, title, lines):
        yy = y
        c.setFont(FONT_BOLD, 9)
        c.setFillColor(MUTED)
        c.drawString(x, yy, title)
        yy -= 6 * mm
        c.setFont(FONT, 10)
        c.setFillColor(TEXT)
        for ln in lines:
            if ln:
                c.drawString(x, yy, ln)
                yy -= 5 * mm
        return yy

    issuer_lines = [
        issuer.get('name', ''),
        f"ЕИК: {issuer.get('eik', '')}" if issuer.get('eik') else '',
        f"ДДС №: {issuer.get('vat_number', '')}" if issuer.get('vat_number') else '',
        issuer.get('address', ''),
        f"МОЛ: {issuer.get('mol', '')}" if issuer.get('mol') else '',
    ]
    buyer_lines = [
        invoice.buyer_name,
        f'ЕИК: {invoice.buyer_eik}' if invoice.buyer_eik else '',
        f'ДДС №: {invoice.buyer_vat}' if invoice.buyer_vat else '',
        invoice.buyer_address,
    ]
    y_issuer = block(left, 'ИЗДАТЕЛ', issuer_lines)
    y_buyer = block(col2, 'ПОЛУЧАТЕЛ', buyer_lines)
    y = min(y_issuer, y_buyer) - 8 * mm

    # --- Таблица с услугата ---
    row_h = 9 * mm
    c.setFillColor(DARK)
    c.rect(left, y - row_h, right - left, row_h, fill=1, stroke=0)
    c.setFillColor(HexColor('#FFFFFF'))
    c.setFont(FONT_BOLD, 9)
    c.drawString(left + 3 * mm, y - row_h + 3 * mm, 'ОПИСАНИЕ')
    c.drawRightString(right - 3 * mm, y - row_h + 3 * mm, 'СУМА')

    y -= row_h
    c.setFillColor(TEXT)
    c.setFont(FONT, 10)
    desc_lines = [invoice.description]
    if invoice.route_from or invoice.route_to:
        desc_lines.append(f'Маршрут: {invoice.route_from} → {invoice.route_to}')
    yy = y - 6 * mm
    for ln in desc_lines:
        c.drawString(left + 3 * mm, yy, ln[:80])
        yy -= 5 * mm
    c.drawRightString(right - 3 * mm, y - 6 * mm, _money(invoice.net_amount, invoice.currency))
    y = yy - 2 * mm
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(left, y, right, y)

    # --- Суми: нето / ДДС / бруто ---
    y -= 8 * mm
    tot_x = right - 90 * mm

    def total_row(label, value, bold=False, accent=False):
        nonlocal y
        c.setFont(FONT_BOLD if bold else FONT, 11 if bold else 10)
        c.setFillColor(ACCENT if accent else (TEXT if bold else MUTED))
        c.drawString(tot_x, y, label)
        c.setFillColor(TEXT if not accent else ACCENT)
        c.drawRightString(right, y, value)
        y -= 6.5 * mm

    total_row('Данъчна основа:', _money(invoice.net_amount, invoice.currency))
    total_row(f'ДДС {invoice.vat_rate:.0f}%:', _money(invoice.vat_amount, invoice.currency))
    y -= 1 * mm
    c.setStrokeColor(ACCENT)
    c.setLineWidth(1)
    c.line(tot_x, y, right, y)
    y -= 7 * mm
    total_row('Сума за плащане:', _money(invoice.gross_amount, invoice.currency), bold=True, accent=True)

    # --- Банкови данни / футър ---
    if issuer.get('iban'):
        y -= 6 * mm
        c.setFont(FONT, 9)
        c.setFillColor(MUTED)
        c.drawString(left, y, f"Плащане по IBAN: {issuer.get('iban')}  ({issuer.get('bank', '')})")

    c.setFont(FONT, 8)
    c.setFillColor(MUTED)
    c.drawCentredString(width / 2, 15 * mm, 'CargoDesk · Автоматично генерирана фактура')

    c.showPage()
    c.save()
    buf.seek(0)
    return buf.getvalue()
