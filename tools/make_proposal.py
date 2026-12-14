import sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

out = sys.argv[1]
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
d = Document()
s = d.sections[0]
s.page_height, s.page_width = Cm(29.7), Cm(21.0)
s.left_margin = s.right_margin = Cm(1.6); s.top_margin = Cm(1.3); s.bottom_margin = Cm(1.2)
st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(9.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st.paragraph_format.space_after = Pt(1.5); st.paragraph_format.line_spacing = 1.0

def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcol); tcPr.append(sh)

def para(text="", bold=False, size=None, color=None, align=None, after=1.5, italic=False):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(after)
    if align: p.alignment = align
    if text:
        r = p.add_run(text); r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = color
    return p

def rich(parts, style=None, after=1):
    p = d.add_paragraph(style=style); p.paragraph_format.space_after = Pt(after)
    if style: p.paragraph_format.left_indent = Cm(0.45); p.paragraph_format.first_line_indent = Cm(-0.3)
    import re
    for t in re.split(r"(\*\*.+?\*\*)", "".join(parts)):
        if not t: continue
        b = t.startswith("**")
        r = p.add_run(t[2:-2] if b else t); r.bold = b
    return p

def bullet(text): 
    return rich([x for x in text.split("|")], style="List Bullet")

def heading(t):
    p = para(t, bold=True, size=11, color=NAVY, after=2)
    p.paragraph_format.space_before = Pt(5)
    pPr = p._p.get_or_add_pPr(); b = OxmlElement("w:pBdr"); bt = OxmlElement("w:bottom")
    for k, v in (("val", "single"), ("sz", "6"), ("space", "1"), ("color", "1F3A5F")): bt.set(qn("w:" + k), v)
    b.append(bt); pPr.append(b)

def table(rows, widths, header=True, size=9):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for j, wd in enumerate(widths): t.columns[j].width = Cm(wd)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j]); c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val); r.font.size = Pt(size)
            if header and i == 0: r.bold = True; r.font.color.rgb = RGBColor(255, 255, 255); shade(c, "1F3A5F")
            elif i % 2 == 0: shade(c, "EEF2F7")
    d.add_paragraph().paragraph_format.space_after = Pt(0)
    return t

# ---------- Title ----------
para("TECHNICAL PROPOSAL", bold=True, size=9, color=RGBColor(0x70, 0x70, 0x70), after=0)
para("Vision Inspection Software – Component & Weld Presence (Jetson Orin)", bold=True, size=15, color=NAVY, after=1)
para("To: [Client Name] – Attn. Mr. Govinda     |     From: GMS     |     Date: 14 Dec 2026     |     Rev. 1.0", size=9, after=3)

heading("1. Objective")
rich(["Automatically verify, on the robot welding fixture and right after welding, that every component and every weld required for the "
      "loaded variant is present, and give an OK / NOK result to the machine within the available 30 s, using 2 fixed cameras and an NVIDIA Jetson Orin. "
      "**Scope of GMS: inspection software only. All hardware is supplied, installed and wired by the client.**"])

heading("2. Scope of Inspection")
st_ = table([
    ["Inspection item", "Variant 1", "Variant 2", "Variant 3", "Variant 4", "Check"],
    ["Components (brackets / plates)", "4 parts", "2 parts", "1 part at X", "1 part at Y", "Present / absent at its defined location"],
    ["MIG weld at end joints", "2 + 2", "2 + 2", "2 + 2", "2 + 2", "Bead present / absent"],
    ["Spot / projection welds", "As per marked drawing (count differs per variant)", "", "", "", "Weld mark present / absent"],
], [4.2, 1.9, 1.9, 2.1, 2.1, 5.6])
m = st_.cell(3, 1).merge(st_.cell(3, 4))
for extra in m.paragraphs[1:]: extra._p.getparent().remove(extra._p)
for r_ in m.paragraphs[0].runs: r_.text = ""
rr = m.paragraphs[0].add_run("As per marked drawing (count differs per variant)"); rr.font.size = Pt(9)
rich(["**Result: **overall OK / NOK, plus which item failed, highlighted on the screen image. A component found in the wrong location "
      "(e.g. X instead of Y) is reported as missing at its required location."])

heading("3. System Setup – Hardware by Client (GMS recommended specification)")
bullet("**Cameras: **2 × 5 MP industrial GigE (PoE) cameras with fixed lenses on an overhead rod above the robot working envelope (≈1 m+ above the job), each covering ≈650 mm of the 1060 mm part (≈0.3 mm/pixel).")
bullet("**Lighting: **diffuse LED bar lights fixed to the same rod (the part surface is reflective), with protective covers against spatter and fumes.")
bullet("**Processing: **NVIDIA Jetson Orin 8 GB (Nano / NX) with NVMe SSD (≥ 256 GB) in an industrial enclosure, plus a local monitor for OK/NOK display.")
bullet("**Network: **a small industrial PoE switch connects the 2 cameras and the client's embedded I/O controller (RJ45) to the Jetson.")
bullet("**Sequence: **controller sends Start + variant code  →  images captured  →  inspection (target < 5 s)  →  OK/NOK and item-wise outputs to controller  →  images and result logged with date/time.")

heading("4. Inspection Approach")
bullet("**Variant selection: **taken from the controller input (automatic image-based identification as a cross-check).")
bullet("**Alignment: **each image is aligned to a ‘golden’ reference of the variant, so small part/fixture shifts do not cause false results.")
bullet("**Region check: **an inspection region is defined for each component and weld from the client-marked drawings. Each region is checked by "
       "(a) comparison with the reference (difference heat map) and (b) a lightweight AI classifier (OK / NOK) trained on images taken by the installed cameras.")
bullet("**Tuning: **thresholds are tuned and validated on the client's OK and NOK sample parts; one final version is delivered.")

heading("5. Deliverables")
bullet("**Software (GMS scope): **inspection application installed on the client's Jetson Orin – operator screen, OK/NOK with marked defect, image and result log, reference/teach mode for regions.")
bullet("Trained and validated inspection models for the 4 variants; I/O exchange with the embedded controller as per the client's I/O list.")
bullet("Recommended hardware specification and camera layout (for client procurement), software installation and commissioning support, trial run, validation report, and operator manual.")

heading("6. Project Plan (indicative)")
table([
    ["Phase", "Activity", "Duration"],
    ["1", "Final layout, camera/lens/lighting selection, I/O list freeze", "1 week"],
    ["2", "Hardware procurement, mounting & wiring on robot bay (by client)", "2–3 weeks*"],
    ["3", "Image collection on site with OK and deliberately NOK parts (all 4 variants)", "1–2 weeks*"],
    ["4", "Software development, model training, I/O integration", "3 weeks"],
    ["5", "Trial run on line, threshold tuning, validation & handover", "1–2 weeks"],
], [1.3, 13.2, 3.3])
para("* depends on hardware delivery and availability of sample parts. Total ≈ 8–10 weeks from PO.", italic=True, size=8.5, after=2)

heading("7. Assumptions")
for a in [
    "Only the 4 defined variants. A new variant, component or weld location is a change request.",
    "All components and welds to be inspected are **visible from the overhead camera position** while the part is clamped. Items hidden by clamps, the fixture or the part itself are excluded (or need an additional camera supplied by the client).",
    "Part is located by the fixture; position repeatability within a few mm. Camera rod and lights are rigid and are not moved after commissioning.",
    "Inspection is for **presence / absence only**. No dimensional measurement, size or surface-finish check.",
    "Models are trained only on the images provided/collected. A defect or pattern **outside these references may not be detected**.",
    "Client provides: CAD and marked weld/component locations per variant, ≈50 OK parts per variant and NOK samples for each defect type, PLC start signal, I/O list and protocol of the embedded controller, power and mounting access.",
    "**All hardware is supplied, installed, wired and powered by the client** (Jetson Orin, cameras, lenses, lights, switch, rod/mounting, enclosure, monitor, embedded controller), as per the GMS recommended specification. Different hardware may change performance and must be agreed with GMS before purchase.",
    "Client provides remote / on-site access to the Jetson for installation and tuning. Any later change in camera, lens, lighting or mounting position needs re-tuning (separate effort).",
    "Acceptance targets are agreed after Phase 3 based on the collected data (indicative: ≥ 98 % detection of missing items, ≤ 3 % false rejects on the agreed validation set).",
]:
    bullet(a)

heading("8. Exclusions")
bullet("Weld quality: strength, penetration, porosity, cracks, bead size or length.")
bullet("Supply, installation, wiring and maintenance of any hardware (computer, cameras, lights, mounting, enclosure, network, controller).")
bullet("Inspection of the underside or of hidden areas; robot/PLC program changes; reject mechanism; mechanical fixture changes.")
bullet("Continuous retraining after handover (can be offered as a separate support package).")

heading("9. Commercials")
rich(["Commercial offer for the software solution (development, model training, integration, commissioning support) will be shared separately. Hardware is not part of the GMS offer."])
d.save(out)
