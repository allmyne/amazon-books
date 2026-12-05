"""Build the Assignment 07 decision PDF or check the proposed engine layout."""

import argparse
from importlib.resources import files
from io import BytesIO
import json
from pathlib import Path
import sys

from PIL import Image
import fitz
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path.cwd()
SCRIPT = Path(__file__).resolve()
if SCRIPT.parents[6] != ROOT or ROOT.resolve() != ROOT:
    raise SystemExit("Run from the verified physical project root.")
sys.path.insert(0, str(ROOT))

from tools.book_engine.configuration import load_profile
from tools.book_engine.layout import plan
from tools.book_engine.workspace import Sources, verify_workspace

verify_workspace()
BOOK = SCRIPT.parents[4].relative_to(ROOT)
UNIT = SCRIPT.parents[2].relative_to(ROOT)
HERE = SCRIPT.parent.relative_to(ROOT)
SHARED = BOOK / "book_bible/references"
SOURCE = Sources()
COPY = SOURCE.json(str(HERE / "proposed-copy.json"))["blocks"]
LAYOUT = SOURCE.json(str(HERE / "proposed-layout.json"))
FONTS = files("reportlab").joinpath("fonts")
FONT_FILES = {"regular": "Vera.ttf", "bold": "VeraBd.ttf"}
STAR = SHARED / "page-number/Page_Number_Badge_Blank_Master.png"
PANORAMA = SHARED / "panoramic-design/Pages_04-05_Panoramic_Master_SafeLayout_Review.png"
CHARACTER = SHARED / "character/Meet_Your_Mission_Page03_KDP_Refined_artwork.png"
ORBIT = BOOK / "spreads/P06_P07/references/legacy-pdfs/06.Pages_06-07_KDP_Final.pdf"
W, H = 842, 595
NAVY, BLUE, GOLD, PAPER, INK, SLATE = "#102348", "#154C83", "#FDCC62", "#F5F7FC", "#15294B", "#48607A"
CREAM, RED, CYAN, WHITE = "#FFF3D6", "#BD294D", "#0B9ECC", "#FFFFFF"
SAFE = {4: (45,45,405,621), 5: (36,45,396,621)}
TRIM = {4: (9,9,441,657), 5: (0,9,432,657)}


def legacy_page(page, guides=False):
    if guides:
        return UNIT / f"reviews/historical/Page_{page:02d}_SafeMargin_Guide.png"
    return UNIT / f"references/artwork/Page_{page:02d}_SafeLayout_Review_300dpi.png"


def load_image(path):
    return Image.open(BytesIO(SOURCE.read(str(path))))


def register_fonts():
    for weight, filename in FONT_FILES.items():
        pdfmetrics.registerFont(TTFont(weight, BytesIO(FONTS.joinpath(filename).read_bytes())))


def check_layout():
    """Exercise exact copy, image split and placement with the historical art in memory."""
    class ProposalSources(Sources):
        def read(self, name):
            if name in FONT_FILES.values():
                return FONTS.joinpath(name).read_bytes()
            if name == "assignment-07-plan.json":
                return json.dumps(proposal).encode()
            return super().read(name)

    styles = {}
    for key, (weight, size, leading, align) in LAYOUT["styles"].items():
        styles[key] = dict(family="Vera", weight=weight, size_pt=size,
                           line_spacing_pt=leading, paragraph_spacing_pt=0,
                           align=align, color=INK)
    fonts = {f"Vera/{weight}": dict(path=filename, version="1.10",
            license="Bitstream Vera Fonts Copyright and License (ReportLab)", embedding_permitted=True)
             for weight, filename in FONT_FILES.items()}
    proposal = dict(schema_version=1, edition_id="assignment-07-planning", unit="P04_P05",
                    pages=[4, 5], metadata={}, fonts=fonts, styles=styles,
                    background=dict(path=str(PANORAMA)), elements=[], folios={})
    controls = LAYOUT["controls"]
    folios = LAYOUT["folios"]
    for page, regions in LAYOUT["regions"].items():
        for kind, block, style, rect in regions:
            item = dict(kind=kind, space="page", page=int(page), box=rect)
            if kind == "checklist":
                item.update(items=block, style=style, color=INK,
                            **{k: controls[k] for k in ("checkbox_pt", "gap_pt", "stroke_pt")})
            elif kind == "writing_line":
                item.update(color=INK, stroke_pt=controls["writing_line_pt"])
            else:
                item.update(block=block, style=style)
            proposal["elements"].append(item)
        proposal["folios"][page] = dict(mode="badge", path=str(STAR), style="folio",
            size_pt=folios["asset_size_pt"], offset_from_safe_pt=folios["offset_from_safe_pt"],
            numeral_box_pt=folios["numeral_box_pt"], flatten_to_background=True)
    sources = ProposalSources()
    profile = load_profile(sources, str(BOOK / "book_config.yaml"),
                           str(BOOK / "book_bible/layout_rules.yaml"),
                           str(BOOK / "book_bible/typography.yaml"))
    result = plan(sources, profile, "assignment-07-plan.json", str(HERE / "proposed-copy.json"))
    for page, page_plan in result["plan"].items():
        print(f"Page {page}: {len(page_plan['lines'])} text lines, "
              f"{len(page_plan['vectors'])} vector controls")
        for record in page_plan["boxes"]:
            if record["kind"] == "badge":
                assert all(abs(a - b) < 0.001 for a, b in zip(record["rect"], folios[str(page)]))
        for line in page_plan["lines"]:
            print(f"  {line['size']:4.0f} pt  {line['text']}")


def draw_pdf():
    register_fonts()
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=(W, H), pageCompression=1, invariant=1,
                      initialFontName="regular")
    c.setTitle("Mission Preparation & Launch | Assignment 07 Owner Decision Package")
    c.setSubject("Planning and editorial proposals for pages 4–5")
    c.setAuthor("Cleverly Beads")

    def rect(x, t, w, h, fill=None, stroke=None, radius=0):
        if fill:
            c.setFillColor(HexColor(fill))
        if stroke:
            c.setStrokeColor(HexColor(stroke))
        method = c.roundRect if radius else c.rect
        radius_args = (radius,) if radius else ()
        method(x, H-t-h, w, h, *radius_args, fill=bool(fill), stroke=bool(stroke))

    def text(x, top, value, size=11, color=INK, face="regular"):
        c.setFillColor(HexColor(color))
        c.setFont(face, size)
        c.drawString(x, H-top-size, value)

    def wrap(x, top, value, width, size=11, color=INK, face="regular", leading=None):
        step = leading or size * 1.4
        for para in value.split("\n"):
            line = ""
            for word in para.split():
                trial = f"{line} {word}".strip()
                if line and pdfmetrics.stringWidth(trial, face, size) > width:
                    text(x, top, line, size, color, face)
                    top += step
                    line = word
                else:
                    line = trial
            if line:
                text(x, top, line, size, color, face)
                top += step
        return top

    def img(source, x, top, w, h, max_pixels=1600, jpeg=False):
        if isinstance(source, Path):
            source = load_image(source)
        picture = source.copy()
        picture.thumbnail((max_pixels, max_pixels), Image.Resampling.LANCZOS)
        if jpeg:
            encoded = BytesIO()
            picture.convert("RGB").save(encoded, "JPEG", quality=92, optimize=True)
            encoded.seek(0)
            reader = ImageReader(encoded)
        else:
            reader = ImageReader(picture)
        scale = min(w / picture.width, h / picture.height)
        iw, ih = picture.width * scale, picture.height * scale
        left = x + (w-iw)/2
        upper = top + (h-ih)/2
        c.drawImage(reader, left, H-upper-ih, iw, ih, mask="auto")
        return left, upper, iw, ih

    def start(index, section, title):
        rect(0, 0, W, H, PAPER)
        rect(0, 0, W, 102, NAVY)
        text(32, 19, f"SPACE TRAVEL JOURNAL   /   {section.upper()}", 10, GOLD, "bold")
        text(32, 40, title, 30, WHITE, "bold")
        text(32, 570, "ASSIGNMENT 07   /   OWNER DECISION PACKAGE   /   PAGES 4–5", 8.5, SLATE, "bold")
        text(765, 570, f"{index:02} / 08", 8.5, SLATE, "bold")

    def end():
        c.showPage()

    def note(x, top, label, value, width):
        text(x, top, label, 12, BLUE, "bold")
        return wrap(x, top+20, value, width, 11) + 10

    def guide(box, display, color, dashed=()):
        x, y, w, h = display
        x0, y0, x1, y1 = box
        c.saveState()
        c.setDash(list(dashed))
        c.setLineWidth(1)
        rect(x+x0*w/441, y+y0*h/666, (x1-x0)*w/441, (y1-y0)*h/666, stroke=color)
        c.restoreState()

    def badge(digit, x, top, face="bold"):
        img(STAR, x, top, 43.2, 39.6)
        num_x = x + 19.6 - pdfmetrics.stringWidth(digit, face, 20)/2
        text(num_x, top+3.2, digit, 20, NAVY, face)

    start(1, "Recovered panorama", "Mission Preparation & Launch")
    img(PANORAMA, 30, 115, 560, 425, jpeg=True)
    rect(611, 123, 199, 425, CREAM, radius=14)
    y = note(629, 145, "Owner review", "Pages 4–5 of the 42-page journal. Compare the recovered illustration with the proposed copy and composition before authorizing the pilot.", 162)
    y = note(629, y+10, "What to preserve", "The astronaut’s likeness, the blue-lit hangar, the rocket and the dimensional cream and gold panels.", 162)
    y = note(629, y+10, "What to decide", "Two short crew and cargo responses, a simple countdown, and a clear transition to Earth orbit.", 162)
    note(629, y+10, "Source", "Recovered 3,676 × 2,775 px SafeLayout panorama. Visual benchmark for art direction.", 162)
    end()

    start(2, "Clean references", "Original pages and astronaut")
    for x, page in [(32, 4), (296, 5)]:
        img(legacy_page(page), x, 127, 250, 365, jpeg=True)
        text(x+10, 503, f"Page {page}  /  Original split PNG", 12, BLUE, "bold")
    img(CHARACTER, 562, 127, 248, 365, jpeg=True)
    text(567, 503, "Page 3  /  Identity reference", 12, BLUE, "bold")
    wrap(42, 529, "Each legacy PDF page matches its split PNG. Page 3 establishes the hair, eyes, suit, helmet and character proportions.", 747, 11)
    end()

    start(3, "Measured review", "Trim, safe areas and the fold")
    left = img(legacy_page(4), 32, 127, 240, 368, jpeg=True)
    right = img(legacy_page(5), 276, 127, 240, 368, jpeg=True)
    for page, display in [(4,left),(5,right)]:
        x,t,w,h = display
        inset = 36*w/441
        c.saveState()
        c.setFillColor(HexColor("#FF4D74"))
        c.setFillAlpha(0.27)
        c.rect(x+w-inset if page == 4 else x, H-t-h, inset, h, fill=1, stroke=0)
        c.restoreState()
        guide(TRIM[page], display, "#03D6FA")
        guide(SAFE[page], display, "#FF4D74", (4,2))
    text(39, 505, "Cyan  /  trim", 11, BLUE, "bold")
    text(154, 505, "Pink dashes  /  safe area", 11, RED, "bold")
    text(337, 505, "Pink tint  /  center", 11, RED, "bold")
    y = note(536, 127, "Page 4", "Checklist labels reach about x=414–417 pt. Inner safe limit is x=405 pt. The star crosses the outer and bottom limits.", 270)
    y = note(536, y+4, "Page 5", "The star reaches about x=412 pt. Outer safe limit is x=396 pt. Its bottom also crosses the safe line. Inspect the dark change at the fold.", 270)
    y = note(536, y+4, "Guide evidence", "The historical DOCX and standalone guides agree with the exact geometry to about 1 pt. Object positions in this flattened art are visually estimated.", 270)
    for i, page in enumerate((4,5)):
        img(legacy_page(page, True), 560+112*i, y+2, 80, 119, jpeg=True)
    text(536, y+129, "Historical margin guides from the review DOCX", 9, SLATE)
    wrap(39, 532, "Each page is 441 × 666 pt. The essential-content exclusion spans 36 pt on either side of the fold.", 480, 10.5)
    end()

    start(4, "Proposed editorial baseline", "Exact copy and two short responses")
    for x in (32, 430):
        rect(x, 120, 378, 327, WHITE, radius=12)
    text(48, 132, "PAGE 4  /  LEFT", 10, BLUE, "bold")
    text(446, 132, "PAGE 5  /  RIGHT", 10, BLUE, "bold")
    y = wrap(48, 154, COPY["mission_title"], 337, 18, NAVY, "bold") + 10
    y = wrap(48, y, COPY["mission_bubble"], 337, 13) + 12
    y = wrap(48, y, COPY["checklist_heading"], 337, 15, NAVY, "bold") + 4
    for key in ("suit","helmet","comms","pack"):
        rect(49, y+4, 10, 10, stroke=BLUE, radius=2)
        text(67, y, COPY[key], 13)
        y += 21
    y = wrap(48, y+7, COPY["manifest_heading"], 337, 15, NAVY, "bold")+4
    for key in ("copilot","cargo"):
        text(48, y, COPY[key], 13)
        c.setStrokeColor(HexColor(BLUE))
        c.line(186, H-y-15, 332, H-y-15)
        y += 21
    text(370, 407, "4", 13, NAVY, "bold")
    y = wrap(446, 154, COPY["countdown_heading"], 337, 18, NAVY, "bold")+10
    y = wrap(446, y, COPY["prelaunch"], 337, 13)+13
    for key, fill in zip(("three","two","one"), ("#F9DBE3","#FCE2C6","#DFEFE2")):
        rect(446, y, 65, 36, fill, radius=7)
        text(472, y+5, COPY[key], 17, NAVY, "bold")
        y += 42
    y = wrap(446, y+10, COPY["liftoff"], 330, 17, NAVY, "bold")+5
    wrap(446, y, COPY["orbit"], 330, 13)
    text(765, 407, "5", 13, NAVY, "bold")
    note(37, 464, "Recommended  /  Two short answers", "A child can name a friend or plush co-pilot and one item in a word or two. The two 128 pt writing lines fit inside a flight tag.", 237)
    note(300, 464, "Alternative  /  Illustration only", "Use the plush and cargo cases as visual clues. This preserves space and drops the written interaction.", 232)
    note(563, 464, "Alternative  /  Longer manifest", "Ask about a personal item, co-pilot and meal, plus launch sensations. This requires a larger writing area and revised art.", 230)
    end()

    start(5, "Physical-size specimen", "Lettering and gold folios")
    for x, name, display in [(32,"A  /  Regular + Bold","bold"),(432,"B  /  All Regular","regular")]:
        rect(x, 125, 378, 345, CREAM, radius=12)
        text(x+18, 140, name, 12, BLUE, "bold")
        text(x+18, 176, "Mission Preparation", 25, NAVY, display)
        text(x+18, 206, "& Launch", 25, NAVY, display)
        text(x+18, 252, COPY["checklist_heading"], 22, NAVY, display)
        text(x+18, 298, "Body", 9, SLATE, "bold")
        text(x+103, 291, COPY["copilot"], 14)
        text(x+18, 328, "Checklist", 9, SLATE, "bold")
        text(x+103, 321, COPY["suit"], 14)
        text(x+18, 358, "Bubble", 9, SLATE, "bold")
        wrap(x+103, 351, COPY["mission_bubble"], 235, 14)
        badge("4", x+17, 411, display)
        badge("5", x+71, 411, display)
        img(SHARED / "page-number/Page_Number_Badge_Reference_03.png", x+126, 411, 43.2, 39.6)
        text(x+179, 425, "3  /  recovered design", 9, SLATE)
    wrap(35, 484, "Print at actual size. Both samples use Bitstream Vera Sans 1.10. A uses 25 pt Bold title, 22 pt Bold section headings, 14 pt Regular activity, checklist and bubble text, and 20 pt Bold folios. It gives the clearest hierarchy and is recommended for the pilot.", 770, 11)
    wrap(35, 529, "Legacy lettering has heavy, rounded display forms, a navy and cream color scheme and golden accents. The flattened artwork does not identify the original typeface.", 770, 10.5)
    end()

    start(6, "Proposed composition", "The spread and its editable layers")
    scale = .595
    for i, page in enumerate((4,5)):
        x, t, w, h = 32+i*441*scale, 125, 441*scale, 666*scale
        rect(x,t,w,h,"#DFEBFA",BLUE)
        gutter = 36*scale
        rect(x+w-gutter if page == 4 else x,t,gutter,h,"#F8DDE5")
        guide(TRIM[page], (x,t,w,h), CYAN)
        guide(SAFE[page], (x,t,w,h), RED, (3,2))
        for name, box in LAYOUT["composition"][str(page)].items():
            xx, yy, xe, ye = box
            art = any(word in name for word in ("Astronaut","Rocket","Cargo cases"))
            rect(x+xx*scale,t+yy*scale,(xe-xx)*scale,(ye-yy)*scale,
                 "#BED7F3" if art else "#FFF0CB",BLUE,6)
            wrap(x+xx*scale+4, t+yy*scale+4, name, (xe-xx)*scale-8,
                 7 if art else 6.7, BLUE, "bold", 8)
        for kind, _, _, box in LAYOUT["regions"][str(page)]:
            if kind != "writing_line":
                guide(box, (x,t,w,h), "#A16C12",(2,2))
            else:
                a,b,e,f = box
                b = (b+f)/2
                c.setStrokeColor(HexColor(INK))
                c.line(x+a*scale,H-t-b*scale,x+e*scale,H-t-b*scale)
        a,b,e,f = LAYOUT["folios"][str(page)]
        img(STAR,x+a*scale,t+b*scale,(e-a)*scale,(f-b)*scale)
        text(x+a*scale+7,t+b*scale+1,str(page),11,NAVY,"bold")
    text(36, 532, "Page 4  /  Left", 11, BLUE, "bold")
    text(314, 532, "Page 5  /  Right", 11, BLUE, "bold")
    y = note(583, 126, "Illustrated layer", "Create the character, equipment, rocket, architecture and continuous reflections. Build the empty plaques, bubble, clipboard, cargo tag and cards into the scene.", 222)
    y = note(583, y+8, "Editable layer", "The amber dashed boxes hold live text. The engine adds all numbers, vector checkboxes and writing rules. The two stars are separate original assets.", 222)
    y = note(583, y+8, "Fold and bleed", "Keep the pink 72 pt band quiet. Let beams, soft smoke and reflections cross it. Extend actual artwork to the three outside print edges on each page.", 222)
    note(583, y+8, "Folio placement", "0.60 × 0.55 in at 300 PPI. Each star sits 8 pt inside its outer and bottom safe edges, with an optically shifted live numeral.", 222)
    end()

    start(7, "Editorial reconciliation", "What changes, and why")
    rows = [
        ("P4  /  Mission", "Mission title, “I’m getting ready…” and the four checklist items.", "Keep the exact benchmark wording. The equipment checks already introduce astronaut preparation."),
        ("P4  /  Crew + cargo", "No response fields. The artwork shows a plush dog and gear. The logbook asks for a personal item, a co-pilot and a meal.", "Restore two short prompts. Keep the plush and cargo as visual cues. Leave the meal to an optional later revision."),
        ("P5  /  Countdown", "“3 Check the rocket!”, “2 Buckle up!”, “1 Blast off!” The logbook gives a vehicle-specific timed sequence.", "Keep the two commands as a preparation strip. Count 3, 2, 1, then lift off. The sequence reads as playful participation."),
        ("P5  /  Orbit", "“Off to explore the Solar System!” The logbook links leaving Earth to about 25,000 mph.", "Use “First stop: Earth orbit!” to connect with pages 6–7. Omit the fixed-speed claim from this imaginative launch."),
        ("P5  /  Sensations", "No writing area in the art. The logbook asks for a description of rumble and g-forces.", "Leave it out of this pilot. A brief oral question is an option if the owner elects to add it.")
    ]
    text(36, 127, "REGION", 10, BLUE, "bold")
    text(164, 127, "RECOVERED EVIDENCE", 10, BLUE, "bold")
    text(478, 127, "PROPOSED TREATMENT", 10, BLUE, "bold")
    y=147
    for i,(label, prior, proposed) in enumerate(rows):
        rect(32,y,778,69,WHITE if i%2==0 else "#E8EFF9",radius=5)
        wrap(39,y+8,label,117,10.5,NAVY,"bold")
        wrap(164,y+8,prior,290,11)
        wrap(478,y+8,proposed,315,11)
        y+=70
    text(35, 513, "Sources", 10, BLUE, "bold")
    wrap(35, 529, "Recovered panorama and original logbook section 02. NASA launch mechanics, JPL orbital mechanics and NASA’s Artemis I launch timeline inform the editorial audit in the production brief.", 763, 10.5)
    end()

    start(8, "Owner decisions and production gates", "What to approve for Assignment 08")
    y = 124
    y = note(35,y,"1  /  Copy and activity  •  Pages 4–5","Approve the exact copy and two short answers on sheet 4, or select illustration-only or a longer manifest. Two fields restore the source objective and leave room for the scene.",490)
    y = note(35,y+4,"2  /  Type and folios  •  Pilot first, then book-wide","Approve specimen A for this spread and the badges at the outer lower corners. It keeps the strongest hierarchy. A book-wide choice can follow the printed pilot.",490)
    y = note(35,y+4,"3  /  Art and composition  •  Pages 4–5","Approve the continuous scene on sheet 6 and authorize new art using the exact references. Favor the original-resolution Work route if it can deliver the bytes. Manual import into incoming/ is the fallback.",490)
    y = note(35,y+4,"4  /  Neighbor and reviewer  •  Pages 4–5","Confirm pages 6–7 as transition evidence and identify the separate reviewer before review. Their exact historical PDF approval is unverified. Review uses the future PDF and its actual previews.",490)
    note(35,y+4,"Deferred","Whole-book typography, extra writing prompts, the physical proof and release decisions belong to later stages.",490)
    rect(555,125,255,421,"#E7EFFA",radius=12)
    text(569,142,"NEXT  /  LIFE IN EARTH ORBIT",10,BLUE,"bold")
    with fitz.open(stream=SOURCE.read(str(ORBIT)), filetype="pdf") as source:
        for i,page in enumerate(source):
            pix = page.get_pixmap(matrix=fitz.Matrix(.7,.7), alpha=False)
            im = Image.frombytes("RGB",(pix.width,pix.height),pix.samples)
            img(im,568+113*i,164,108,165,jpeg=True)
    note(569,347,"Historical pages 6–7","Use the cabin lighting and child’s likeness for continuity. This recovered PDF carries unresolved safety and editorial findings.",220)
    note(569,436,"Current status","Owner decisions pending. Candidate production and independent review are Assignment 08.",220)
    end()
    c.save()
    return buffer.getvalue()


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--check-layout", action="store_true")
    args = options.parse_args()
    if args.check_layout:
        check_layout()
    else:
        data = draw_pdf()
        with (HERE / "owner-decision-package.pdf").open("xb") as output:
            output.write(data)
