#!/usr/bin/env python3
"""KSCCN house-style builder for Mamun, 'Defensive Decision Guide for Cognitive Warfare:
Findings from Simulations, a Blind Test, and Review Instruments' (23 December 2026).

Adapted from ../ksccn-format/make_liquid_institutions.py (palette, fonts, header, footer, watermark).
Inputs: ../co-scientist-2026-12-23/ (25 original Academia Co-Scientist output files, read only).
Outputs (this folder): the PDF, and source/co-scientist-findings-source.md (the compiled source).
Author block: name + ORCID only (no affiliation), per 9 Dec 2026 rule.
"""
import os, re, html, json
import markdown
import openpyxl
from html.parser import HTMLParser
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, HRFlowable, KeepTogether, Image,
                                PageBreak, NextPageTemplate, CondPageBreak, XPreformatted,
                                ListFlowable, ListItem)

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', 'co-scientist-2026-12-23'))
if not os.path.isdir(SRC):  # repository layout: findings/ sits beside source/
    SRC = os.path.normpath(os.path.join(HERE, '..', 'findings'))
OUT = os.path.join(os.path.dirname(HERE), 'Mamun_Defensive_Decision_Guide_Cognitive_Warfare_Findings.pdf')
SRCOUT = os.path.join(HERE,  'co-scientist-findings-source.md')

TITLE = ('Defensive Decision Guide for Cognitive Warfare: Findings from Simulations, '
         'a Blind Test, and Review Instruments')
SUBTITLE = ('Six outputs of the Academia Co-Scientist project on psychological operations, '
            'cognitive warfare and the protection of decision-making')
RUNNING = 'Defensive Decision Guide for Cognitive Warfare'
KICKER = 'KSCCN SERIES&nbsp;&nbsp;\u00b7&nbsp;&nbsp;COGNITIVE SECURITY AND INFORMATION GOVERNANCE'
DATE = '23 December 2026'
AUTHOR = 'Dr Syed Muntasir Mamun'
ORCID = '0000-0001-6845-2853'

# ---- fonts: Liberation (Times-metric) and DejaVu for glyphs Liberation lacks ----
LF = '/usr/share/fonts/truetype/liberation/'
pdfmetrics.registerFont(TTFont('Lib', LF + 'LiberationSerif-Regular.ttf'))
pdfmetrics.registerFont(TTFont('Lib-B', LF + 'LiberationSerif-Bold.ttf'))
pdfmetrics.registerFont(TTFont('Lib-I', LF + 'LiberationSerif-Italic.ttf'))
pdfmetrics.registerFont(TTFont('Lib-BI', LF + 'LiberationSerif-BoldItalic.ttf'))
registerFontFamily('Lib', normal='Lib', bold='Lib-B', italic='Lib-I', boldItalic='Lib-BI')
pdfmetrics.registerFont(TTFont('Mono', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'))
pdfmetrics.registerFont(TTFont('DJV', '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'))
LIB_CHARS = set(pdfmetrics.getFont('Lib').face.charToGlyph.keys())

NAVY = Color(.105882, .211765, .364706)
INK = Color(.141176, .188235, .266667)
MUTED = Color(.239216, .309804, .4)
SUBH = Color(.172549, .290196, .431373)
PALE = Color(.541176, .627451, .721569)
ROWALT = Color(.933333, .952941, .972549)
WMARK = Color(.72, .76, .82)
CODEBG = Color(.955, .962, .972)
LAV = Color(.93, .91, .97)

LM = RM = 18 * mm
TM = BM = 20 * mm
PW, PH = A4
FW = PW - LM - RM

def S_(name, **kw):
    base = dict(fontName='Lib', textColor=INK)
    base.update(kw)
    return ParagraphStyle(name, **base)

S = {
    'kicker': S_('kicker', fontName='Lib-B', fontSize=9, leading=12, alignment=TA_CENTER, textColor=NAVY, spaceAfter=6),
    'title': S_('title', fontName='Lib-B', fontSize=16, leading=20.5, alignment=TA_CENTER, textColor=NAVY, spaceAfter=6),
    'subtitle': S_('subtitle', fontName='Lib-I', fontSize=11, leading=14.5, alignment=TA_CENTER, textColor=INK),
    'author': S_('author', fontSize=11.5, leading=15, alignment=TA_CENTER, spaceAfter=1),
    'meta': S_('meta', fontName='Lib-I', fontSize=9.5, leading=12.5, alignment=TA_CENTER, textColor=MUTED, spaceAfter=2),
    'part': S_('part', fontName='Lib-B', fontSize=13.5, leading=17, textColor=NAVY, spaceBefore=4, spaceAfter=6, keepWithNext=1),
    'h1': S_('h1', fontName='Lib-B', fontSize=12, leading=15.4, textColor=NAVY, spaceBefore=11, spaceAfter=4, keepWithNext=1),
    'h2': S_('h2', fontName='Lib-B', fontSize=11, leading=14, textColor=SUBH, spaceBefore=9, spaceAfter=3, keepWithNext=1),
    'h3': S_('h3', fontName='Lib-BI', fontSize=10.5, leading=13.2, textColor=SUBH, spaceBefore=8, spaceAfter=3, keepWithNext=1),
    'h4': S_('h4', fontName='Lib-I', fontSize=10.2, leading=13, textColor=SUBH, spaceBefore=6, spaceAfter=2, keepWithNext=1),
    'body': S_('body', fontSize=10, leading=13.2, alignment=TA_JUSTIFY, spaceAfter=6.5),
    'quote': S_('quote', fontName='Lib-I', fontSize=10, leading=13.2, alignment=TA_JUSTIFY, leftIndent=18, rightIndent=12, spaceBefore=2, spaceAfter=6.5),
    'li': S_('li', fontSize=10, leading=13.2, alignment=TA_JUSTIFY),
    'ref': S_('ref', fontSize=9, leading=11.8, leftIndent=14, firstLineIndent=-14, spaceAfter=3.6),
    'cell': S_('cell', fontSize=7.6, leading=9.6),
    'cellb': S_('cellb', fontName='Lib-B', fontSize=7.6, leading=9.6),
    'cellh': S_('cellh', fontName='Lib-B', fontSize=7.6, leading=9.6, textColor=white),
    'celln': S_('celln', fontSize=7.6, leading=9.6, alignment=TA_RIGHT),
    'scell': S_('scell', fontSize=6.6, leading=8.2),
    'scellh': S_('scellh', fontName='Lib-B', fontSize=6.6, leading=8.2, textColor=white),
    'scelln': S_('scelln', fontSize=6.6, leading=8.2, alignment=TA_RIGHT),
    'caption': S_('caption', fontName='Lib-I', fontSize=8.5, leading=11, textColor=MUTED, spaceBefore=3, spaceAfter=8),
    'tcap': S_('tcap', fontName='Lib-B', fontSize=8.6, leading=11, textColor=NAVY, spaceBefore=6, spaceAfter=3, keepWithNext=1),
    'code': S_('code', fontName='Mono', fontSize=6.3, leading=8.0, textColor=INK, leftIndent=4, rightIndent=2),
    'codeline': S_('codeline', fontName='Mono', fontSize=8.2, leading=11, textColor=INK),
    'endnote': S_('endnote', fontName='Lib-I', fontSize=8.5, leading=11, textColor=MUTED, spaceBefore=8),
    'toc': S_('toc', fontSize=10, leading=14.5),
    'toc2': S_('toc2', fontSize=9.5, leading=13, leftIndent=16, textColor=MUTED),
}

MISSING_GLYPHS = set()

def glyphs(t):
    """Wrap characters Liberation Serif lacks in DejaVu Serif so nothing renders as a box."""
    out = []
    for ch in t:
        if ord(ch) > 127 and ord(ch) not in LIB_CHARS and ch not in '<>&':
            MISSING_GLYPHS.add(ch)
            out.append(f'<font name="DJV">{ch}</font>')
        else:
            out.append(ch)
    return ''.join(out)

def esc(t):
    return str(t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

# ---------------------------------------------------------------- HTML -> reportlab markup
BLOCK = {'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'table', 'blockquote', 'pre', 'hr', 'div', 'section', 'li'}

class Frag(HTMLParser):
    """Collects inline markup of one block, or nested blocks."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.buf = []
        self.in_code = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('strong', 'b'): self.buf.append('<b>')
        elif tag in ('em', 'i'): self.buf.append('<i>')
        elif tag == 'code':
            self.in_code += 1
            self.buf.append('<font name="Mono" size="-0.8">')
        elif tag == 'br': self.buf.append('<br/>')
        elif tag == 'a':
            href = a.get('href', '')
            if href.startswith('http'):
                self.buf.append(f'<link href="{esc(href)}" color="#1B365D">')
            else:
                self.buf.append('<u>')
        elif tag == 'sup': self.buf.append('<super>')
        elif tag == 'sub': self.buf.append('<sub>')
    def handle_endtag(self, tag):
        if tag in ('strong', 'b'): self.buf.append('</b>')
        elif tag in ('em', 'i'): self.buf.append('</i>')
        elif tag == 'code':
            self.in_code -= 1
            self.buf.append('</font>')
        elif tag == 'a': self.buf.append('</link>')  # replaced below if needed
        elif tag == 'sup': self.buf.append('</super>')
        elif tag == 'sub': self.buf.append('</sub>')
    def handle_startendtag(self, tag, attrs):
        if tag == 'br': self.buf.append('<br/>')
    def handle_data(self, d):
        if False:
            pass
        else:
            d = re.sub(r'\s+', ' ', d)
        self.buf.append(esc(d))

def inline_html(fragment):
    # handle <a> without href gracefully: we used </link> always; strip link tags for non-http anchors
    p = Frag()
    p.feed(fragment)
    t = ''.join(p.buf)
    # balance: non-http anchors opened <u>; fix closing
    # Simpler: replace </link> that has no matching link by </u>
    res, stack = [], []
    for tok in re.split(r'(<link [^>]*>|</link>|<u>)', t):
        if tok.startswith('<link '):
            stack.append('link'); res.append(tok)
        elif tok == '<u>':
            stack.append('u'); res.append(tok)
        elif tok == '</link>':
            kind = stack.pop() if stack else 'link'
            res.append('</link>' if kind == 'link' else '</u>')
        else:
            res.append(tok)
    return glyphs(''.join(res).strip())

class Tree(HTMLParser):
    """Very small DOM for markdown/HTML output."""
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.root = {'tag': 'root', 'children': [], 'attrs': {}}
        self.stack = [self.root]
    def handle_starttag(self, tag, attrs):
        node = {'tag': tag, 'children': [], 'attrs': dict(attrs)}
        self.stack[-1]['children'].append(node)
        if tag not in ('br', 'hr', 'img', 'input', 'meta'):
            self.stack.append(node)
    def handle_startendtag(self, tag, attrs):
        self.stack[-1]['children'].append({'tag': tag, 'children': [], 'attrs': dict(attrs)})
    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i]['tag'] == tag:
                del self.stack[i:]
                return
    def handle_data(self, d):
        self.stack[-1]['children'].append(d)
    def handle_entityref(self, n):
        self.stack[-1]['children'].append(html.unescape('&' + n + ';'))
    def handle_charref(self, n):
        self.stack[-1]['children'].append(html.unescape('&#' + n + ';'))

def serialize(node):
    if isinstance(node, str):
        return esc(node)
    tag = node['tag']
    inner = ''.join(serialize(c) for c in node['children'])
    if tag in ('br',): return '<br/>'
    if tag == 'a':
        href = node['attrs'].get('href', '')
        return f'<a href="{esc(href)}">{inner}</a>'
    if tag in ('root',): return inner
    return f'<{tag}>{inner}</{tag}>'

def text_of(node):
    if isinstance(node, str): return node
    return ''.join(text_of(c) for c in node['children'])

def parse_html(s):
    t = Tree(); t.feed(s); return t.root

# ---------------------------------------------------------------- tables
NUMRE = re.compile(r'^[\s\u2212\-+]?[\d.,]+(?:[eE][\-\u2212+]?\d+)?%?$')

def fmt_num(v):
    if isinstance(v, float):
        if v != 0 and (abs(v) < 1e-4 or abs(v) >= 1e7):
            return f'{v:.3e}'
        s = f'{v:.6f}'.rstrip('0')
        if s.endswith('.'): s += '0'
        return s
    return str(v)

def cellval(v):
    if v is None: return ''
    if isinstance(v, bool): return str(v)
    if isinstance(v, (int, float)): return fmt_num(v)
    return str(v)

def plain_inline(t):
    """Plain text cell -> markup (escape, glyph fallback, keep code-ish underscores)."""
    t = str(t)
    t = esc(t).replace('\n', '<br/>')
    return glyphs(t)

def make_table(head, rows, widths=None, small=False, first_bold=False, numeric=None, repeat=True):
    cs, ch, cn = ('scell', 'scellh', 'scelln') if small else ('cell', 'cellb', 'celln')
    ncol = len(head) if head else len(rows[0])
    if widths is None:
        widths = [1.0 / ncol] * ncol
    tot = sum(widths)
    cw = [FW * w / tot for w in widths]
    if numeric is None:
        numeric = []
        for j in range(ncol):
            vals = [rows[i][j] for i in range(len(rows)) if j < len(rows[i]) and str(rows[i][j]).strip()]
            numeric.append(bool(vals) and all(NUMRE.match(str(v).strip()) or str(v).strip() in ('\u2014', '-', '') for v in vals) and len(vals) > 0)
    data = []
    if head:
        data.append([Paragraph(h if isinstance(h, str) and '<' in h else plain_inline(h), S[ch]) for h in head])
    for r in rows:
        line = []
        for j, v in enumerate(r):
            txt = v if isinstance(v, str) and getattr(v, 'markup', False) else (v if isinstance(v, str) and v.startswith('<') and '</' in v else plain_inline(v))
            st = cn if numeric[j] else (cs + ('b' if first_bold and j == 0 and not small else ''))
            if first_bold and j == 0 and small: st = cs
            line.append(Paragraph(txt, S[st]))
        while len(line) < ncol: line.append('')
        data.append(line)
    t = Table(data, colWidths=cw, repeatRows=1 if (head and repeat) else 0)
    pad = 2 if small else 3
    st = [('VALIGN', (0, 0), (-1, -1), 'TOP'),
          ('GRID', (0, 0), (-1, -1), .3, PALE),
          ('LEFTPADDING', (0, 0), (-1, -1), pad), ('RIGHTPADDING', (0, 0), (-1, -1), pad),
          ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]
    off = 0
    if head:
        st.append(('BACKGROUND', (0, 0), (-1, 0), NAVY)); off = 1
    for i in range(off, len(data)):
        st.append(('BACKGROUND', (0, i), (-1, i), white if (i - off) % 2 == 0 else ROWALT))
    t.setStyle(TableStyle(st))
    return t

class M(str):
    markup = True

TCount = [0]
FCount = [0]
def tcaption(text):
    TCount[0] += 1
    return Paragraph(f'Table {TCount[0]}. {text}', S['tcap'])
def fcaption(text):
    FCount[0] += 1
    return Paragraph(f'Figure {FCount[0]}. {text}', S['caption'])

# ---------------------------------------------------------------- markdown -> flowables
class MDConv:
    def __init__(self, part_no=None, hshift=1, drop_first_h1=True, drop_h2_subtitle=False,
                 heading_prefix=None, skip_refs=False):
        self.part = part_no
        self.hshift = hshift
        self.drop_first_h1 = drop_first_h1
        self.drop_h2_subtitle = drop_h2_subtitle
        self.heading_prefix = heading_prefix
        self.skip_refs = skip_refs
        self.seen_h1 = False
        self.stopped = False
        self.md_tables = 0

    def heading(self, node, level):
        txt = inline_html(serialize(node)[len(f'<h{level}>'):-len(f'</h{level}>')])
        raw = text_of(node).strip()
        if level == 1 and self.drop_first_h1 and not self.seen_h1:
            self.seen_h1 = True
            return []
        if level == 2 and self.part == 3 and raw.startswith('Recent cognitive-warfare definitions'):
            return [Paragraph(txt, S['subtitle'].clone('subl', alignment=TA_LEFT, spaceAfter=4))]
        if self.skip_refs and raw.lower().startswith('references'):
            self.stopped = True
            return []
        lvl = min(level + self.hshift - 1, 4)
        if self.part is not None and level == 2:
            m = re.match(r'^(\d+)\.\s+(.*)$', raw)
            if m:
                txt = f'{self.part}.{m.group(1)} {inline_html(esc(m.group(2)))}'
            else:
                pass  # unnumbered source headings (e.g. Bottom line) stay unnumbered
        style = {1: 'part', 2: 'h1', 3: 'h2', 4: 'h3'}[lvl] if lvl < 4 else 'h4'
        return [Paragraph(txt, S[style])]

    def blocks(self, children):
        out = []
        for node in children:
            if self.stopped: break
            if isinstance(node, str):
                if node.strip():
                    out.append(Paragraph(glyphs(esc(node.strip())), S['body']))
                continue
            tag = node['tag']
            if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
                out += self.heading(node, int(tag[1]))
            elif tag == 'p':
                inner = serialize(node)[3:-4]
                txt = inline_html(inner)
                if txt:
                    out.append(Paragraph(txt, S['body']))
            elif tag in ('ul', 'ol'):
                out.append(self.list(node, tag))
                out.append(Spacer(1, 4))
            elif tag == 'blockquote':
                for c in node['children']:
                    if isinstance(c, dict) and c['tag'] == 'p':
                        out.append(Paragraph(inline_html(serialize(c)[3:-4]), S['quote']))
            elif tag == 'table':
                out += self.table(node)
            elif tag == 'pre':
                codes = [c for c in node['children'] if isinstance(c, dict) and c['tag'] == 'code']
                out += self.code(text_of(codes[0]) if codes else text_of(node))
            elif tag == 'hr':
                out.append(Spacer(1, 4))
            elif tag in ('div', 'section', 'main', 'header', 'footer'):
                out += self.blocks(node['children'])
            else:
                out += self.blocks(node['children'])
        return out

    def list(self, node, tag, depth=0):
        items = []
        start = node['attrs'].get('start')
        n = int(start) if start else 1
        for li in node['children']:
            if not isinstance(li, dict) or li['tag'] != 'li':
                continue
            flows = []
            inline_parts = []
            def flush_inline():
                if inline_parts:
                    txt = inline_html(''.join(inline_parts)).strip()
                    if txt: flows.append(Paragraph(txt, S['li']))
                    inline_parts.clear()
            for c in li['children']:
                if isinstance(c, dict) and c['tag'] in ('ul', 'ol'):
                    flush_inline()
                    flows.append(self.list(c, c['tag'], depth + 1))
                elif isinstance(c, dict) and c['tag'] == 'p':
                    flush_inline()
                    flows.append(Paragraph(inline_html(serialize(c)[3:-4]), S['li']))
                else:
                    inline_parts.append(serialize(c))
            flush_inline()
            if tag == 'ol':
                items.append(ListItem(flows, value=n)); n += 1
            else:
                items.append(ListItem(flows))
        kw = dict(bulletFontName='Lib', bulletFontSize=9, leftIndent=16 + 12 * depth, bulletDedent=10,
                  spaceBefore=1, spaceAfter=1)
        if tag == 'ol':
            return ListFlowable(items, bulletType='1', start=start or '1', **kw)
        return ListFlowable(items, bulletType='bullet', start='\u2022' if depth == 0 else '\u2013', **kw)

    def table(self, node):
        head, rows = [], []
        aligns = []
        def cells(tr):
            res = []
            for c in tr['children']:
                if isinstance(c, dict) and c['tag'] in ('td', 'th'):
                    inner = serialize(c)
                    inner = re.sub(r'^<t[dh][^>]*>|</t[dh]>$', '', inner)
                    res.append(M(inline_html(inner)))
                    if len(aligns) < 99 and c['tag'] == 'th':
                        aligns.append(c['attrs'].get('align') or c['attrs'].get('style', ''))
            return res
        for sec in node['children']:
            if not isinstance(sec, dict): continue
            if sec['tag'] == 'thead':
                for tr in sec['children']:
                    if isinstance(tr, dict) and tr['tag'] == 'tr': head = cells(tr)
            elif sec['tag'] == 'tbody':
                for tr in sec['children']:
                    if isinstance(tr, dict) and tr['tag'] == 'tr': rows.append(cells(tr))
            elif sec['tag'] == 'tr':
                r = cells(sec)
                if not head: head = r
                else: rows.append(r)
        ncol = len(head)
        # column widths proportional to content length, bounded
        lens = []
        for j in range(ncol):
            L = [len(re.sub('<[^>]+>', '', str(head[j])))] + [len(re.sub('<[^>]+>', '', str(r[j]))) for r in rows if j < len(r)]
            avg = sum(L) / max(len(L), 1)
            mx = max(L)
            lens.append(max(6, min(0.6 * mx + 0.4 * avg, 140)))
        small = ncol >= 5 or sum(lens) > 420
        numeric = []
        for j in range(ncol):
            vals = [re.sub('<[^>]+>', '', str(r[j])).strip() for r in rows if j < len(r)]
            vals = [v for v in vals if v]
            numeric.append(bool(vals) and all(NUMRE.match(v) for v in vals))
        self.md_tables += 1
        return [Spacer(1, 2), make_table(head, rows, lens, small=small, numeric=numeric), Spacer(1, 8)]

    def code(self, code):
        lines = code.rstrip('\n').split('\n')
        out = []
        for ln in lines:
            out.append(Paragraph(esc(ln).replace(' ', '\u00a0') or '\u00a0', S['codeline']))
        t = Table([[o] for o in out], colWidths=[FW * 0.9], hAlign='CENTER')
        t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), CODEBG),
                               ('LEFTPADDING', (0, 0), (-1, -1), 6), ('RIGHTPADDING', (0, 0), (-1, -1), 4),
                               ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
        return [Spacer(1, 2), t, Spacer(1, 7)]

def md_flowables(path, **kw):
    text = open(path, encoding='utf-8').read()
    conv = MDConv(**kw)
    # display math \[ ... \] -> centred code-style line
    maths = []
    def mm_(m):
        maths.append(m.group(1).strip())
        return f'\n\n<p>@@MATH{len(maths)-1}@@</p>\n\n'
    text = re.sub(r'\\\[(.*?)\\\]', mm_, text, flags=re.S)
    htm = markdown.markdown(text, extensions=['tables', 'sane_lists', 'fenced_code'])
    root = parse_html(htm)
    flows = conv.blocks(root['children'])
    fixed = []
    for f in flows:
        if isinstance(f, Paragraph) and '@@MATH' in f.getPlainText():
            k = int(re.search(r'@@MATH(\d+)@@', f.getPlainText()).group(1))
            mt = maths[k]
            mt = esc(mt)
            mt = re.sub(r'_\{([^}]*)\}', r'<sub>\1</sub>', mt)
            mt = re.sub(r'_([A-Za-z0-9])', r'<sub>\1</sub>', mt)
            mt = re.sub(r'\^\{([^}]*)\}', r'<super>\1</super>', mt)
            mt = re.sub(r'\^([A-Za-z0-9])', r'<super>\1</super>', mt)
            mt = mt.replace('\\', '').replace('{', '').replace('}', '')
            mt = mt.replace('geq', '\u2265').replace('in ', '\u2208 ')
            fixed.append(Paragraph(glyphs(mt), ParagraphStyle('math', parent=S['body'], alignment=TA_CENTER, fontName='Lib-I')))
        else:
            fixed.append(f)
    return fixed, conv

def xsheet(path, name):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[name]
    return [[c for c in r] for r in ws.iter_rows(values_only=True)]

# ================================================================ document content
P = lambda t, s='body': Paragraph(glyphs(t), S['body' if s == 'p' else s])

def src(*p): return os.path.join(SRC, *p)

ABSTRACT = [
 'This report brings together six sets of findings produced on 23 December 2026 within the collaborative project on '
 'psychological operations, cognitive warfare and the protection of decision-making, whose defensive decision guide '
 'is not approved for operational use. The project asks what analytical value the cognitive-warfare concept adds to '
 'established accounts of psychological operations and information influence, and how a defensive guide can reflect '
 'the evidence without turning conceptual claims into operational authority. Its revised comparison organises that '
 'question around four dimensions\u2014strategic purpose, mechanisms, temporality, and autonomy and law\u2014treated as '
 'questions for comparative inquiry rather than validated diagnostic criteria.',
 'The six outputs are: (1) a preregistration-ready pilot protocol, with two coding manuals, coder worksheets, '
 'fourteen fictional case vignettes and a facilitator construction key, for a blind descriptive comparison of the '
 'four-question approach against a historical psychological-operations-informed baseline; (2) a concept crosswalk of '
 'the four dimensions against five recent cognitive-warfare definitions and the 2010 Joint Publication 3-13.2 '
 'baseline, with a contribution and overlap memo; (3) a proposed field log for decisions and outcomes, with a data '
 'dictionary, coding manual and fictional worked examples; (4) an illustrative feedback simulation of disruption and '
 'recovery; (5) a synthetic model of the costs of defensive overreaction; and (6) a draft rights-review annex with an '
 'action and safeguard review matrix.',
 'Across the outputs, the four dimensions are positioned as a structured, evidence-disciplined way to compare rival '
 'influence claims, not as a boundary separating psychological operations from cognitive warfare. The simulations '
 'use deliberately invented inputs, are toy or synthetic models and are not for operational use; the blind test has '
 'not been run by coders; the field log and rights annex are proposed instruments, and the annex is a draft checklist, '
 'not legal advice. The original output files are provided as supplementary material.',
]
KEYWORDS = ('cognitive warfare; psychological operations; defensive decision-making; blind descriptive comparison; '
            'concept crosswalk; field log; feedback simulation; defensive overreaction; rights review; KSCCN')

INTRO = [
 ('h1', 'Purpose and scope of this report'),
 ('p', 'This report assembles, in one place and in full, the six sets of findings produced on 23 December 2026 by '
       'Academia Co-Scientist for the project referred to in those outputs as the defensive decision guide for '
       'cognitive warfare. Each output is reproduced with its findings, tables, caveats and limitations. The '
       'wording of the source outputs is retained; changes are limited to formatting, to the renumbering of '
       'headings under the sections of this report, to the conversion of source-internal cross-references into '
       'Harvard form, and to the presentation of workbook contents as tables. Where a workbook is too large to '
       'render readably, its structure and representative rows are given and the omitted material is identified '
       'exactly; the complete workbooks are in the supplementary files.'),
 ('h1', 'The project'),
 ('p', 'The project began from a claim-level evidence audit, a revised conceptual comparison and a defensive '
       'decision guide, all prepared on 19 December 2026. The collaborative project brief of that date states the '
       'research question as follows: what analytical value does the cognitive-warfare concept add to established '
       'accounts of psychological operations and information influence, and how can a defensive guide reflect the '
       'evidence without turning conceptual claims into operational authority? The brief treats the working '
       'draft\u2019s four dimensions\u2014strategic purpose, mechanisms, temporality, and autonomy and law\u2014as '
       'questions for comparative inquiry, not validated diagnostic criteria, and invites collaborators to '
       'challenge that starting proposition.'),
 ('p', 'The brief sets out two workstreams. Workstream A, conceptual and evidence review, assesses the doctrinal '
       'baseline, sharpens the contribution and adjudicates disputed claims. Workstream B, defensive-guide review '
       'and evaluation design, examines the guide\u2019s proposed branches, practical responsibilities and rights '
       'safeguards, separates source-backed practice guidance from local proposals, and proposes a tabletop '
       'evaluation protocol using fictional or appropriately authorised, de-identified material. The brief also '
       'sets boundaries: the collaboration does not authorise influence campaigns, intrusive monitoring or '
       'deployment of the guide, and it will not treat lawful dissent, distrust or emotional expression as '
       'evidence of attack. The defensive guide itself is marked as not approved for operational use; it is '
       'explicitly not an attack detector, an attribution method or a classifier of psychological operations '
       'versus cognitive warfare.'),
 ('h1', 'How the six outputs fit the project'),
 ('p', 'The six outputs of 23 December 2026 extend both workstreams, and each is reproduced here as a separate part.'),
 ('li', [
   '<b>Part 2, blind descriptive comparison.</b> A pilot protocol and materials for testing whether organising '
   'analysis around purpose, mechanism, duration and autonomy produces additional evidence-grounded descriptive '
   'information relative to a historical psychological-operations-informed approach, using fourteen fictional '
   'dossiers. It addresses the contribution test posed by the crosswalk. It is proposed study material: no '
   'participants have been recruited and no coders have run it.',
   '<b>Part 3, concept crosswalk.</b> A targeted comparison of the four questions with five recent '
   'cognitive-warfare definitions, the historical doctrinal baseline, and related conceptual and legal sources, '
   'belonging to workstream A.',
   '<b>Part 4, field log.</b> A proposed workbook for recording incidents, evidence, authentication of '
   'instructions, decisions, reviews and adjudication, with two fictional worked examples, belonging to '
   'workstream B.',
   '<b>Part 5, feedback-loop simulation.</b> A synthetic thought experiment examining whether persistence of '
   'disruption follows from exposure patterns or from an assumed balance of reinforcement and recovery.',
   '<b>Part 6, costs of defensive overreaction.</b> A synthetic expected-loss model comparing correction, '
   'verification and protection, and bounded escalation, belonging to workstream B.',
   '<b>Part 7, rights-review annex.</b> A draft, jurisdiction-neutral policy and ethics checklist and review '
   'matrix for the guide\u2019s branches, belonging to workstream B.',
 ]),
 ('h1', 'Status of the findings'),
 ('p', 'None of the six outputs is an empirical finding about real incidents, and none approves the guide for '
       'operational use. The simulations use made-up inputs and are toy or synthetic models, not for operational '
       'use. The blind test has not been run by coders, and its materials contain no results. The field log is a '
       'proposed template in which no real incident has been recorded. The rights-review annex is a draft '
       'checklist, not legal advice, and grants no power to monitor, identify, remove content, compel '
       'participation, disclose data or declare an emergency. These caveats are repeated where they appear in '
       'each source output and are drawn together in Part 8.'),
 ('h1', 'Supplementary material'),
 ('p', 'The 25 original output files are supplied unchanged as supplementary material (supplementary-files.zip), '
       'in six folders: 01-blind-test, 02-concept-crosswalk, 03-field-log, 04-feedback-simulation, '
       '05-overreaction-costs and 06-rights-annex. Appendix C lists them. The two Python scripts are reproduced '
       'in full in Appendices A and B.'),
]

PARTS = [
 (2, 'Blind descriptive comparison and disagreement analysis',
  'Source files: 01-blind-test/comparison-and-disagreement-plan.md, manual-A.md, manual-B.md, '
  'fictional-vignettes.md, facilitator-construction-key.md, coder-worksheet-A.xlsx and coder-worksheet-B.xlsx.'),
 (3, 'Four-dimension concept crosswalk',
  'Source files: 02-concept-crosswalk/four-dimension-concept-crosswalk.md and contribution-and-overlap-memo.md.'),
 (4, 'Field log for decisions and outcomes',
  'Source file: 03-field-log/incident-log.xlsx (eleven sheets).'),
 (5, 'Illustrative feedback simulation',
  'Source files: 04-feedback-simulation/results-memo.md, assumptions-and-results.xlsx, scenario-trajectories.png, '
  'sensitivity.png, counterexamples.png and simulation.py (Appendix A).'),
 (6, 'Costs of defensive overreaction: synthetic response trade-offs',
  'Source files: 05-overreaction-costs/interpretation-memo.md, synthetic-assumptions.xlsx, '
  '01-one-way-sensitivity.png, 02-delay-reversibility.png, 03-scenario-loss-components.png and '
  'defensive_response_model.py (Appendix B).'),
 (7, 'Rights-review annex',
  'Source files: 06-rights-annex/rights-review-annex.pdf, rights-review-annex.html and '
  'action-safeguard-review-matrix.xlsx.'),
]

def part_head(n, title, note):
    return [PageBreak(), Paragraph(f'{n}. {title}', S['part']),
            Paragraph(glyphs(esc(note)), S['meta'].clone('metal', alignment=TA_LEFT)), Spacer(1, 4)]

def sub(n, k, title):
    return Paragraph(f'{n}.{k} {title}', S['h1'])

# ---- record-card rendering for wide workbook rows
def record_cards(header, rows, title_field=0, label_w=0.27):
    out = []
    for r in rows:
        data = []
        for h, v in zip(header, r):
            if v is None or str(v).strip() == '':
                v = '\u2014'
            data.append([Paragraph(plain_inline(h), S['cellb']), Paragraph(plain_inline(v), S['cell'])])
        t = Table(data, colWidths=[FW * label_w, FW * (1 - label_w)])
        st = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('GRID', (0, 0), (-1, -1), .3, PALE),
              ('BACKGROUND', (0, 0), (0, -1), ROWALT),
              ('LEFTPADDING', (0, 0), (-1, -1), 3), ('RIGHTPADDING', (0, 0), (-1, -1), 3),
              ('TOPPADDING', (0, 0), (-1, -1), 1.6), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.6)]
        t.setStyle(TableStyle(st))
        out += [t, Spacer(1, 7)]
    return out

def rows_filled(rows, start):
    return [r for r in rows[start:] if any(v is not None and str(v).strip() != '' for v in r)]

def figure(path, caption, max_h=200 * mm):
    from PIL import Image as PILImage
    w, h = PILImage.open(path).size
    W = FW
    H = W * h / w
    if H > max_h:
        H = max_h; W = H * w / h
    img = Image(path, width=W, height=H)
    img.hAlign = 'CENTER'
    return [Spacer(1, 4), img, fcaption(caption)]

def code_appendix(path, width_chars=118):
    import textwrap
    lines = open(path, encoding='utf-8').read().rstrip('\n').split('\n')
    out = []
    style = ParagraphStyle('code2', parent=S['code'], fontSize=6.1, leading=7.7)
    for i, ln in enumerate(lines, 1):
        ln = ln.replace('\t', '    ')
        if len(ln) <= width_chars:
            chunks = [ln]
        else:
            indent = len(ln) - len(ln.lstrip(' '))
            chunks = textwrap.wrap(ln, width=width_chars, subsequent_indent=' ' * (indent + 4),
                                   break_long_words=True, break_on_hyphens=False, drop_whitespace=False,
                                   replace_whitespace=False) or ['']
        for k, ch in enumerate(chunks):
            num = f'{i:>4} ' if k == 0 else '     '
            body = esc(ch).replace(' ', '\u00a0')
            out.append(Paragraph(f'<font color="#8AA0B8">{num}</font>' + glyphs(body), style))
    return out

def intro_story():
    st = []
    # title page
    st += [Spacer(1, 30 * mm), Paragraph(KICKER, S['kicker']),
           Paragraph(TITLE, S['title']), Paragraph(SUBTITLE, S['subtitle']),
           HRFlowable(width='38%', thickness=.6, color=NAVY, spaceBefore=8, spaceAfter=10, lineCap='round', hAlign='CENTER'),
           Paragraph(AUTHOR, S['author']), Paragraph(f'ORCID: {ORCID}', S['meta']), Spacer(1, 4),
           Paragraph(f'Report | {DATE}', S['meta']),
           Paragraph('Findings of the Academia Co-Scientist outputs of 23 December 2026, compiled in full with the original files as supplementary material.', S['meta']),
           Spacer(1, 18 * mm)]
    box = [[Paragraph('<b>Status of the findings.</b> The simulations use deliberately invented inputs; they are toy or synthetic '
                      'models and are not for operational use. The blind test has not been run by coders. The field log is a proposed '
                      'template with fictional examples only. The rights-review annex is a draft checklist, not legal advice. '
                      'The defensive decision guide to which these outputs relate is not approved for operational use.', S['body'])]]
    tb = Table(box, colWidths=[FW * 0.86], hAlign='CENTER')
    tb.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), .5, PALE), ('BACKGROUND', (0, 0), (-1, -1), ROWALT),
                            ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                            ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    st += [tb, PageBreak()]
    st.append(Paragraph('Abstract', S['h1']))
    for a in ABSTRACT: st.append(P(a))
    st.append(Paragraph(f'<b>Keywords:</b> {KEYWORDS}', S['body']))
    st.append(Paragraph('Contents', S['h1']))
    toc = [('1. Introduction', 0), ('2. Blind descriptive comparison and disagreement analysis', 0),
           ('3. Four-dimension concept crosswalk', 0), ('4. Field log for decisions and outcomes', 0),
           ('5. Illustrative feedback simulation', 0), ('6. Costs of defensive overreaction: synthetic response trade-offs', 0),
           ('7. Rights-review annex', 0), ('8. Conclusions and limitations', 0), ('References', 0),
           ('Appendix A. Feedback simulation code (simulation.py)', 0),
           ('Appendix B. Defensive response model code (defensive_response_model.py)', 0),
           ('Appendix C. Supplementary files', 0)]
    for t, _ in toc: st.append(Paragraph(t, S['toc']))
    st += [PageBreak(), Paragraph('1. Introduction', S['part'])]
    for kind, val in INTRO:
        if kind == 'li':
            st.append(ListFlowable([ListItem(Paragraph(glyphs(x), S['li'])) for x in val], bulletType='bullet',
                                   start='\u2022', bulletFontName='Lib', bulletFontSize=9, leftIndent=16, bulletDedent=10))
            st.append(Spacer(1, 4))
        else:
            st.append(P(val, kind))
    return st

def part2():
    n = 2
    st = part_head(n, PARTS[0][1], PARTS[0][2])
    st.append(P('<b>Status.</b> The protocol describes proposed study materials, not a registered or conducted study. '
                'No participants have been recruited, no expert judgements obtained, and no results simulated. '
                'The blind test has not been run by coders.'))
    f, _ = md_flowables(src('01-blind-test', 'comparison-and-disagreement-plan.md'), part_no=n, hshift=2)
    st += f
    for k, (fn, title) in enumerate([('manual-A.md', 'Manual A: historical PSYOP-informed description'),
                                     ('manual-B.md', 'Manual B: four-question analytical description')], start=1):
        st.append(sub(n, f'1{2+k}', title))
        f, _ = md_flowables(src('01-blind-test', fn), hshift=3)
        st += f
    st.append(sub(n, '15', 'Fictional case set: participant packet'))
    f, _ = md_flowables(src('01-blind-test', 'fictional-vignettes.md'), hshift=3)
    st += f
    st.append(sub(n, '16', 'Facilitator-only construction key'))
    f, _ = md_flowables(src('01-blind-test', 'facilitator-construction-key.md'), hshift=3)
    st += f
    st.append(sub(n, '17', 'Coder worksheets A and B'))
    st += worksheets()
    return st

def worksheets():
    st = []
    A = src('01-blind-test', 'coder-worksheet-A.xlsx')
    B = src('01-blind-test', 'coder-worksheet-B.xlsx')
    st.append(P('Each coder worksheet is a blank study template with sixteen sheets: a \u201cStart here\u201d sheet, one response '
                'sheet for each case V01\u2013V14, and a \u201cFeedback\u201d sheet. All response cells are intentionally blank. '
                'Within each workbook, the sheets V02\u2013V14 are identical to V01 except for the case identifier, so the '
                '\u201cStart here\u201d sheet, the V01 sheet and the Feedback sheet are reproduced below for each arm. '
                'Worksheets A and B differ only in the arm letter, the manual named in the distribution line, and the five '
                'working-note fields (B1\u2013B5 in worksheet A; Q1\u2013Q5 in worksheet B).'))
    for arm, path in (('A', A), ('B', B)):
        rows = xsheet(path, 'Start here')
        body = []
        for r in rows:
            vals = [v for v in r if v is not None and str(v).strip()]
            if not vals: continue
            body.append([M('<b>' + plain_inline(vals[0]) + '</b>'), plain_inline(' \u00b7 '.join(str(v) for v in vals[1:]))])
        st.append(tcaption(f'Coder worksheet {arm}: \u201cStart here\u201d sheet (coder-worksheet-{arm}.xlsx).'))
        st.append(make_table(None, body, [0.24, 0.76]))
        st.append(Spacer(1, 8))
    for arm, path in (('A', A), ('B', B)):
        rows = xsheet(path, 'V01')
        st.append(tcaption(f'Coder worksheet {arm}: case response sheet V01, blank template; sheets V02\u2013V14 repeat this layout with their own case identifier.'))
        hdr_i = next(i for i, r in enumerate(rows) if r[0] == 'Field and prompt')
        top = []
        for r in rows[:hdr_i]:
            vals = [str(v) for v in r if v is not None and str(v).strip()]
            if vals: top.append(' \u00b7 '.join(vals))
        st.append(P('<i>' + esc(' | '.join(top)) + '</i>', 'caption'))
        head = [cellval(v) for v in rows[hdr_i]]
        body = [[cellval(v) for v in r] for r in rows[hdr_i + 1:] if any(v is not None for v in r)]
        st.append(make_table(head, body, [0.40, 0.24, 0.16, 0.20]))
        st.append(Spacer(1, 4))
        st.append(P('Entry checks on each case sheet: assigned position must be a whole number from 1 to 14; elapsed minutes '
                    'from 0 to 8; description word count a whole number from 0 to 180. Numeric warnings flag more than '
                    '8 minutes or more than 180 words but do not prevent recording a deviation.', 'caption'))
    rows = xsheet(A, 'Feedback')
    st.append(tcaption('Post-coding feedback sheet, identical in worksheets A and B (blank participant fields, not study findings).'))
    body = []
    for r in rows:
        vals = [v for v in r if v is not None and str(v).strip()]
        if vals: body.append([' \u00b7 '.join(str(v) for v in vals)])
    st.append(make_table(None, body, [1]))
    st.append(Spacer(1, 8))
    return st

def part3():
    n = 3
    st = part_head(n, PARTS[1][1], PARTS[1][2])
    f, _ = md_flowables(src('02-concept-crosswalk', 'four-dimension-concept-crosswalk.md'), part_no=n, hshift=2, skip_refs=True)
    st += f
    st.append(sub(n, '6', 'Contribution and overlap memo'))
    f, _ = md_flowables(src('02-concept-crosswalk', 'contribution-and-overlap-memo.md'), hshift=3)
    st += f
    return st

def part4():
    n = 4
    X = src('03-field-log', 'incident-log.xlsx')
    st = part_head(n, PARTS[3-1][1], PARTS[3-1][2])
    st.append(P('<b>Status.</b> The field log is version 0.1-PROPOSED and is not approved for operational use. '
                'Its measures are proposed, not validated indicators, diagnostic scores or escalation thresholds. '
                'No real incident has been recorded and no effectiveness claim is made; all worked records are fictional.'))
    # Start here
    rows = xsheet(X, 'Start here')
    st.append(sub(n, 1, 'Workbook overview (\u201cStart here\u201d sheet)'))
    st.append(P(f'<i>{plain_inline(rows[0][0])} \u00b7 {plain_inline(rows[1][0])} \u00b7 {plain_inline(rows[2][0])}</i>'))
    hi = next(i for i, r in enumerate(rows) if r[0] == 'Tab')
    body = [[cellval(r[0]), cellval(r[1])] for r in rows[hi + 1:] if any(v is not None for v in r)]
    st.append(tcaption('Field-log workbook: overview of sheets and use.'))
    st.append(make_table(['Tab', 'Use'], body, [0.2, 0.8], first_bold=True)); st.append(Spacer(1, 8))
    # Coding manual
    rows = xsheet(X, 'Coding manual')
    st.append(sub(n, 2, 'Coding manual: proposed measures'))
    st.append(P(f'<i>{plain_inline(rows[1][0])}. {plain_inline(rows[2][0])}</i>'))
    hi = next(i for i, r in enumerate(rows) if r[0] == 'Section')
    body = [[cellval(r[0]), cellval(r[1])] for r in rows[hi + 1:] if any(v is not None for v in r)]
    st.append(tcaption('Field-log coding manual (sheet \u201cCoding manual\u201d), reproduced in full.'))
    st.append(make_table(['Section', 'Rule / implementation'], body, [0.22, 0.78], first_bold=True)); st.append(Spacer(1, 8))
    # fictional examples
    st.append(sub(n, 3, 'Fictional worked examples'))
    st.append(P('The workbook contains two fictional worked examples, FIC-01 (a false closure rumour, working verification '
                'and a correction) and FIC-02 (conflicting work instructions, a temporary safeguard and authorised '
                'escalation). All 2030 dates, procedures and evidence are invented. Each data sheet is wide (12 to 19 '
                'columns), so every fictional record is shown here as a field-by-field record rather than as a wide row. '
                'Empty entry rows are not reproduced. A dash marks a cell left empty in the workbook.'))
    k = 0
    for sheet, desc in [('Incidents', 'one record per incident'), ('Evidence', 'one proposition or check per row'),
                        ('Authentication', 'one instruction-check attempt per row'), ('Decisions', 'one action choice per row'),
                        ('Reviews', 'one outcome snapshot per row'), ('Adjudication', 'one disputed field per row')]:
        rows = xsheet(X, sheet)
        header = [cellval(v) for v in rows[3]]
        while header and header[-1] == '': header.pop()
        data = rows_filled(rows, 4)
        k += 1
        st.append(Paragraph(f'{n}.3.{k} Sheet \u201c{sheet}\u201d', S['h2']))
        st.append(P(f'<i>{plain_inline(rows[0][0])}. {plain_inline(rows[1][0])}</i> {plain_inline(rows[2][0])} '
                    f'The sheet has {len(header)} fields ({desc}) and {len(data)} fictional records.'))
        st.append(tcaption(f'Fictional records on the \u201c{sheet}\u201d sheet, shown field by field.'))
        st += record_cards(header, [list(r[:len(header)]) for r in data])
    # dictionary
    rows = xsheet(X, 'Dictionary')
    st.append(sub(n, 4, 'Data dictionary'))
    st.append(P(f'<i>{plain_inline(rows[0][0])}.</i> {plain_inline(rows[1][0])} {plain_inline(rows[2][0])}'))
    hi = next(i for i, r in enumerate(rows) if r[0] == 'Sheet')
    dic = [r for r in rows[hi + 1:] if any(v is not None for v in r)]
    sheets = []
    for r in dic:
        if r[0] not in sheets: sheets.append(r[0])
    st.append(P(f'The dictionary defines {len(dic)} fields across the six data sheets: ' +
                '; '.join(f'{s} ({sum(1 for r in dic if r[0] == s)})' for s in sheets) +
                '. It is reproduced in full below, one table per sheet.'))
    for s in sheets:
        body = [[cellval(r[1]), cellval(r[2]), cellval(r[3]), cellval(r[4]), cellval(r[6])] for r in dic if r[0] == s]
        st.append(tcaption(f'Data dictionary, sheet \u201c{s}\u201d. The missingness rule for every field except identifiers and '
                           'record class reads: \u201cUNK=unknown; NA=inapplicable; NR=not recorded; WITHHELD=known but excluded. '
                           'Explain reason/follow-up in limitations/rationale.\u201d Identifiers and record class are marked '
                           '\u201cNo missing code: required identifier/class.\u201d'))
        st.append(make_table(['Field', 'Type / allowed values', 'Applicability', 'Operational definition / coding rule', 'Source anchor'],
                             body, [0.15, 0.17, 0.10, 0.48, 0.10], small=True, first_bold=False))
        st.append(Spacer(1, 8))
    # code lists
    rows = xsheet(X, 'Code lists')
    st.append(sub(n, 5, 'Code lists'))
    st.append(P(f'<i>{plain_inline(rows[0][0])}.</i> {plain_inline(rows[1][0])} {plain_inline(rows[2][0])}'))
    hi = next(i for i, r in enumerate(rows) if r[0] == 'record_class')
    heads = [cellval(v) for v in rows[hi]]
    cols = [[cellval(r[j]) for r in rows[hi + 1:] if j < len(r) and r[j] not in (None, '')] for j in range(len(heads))]
    body = [[heads[j], ', '.join(cols[j])] for j in range(len(heads))]
    st.append(tcaption('Controlled values supporting the workbook drop-downs, listed by field (sheet \u201cCode lists\u201d).'))
    st.append(make_table(['List', 'Allowed values, in workbook order'], body, [0.2, 0.8], first_bold=True)); st.append(Spacer(1, 8))
    # sources
    rows = xsheet(X, 'Sources')
    st.append(sub(n, 6, 'Source map and limits'))
    st.append(P(f'<i>{plain_inline(rows[0][0])}.</i> {plain_inline(rows[1][0])} {plain_inline(rows[2][0])}'))
    hi = next(i for i, r in enumerate(rows) if r[0] == 'Anchor')
    body = [[cellval(v) for v in r[:4]] for r in rows[hi + 1:] if any(v is not None for v in r)]
    st.append(tcaption('Field-log source map and limits (sheet \u201cSources\u201d).'))
    st.append(make_table([cellval(v) for v in rows[hi][:4]], body, [0.12, 0.28, 0.30, 0.30])); st.append(Spacer(1, 8))
    return st

def part5():
    n = 5
    D = '04-feedback-simulation'
    X = src(D, 'assumptions-and-results.xlsx')
    st = part_head(n, PARTS[3][1], PARTS[3][2])
    f, _ = md_flowables(src(D, 'results-memo.md'), part_no=n, hshift=2)
    # insert figures after the relevant sections: place all three after memo? Better inline by heading text.
    figs = {
        'Scenario results': ('scenario-trajectories.png',
            'Illustrative scenarios of the feedback simulation (scenario-trajectories.png). Synthetic, not calibrated. '
            'Left: transient differences; right: the full horizon, in which the unsafeguarded paths converge to the same state.'),
        'Sensitivity: what drives divergence?': ('sensitivity.png',
            'Synthetic sensitivity sweep, 3,003 grid runs and 42 amplitude runs (sensitivity.png). The white dashed line is '
            'the asymptotic boundary of the invented model, not an empirical threshold.'),
        'Counterexamples and structural limits': ('counterexamples.png',
            'Counterexamples to \u201crepetition necessarily causes lasting disruption\u201d (counterexamples.png). Same synthetic '
            'response law; the shaded region marks the input window.'),
    }
    out = []
    for fl in f:
        out.append(fl)
        if isinstance(fl, Paragraph):
            t = fl.getPlainText()
            for key, (fn, cap) in figs.items():
                if key in t and t.strip().startswith('5.'):
                    out += figure(src(D, fn), cap, max_h=150 * mm if 'scenario' in fn else 185 * mm)
    st += out
    # workbook
    st.append(sub(n, 8, 'Workbook: assumptions and results'))
    rows = xsheet(X, 'Assumptions')
    st.append(Paragraph(f'{n}.8.1 Assumptions', S['h2']))
    body = [[cellval(v) for v in r[:4]] for r in rows[1:] if any(v is not None for v in r)]
    st.append(tcaption('Feedback simulation: parameter and assumption table (sheet \u201cAssumptions\u201d), reproduced in full.'))
    st.append(make_table([cellval(v) for v in rows[0][:4]], body, [0.18, 0.22, 0.14, 0.46])); st.append(Spacer(1, 8))
    rows = xsheet(X, 'Scenario metrics')
    st.append(Paragraph(f'{n}.8.2 Scenario metrics', S['h2']))
    hdr = [cellval(v) for v in rows[0]]
    data = rows_filled(rows, 1)
    st.append(P('The sheet \u201cScenario metrics\u201d has thirteen columns. It is shown below in two panels that share the scenario name. '
                'Blank cells in \u201cbelow_0_05_through_horizon_at\u201d mean the arbitrary descriptive cutoff was not reached by step 300.'))
    b1 = [[cellval(r[1])] + [cellval(v) for v in r[2:7]] for r in data]
    b2 = [[cellval(r[1])] + [cellval(v) for v in r[7:13]] for r in data]
    st.append(tcaption('Scenario metrics, panel 1: setting, parameters and input sum.'))
    st.append(make_table(['scenario', 'feedback', 'decay', 'safeguard', 'input_sum', 'peak'],
                         [[x[0]] + x[1:5] + [x[5]] for x in b1], None, small=True)); st.append(Spacer(1, 6))
    st.append(tcaption('Scenario metrics, panel 2: state values, cumulative sum, cutoff step and seeded post-input equilibrium.'))
    st.append(make_table(['scenario', 'x20', 'x60', 'x300', 'burden_sum_x1_to_x300', 'below_0_05_through_horizon_at', 'seeded_post_input_equilibrium'],
                         b2, [0.24, 0.12, 0.12, 0.13, 0.15, 0.12, 0.12], small=True)); st.append(Spacer(1, 8))
    # trajectories
    rows = xsheet(X, 'Scenario trajectories')
    st.append(Paragraph(f'{n}.8.3 Scenario trajectories', S['h2']))
    hdr = [cellval(v) for v in rows[0]]
    data = rows_filled(rows, 1)
    steps = [0, 1, 2, 5, 10, 15, 20, 21, 25, 30, 40, 50, 60, 80, 100, 150, 200, 250, 300]
    sel = [r for r in data if r[0] in steps]
    st.append(P(f'The sheet \u201cScenario trajectories\u201d holds the state x at every step t from 0 to 300 for the four baseline '
                f'scenarios ({len(data)} rows, five columns: {", ".join(hdr)}). Because the full series is a numerical trace '
                f'best read from the workbook, Table entries below give representative steps only, rounded to six decimal places. '
                f'The complete series is in assumptions-and-results.xlsx in the supplementary files.'))
    def r6(v):
        return f'{v:.6f}' if isinstance(v, float) else cellval(v)
    st.append(tcaption('Scenario trajectories at representative steps (extract; full series in the supplementary workbook).'))
    st.append(make_table(hdr, [[cellval(r[0])] + [r6(v) for v in r[1:5]] for r in sel], None, small=False)); st.append(Spacer(1, 8))
    # sensitivity grid
    rows = xsheet(X, 'Sensitivity grid')
    st.append(Paragraph(f'{n}.8.4 Sensitivity grid', S['h2']))
    hdr = [cellval(v) for v in rows[0]]
    data = rows_filled(rows, 1)
    base = [r for r in data if (r[0] in (0, 0.12, 0.24, 0.36)) and (r[1] in (0.04, 0.12, 0.24)) and (r[2] in (0, 0.5, 0.65, 1))]
    st.append(P(f'The sheet \u201cSensitivity grid\u201d contains the full sweep of {len(data):,} repeated-input runs, with columns '
                f'{", ".join(hdr)}. Its structure is: feedback b from 0 to 0.36 in steps of 0.03 (13 values), decay d from 0.04 to '
                f'0.24 in steps of 0.02 (11 values), and safeguard s from 0 to 1 in steps of 0.05 (21 values). The table below '
                f'shows {len(base)} representative rows at selected values; all {len(data):,} rows are in the supplementary workbook. '
                'Values are rounded to six decimal places, and very small positive residuals may display as zero.'))
    st.append(tcaption('Sensitivity grid, representative rows (extract).'))
    st.append(make_table(hdr, [[r6(v) for v in r[:6]] for r in base], None, small=True)); st.append(Spacer(1, 8))
    # exposure sensitivity
    rows = xsheet(X, 'Exposure sensitivity')
    st.append(Paragraph(f'{n}.8.5 Exposure sensitivity', S['h2']))
    hdr = [cellval(v) for v in rows[0]]
    data = rows_filled(rows, 1)
    st.append(P(f'The sheet \u201cExposure sensitivity\u201d varies repeated-input amplitude from 0 to 1 at safeguard s = 0 and s = 0.65 '
                f'({len(data)} runs). All rows are reproduced.'))
    st.append(tcaption('Exposure sensitivity, all runs.'))
    st.append(make_table(hdr, [[r6(v) for v in r[:5]] for r in data], None, small=True)); st.append(Spacer(1, 8))
    # counterexample metrics
    rows = xsheet(X, 'Counterexample metrics')
    st.append(Paragraph(f'{n}.8.6 Counterexample metrics', S['h2']))
    hdr = [cellval(v) for v in rows[0]]
    data = rows_filled(rows, 1)
    st.append(P('The sheet \u201cCounterexample metrics\u201d has fourteen columns and is shown in three panels that share the setting and '
                'scenario. In the withdrawal case, the metrics\u2019 safeguard column records the final, post-input value, and '
                'safeguard_during_exposure records the earlier value.'))
    st.append(tcaption('Counterexample metrics, panel 1: setting, scenario, parameters and input sum.'))
    st.append(make_table(['setting', 'scenario', 'feedback', 'decay', 'safeguard', 'safeguard_during_exposure', 'input_sum'],
                         [[cellval(r[0]), cellval(r[1]), r6(r[2]), r6(r[3]), r6(r[4]), r6(r[13]), r6(r[5])] for r in data],
                         [0.24, 0.22, 0.10, 0.09, 0.11, 0.14, 0.10], small=True)); st.append(Spacer(1, 6))
    st.append(tcaption('Counterexample metrics, panel 2: peak, state values, cumulative sum, cutoff step and seeded equilibrium.'))
    st.append(make_table(['setting', 'scenario', 'peak', 'x20', 'x60', 'x300', 'burden_sum_x1_to_x300', 'below_0_05_through_horizon_at', 'seeded_post_input_equilibrium'],
                         [[cellval(r[0]), cellval(r[1])] + [r6(v) for v in r[6:13]] for r in data],
                         [0.20, 0.18, 0.09, 0.09, 0.09, 0.09, 0.10, 0.08, 0.08], small=True)); st.append(Spacer(1, 8))
    rows = xsheet(X, 'Counterexample traces')
    data_t = rows_filled(rows, 1)
    st.append(Paragraph(f'{n}.8.7 Counterexample traces', S['h2']))
    st.append(P(f'The sheet \u201cCounterexample traces\u201d records the state x at each step t for each counterexample setting and '
                f'scenario ({len(data_t):,} rows; columns setting, scenario, t, x). It is the numerical trace behind the '
                f'counterexample figure and is not reproduced here; it is available in assumptions-and-results.xlsx in the '
                f'supplementary files. Its summary metrics are in the counterexample metrics tables above.'))
    return st

def part6():
    n = 6
    D = '05-overreaction-costs'
    X = src(D, 'synthetic-assumptions.xlsx')
    st = part_head(n, PARTS[4][1], PARTS[4][2])
    f, _ = md_flowables(src(D, 'interpretation-memo.md'), part_no=n, hshift=2)
    figs = [('01-one-way-sensitivity.png', 'Synthetic response trade-offs: one-way sensitivity (01-one-way-sensitivity.png). '
             'One input varied at a time, others fixed; dotted lines mark the baseline illustration. Ranges are invented stress tests, not confidence intervals. Not approved for operational use.'),
            ('02-delay-reversibility.png', 'Synthetic delay \u00d7 reversibility comparison (02-delay-reversibility.png). Other baseline '
             'inputs fixed; the dot marks the baseline. No deployment boundaries.'),
            ('03-scenario-loss-components.png', 'Synthetic scenario decomposition (03-scenario-loss-components.png). Utilities assumed, '
             'outcomes not measured; panel x scales differ.')]
    out = []
    inserted = False
    for fl in f:
        if not inserted and isinstance(fl, Paragraph) and fl.getPlainText().strip().startswith('6.4'):
            for fn, cap in figs:
                out += figure(src(D, fn), cap, max_h=175 * mm)
            inserted = True
        out.append(fl)
    if not inserted:
        for fn, cap in figs: out += figure(src(D, fn), cap)
    st += out
    st.append(sub(n, 6, 'Workbook: synthetic assumptions and results'))
    rows = xsheet(X, 'Read me')
    st.append(Paragraph(f'{n}.6.1 Read me', S['h2']))
    body = [[cellval(r[0]), cellval(r[1])] for r in rows[1:] if any(v is not None for v in r)]
    st.append(P(f'<i>{plain_inline(rows[0][0])}.</i>'))
    st.append(tcaption('Overreaction model workbook, sheet \u201cRead me\u201d.'))
    st.append(make_table(['Item', 'Note'], body, [0.18, 0.82], first_bold=True)); st.append(Spacer(1, 8))
    rows = xsheet(X, 'Global inputs')
    st.append(Paragraph(f'{n}.6.2 Global inputs', S['h2']))
    st.append(tcaption('Global inputs (sheet \u201cGlobal inputs\u201d). Every input is a synthetic author-set illustration of 23 December 2026, not measured, calibrated or evidence-derived.'))
    st.append(make_table([cellval(v) for v in rows[0][:6]], [[cellval(v) for v in r[:6]] for r in rows[1:] if r[0] is not None],
                         [0.06, 0.08, 0.15, 0.09, 0.09, 0.53], small=True)); st.append(Spacer(1, 8))
    rows = xsheet(X, 'Actions')
    st.append(Paragraph(f'{n}.6.3 Actions', S['h2']))
    hdr = [cellval(v) for v in rows[0]]
    data = [r for r in rows[1:] if r[0] is not None]
    st.append(P('The sheet \u201cActions\u201d records, for each response package, effort, the fraction prevented afterwards (e), the '
                'fraction of incident harm still accruing during rollout (q), the rollout-delay multiplier (m), the burden relative '
                'to the false-escalation scale (b), rollback success (r) and the burden in the incident-present state relative to the '
                'absent state (g).'))
    st.append(tcaption('Action parameters (sheet \u201cActions\u201d).'))
    st.append(make_table(hdr[:8], [[cellval(v) for v in r[:8]] for r in data], None, small=True)); st.append(Spacer(1, 6))
    st.append(tcaption('Action mapping and evidence status (sheet \u201cActions\u201d).'))
    st.append(make_table(['name', 'mapping / evidence status'], [[cellval(r[0]), cellval(r[8])] for r in data], [0.22, 0.78])); st.append(Spacer(1, 8))
    rows = xsheet(X, 'Scenarios')
    st.append(Paragraph(f'{n}.6.4 Scenarios', S['h2']))
    hdr = [cellval(v) for v in rows[0]]
    data = [r for r in rows[1:] if r[0] is not None]
    st.append(P('Blank scenario overrides inherit the global inputs.'))
    st.append(tcaption('Named synthetic scenarios (sheet \u201cScenarios\u201d).'))
    st.append(make_table(hdr[:7], [[cellval(v) if v is not None else '(inherit)' for v in r[:7]] for r in data], None, small=True)); st.append(Spacer(1, 8))
    rows = xsheet(X, 'Results')
    st.append(Paragraph(f'{n}.6.5 Results', S['h2']))
    hdr = [cellval(v) for v in rows[0]]
    data = [r for r in rows[1:] if r[0] is not None]
    st.append(P('The sheet \u201cResults\u201d is calculated by spreadsheet formulas and is shown in two panels sharing the scenario and action.'))
    st.append(tcaption('Results, panel 1: scenario inputs and rollout fraction.'))
    st.append(make_table(hdr[:9], [[cellval(v) for v in r[:9]] for r in data], None, small=True)); st.append(Spacer(1, 6))
    st.append(tcaption('Results, panel 2: loss components and total assumed loss.'))
    st.append(make_table([hdr[0], hdr[1]] + hdr[9:14], [[cellval(r[0]), cellval(r[1])] + [cellval(v) for v in r[9:14]] for r in data],
                         None, small=True)); st.append(Spacer(1, 8))
    return st

def part7():
    n = 7
    D = '06-rights-annex'
    st = part_head(n, PARTS[5][1], PARTS[5][2])
    st.append(P('<b>Status.</b> The rights-review annex is a draft, not approved. It is a jurisdiction-neutral policy and '
                'ethics checklist, not legal advice, and it grants no power to monitor, identify, remove content, compel '
                'participation, disclose data or declare an emergency.'))
    h = open(src(D, 'rights-review-annex.html'), encoding='utf-8').read()
    root = parse_html(h)
    # take body children
    def find(node, tag):
        if isinstance(node, dict):
            if node['tag'] == tag: return node
            for c in node['children']:
                r = find(c, tag)
                if r is not None: return r
        return None
    body = find(root, 'body') or root
    conv = MDConv(hshift=2)
    flows = []
    started = [False]
    def walk(children):
        nonlocal flows
        for node in children:
            if isinstance(node, str):
                continue
            tag = node['tag']
            cls = node['attrs'].get('class', '')
            if tag in ('header',) or (tag == 'footer'):
                continue
            if tag in ('h1',):
                started[0] = True
                flows.append(Paragraph(inline_html(serialize(node)[4:-5]), S['h1']))
                continue
            if not started[0] and tag not in ('main', 'section', 'div'):
                # capture the banner lines before h1
                pass
            if tag in ('h2', 'h3'):
                txt = inline_html(serialize(node)[4:-5])
                raw = text_of(node).strip()
                m = re.match(r'^(\d+)\s*/\s*(.*)$', raw)
                if m:
                    txt = f'{n}.{m.group(1)} {esc(m.group(2))}'
                flows.append(Paragraph(txt, S['h1'] if tag == 'h2' else S['h2']))
            elif tag == 'p':
                txt = inline_html(serialize(node)[3:-4])
                if txt:
                    flows.append(Paragraph(txt, S['body']))
            elif tag in ('ul', 'ol'):
                flows.append(conv.list(node, tag)); flows.append(Spacer(1, 4))
            elif tag == 'table':
                flows += conv.table(node)
            elif tag in ('main', 'section', 'div', 'article'):
                # if div holds only inline content treat as paragraph
                if any(isinstance(c, dict) and c['tag'] in BLOCK for c in node['children']):
                    walk(node['children'])
                else:
                    txt = inline_html(serialize(node))
                    txt = re.sub(r'^<div>|</div>$', '', txt)
                    if txt.strip(): flows.append(Paragraph(txt, S['body']))
            else:
                walk(node['children'])
    walk(body['children'])
    st += flows
    # matrix
    X = src(D, 'action-safeguard-review-matrix.xlsx')
    st.append(sub(n, 7, 'Action and safeguard review matrix'))
    rows = xsheet(X, 'Branch matrix')
    st.append(P(f'<i>{plain_inline(rows[0][0])}</i> {plain_inline(rows[1][0])}'))
    hdr = [cellval(v) for v in rows[2]]
    data = [r for r in rows[3:] if r[0] is not None]
    st.append(P(f'The sheet \u201cBranch matrix\u201d has {len(hdr)} columns and {len(data)} rows, one per approval gate. Because a '
                'twenty-column table cannot be read on the page, each row is shown as a field-by-field record. The nine '
                'completion columns from \u201cDecision owner \u2014 name\u201d to \u201cConditions / rationale / approval signature and date\u201d '
                'are blank in the workbook, except that the Decision column is pre-set to HOLD; a dash marks an empty cell. '
                'The Decision cell accepts HOLD, REJECT, APPROVE, CONDITIONAL, N/A or OUTSIDE SCOPE.'))
    st.append(tcaption('Action and safeguard review matrix, one record per gate (sheet \u201cBranch matrix\u201d).'))
    st += record_cards(hdr, [list(r[:len(hdr)]) for r in data], label_w=0.25)
    rows = xsheet(X, 'Approval record')
    st.append(sub(n, 8, 'Approval record'))
    body = []
    for r in rows:
        vals = [v for v in r[:2]]
        if all(v is None or str(v).strip() == '' for v in vals): continue
        body.append([cellval(vals[0]), cellval(vals[1]) if vals[1] is not None else '\u2014'])
    st.append(tcaption('Approval record (sheet \u201cApproval record\u201d); entry cells are blank in the workbook.'))
    st.append(make_table(None, body, [0.42, 0.58], first_bold=True)); st.append(Spacer(1, 8))
    rows = xsheet(X, 'Sources and scope')
    st.append(sub(n, 9, 'Sources and scope of the review matrix'))
    hdr_i = next(i for i, r in enumerate(rows) if r[0] and str(r[0]).strip() in ('Key', 'ID', 'Source', 'Code'))
    pre = [' '.join(str(v) for v in r if v is not None) for r in rows[:hdr_i]]
    for p in pre: st.append(P(f'<i>{plain_inline(p)}</i>'))
    st.append(tcaption('Sources and scope (sheet \u201cSources and scope\u201d).'))
    st.append(make_table([cellval(v) for v in rows[hdr_i][:4]], [[cellval(v) for v in r[:4]] for r in rows[hdr_i + 1:] if r[0] is not None],
                         [0.08, 0.30, 0.40, 0.22], small=True)); st.append(Spacer(1, 8))
    return st

CONCLUSIONS = [
 ('p', 'The six outputs of 23 December 2026 develop the project\u2019s two workstreams without resolving its research '
       'question empirically. Read together, they support a narrow position: the four dimensions\u2014purpose, mechanism, '
       'duration or temporality, and autonomy and law\u2014are a structured way to compare rival influence claims while '
       'recording the evidential status of those claims. They do not establish a boundary between psychological '
       'operations and cognitive warfare, a new mechanism, or a demonstrated defensive benefit.'),
 ('p', 'The concept crosswalk concludes that all four questions remain useful and that none establishes an exclusive '
       'boundary. It identifies making autonomy and law a coequal dimension, including harms from defence, as the '
       'strongest structural extension to the review tables it examined, and it recommends claiming analytical '
       'discipline and a testable research agenda rather than a new mechanism, exclusive taxonomy or demonstrated '
       'defensive benefit. The blind descriptive comparison is designed to supply the test: whether the explicit '
       'four-question organisation adds evidence-grounded descriptive information relative to a fair historical '
       'baseline. It has not been run, so it provides materials and an analysis plan, not results.'),
 ('p', 'The feedback simulation finds that, within its invented dynamics, persistence follows from an assumed balance '
       'of reinforcement and recovery, not from the label \u201ccognitive warfare\u201d. With identical dynamics, a one-off '
       'shock and repeated exposure can reach the same positive equilibrium, and with weaker feedback both recover. '
       'The overreaction model finds no response with the lowest assumed loss across all its illustrations: '
       'correction is lowest in the baseline and in the high false-escalation-cost example, while bounded escalation is '
       'lowest in the two higher-disruption and harm examples. Both models state that their outputs are consequences '
       'of invented assumptions, not measured effects.'),
 ('p', 'The field log and the rights-review annex translate the defensive guide into proposed recording and review '
       'instruments. Both keep observation separate from inferred intent and attribution, require review and exit '
       'conditions, and protect lawful dissent and genuine grievances from any presumption of attack. Both remain '
       'proposed and unapproved.'),
 ('h1', 'Limitations'),
 ('li', [
   '<b>Simulations.</b> Both simulations use deliberately invented inputs. The feedback simulation is a synthetic '
   'thought experiment, not a fitted model, efficacy estimate, incident detector or operational decision rule. The '
   'overreaction model is a specialist-discussion prototype, not approved for operational use; its numbers are not '
   'measured benefits, real threat probabilities or a recommendation to escalate. Neither is for operational use.',
   '<b>Blind test.</b> The protocol and materials are proposed, not registered or conducted. No participants have '
   'been recruited, no expert judgements obtained and no results simulated; no coders have run the test. The '
   'construction key is not a gold standard.',
   '<b>Field log.</b> Version 0.1-PROPOSED, not approved for operational use. Its measures are proposed, not '
   'validated indicators, scales, cut-offs or escalation thresholds, and its worked records are fictional.',
   '<b>Rights-review annex.</b> A draft, not approved. It is a jurisdiction-neutral policy and ethics checklist, '
   'not legal advice, and grants no powers.',
   '<b>Crosswalk.</b> A targeted conceptual crosswalk, not a new systematic review, legal opinion or validation '
   'study; it does not establish originality or empirical validity.',
   '<b>This compilation.</b> The outputs are reproduced as delivered. No output was re-run for this report, and no '
   'new literature review or independent verification of the sources cited within the outputs was performed.',
 ]),
]

REFS = [
 'Collaborative project brief (19 December 2026) <i>Psychological operations, cognitive warfare and the protection of decision-making</i>. Academia Co-Scientist project document.',
 'Defensive decision guide (16 December 2026) <i>Cognitive warfare: protect the decision, not just the message</i>. Supplied draft decision guide (decision-guide.html), not approved for operational use.',
 'Defensive decision guide, redrafted (19 December 2026) <i>Protecting decision-making during suspected information disruption: a defensive decision guide informed by the four-part comparison</i>. Revised draft, not approved for operational use.',
 'Deppe, C. and Schaal, G.S. (2024) \u2018Cognitive warfare: a conceptual analysis of the NATO ACT cognitive warfare exploratory concept\u2019, <i>Frontiers in Big Data</i>, 7, 1452129. doi:10.3389/fdata.2024.1452129.',
 'Four-part comparison: claim-by-claim evidence check (19 December 2026). Academia Co-Scientist project document.',
 'Joint Chiefs of Staff (2010) <i>Joint Publication 3-13.2: Psychological Operations</i>. 7 January. Available at: https://bits.de/NRANEU/others/jp-doctrine/jp3_13_2(10).pdf (Accessed: 23 December 2026).',
 'Mamun, S.M. (2026) <i>From persuasion to programmability: a comparative analysis of traditional psychological operations and the emerging paradigm of cognitive warfare</i>. Supplied PDF.',
 'Mamun, S.M. (2026) <i>Psychological operations and cognitive warfare: a four-dimensional comparison of strategic purpose, mechanisms, temporality and autonomy</i>. Revised draft, 19 December 2026.',
 'Nilsson, P.-E., Haga, A. and Hellstr\u00f6m, K. (2026) \u2018Definitional ambiguity in cognitive warfare: a critical and systematic conceptual review through ideal-type analysis\u2019, <i>Frontiers in Big Data</i>, 9, 1762571. doi:10.3389/fdata.2026.1762571.',
 'Nyhan, B., Settle, J., Thorson, E. et al. (2023) \u2018Like-minded sources on Facebook are prevalent but not polarizing\u2019, <i>Nature</i>, 620, pp. 137\u2013144. doi:10.1038/s41586-023-06297-w.',
 'Role-specific review packet (19 December 2026) <i>Expert adjudication pack for disputed claims</i>. Academia Co-Scientist project document.',
 'UNESCO (2025) <i>Recommendation on the Ethics of Neurotechnology</i>. Adopted 11 November 2025, 43rd session of the General Conference, Samarkand.',
 'United Nations (1948) <i>Universal Declaration of Human Rights</i>. Available at: https://www.un.org/en/about-us/universal-declaration-of-human-rights (Accessed: 23 December 2026).',
 'United Nations (1966) <i>International Covenant on Civil and Political Rights</i>. Adopted 1966, entered into force 1976.',
]

SUPP = [
 ('01-blind-test', ['coder-worksheet-A.xlsx', 'coder-worksheet-B.xlsx', 'comparison-and-disagreement-plan.md', 'facilitator-construction-key.md', 'fictional-vignettes.md', 'manual-A.md', 'manual-B.md']),
 ('02-concept-crosswalk', ['contribution-and-overlap-memo.md', 'four-dimension-concept-crosswalk.md']),
 ('03-field-log', ['incident-log.xlsx']),
 ('04-feedback-simulation', ['assumptions-and-results.xlsx', 'counterexamples.png', 'results-memo.md', 'scenario-trajectories.png', 'sensitivity.png', 'simulation.py']),
 ('05-overreaction-costs', ['01-one-way-sensitivity.png', '02-delay-reversibility.png', '03-scenario-loss-components.png', 'defensive_response_model.py', 'interpretation-memo.md', 'synthetic-assumptions.xlsx']),
 ('06-rights-annex', ['action-safeguard-review-matrix.xlsx', 'rights-review-annex.html', 'rights-review-annex.pdf']),
]

def back_matter():
    st = [PageBreak(), Paragraph('8. Conclusions and limitations', S['part'])]
    k = 0
    for kind, val in CONCLUSIONS:
        if kind == 'h1':
            k += 1
            st.append(Paragraph(f'8.{k} {val}', S['h1']))
        elif kind == 'li':
            k += 1
            st.append(Paragraph(f'8.{k} Limitations stated by the outputs', S['h1']))
            st.append(ListFlowable([ListItem(Paragraph(glyphs(x), S['li'])) for x in val], bulletType='bullet',
                                   start='\u2022', bulletFontName='Lib', bulletFontSize=9, leftIndent=16, bulletDedent=10))
        else:
            st.append(P(val))
    st.append(Paragraph('References', S['part'].clone('refs', spaceBefore=12)))
    for r in REFS:
        st.append(Paragraph(glyphs(r), S['ref']))
    st.append(Paragraph('The views expressed are those of the author.', S['endnote']))
    # appendices
    st += [PageBreak(), Paragraph('Appendix A. Feedback simulation code (simulation.py)', S['part']),
           P('Reproduced in full from 04-feedback-simulation/simulation.py. Line numbers are added for reference and are '
             'not part of the code; long lines are wrapped with a hanging indent. Requires Python 3.10+, numpy, matplotlib, '
             'pandas and openpyxl. Run <font name="Mono">python3 simulation.py --self-test</font>, then '
             '<font name="Mono">python3 simulation.py</font>.')]
    st += code_appendix(src('04-feedback-simulation', 'simulation.py'))
    st += [PageBreak(), Paragraph('Appendix B. Defensive response model code (defensive_response_model.py)', S['part']),
           P('Reproduced in full from 05-overreaction-costs/defensive_response_model.py. Line numbers are added for reference '
             'and are not part of the code; long lines are wrapped with a hanging indent. Requires Python 3, NumPy, matplotlib '
             'and openpyxl. Run <font name="Mono">python3 defensive_response_model.py --test</font>, then '
             '<font name="Mono">python3 defensive_response_model.py</font>.')]
    st += code_appendix(src('05-overreaction-costs', 'defensive_response_model.py'))
    st += [PageBreak(), Paragraph('Appendix C. Supplementary files', S['part']),
           P('The supplementary archive supplementary-files.zip contains the 25 original output files, unchanged, in their six folders.')]
    body = []
    import hashlib
    for folder, files in SUPP:
        for fn in files:
            p = src(folder, fn)
            size = os.path.getsize(p)
            sha = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
            body.append([folder, fn, f'{size:,}', sha])
    st.append(tcaption('Supplementary files, with size in bytes and the first 16 characters of the SHA-256 digest.'))
    st.append(make_table(['Folder', 'File', 'Bytes', 'SHA-256 (prefix)'], body, [0.24, 0.40, 0.12, 0.24], small=True))
    return st

def on_page(c, doc):
    c.saveState()
    c.setFillColor(WMARK); c.setFillAlpha(.18)
    c.setFont('Lib-B', 118)
    c.translate(PW / 2, PH / 2); c.rotate(52)
    w = c.stringWidth('KSC', 'Lib-B', 118)
    c.drawString(-w / 2, -18, 'KSC')
    c.restoreState()
    c.saveState()
    x0, x1 = LM, PW - RM
    if doc.page > 1:
        c.setStrokeColor(NAVY); c.setLineWidth(1.1); c.line(x0, PH - 12.5 * mm, x1, PH - 12.5 * mm)
        c.setStrokeColor(PALE); c.setLineWidth(.3); c.line(x0, PH - 13.4 * mm, x1, PH - 13.4 * mm)
        c.setFillColor(NAVY)
        c.setFont('Lib-B', 8); c.drawString(x0, 812.9764, 'KSCCN')
        c.setFont('Lib-I', 8); c.drawRightString(x1, 812.9764, RUNNING)
    c.setStrokeColor(NAVY); c.setLineWidth(.8); c.line(x0, 12 * mm, x1, 12 * mm)
    c.setFillColor(NAVY)
    c.setFont('Lib-B', 9); c.drawCentredString(PW / 2, 7.2 * mm, 'KSCCN')
    c.setFont('Lib', 8); c.setFillColor(MUTED)
    c.drawString(x0, 7.2 * mm, 'Mamun')
    c.drawRightString(x1, 7.2 * mm, str(doc.page))
    c.restoreState()

def build():
    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
                          title=TITLE, author=AUTHOR, creator='KSCCN',
                          subject=f'KSCCN article. ORCID {ORCID}.')
    frame = Frame(LM, BM, PW - LM - RM, PH - TM - BM, id='body')
    doc.addPageTemplates([PageTemplate(id='ksccn', frames=[frame], onPage=on_page)])
    st = intro_story() + part2() + part3() + part4() + part5() + part6() + part7() + back_matter()
    doc.build(st)
    print('glyphs drawn from DejaVu:', sorted(MISSING_GLYPHS))

if __name__ == '__main__':
    build()
