from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


def write_pdf_report(path: str, title: str, payload: dict) -> str:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = [Paragraph(title, styles["Title"]), Spacer(1, 14)]
    for key, value in payload.items():
        story.append(Paragraph(str(key), styles["Heading2"]))
        text = str(value).replace("\n", "<br/>")
        story.append(Paragraph(text[:5000], styles["BodyText"]))
        story.append(Spacer(1, 10))
    doc.build(story)
    return path
