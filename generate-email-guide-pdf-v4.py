#!/usr/bin/env python3
"""Generate 'Email Flows & Email Types' PDF (v4).

Print-first minimalist editorial guide on pure white paper using the
IBM Plex Serif + IBM Plex Sans typeface family, generous 1-inch margins,
upfront Contents index, One-Shot flow with concrete examples, aligned
two-column structure & example layouts on email-type pages, zero em-dashes,
and grids used sparingly.
"""

import ctypes
import glob
import html
import os
import re
import sys

# ---------------------------------------------------------------------------
# Register local IBM Plex font directory via Fontconfig BEFORE Pango loads
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FONTS_DIR = os.path.join(SCRIPT_DIR, "fonts")

fontconfig = ctypes.CDLL("libfontconfig.so.1")
fontconfig.FcConfigAppFontAddDir.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
fontconfig.FcConfigAppFontAddDir.restype = ctypes.c_int
if os.path.isdir(FONTS_DIR):
    if not fontconfig.FcConfigAppFontAddDir(None, FONTS_DIR.encode("utf-8")):
        raise RuntimeError(f"Failed to register font directory: {FONTS_DIR}")

# ---------------------------------------------------------------------------
# Load Cairo / Pango C libraries
# ---------------------------------------------------------------------------
cairo = ctypes.CDLL("libcairo.so.2")
pango = ctypes.CDLL("libpango-1.0.so.0")
pangocairo = ctypes.CDLL("libpangocairo-1.0.so.0")
gobject = ctypes.CDLL("libgobject-2.0.so.0")

c_void_p = ctypes.c_void_p
c_char_p = ctypes.c_char_p
c_double = ctypes.c_double
c_int = ctypes.c_int

# Cairo signatures
cairo.cairo_pdf_surface_create.argtypes = [c_char_p, c_double, c_double]
cairo.cairo_pdf_surface_create.restype = c_void_p
cairo.cairo_pdf_surface_set_metadata.argtypes = [c_void_p, c_int, c_char_p]
cairo.cairo_pdf_surface_set_metadata.restype = None
cairo.cairo_image_surface_create.argtypes = [c_int, c_int, c_int]
cairo.cairo_image_surface_create.restype = c_void_p
cairo.cairo_surface_write_to_png.argtypes = [c_void_p, c_char_p]
cairo.cairo_surface_write_to_png.restype = c_int
cairo.cairo_surface_finish.argtypes = [c_void_p]
cairo.cairo_surface_destroy.argtypes = [c_void_p]
cairo.cairo_create.argtypes = [c_void_p]
cairo.cairo_create.restype = c_void_p
cairo.cairo_destroy.argtypes = [c_void_p]
cairo.cairo_show_page.argtypes = [c_void_p]
cairo.cairo_save.argtypes = [c_void_p]
cairo.cairo_restore.argtypes = [c_void_p]
cairo.cairo_scale.argtypes = [c_void_p, c_double, c_double]
cairo.cairo_set_source_rgb.argtypes = [c_void_p, c_double, c_double, c_double]
cairo.cairo_set_line_width.argtypes = [c_void_p, c_double]
cairo.cairo_move_to.argtypes = [c_void_p, c_double, c_double]
cairo.cairo_line_to.argtypes = [c_void_p, c_double, c_double]
cairo.cairo_rectangle.argtypes = [c_void_p, c_double, c_double, c_double, c_double]
cairo.cairo_fill.argtypes = [c_void_p]
cairo.cairo_stroke.argtypes = [c_void_p]
cairo.cairo_tag_begin.argtypes = [c_void_p, c_char_p, c_char_p]
cairo.cairo_tag_end.argtypes = [c_void_p, c_char_p]
cairo.cairo_font_options_create.argtypes = []
cairo.cairo_font_options_create.restype = c_void_p
cairo.cairo_font_options_set_hint_metrics.argtypes = [c_void_p, c_int]
cairo.cairo_font_options_set_hint_style.argtypes = [c_void_p, c_int]

# Pango / PangoCairo signatures
pangocairo.pango_cairo_create_layout.argtypes = [c_void_p]
pangocairo.pango_cairo_create_layout.restype = c_void_p
pangocairo.pango_cairo_show_layout.argtypes = [c_void_p, c_void_p]
pangocairo.pango_cairo_update_layout.argtypes = [c_void_p, c_void_p]
pangocairo.pango_cairo_context_set_resolution.argtypes = [c_void_p, c_double]
pangocairo.pango_cairo_context_set_resolution.restype = None
pangocairo.pango_cairo_context_set_font_options.argtypes = [c_void_p, c_void_p]
pangocairo.pango_cairo_context_set_font_options.restype = None

pango.pango_layout_get_context.argtypes = [c_void_p]
pango.pango_layout_get_context.restype = c_void_p
pango.pango_font_description_from_string.argtypes = [c_char_p]
pango.pango_font_description_from_string.restype = c_void_p
pango.pango_font_description_free.argtypes = [c_void_p]
pango.pango_layout_set_font_description.argtypes = [c_void_p, c_void_p]
pango.pango_layout_set_width.argtypes = [c_void_p, c_int]
pango.pango_layout_set_wrap.argtypes = [c_void_p, c_int]
pango.pango_layout_set_alignment.argtypes = [c_void_p, c_int]
pango.pango_layout_set_markup.argtypes = [c_void_p, c_char_p, c_int]
pango.pango_layout_set_spacing.argtypes = [c_void_p, c_int]
pango.pango_layout_get_size.argtypes = [c_void_p, ctypes.POINTER(c_int), ctypes.POINTER(c_int)]
pango.pango_layout_get_line_count.argtypes = [c_void_p]
pango.pango_layout_get_line_count.restype = c_int

gobject.g_object_unref.argtypes = [c_void_p]

PANGO_SCALE = 1024
PANGO_WRAP_WORD_CHAR = 2
PANGO_ALIGN_LEFT = 0
PANGO_ALIGN_CENTER = 1
PANGO_ALIGN_RIGHT = 2
CAIRO_FORMAT_ARGB32 = 0
CAIRO_HINT_STYLE_SLIGHT = 2
CAIRO_HINT_METRICS_OFF = 1
CAIRO_PDF_METADATA_TITLE = 0
CAIRO_PDF_METADATA_AUTHOR = 1
CAIRO_PDF_METADATA_SUBJECT = 2

FONT_OPTS = cairo.cairo_font_options_create()
cairo.cairo_font_options_set_hint_metrics(FONT_OPTS, CAIRO_HINT_METRICS_OFF)
cairo.cairo_font_options_set_hint_style(FONT_OPTS, CAIRO_HINT_STYLE_SLIGHT)

# ---------------------------------------------------------------------------
# Print-First Minimalist Editorial System (IBM Plex Serif & IBM Plex Sans)
# ---------------------------------------------------------------------------
VERSION = "v4"
PAGE_W = 595.28   # A4 portrait width in pt
PAGE_H = 841.89   # A4 portrait height in pt
MARGIN_X = 72.0   # Generous 1-inch margins left & right
CONTENT_W = PAGE_W - 2 * MARGIN_X  # 451.28 pt
TOP_START_Y = 74.0
FOOTER_Y = PAGE_H - 48.0
SAFE_BOTTOM_Y = FOOTER_Y - 26.0

MAILFLOW_URL = "https://liamvictor.github.io/mailflow/"

INK = {
    "white": "#ffffff",      # Pure printable paper white
    "black": "#141414",      # Rich editorial black
    "body": "#262626",       # Crisp readable body ink
    "secondary": "#525252",  # Standfirsts & notes
    "muted": "#737373",      # Captions, folios, quiet labels
    "rule": "#c8c8c8",       # Subtle hairline rule
    "rule_faint": "#e2e2e2", # Ultra-light divider
}

SERIF = "IBM Plex Serif"
SANS = "IBM Plex Sans"

TOTAL_PAGES = 14


# ---------------------------------------------------------------------------
# Drawing Primitives
# ---------------------------------------------------------------------------
def hex_rgb(code: str):
    code = code.lstrip("#")
    return (
        int(code[0:2], 16) / 255.0,
        int(code[2:4], 16) / 255.0,
        int(code[4:6], 16) / 255.0,
    )


def set_rgb(cr, code: str):
    r, g, b = hex_rgb(code)
    cairo.cairo_set_source_rgb(cr, r, g, b)


def fill_rect(cr, x, y, w, h, color):
    set_rgb(cr, color)
    cairo.cairo_rectangle(cr, x, y, w, h)
    cairo.cairo_fill(cr)


def draw_hline(cr, x1, x2, y, color=INK["rule"], line_w=0.55):
    set_rgb(cr, color)
    cairo.cairo_set_line_width(cr, line_w)
    cairo.cairo_move_to(cr, x1, y)
    cairo.cairo_line_to(cr, x2, y)
    cairo.cairo_stroke(cr)


def draw_vline(cr, x, y1, y2, color=INK["rule"], line_w=0.75):
    set_rgb(cr, color)
    cairo.cairo_set_line_width(cr, line_w)
    cairo.cairo_move_to(cr, x, y1)
    cairo.cairo_line_to(cr, x, y2)
    cairo.cairo_stroke(cr)


def esc(text: str) -> str:
    if "\u2014" in text:
        raise ValueError(f"Em-dash found in text: {text!r}")
    escaped = html.escape(text, quote=False)
    return re.sub(
        r"(www\.[^\s<]+)",
        r"<span allow_breaks='false'>\1</span>",
        escaped,
    )


def label_caps(text: str, bold: bool = False) -> str:
    """Clean uppercase label with very light tracking so kerning stays smooth on screen."""
    safe = esc(text)
    inner = f"<b>{safe}</b>" if bold else safe
    return f"<span letter_spacing='220'>{inner}</span>"


def make_layout(cr, markup, font=f"{SERIF} 10.2", width=None, align=PANGO_ALIGN_LEFT, line_gap=4.4):
    if "\u2014" in markup:
        raise ValueError(f"Em-dash found in markup: {markup!r}")
    layout = pangocairo.pango_cairo_create_layout(cr)
    ctx = pango.pango_layout_get_context(layout)
    pangocairo.pango_cairo_context_set_resolution(ctx, 72.0)
    pangocairo.pango_cairo_context_set_font_options(ctx, FONT_OPTS)
    pangocairo.pango_cairo_update_layout(cr, layout)

    desc = pango.pango_font_description_from_string(font.encode("utf-8"))
    pango.pango_layout_set_font_description(layout, desc)
    pango.pango_font_description_free(desc)

    if width is not None:
        pango.pango_layout_set_width(layout, int(width * PANGO_SCALE))
        pango.pango_layout_set_wrap(layout, PANGO_WRAP_WORD_CHAR)
    pango.pango_layout_set_alignment(layout, align)
    pango.pango_layout_set_spacing(layout, int(line_gap * PANGO_SCALE))
    pango.pango_layout_set_markup(layout, markup.encode("utf-8"), -1)
    return layout


def measure_text(cr, markup, font=f"{SERIF} 10.2", width=None, align=PANGO_ALIGN_LEFT, line_gap=4.4):
    layout = make_layout(cr, markup, font=font, width=width, align=align, line_gap=line_gap)
    w = c_int(0)
    h = c_int(0)
    pango.pango_layout_get_size(layout, ctypes.byref(w), ctypes.byref(h))
    lines = pango.pango_layout_get_line_count(layout)
    gobject.g_object_unref(layout)
    return w.value / PANGO_SCALE, h.value / PANGO_SCALE, lines


def draw_text(cr, x, y, markup, font=f"{SERIF} 10.2", color=INK["body"], width=None,
              align=PANGO_ALIGN_LEFT, line_gap=4.4, link_uri=None):
    layout = make_layout(cr, markup, font=font, width=width, align=align, line_gap=line_gap)
    w = c_int(0)
    h = c_int(0)
    pango.pango_layout_get_size(layout, ctypes.byref(w), ctypes.byref(h))
    tw, th = w.value / PANGO_SCALE, h.value / PANGO_SCALE

    if link_uri:
        attrs = f"uri='{link_uri}'".encode("utf-8")
        cairo.cairo_tag_begin(cr, b"Link", attrs)

    cairo.cairo_save(cr)
    set_rgb(cr, color)
    cairo.cairo_move_to(cr, x, y)
    pangocairo.pango_cairo_show_layout(cr, layout)
    cairo.cairo_restore(cr)

    if link_uri:
        cairo.cairo_tag_end(cr, b"Link")

    gobject.g_object_unref(layout)
    return tw, th


# ---------------------------------------------------------------------------
# Content (Plain British English, Calm, Jargon-Free, Zero Em-Dashes)
# ---------------------------------------------------------------------------
PRINCIPLES = [
    (
        "01",
        "Give each email one clear job",
        "Resist the urge to explain everything you offer in every message. One focused idea per email is far quicker to read on a busy morning and far easier to remember.",
    ),
    (
        "02",
        "Leave breathing room between messages",
        "Space your messages thoughtfully rather than emailing back to back. As a rough guide, five emails might be spread over twenty working days, though the right rhythm always depends on your audience.",
    ),
    (
        "03",
        "Be useful before you ask for anything",
        "Offer a practical tip, share how a similar organisation solved a familiar problem, or settle a common doubt before inviting someone onto a call.",
    ),
    (
        "04",
        "Finish politely and leave the door open",
        "If someone is not ready right now, close the sequence warmly. A gracious final message protects your reputation for the day their timing changes.",
    ),
]

FLOWS = [
    {
        "num": "FLOW 1 OF 5",
        "title": "New Enquiry & Download",
        "situation": (
            "Someone has downloaded a guide, joined a webinar, or filled in an early enquiry form. "
            "They have shown mild interest, yet do not know enough about your work to request a call."
        ),
        "aim": (
            "Turn early curiosity into a comfortable conversation by delivering what you promised "
            "and gradually showing how you help organisations in their position."
        ),
        "steps": [
            ("Email 1", "Welcome and deliver", "Send the promised resource straight away with a warm, human note and zero sales pressure."),
            ("Email 2", "Share one practical idea", "Pick a single everyday bottleneck they will recognise and offer a genuinely useful tip they can apply immediately."),
            ("Email 3", "Show a real-world result", "Tell a brief story about a similar organisation and what changed for them, so the reader can picture the same outcome."),
            ("Email 4", "Answer common doubts", "Address the quiet reasons people usually hesitate, such as setup effort, team adoption, or disruption to daily work."),
            ("Email 5", "Offer a light invitation", "Suggest one clear, low-pressure next step, such as a brief ten-minute walkthrough or a link to an overview page."),
        ],
    },
    {
        "num": "FLOW 2 OF 5",
        "title": "Partner Introduction",
        "situation": (
            "A trusted partner, trade association, or adviser has introduced you to their members or "
            "contacts. Because someone they know vouched for you, your tone must protect that goodwill."
        ),
        "aim": (
            "Convert a warm introduction into a direct conversation while making the introducing "
            "partner look thoughtful and genuinely helpful."
        ),
        "steps": [
            ("Email 1", "Acknowledge the introduction", "Mention the partner clearly in the opening line, explain briefly why they suggested connecting, and keep the tone helpful rather than salesy."),
            ("Email 2", "Deliver tailored value", "Share a practical insight, checklist, or member benefit chosen specifically for that partner's audience so the introduction feels worthwhile."),
            ("Email 3", "Share proof from the same community", "Show how similar organisations within that partner's sector or network solved a shared challenge and saved time."),
            ("Email 4", "Wrap up respectfully", "Offer one easy option to book a brief introductory chat or read more, and close out politely if the timing is not right."),
        ],
    },
    {
        "num": "FLOW 3 OF 5",
        "title": "Demo & Preview Follow-Up",
        "situation": (
            "The recipient has already seen a walkthrough of your product or service, or asked about "
            "pricing. They are often comparing options, checking budgets, or consulting colleagues."
        ),
        "aim": (
            "Keep momentum calm and steady after a meeting, giving the recipient clear, shareable "
            "information so they can decide with confidence."
        ),
        "steps": [
            ("Email 1", "Send a warm recap", "Summarise the main priority they mentioned and leave one clear link that is easy to forward internally to colleagues."),
            ("Email 2", "Spotlight one key time-saver", "Focus on a single weekly benefit that stood out during your conversation, rather than listing every feature again."),
            ("Email 3", "Show what getting started looks like", "Describe what the first month typically looks like for a similar team so moving ahead feels safe and predictable."),
            ("Email 4", "Reassure on setup and support", "Explain how smoothly onboarding works and how your team supports them without disrupting day-to-day operations."),
            ("Email 5", "Invite a clear decision", "Ask one simple, polite question so they can either move ahead or let you know if their timing has shifted."),
        ],
    },
    {
        "num": "FLOW 4 OF 5",
        "title": "Quiet Prospect Re-Engagement",
        "situation": (
            "Someone enquired months ago and then went quiet. Usually they were simply busy or the "
            "timing was wrong; now fresh deadlines, growth, or regulatory updates may have brought "
            "the topic back."
        ),
        "aim": (
            "Reopen an older conversation lightly, with zero guilt or repetition, giving them a "
            "fresh, genuine reason to take another look."
        ),
        "steps": [
            ("Email 1", "Send a friendly check-in", "Acknowledge that time has passed without guilt-tripping, and ask lightly whether the topic is back on their radar."),
            ("Email 2", "Share a timely change", "Lead with a genuine shift in legislation, deadlines, or sector standards that gives them a real reason to care now."),
            ("Email 3", "Draw a simple contrast", "Briefly compare the frustration of manual chasing with the calm of having one current, dependable system."),
            ("Email 4", "Close politely", "Let them know you will stop following up, leave one helpful link for later, and finish on a respectful note."),
        ],
    },
]

ONE_SHOT_EXAMPLES = [
    (
        "A timely deadline or rule change",
        "Reminder: updated payroll reporting rules take effect next month",
        "With the new HMRC reporting changes taking effect in April, many practices are double-checking their client templates this week. We have put together a short, practical checklist covering what has changed and what stays the same: www.example.co.uk/payroll",
    ),
    (
        "An event or briefing invitation",
        "Short online briefing next Thursday: preparing for a CQC inspection",
        "Next Thursday at 11:00, our compliance advisers are hosting a 25-minute briefing on the three policy gaps inspectors flag most often, with time for questions at the end. Reserve a free place here: www.example.co.uk/briefing",
    ),
    (
        "A practical update for existing contacts",
        "Updated 2026 employment contract templates are now ready",
        "We have refreshed all standard employment contracts and staff handbook policies inside your account to reflect this year's statutory pay and leave updates. You can review and download the latest versions directly here: www.example.co.uk/hr",
    ),
]

EMAIL_TYPES = [
    {
        "num": "EMAIL TYPE 1 OF 5",
        "short": "AIDA",
        "full_name": "Attention · Interest · Desire · Action",
        "headline": "AIDA: Introducing Something New",
        "stages_chain": "Attention → Interest → Desire → Action",
        "matrix_when": "The reader does not know you yet and needs clear context first.",
        "why_it_works": (
            "When an email arrives from an unfamiliar name, a busy reader decides within seconds whether "
            "to keep reading. AIDA follows the natural order in which a person warms up to a new idea: "
            "first you catch their eye with a relevant observation, then you explain why it matters today, "
            "then you show the practical payoff, and only at the end do you suggest one small next step."
        ),
        "best_for": "First-time outreach, introducing a new service, or writing to people unfamiliar with your offer.",
        "stages": [
            ("1. Attention", "about 1 sentence", "Open with a crisp fact, number, or thoughtful question that earns the next five seconds of reading."),
            ("2. Interest", "about 2 sentences", "Connect that opening line to a timely shift, deadline, or familiar pressure they recognise."),
            ("3. Desire", "about 2 sentences", "Show what improves once your offer is in place, such as time saved, lower risk, or genuine peace of mind."),
            ("4. Action", "about 1 sentence", "Close with one clear, low-pressure link or invitation so they know exactly what to do next."),
        ],
        "example_subject": "Faster answers on tax legislation ahead of tax return season",
        "example_parts": [
            ("Attention", "Accountancy teams spend an average of seven hours every week hunting through HMRC manuals and scattered legislation notes."),
            ("Interest", "With tax legislation, HMRC scrutiny, and reporting standards evolving rapidly, practices cannot afford to rely on memory or static notes. Clients expect fast, defensible answers every time."),
            ("Desire", "Practices using Tax & Audit Hub from Acme Advisory cut technical research time by up to half, turning complex questions on tax legislation and client advisory into clear, defensible client advice in minutes."),
            ("Action", "See how Tax & Audit Hub supports practices and book a brief 10-minute demo here: www.example.co.uk/tax-hub"),
        ],
        "note": "Keep the Interest section focused on the reader's day rather than your company's history.",
    },
    {
        "num": "EMAIL TYPE 2 OF 5",
        "short": "PAS",
        "full_name": "Problem · Agitate · Solution",
        "headline": "PAS: Addressing an Urgent Problem",
        "stages_chain": "Problem → Agitate → Solution",
        "matrix_when": "The reader already feels a daily bottleneck, delay, or compliance risk.",
        "why_it_works": (
            "People pay far closer attention to a frustration they already feel than to a general list "
            "of features. PAS starts by naming that exact headache so the reader nods straight away. "
            "Next, it calmly spells out what leaving it unfixed is costing them in time, stress, or risk, "
            "without exaggeration, before offering a straightforward way out."
        ),
        "best_for": "Readers facing a familiar bottleneck, regulatory burden, or recurring frustration.",
        "stages": [
            ("1. Problem", "1 to 2 sentences", "State the exact friction or compliance risk in your opening sentence so the reader immediately recognises it."),
            ("2. Agitate", "about 2 sentences", "Show calmly what happens if nothing changes, such as wasted evenings, stress, or cost, without sounding dramatic."),
            ("3. Solution", "about 2 sentences", "Present your service as the practical, uncomplicated fix and close with one clear next step."),
        ],
        "example_subject": "Taking the stress out of care policies and audits",
        "example_parts": [
            ("Problem", "Out-of-date care policies or incomplete self-audits can hold back your CQC or regulator rating, even when your frontline care is outstanding."),
            ("Agitate", "Instead of going home proud after a shift supporting residents, registered managers end up spending evenings and weekends catching up on policy folders and worrying about unannounced inspections."),
            ("Solution", "Care Compliance Hub by Acme Advisory puts hundreds of up-to-date model care policies, regulator self-audits, and training tools in one easy hub. Explore it here: www.example.co.uk/care"),
        ],
        "note": "Keep the Agitate step calm and accurate. Exaggeration puts sensible readers off.",
    },
    {
        "num": "EMAIL TYPE 3 OF 5",
        "short": "BAB",
        "full_name": "Before · After · Bridge",
        "headline": "BAB: Showing a Better Way",
        "stages_chain": "Before → After → Bridge",
        "matrix_when": "The reader puts up with a clunky routine and needs to picture a calmer way.",
        "why_it_works": (
            "Many teams do not see their current process as a crisis; it is simply 'the way we have "
            "always done it'. BAB holds up a fair, friendly mirror to today's routine, then invites the "
            "reader to picture how smooth work could feel tomorrow. Once they like that calmer 'after' "
            "scene, your service arrives naturally as the simple bridge between the two."
        ),
        "best_for": "Encouraging upgrades, replacing manual workarounds, and helping readers picture a calmer workday.",
        "stages": [
            ("1. Before", "1 to 2 sentences", "Describe their current routine plainly and fairly so they feel understood rather than criticised."),
            ("2. After", "1 to 2 sentences", "Paint a concrete picture of how smooth the task feels once solved. Hold off mentioning your offer until the next step."),
            ("3. Bridge", "about 2 sentences", "Introduce your service as the simple bridge from Before to After, followed by one clear link."),
        ],
        "example_subject": "From outdated Word templates to compliant HR policies",
        "example_parts": [
            ("Before", "Right now, handling a routine HR query often means searching old drives, tweaking dated Word letters, and checking several websites for employment law updates."),
            ("After", "Imagine opening one clean platform where every contract, policy template, letter, and employment law update is already current and ready to download in seconds."),
            ("Bridge", "HR Policy Toolkit from Northstar People puts thousands of up-to-date templates, daily employment law updates, and practical toolkits in one simple hub. Explore it here: www.example.co.uk/hr"),
        ],
        "note": "Save your product name for the Bridge so the reader can picture the improved routine first.",
    },
    {
        "num": "EMAIL TYPE 4 OF 5",
        "short": "FAB",
        "full_name": "Features · Advantages · Benefits",
        "headline": "FAB: Announcing an Update",
        "stages_chain": "Feature → Advantage → Benefit",
        "matrix_when": "You are sharing a new tool, enhancement, or product update.",
        "why_it_works": (
            "When announcing something new, it is tempting to describe what was built and stop there. "
            "Readers, however, quietly ask, 'What does that mean for my day?' FAB answers that question "
            "in three steps: what has been added (Feature), why it beats the old way (Advantage), and "
            "the practical relief it brings (Benefit)."
        ),
        "best_for": "Product updates, new tools, portal enhancements, and announcements to existing customers.",
        "stages": [
            ("1. Feature", "about 1 sentence", "State the new tool, service, or improvement factually and concisely in plain English."),
            ("2. Advantage", "1 to 2 sentences", "Explain how it works better than the old approach or manual workaround, such as saving time or reducing errors."),
            ("3. Benefit", "about 2 sentences", "Translate that improvement into an everyday outcome, such as peace of mind, saved hours, or lower risk, and close with one link."),
        ],
        "example_subject": "New CQC mock-inspection checklist inside Care Compliance Hub",
        "example_parts": [
            ("Feature", "We have added a new CQC mock-inspection checklist tool directly inside your Care Compliance Hub dashboard."),
            ("Advantage", "Instead of cross-referencing guidance across multiple spreadsheets, the tool flags missing documentation automatically before an inspector arrives."),
            ("Benefit", "You walk into your next inspection knowing your paperwork is compliant and up to date. Explore the new tool here: www.example.co.uk/care"),
        ],
        "note": "Never stop at the Feature. Always spell out what it changes in the reader's day.",
    },
    {
        "num": "EMAIL TYPE 5 OF 5",
        "short": "4 Ps",
        "full_name": "Picture · Promise · Prove · Push",
        "headline": "The 4 Ps: Reassuring a Cautious Buyer",
        "stages_chain": "Picture → Promise → Prove → Push",
        "matrix_when": "The reader is cautious or senior and wants solid proof before acting.",
        "why_it_works": (
            "Senior managers and careful buyers hear bold claims every day and rightly treat them with "
            "scepticism. The 4 Ps earns trust step by step: first paint a vivid outcome they care about, "
            "then make a clear commitment, then back it up straight away with real numbers or peer "
            "evidence, and close with a light nudge."
        ),
        "best_for": "Cautious decision-makers, leadership outreach, advisory services, and higher-value purchases.",
        "stages": [
            ("1. Picture", "about 1 sentence", "Create a relatable snapshot of a situation or outcome the reader genuinely cares about."),
            ("2. Promise", "about 1 sentence", "Make a clear, specific commitment about how your service delivers that outcome."),
            ("3. Prove", "1 to 2 sentences", "Remove doubt with real numbers, years of expertise, client outcomes, or recognised credentials."),
            ("4. Push", "about 1 sentence", "Give one straightforward, low-friction next step so they can verify the promise themselves."),
        ],
        "example_subject": "Specialist compliance backing whenever a staffing issue arises",
        "example_parts": [
            ("Picture", "Imagine handling a complex staffing issue or sudden regulatory change with an experienced specialist reviewing your exact paperwork within minutes."),
            ("Promise", "With HR & Employment Support from Northstar People, your team gets unlimited access to qualified advisers and legally vetted templates whenever an issue arises."),
            ("Prove", "Over 10,000 UK organisations rely on Northstar People every year to stay compliant, cutting external consultancy costs while keeping policies aligned with current legislation."),
            ("Push", "See how HR & Employment Support fits your team's workflow: www.example.co.uk/hr"),
        ],
        "note": None,
    },
]


# ---------------------------------------------------------------------------
# Shared Print-Clean Page Chrome (Pure White, Quiet Folio Only)
# ---------------------------------------------------------------------------
def draw_white_page(cr, page_num: int, running_title: str = None):
    fill_rect(cr, 0, 0, PAGE_W, PAGE_H, INK["white"])

    if running_title:
        draw_text(
            cr,
            MARGIN_X,
            38.0,
            label_caps(running_title.upper()),
            font=f"{SANS} Medium 7.0",
            color=INK["muted"],
            line_gap=0.0,
        )

    if page_num > 1:
        draw_text(
            cr,
            MARGIN_X,
            FOOTER_Y,
            "Liam Victor Delahunty",
            font=f"{SERIF} 8.4",
            color=INK["muted"],
            line_gap=0.0,
        )
        draw_text(
            cr,
            MARGIN_X,
            FOOTER_Y,
            str(page_num),
            font=f"{SERIF} 8.4",
            color=INK["muted"],
            width=CONTENT_W,
            align=PANGO_ALIGN_CENTER,
            line_gap=0.0,
        )
        draw_text(
            cr,
            MARGIN_X,
            FOOTER_Y,
            "December 2026",
            font=f"{SERIF} 8.4",
            color=INK["muted"],
            width=CONTENT_W,
            align=PANGO_ALIGN_RIGHT,
            line_gap=0.0,
        )


# ---------------------------------------------------------------------------
# Page 1: Serene Title Page & Upfront Contents (Index)
# ---------------------------------------------------------------------------
def draw_page_1(cr):
    draw_white_page(cr, page_num=1, running_title=None)

    y = 94.0

    _, th = draw_text(
        cr,
        MARGIN_X,
        y,
        "<b>Email Flows &amp; Types</b>",
        font=f"{SERIF} SemiBold 30.0",
        color=INK["black"],
        width=CONTENT_W,
        line_gap=3.0,
    )
    y += th + 18.0

    subtitle = (
        "<i>A straightforward introduction to planning business email conversations: "
        "why a short sequence of messages often works better than a single pitch, "
        "when a one-shot email is enough, and how five classic structures make every email clearer.</i>"
    )
    _, sh = draw_text(
        cr,
        MARGIN_X,
        y,
        subtitle,
        font=f"{SERIF} 10.8",
        color=INK["secondary"],
        width=CONTENT_W - 14.0,
        line_gap=4.6,
    )
    y += sh + 20.0

    # Author byline
    _, b1_h = draw_text(
        cr,
        MARGIN_X,
        y,
        "<b>Liam Victor Delahunty</b>",
        font=f"{SERIF} SemiBold 9.6",
        color=INK["black"],
        line_gap=0.0,
    )
    y += b1_h + 3.0
    _, b2_h = draw_text(
        cr,
        MARGIN_X,
        y,
        "Head of Content &amp; SEO, Croner Limited",
        font=f"{SERIF} 9.0",
        color=INK["muted"],
        line_gap=0.0,
    )
    y += b2_h + 28.0

    draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["black"], line_w=0.8)
    y += 30.0

    # Contents / Index
    draw_text(
        cr,
        MARGIN_X,
        y,
        label_caps("CONTENTS", bold=True),
        font=f"{SANS} SemiBold 8.0",
        color=INK["black"],
        line_gap=0.0,
    )
    y += 24.0

    sections = [
        (
            "Introduction",
            [
                ("Why one email is rarely enough", "2"),
                ("Four simple principles", "3"),
            ],
        ),
        (
            "Part I  ·  Example Email Flows",
            [
                ("1.  New Enquiry & Download", "4"),
                ("2.  Partner Introduction", "5"),
                ("3.  Demo & Preview Follow-Up", "6"),
                ("4.  Quiet Prospect Re-Engagement", "7"),
                ("5.  The One-Shot Email (single send)", "8"),
            ],
        ),
        (
            "Part II  ·  The Five Email Types",
            [
                ("Choosing the right structure", "9"),
                ("1.  AIDA: Introducing something new", "10"),
                ("2.  PAS: Addressing an urgent problem", "11"),
                ("3.  BAB: Showing a better way", "12"),
                ("4.  FAB: Announcing an update", "13"),
                ("5.  The 4 Ps: Reassuring a cautious buyer", "14"),
            ],
        ),
    ]

    for s_idx, (sec_heading, items) in enumerate(sections):
        draw_text(
            cr,
            MARGIN_X,
            y,
            f"<b>{esc(sec_heading)}</b>",
            font=f"{SERIF} SemiBold 10.0",
            color=INK["black"],
            line_gap=0.0,
        )
        y += 19.0

        for label, pg in items:
            draw_text(
                cr,
                MARGIN_X + 16.0,
                y,
                esc(label),
                font=f"{SERIF} 9.6",
                color=INK["secondary"],
                line_gap=0.0,
            )
            draw_text(
                cr,
                MARGIN_X,
                y,
                esc(pg),
                font=f"{SERIF} 9.6",
                color=INK["muted"],
                width=CONTENT_W,
                align=PANGO_ALIGN_RIGHT,
                line_gap=0.0,
            )
            y += 18.0

        if s_idx < len(sections) - 1:
            y += 13.0

    return y


# ---------------------------------------------------------------------------
# Page 2: Introduction Essay
# ---------------------------------------------------------------------------
def draw_page_2(cr):
    draw_white_page(cr, page_num=2, running_title=None)

    y = TOP_START_Y
    draw_text(cr, MARGIN_X, y, label_caps("INTRODUCTION"),
              font=f"{SANS} Medium 7.4", color=INK["muted"], line_gap=0.0)
    y += 18.0
    _, hh = draw_text(cr, MARGIN_X, y, "<b>Why one email is rarely enough</b>",
                      font=f"{SERIF} SemiBold 21.5", color=INK["black"], width=CONTENT_W, line_gap=3.0)
    y += hh + 24.0

    paragraphs = [
        (
            "Imagine meeting someone for the first time at a local business event. You would not "
            "shake their hand and immediately ask them to sign a contract. You would introduce "
            "yourself, ask about their work, share something genuinely helpful, and only suggest "
            "a proper meeting once they felt comfortable."
        ),
        (
            "Business email works in the same way. Most people opening their inbox are busy or "
            "simply not ready to decide on the spot. Sending a single, crowded sales pitch asks a "
            "stranger to trust you within thirty seconds, so most delete it."
        ),
        (
            "An <b>email flow</b> solves this gently. Rather than saying everything at once, you "
            "plan a short sequence of messages spaced calmly over time (for instance, five short "
            "emails spread across twenty working days, though the exact pace always depends on your "
            "audience). Each message has one modest job so familiarity builds naturally before you ask "
            "for a call. When a single standalone message is all that is needed, a simple "
            "<i>one-shot</i> email does the job cleanly (see page\u00a08)."
        ),
    ]

    for p in paragraphs:
        _, ph = draw_text(cr, MARGIN_X, y, p, font=f"{SERIF} 10.2", color=INK["body"], width=CONTENT_W, line_gap=4.6)
        y += ph + 15.0

    # Quiet editorial pull quote
    y += 8.0
    q_top = y
    quote = (
        "<i>“A good email flow feels less like a sales campaign and more like a thoughtful "
        "conversation unfolding at a comfortable pace.”</i>"
    )
    _, qh = draw_text(cr, MARGIN_X + 22.0, y, quote, font=f"{SERIF} 11.6", color=INK["black"],
                      width=CONTENT_W - 36.0, line_gap=5.0)
    draw_vline(cr, MARGIN_X + 5.0, q_top + 2.0, q_top + qh - 2.0, color=INK["black"], line_w=1.0)
    y += qh + 26.0

    # Two simple building blocks
    _, sh = draw_text(cr, MARGIN_X, y, "<b>Two simple building blocks</b>",
                      font=f"{SERIF} SemiBold 13.0", color=INK["black"], width=CONTENT_W, line_gap=2.0)
    y += sh + 12.0

    block1 = (
        "<b>An email flow</b> is the overall conversation: how many emails you send, the order "
        "they follow, and what each step is there to achieve."
    )
    _, h1 = draw_text(cr, MARGIN_X, y, block1, font=f"{SERIF} 10.0", color=INK["body"], width=CONTENT_W, line_gap=4.4)
    y += h1 + 11.0

    block2 = (
        "<b>An email type</b> is the shape of a single email inside that sequence: a simple "
        "three- or four-part outline that keeps one message clear, persuasive, and easy to read."
    )
    _, h2 = draw_text(cr, MARGIN_X, y, block2, font=f"{SERIF} 10.0", color=INK["body"], width=CONTENT_W, line_gap=4.4)
    y += h2 + 20.0

    adapt_note = (
        "<i>A note on using this guide: Every flow and email in the following pages is an illustrative "
        "example rather than a rigid script. Always adapt the number of emails, the spacing, and the "
        "wording to fit your own audience and purpose.</i>"
    )
    _, ah = draw_text(cr, MARGIN_X, y, adapt_note, font=f"{SERIF} 9.4", color=INK["secondary"], width=CONTENT_W, line_gap=4.0)
    y += ah

    return y


# ---------------------------------------------------------------------------
# Page 3: Four Simple Principles
# ---------------------------------------------------------------------------
def draw_page_3(cr):
    draw_white_page(cr, page_num=3, running_title="Introduction")

    y = TOP_START_Y
    draw_text(cr, MARGIN_X, y, label_caps("PRINCIPLES"),
              font=f"{SANS} Medium 7.4", color=INK["muted"], line_gap=0.0)
    y += 18.0
    _, hh = draw_text(cr, MARGIN_X, y, "<b>Four simple principles</b>",
                      font=f"{SERIF} SemiBold 21.5", color=INK["black"], width=CONTENT_W, line_gap=3.0)
    y += hh + 12.0
    _, sh = draw_text(
        cr,
        MARGIN_X,
        y,
        "<i>Every thoughtful email flow, whether long or short, rests on the same four habits.</i>",
        font=f"{SERIF} 10.2",
        color=INK["secondary"],
        width=CONTENT_W,
        line_gap=4.4,
    )
    y += sh + 34.0

    num_w = 42.0
    body_w = CONTENT_W - num_w

    for num, title, desc in PRINCIPLES:
        draw_text(cr, MARGIN_X, y - 1.0, esc(num), font=f"{SERIF} 14.0", color=INK["muted"], line_gap=0.0)
        _, th = draw_text(cr, MARGIN_X + num_w, y, f"<b>{esc(title)}</b>",
                          font=f"{SERIF} SemiBold 11.4", color=INK["black"], width=body_w, line_gap=2.2)
        _, dh = draw_text(cr, MARGIN_X + num_w, y + th + 6.0, esc(desc),
                          font=f"{SERIF} 10.0", color=INK["body"], width=body_w, line_gap=4.4)
        y += th + 6.0 + dh + 26.0

    y += 10.0
    draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["rule_faint"], line_w=0.6)
    y += 22.0

    draw_text(cr, MARGIN_X, y, label_caps("ONE PRACTICAL RULE"),
              font=f"{SANS} Medium 7.2", color=INK["muted"], line_gap=0.0)
    y += 14.0
    note = (
        "Always pause a sequence the moment someone replies. A planned flow exists only to start "
        "a genuine conversation; once the other person writes back, step in and answer personally."
    )
    _, nh = draw_text(cr, MARGIN_X, y, f"<i>{esc(note)}</i>", font=f"{SERIF} 10.0",
                      color=INK["secondary"], width=CONTENT_W, line_gap=4.5)
    y += nh

    return y


# ---------------------------------------------------------------------------
# Pages 4 to 7: Part I, One Dedicated Page per Multi-Email Flow
# ---------------------------------------------------------------------------
def draw_flow_page(cr, page_num: int, flow: dict):
    draw_white_page(cr, page_num=page_num, running_title="Part I  ·  Example Email Flows")

    y = TOP_START_Y
    draw_text(cr, MARGIN_X, y, label_caps(flow["num"]),
              font=f"{SANS} Medium 7.2", color=INK["muted"], line_gap=0.0)
    y += 18.0

    _, hh = draw_text(cr, MARGIN_X, y, f"<b>{esc(flow['title'])}</b>",
                      font=f"{SERIF} SemiBold 21.5", color=INK["black"], width=CONTENT_W, line_gap=3.0)
    y += hh + 14.0

    _, sit_h = draw_text(cr, MARGIN_X, y, f"<i>{esc(flow['situation'])}</i>",
                         font=f"{SERIF} 10.2", color=INK["secondary"], width=CONTENT_W, line_gap=4.4)
    y += sit_h + 16.0

    aim_markup = f"<b>What it aims to achieve.</b>  {esc(flow['aim'])}"
    _, aim_h = draw_text(cr, MARGIN_X, y, aim_markup, font=f"{SERIF} 10.0", color=INK["body"],
                         width=CONTENT_W, line_gap=4.4)
    y += aim_h + 24.0

    draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["rule"], line_w=0.6)
    y += 22.0

    draw_text(cr, MARGIN_X, y, "<b>Example sequence:</b>",
              font=f"{SANS} SemiBold 8.5", color=INK["black"], line_gap=0.0)
    y += 22.0

    lbl_w = 62.0
    step_w = CONTENT_W - lbl_w
    step_gap = 18.5 if len(flow["steps"]) == 5 else 24.0

    for email_lbl, step_name, step_goal in flow["steps"]:
        draw_text(cr, MARGIN_X, y + 1.5, esc(email_lbl),
                  font=f"{SANS} Medium 8.2", color=INK["muted"], line_gap=0.0)
        _, nh = draw_text(cr, MARGIN_X + lbl_w, y, f"<b>{esc(step_name)}</b>",
                          font=f"{SERIF} SemiBold 10.6", color=INK["black"], width=step_w, line_gap=2.0)
        _, gh = draw_text(cr, MARGIN_X + lbl_w, y + nh + 4.0, esc(step_goal),
                          font=f"{SERIF} 9.8", color=INK["body"], width=step_w, line_gap=4.1)
        y += nh + 4.0 + gh + step_gap

    y = y - step_gap + 22.0
    adapt = (
        "<i>Example only: adjust the number of emails, spacing, and emphasis to suit your own "
        "audience and purpose.</i>"
    )
    _, ah = draw_text(cr, MARGIN_X, y, adapt, font=f"{SERIF} 9.0", color=INK["muted"], width=CONTENT_W, line_gap=3.6)
    return y + ah


# ---------------------------------------------------------------------------
# Page 8: Part I, Flow 5: The One-Shot Email
# ---------------------------------------------------------------------------
def draw_one_shot_page(cr, page_num: int):
    draw_white_page(cr, page_num=page_num, running_title="Part I  ·  Example Email Flows")

    y = TOP_START_Y - 4.0
    draw_text(cr, MARGIN_X, y, label_caps("FLOW 5 OF 5  ·  SINGLE STANDALONE EMAIL"),
              font=f"{SANS} Medium 7.2", color=INK["muted"], line_gap=0.0)
    y += 17.0

    _, hh = draw_text(cr, MARGIN_X, y, "<b>The One-Shot Email</b>",
                      font=f"{SERIF} SemiBold 21.5", color=INK["black"], width=CONTENT_W, line_gap=3.0)
    y += hh + 12.0

    standfirst = (
        "Sometimes a multi-email sequence is neither necessary nor welcome. When you only plan to "
        "send a single message, such as a deadline reminder, an event invitation, or a timely update, "
        "the email must stand completely on its own."
    )
    _, sh = draw_text(cr, MARGIN_X, y, f"<i>{esc(standfirst)}</i>",
                      font=f"{SERIF} 10.0", color=INK["secondary"], width=CONTENT_W, line_gap=4.2)
    y += sh + 14.0

    how = (
        "<b>What makes a one-shot work.</b>  Because there is no second email to add context later, "
        "lead immediately with why the message matters today, keep it brief enough to read in ten "
        "seconds, and give one obvious next step."
    )
    _, hwh = draw_text(cr, MARGIN_X, y, how, font=f"{SERIF} 9.8", color=INK["body"], width=CONTENT_W, line_gap=4.1)
    y += hwh + 20.0

    draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["rule"], line_w=0.6)
    y += 18.0

    draw_text(cr, MARGIN_X, y, "<b>Examples of content that works as a one-shot:</b>",
              font=f"{SANS} SemiBold 8.5", color=INK["black"], line_gap=0.0)
    y += 22.0

    ex_x = MARGIN_X + 14.0
    ex_w = CONTENT_W - 14.0

    for idx, (kind, subject, body) in enumerate(ONE_SHOT_EXAMPLES, start=1):
        draw_text(cr, MARGIN_X, y, f"<b>{idx}.  {esc(kind)}</b>",
                  font=f"{SERIF} SemiBold 10.0", color=INK["black"], line_gap=0.0)
        y += 16.5

        block_top = y
        _, sub_h = draw_text(
            cr,
            ex_x,
            y,
            f"<span color='{INK['muted']}'>Subject:</span>  <b>{esc(subject)}</b>",
            font=f"{SERIF} 9.5",
            color=INK["black"],
            width=ex_w,
            line_gap=2.8,
        )
        y += sub_h + 6.0

        _, bod_h = draw_text(cr, ex_x, y, esc(body), font=f"{SERIF} 9.4", color=INK["body"],
                             width=ex_w, line_gap=3.8)
        block_bottom = y + bod_h
        draw_vline(cr, MARGIN_X + 2.0, block_top + 1.0, block_bottom - 1.0, color=INK["rule"], line_w=0.85)

        y = block_bottom + 20.0

    adapt = (
        "<i>These examples are starting points only. Tailor the detail, tone, and call to action "
        "to match your own audience and message.</i>"
    )
    _, ah = draw_text(cr, MARGIN_X, y, adapt, font=f"{SERIF} 9.0", color=INK["muted"], width=CONTENT_W, line_gap=3.5)
    return y + ah


# ---------------------------------------------------------------------------
# Page 9: Part II, Choosing an Email Type (The One Clean Overview Table)
# ---------------------------------------------------------------------------
def draw_page_9(cr):
    draw_white_page(cr, page_num=9, running_title=None)

    y = TOP_START_Y
    draw_text(cr, MARGIN_X, y, label_caps("PART II  ·  THE FIVE EMAIL TYPES"),
              font=f"{SANS} Medium 7.4", color=INK["muted"], line_gap=0.0)
    y += 18.0
    _, hh = draw_text(cr, MARGIN_X, y, "<b>Choosing the right structure</b>",
                      font=f"{SERIF} SemiBold 21.5", color=INK["black"], width=CONTENT_W, line_gap=3.0)
    y += hh + 12.0

    intro = (
        "Staring at a blank screen makes most people write emails that are either too long or too vague. "
        "For decades, writers have used five simple shapes to keep a message brief, logical, and "
        "respectful of the reader's time."
    )
    _, ih = draw_text(cr, MARGIN_X, y, f"<i>{esc(intro)}</i>", font=f"{SERIF} 10.2",
                      color=INK["secondary"], width=CONTENT_W, line_gap=4.4)
    y += ih + 26.0

    # The single restrained summary table in the guide
    c1_w = 48.0
    c2_w = 178.0
    c4_w = 32.0
    x1 = MARGIN_X
    x2 = x1 + c1_w + 10.0
    x3 = x2 + c2_w + 12.0
    x4 = PAGE_W - MARGIN_X - c4_w
    c3_w = x4 - x3 - 8.0

    draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["black"], line_w=0.8)
    y += 7.0
    draw_text(cr, x1, y, label_caps("TYPE"), font=f"{SANS} Medium 7.0", color=INK["muted"], line_gap=0.0)
    draw_text(cr, x2, y, label_caps("STAGES"), font=f"{SANS} Medium 7.0", color=INK["muted"], line_gap=0.0)
    draw_text(cr, x3, y, label_caps("BEST USED WHEN"), font=f"{SANS} Medium 7.0", color=INK["muted"], line_gap=0.0)
    draw_text(cr, x4, y, label_caps("PAGE"), font=f"{SANS} Medium 7.0", color=INK["muted"], width=c4_w, align=PANGO_ALIGN_RIGHT, line_gap=0.0)
    y += 14.0
    draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["rule"], line_w=0.55)

    for idx, et in enumerate(EMAIL_TYPES):
        y += 10.0
        _, h_st, _ = measure_text(cr, esc(et["stages_chain"]), font=f"{SERIF} 8.8", width=c2_w, line_gap=2.2)
        _, h_wh, _ = measure_text(cr, esc(et["matrix_when"]), font=f"{SERIF} 8.9", width=c3_w, line_gap=2.8)
        row_h = max(h_st, h_wh, 16.0)

        draw_text(cr, x1, y, f"<b>{esc(et['short'])}</b>", font=f"{SERIF} SemiBold 10.0", color=INK["black"], line_gap=0.0)
        draw_text(cr, x2, y + 0.5, esc(et["stages_chain"]), font=f"{SERIF} 8.8", color=INK["secondary"], width=c2_w, line_gap=2.2)
        draw_text(cr, x3, y + 0.5, esc(et["matrix_when"]), font=f"{SERIF} 8.9", color=INK["body"], width=c3_w, line_gap=2.8)
        draw_text(cr, x4, y + 0.5, str(10 + idx), font=f"{SERIF} 9.0", color=INK["muted"], width=c4_w, align=PANGO_ALIGN_RIGHT, line_gap=0.0)

        y += row_h + 10.0
        if idx < len(EMAIL_TYPES) - 1:
            draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["rule_faint"], line_w=0.5)
        else:
            draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["black"], line_w=0.8)

    y += 30.0

    _, sh = draw_text(cr, MARGIN_X, y, "<b>How flows and email types work together</b>",
                      font=f"{SERIF} SemiBold 12.6", color=INK["black"], width=CONTENT_W, line_gap=2.0)
    y += sh + 10.0

    p1 = (
        "A single email flow naturally mixes different email types from one message to the next, "
        "and any of these five structures also works well on its own as a one-shot email. For example, "
        "after someone downloads a guide, Email 1 is a simple welcome, Email 2 might use <b>PAS</b> to "
        "name a familiar headache, Email 3 could use <b>BAB</b> to show a calmer way of working, and "
        "Email 4 might use the <b>4 Ps</b> to share peer proof."
    )
    _, p1h = draw_text(cr, MARGIN_X, y, p1, font=f"{SERIF} 9.9", color=INK["body"], width=CONTENT_W, line_gap=4.3)
    y += p1h + 15.0

    p2 = (
        "Whichever structure you choose, three quiet habits help every message land well: "
        "<b>keep it brief</b> (roughly 100 to 150 words so it reads cleanly on a phone), "
        "<b>write as you speak</b> (read your draft aloud once before sending), and "
        "<b>ask for only one thing</b> so the reader is never left choosing between competing links."
    )
    _, p2h = draw_text(cr, MARGIN_X, y, p2, font=f"{SERIF} 9.9", color=INK["body"], width=CONTENT_W, line_gap=4.3)
    y += p2h

    return y


# ---------------------------------------------------------------------------
# Pages 10 to 14: Part II, One Serene Page per Email Type
# Unified two-column axis for both Structure and Example!
# ---------------------------------------------------------------------------
def draw_email_type_page(cr, page_num: int, et: dict, include_colophon: bool = False):
    draw_white_page(cr, page_num=page_num, running_title="Part II  ·  The Five Email Types")

    is_four = len(et["stages"]) == 4
    y = TOP_START_Y - (8.0 if (is_four and include_colophon) else 4.0)

    draw_text(cr, MARGIN_X, y, label_caps(et["num"]),
              font=f"{SANS} Medium 7.2", color=INK["muted"], line_gap=0.0)
    y += 15.0

    _, hh = draw_text(cr, MARGIN_X, y, f"<b>{esc(et['headline'])}</b>",
                      font=f"{SERIF} SemiBold 19.5", color=INK["black"], width=CONTENT_W, line_gap=2.5)
    y += hh + 4.5

    _, sub_h = draw_text(cr, MARGIN_X, y, f"<i>{esc(et['full_name'])}</i>",
                         font=f"{SERIF} 10.0", color=INK["muted"], width=CONTENT_W, line_gap=2.0)
    y += sub_h + 15.0

    _, why_h = draw_text(cr, MARGIN_X, y, esc(et["why_it_works"]),
                         font=f"{SERIF} 9.6", color=INK["body"], width=CONTENT_W, line_gap=3.9)
    y += why_h + 8.0

    _, bf_h = draw_text(cr, MARGIN_X, y, f"<b>Best used for:</b>  {esc(et['best_for'])}",
                        font=f"{SERIF} 9.4", color=INK["secondary"], width=CONTENT_W, line_gap=3.6)
    y += bf_h + (14.0 if is_four else 18.0)

    draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["rule_faint"], line_w=0.6)
    y += (14.0 if is_four else 18.0)

    # Shared two-column alignment axis for both Structure and Example
    ind_x = MARGIN_X + 16.0
    lbl_col_w = 88.0
    body_x = ind_x + lbl_col_w + 14.0
    body_w = PAGE_W - MARGIN_X - body_x

    # 1. Structure (two-column layout matching the Example below)
    draw_text(cr, MARGIN_X, y, "<b>Structure:</b>",
              font=f"{SANS} SemiBold 8.5", color=INK["black"], line_gap=0.0)
    y += 18.0

    struct_top = y
    step_gap = 10.0 if is_four else 13.5
    for s_title, s_len, s_desc in et["stages"]:
        _, l1_h = draw_text(cr, ind_x, y, f"<b>{esc(s_title)}</b>",
                            font=f"{SERIF} SemiBold 9.4", color=INK["black"], width=lbl_col_w, line_gap=1.6)
        _, l2_h = draw_text(cr, ind_x + 11.0, y + l1_h + 1.5, f"<i>{esc(s_len)}</i>",
                            font=f"{SERIF} 8.0", color=INK["muted"], width=lbl_col_w - 11.0, line_gap=1.5)
        _, desc_h = draw_text(cr, body_x, y, esc(s_desc),
                              font=f"{SERIF} 9.4", color=INK["body"], width=body_w, line_gap=3.6)
        row_h = max(l1_h + 1.5 + l2_h, desc_h)
        y += row_h + step_gap

    struct_bottom = y - step_gap
    draw_vline(cr, MARGIN_X + 2.0, struct_top + 1.0, struct_bottom - 1.0, color=INK["rule_faint"], line_w=0.9)

    y = struct_bottom + (16.0 if is_four else 20.0)
    draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["rule_faint"], line_w=0.6)
    y += (14.0 if is_four else 18.0)

    # 2. Example (generous gap below "Example:", no right-hand context text)
    draw_text(cr, MARGIN_X, y, "<b>Example:</b>",
              font=f"{SANS} SemiBold 8.5", color=INK["black"], line_gap=0.0)
    y += 22.0

    ex_top = y
    ex_w = PAGE_W - MARGIN_X - ind_x

    _, subj_h = draw_text(
        cr,
        ind_x,
        y,
        f"<span color='{INK['muted']}'>Subject:</span>  <b>{esc(et['example_subject'])}</b>",
        font=f"{SERIF} 9.6",
        color=INK["black"],
        width=ex_w,
        line_gap=2.8,
    )
    y += subj_h + 13.0

    para_gap = 9.0 if is_four else 12.0
    for stage_lbl, para in et["example_parts"]:
        draw_text(cr, ind_x, y + 1.0, f"<i>{esc(stage_lbl)}</i>", font=f"{SERIF} 8.4",
                  color=INK["muted"], width=lbl_col_w, line_gap=0.0)
        _, ph = draw_text(cr, body_x, y, esc(para), font=f"{SERIF} 9.3", color=INK["black"],
                          width=body_w, line_gap=3.5)
        y += ph + para_gap

    ex_bottom = y - para_gap
    draw_vline(cr, MARGIN_X + 2.0, ex_top + 1.0, ex_bottom - 1.0, color=INK["rule"], line_w=0.9)

    y = ex_bottom

    if et.get("note"):
        y += 16.0 if is_four else 22.0
        _, nh = draw_text(
            cr,
            MARGIN_X,
            y,
            f"<i>Note: {esc(et['note'])}</i>",
            font=f"{SERIF} 8.9",
            color=INK["muted"],
            width=CONTENT_W,
            line_gap=3.5,
        )
        y += nh

    if include_colophon:
        y += 18.0
        draw_hline(cr, MARGIN_X, PAGE_W - MARGIN_X, y, color=INK["rule"], line_w=0.6)
        y += 11.0
        colophon_text = (
            "Everything in this guide is intended as a starting point to adapt to your own work "
            "in any ordinary email client. If you would like a free interactive browser worksheet "
            "to practise these flows and structures, visit MailFlow at "
            "<u>liamvictor.github.io/mailflow</u>."
        )
        _, ch = draw_text(
            cr,
            MARGIN_X,
            y,
            f"<i>{colophon_text}</i>",
            font=f"{SERIF} 8.8",
            color=INK["secondary"],
            width=CONTENT_W,
            line_gap=3.5,
            link_uri=MAILFLOW_URL,
        )
        y += ch

    return y


# ---------------------------------------------------------------------------
# Render & Export
# ---------------------------------------------------------------------------
def render_page(cr, page_num: int) -> float:
    if page_num == 1:
        return draw_page_1(cr)
    elif page_num == 2:
        return draw_page_2(cr)
    elif page_num == 3:
        return draw_page_3(cr)
    elif 4 <= page_num <= 7:
        return draw_flow_page(cr, page_num, FLOWS[page_num - 4])
    elif page_num == 8:
        return draw_one_shot_page(cr, page_num)
    elif page_num == 9:
        return draw_page_9(cr)
    elif 10 <= page_num <= 14:
        return draw_email_type_page(
            cr,
            page_num=page_num,
            et=EMAIL_TYPES[page_num - 10],
            include_colophon=(page_num == 14),
        )
    return 0.0


def generate(pdf_path: str, preview_dir: str = None):
    os.makedirs(os.path.dirname(os.path.abspath(pdf_path)), exist_ok=True)

    surface = cairo.cairo_pdf_surface_create(pdf_path.encode("utf-8"), PAGE_W, PAGE_H)
    cairo.cairo_pdf_surface_set_metadata(
        surface,
        CAIRO_PDF_METADATA_TITLE,
        b"Email Flows & Types",
    )
    cairo.cairo_pdf_surface_set_metadata(
        surface,
        CAIRO_PDF_METADATA_AUTHOR,
        b"Liam Victor Delahunty, Head of Content & SEO, Croner Limited",
    )
    cairo.cairo_pdf_surface_set_metadata(
        surface,
        CAIRO_PDF_METADATA_SUBJECT,
        b"A guide to email flows (including one-shot emails) and the five classic email structures",
    )
    cr = cairo.cairo_create(surface)

    for p in range(1, TOTAL_PAGES + 1):
        end_y = render_page(cr, p)
        margin_left = SAFE_BOTTOM_Y - end_y
        status = "OK" if margin_left >= 0 else "OVERFLOW!"
        print(f"  Page {p:2d}: content ends at y={end_y:5.1f}pt (spare={margin_left:5.1f}pt) [{status}]")
        cairo.cairo_show_page(cr)

    cairo.cairo_destroy(cr)
    cairo.cairo_surface_finish(surface)
    cairo.cairo_surface_destroy(surface)
    print(f"Generated PDF: {pdf_path} ({os.path.getsize(pdf_path):,} bytes, {TOTAL_PAGES} pages)")

    if preview_dir:
        os.makedirs(preview_dir, exist_ok=True)
        for old_png in glob.glob(os.path.join(preview_dir, "page-*.png")):
            os.remove(old_png)
        scale = 2.0
        img_w = int(round(PAGE_W * scale))
        img_h = int(round(PAGE_H * scale))
        for p in range(1, TOTAL_PAGES + 1):
            img_surf = cairo.cairo_image_surface_create(CAIRO_FORMAT_ARGB32, img_w, img_h)
            icr = cairo.cairo_create(img_surf)
            cairo.cairo_scale(icr, scale, scale)
            render_page(icr, p)
            png_path = os.path.join(preview_dir, f"page-{p:02d}.png")
            cairo.cairo_surface_write_to_png(img_surf, png_path.encode("utf-8"))
            cairo.cairo_destroy(icr)
            cairo.cairo_surface_destroy(img_surf)
        print(f"Generated {TOTAL_PAGES} PNG previews in: {preview_dir}")


if __name__ == "__main__":
    out_pdf = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SCRIPT_DIR, f"email-flows-and-types-guide-{VERSION}.pdf")
    out_previews = sys.argv[2] if len(sys.argv) > 2 else None
    generate(out_pdf, out_previews)
