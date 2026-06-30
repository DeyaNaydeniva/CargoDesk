"""Бизнес логика за курсове: генериране на PDF нареждане (order) за шофьора.

Изнесено отделно от views, за да е тестваемо и преизползваемо (email задачи и т.н.).
Използва ReportLab с кирилски шрифт DejaVu (споделен с invoices)."""
import io
import os

from django.conf import settings

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

# Бранд цветове (виж frontend/src/index.css).
ACCENT = HexColor('#00D4AA')
DARK = HexColor('#1A202C')
TEXT = HexColor('#1A202C')
MUTED = HexColor('#718096')
LINE = HexColor('#E2E8F0')

# Шрифтовете живеят в invoices/fonts (DejaVu поддържа кирилица).
_FONTS_REGISTERED = False
FONT = 'DejaVuSans'
FONT_BOLD = 'DejaVuSans-Bold'
_FONT_DIR = os.path.join(settings.BASE_DIR, 'invoices', 'fonts')


def _register_fonts():
    global _FONTS_REGISTERED
    if _FONTS_REGISTERED:
        return
    pdfmetrics.registerFont(TTFont(FONT, os.path.join(_FONT_DIR, 'DejaVuSans.ttf')))
    pdfmetrics.registerFont(TTFont(FONT_BOLD, os.path.join(_FONT_DIR, 'DejaVuSans-Bold.ttf')))
    _FONTS_REGISTERED = True


def _fmt_dt(value):
    return value.strftime('%d.%m.%Y %H:%M') if value else '—'


def build_order_pdf(course):
    """Рендира нареждане за шофьора като PDF (bytes).

    Съдържа: номер/дата, данни за клиента, маршрут (товарене/разтоварване),
    описание на товара, данни за превозното средство и шофьора (тех. док. 2.5).
    """
    _register_fonts()
    issuer = getattr(settings, 'INVOICE_ISSUER', {})

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    left = 20 * mm
    right = width - 20 * mm
    y = height - 22 * mm

    # --- Хедър: лого + заглавие ---
    c.setFont(FONT_BOLD, 22)
    c.setFillColor(TEXT)
    c.drawString(left, y, 'Cargo')
    cargo_w = c.stringWidth('Cargo', FONT_BOLD, 22)
    c.setFillColor(ACCENT)
    c.drawString(left + cargo_w, y, 'Desk')

    c.setFillColor(TEXT)
    c.setFont(FONT_BOLD, 18)
    c.drawRightString(right, y, 'НАРЕЖДАНЕ ЗА ТРАНСПОРТ')
    c.setFont(FONT, 11)
    c.setFillColor(MUTED)
    c.drawRightString(right, y - 7 * mm, f'№ {course.number}')
    c.drawRightString(right, y - 12 * mm, f'Дата: {_fmt_dt(course.loading_date)}')

    # --- Акцентна линия ---
    y -= 22 * mm
    c.setStrokeColor(ACCENT)
    c.setLineWidth(2)
    c.line(left, y, right, y)

    def section(title, rows):
        nonlocal y
        y -= 11 * mm
        c.setFont(FONT_BOLD, 10)
        c.setFillColor(ACCENT)
        c.drawString(left, y, title)
        y -= 7 * mm
        c.setFont(FONT, 10)
        for lbl, val in rows:
            c.setFillColor(MUTED)
            c.drawString(left, y, lbl)
            c.setFillColor(TEXT)
            for i, line in enumerate(_wrap(str(val or '—'), 70)):
                c.drawString(left + 45 * mm, y, line)
                if i < len(_wrap(str(val or '—'), 70)) - 1:
                    y -= 5 * mm
            y -= 6.5 * mm

    customer = course.customer
    driver = course.driver
    vehicle = course.vehicle

    section('КЛИЕНТ', [
        ('Фирма:', customer.name),
        ('ЕИК:', customer.eik or '—'),
        ('Телефон:', customer.phone or '—'),
    ])
    section('ТОВАРЕНЕ', [
        ('Адрес:', course.loading_address),
        ('Дата/час:', _fmt_dt(course.loading_date)),
    ])
    section('РАЗТОВАРВАНЕ', [
        ('Адрес:', course.unloading_address),
        ('Дата/час:', _fmt_dt(course.unloading_date)),
    ])
    weight = f'{course.cargo_weight} кг' if course.cargo_weight else '—'
    section('ТОВАР', [
        ('Описание:', course.cargo_description),
        ('Тегло:', weight),
    ])
    section('ПРЕВОЗНО СРЕДСТВО / ШОФЬОР', [
        ('Рег. номер:', vehicle.plate_number),
        ('Ремарке:', vehicle.trailer_plate or '—'),
        ('Шофьор:', f'{driver.first_name} {driver.last_name}'),
        ('Телефон:', driver.phone or '—'),
    ])
    if course.notes:
        section('БЕЛЕЖКИ', [('', course.notes)])

    # --- Подписи ---
    y -= 14 * mm
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(left, y, left + 60 * mm, y)
    c.line(right - 60 * mm, y, right, y)
    y -= 5 * mm
    c.setFont(FONT, 9)
    c.setFillColor(MUTED)
    c.drawString(left, y, 'Диспечер')
    c.drawRightString(right, y, 'Шофьор (подпис)')

    c.setFont(FONT, 8)
    c.setFillColor(MUTED)
    c.drawCentredString(width / 2, 15 * mm, f"{issuer.get('name', 'CargoDesk')} · Нареждане за транспорт")

    c.showPage()
    c.save()
    buf.seek(0)
    return buf.getvalue()


def _wrap(text, width):
    """Прост пренос на дълъг ред по думи."""
    words = text.split()
    lines, cur = [], ''
    for w in words:
        if len(cur) + len(w) + 1 <= width:
            cur = f'{cur} {w}'.strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or ['—']
