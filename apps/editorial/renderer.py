"""Structured HTML renderer for Sunfish Boat Rides Naivasha's 200-guide Captain's Journal (Vela format)."""
from django.utils.html import escape


def render_sunfish_article(spec: dict) -> str:
    """Render a structured article spec dict into clean, semantic Electric HTML.

    Keys:
      - intro: list[str]
      - table: {'caption': str, 'headers': list[str], 'rows': list[list[str]]}
      - sections: list[{'heading': str, 'paragraphs': list[str], 'bullets': list[str], 'links': list[(href, label)]}]
      - captain_note: {'captain_name': str, 'text': str}
      - faqs: list[(question, answer)]
    """
    parts: list[str] = []

    for para in spec.get('intro', ()):
        parts.append(f'<p>{escape(para)}</p>')

    table = spec.get('table')
    if table:
        headers = ''.join(f'<th scope="col">{escape(h)}</th>' for h in table['headers'])
        rows_html = []
        for row in table['rows']:
            cells = ''.join(f'<td>{escape(str(c))}</td>' for c in row)
            rows_html.append(f'<tr>{cells}</tr>')
        cap = f'<caption style="text-align:left;font-weight:700;padding:10px 14px;color:var(--sf-obsidian);">{escape(table["caption"])}</caption>' if table.get('caption') else ''
        parts.append(
            '<div class="sf-table-wrap" style="margin:20px 0 24px;">'
            f'<table class="sf-table">{cap}'
            f'<thead><tr>{headers}</tr></thead>'
            f'<tbody>{"".join(rows_html)}</tbody>'
            '</table></div>'
        )

    for sec in spec.get('sections', ()):
        parts.append(f'<h2>{escape(sec["heading"])}</h2>')
        for para in sec.get('paragraphs', ()):
            parts.append(f'<p>{escape(para)}</p>')
        bullets = sec.get('bullets') or ()
        if bullets:
            items = ''.join(f'<li>{escape(b)}</li>' for b in bullets)
            parts.append(f'<ul>{items}</ul>')
        links = sec.get('links') or ()
        if links:
            anchors = ' &middot; '.join(
                f'<a href="{escape(href)}" style="color:var(--sf-accessible-violet);font-weight:600;">{escape(label)}</a>'
                for href, label in links
            )
            parts.append(f'<p class="sf-muted" style="font-size:0.94rem;"><strong>Related Sunfish planning links:</strong> {anchors}.</p>')

    note = spec.get('captain_note')
    if note:
        parts.append(
            '<aside class="sf-answer-box" style="margin:24px 0;">'
            f'<p class="sf-eyebrow" style="margin-bottom:6px;">FIELD NOTE FROM {escape(note["captain_name"]).upper()}</p>'
            f'<p style="margin:0;">{escape(note["text"])}</p>'
            '</aside>'
        )

    faqs = spec.get('faqs') or ()
    if faqs:
        items_html = []
        for q, a in faqs:
            items_html.append(
                '<div class="sf-guide-faq-item" style="margin-bottom:14px;">'
                f'<h3>{escape(q)}</h3>'
                f'<p>{escape(a)}</p>'
                '</div>'
            )
        parts.append(
            '<section class="sf-guide-faq" aria-label="Frequently asked questions">'
            '<h2>Frequently Asked Questions</h2>'
            f'{"".join(items_html)}'
            '</section>'
        )

    return '\n'.join(parts)
