from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_PATH = BASE_DIR / "TrafficVision_Project_Presentation.pptx"
SAMPLE_IMAGE = BASE_DIR / "picture" / "IMG-20251119-WA0001.jpg"

TITLE_COLOR = RGBColor(18, 54, 43)
ACCENT_COLOR = RGBColor(30, 122, 88)
TEXT_COLOR = RGBColor(45, 58, 53)
LIGHT_BG = RGBColor(241, 246, 240)


def set_background(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = LIGHT_BG


def add_title(slide, title, subtitle=None):
    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(8.8), Inches(0.8))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = TITLE_COLOR

    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.62), Inches(1.0), Inches(8.5), Inches(0.55))
        tf = sub_box.text_frame
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = subtitle
        run.font.size = Pt(12)
        run.font.color.rgb = TEXT_COLOR

    line = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0.6), Inches(1.45), Inches(3.2), Inches(0.06))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT_COLOR
    line.line.fill.background()


def add_bullets(slide, items, left=0.8, top=1.8, width=5.8, height=4.8, font_size=20):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.clear()

    for index, item in enumerate(items):
        p = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(font_size)
        p.font.color.rgb = TEXT_COLOR
        p.space_after = Pt(10)


def add_note_box(slide, heading, lines, left=6.7, top=1.9, width=2.7, height=3.9):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(225, 239, 232)
    shape.line.color.rgb = ACCENT_COLOR

    tf = shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = heading
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = TITLE_COLOR

    for line in lines:
        p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_COLOR
        p.space_before = Pt(6)


def add_footer(slide, text):
    box = slide.shapes.add_textbox(Inches(0.6), Inches(6.85), Inches(8.8), Inches(0.3))
    p = box.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    run = p.add_run()
    run.text = text
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(96, 112, 105)


def make_slide(prs, title, subtitle, bullets, note_heading=None, note_lines=None, image_path=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_title(slide, title, subtitle)
    add_bullets(slide, bullets)
    if note_heading and note_lines:
        add_note_box(slide, note_heading, note_lines)
    if image_path and image_path.exists():
        slide.shapes.add_picture(str(image_path), Inches(6.55), Inches(4.15), width=Inches(2.85), height=Inches(1.8))
    add_footer(slide, "TrafficVision Project Presentation")


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)

    band = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(7.5))
    band.fill.solid()
    band.fill.fore_color.rgb = RGBColor(233, 241, 236)
    band.line.fill.background()

    accent = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(1.3))
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT_COLOR
    accent.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.75), Inches(1.7), Inches(8.5), Inches(1.3))
    p = title_box.text_frame.paragraphs[0]
    run = p.add_run()
    run.text = "TrafficVision"
    run.font.size = Pt(30)
    run.font.bold = True
    run.font.color.rgb = TITLE_COLOR

    p = title_box.text_frame.add_paragraph()
    run = p.add_run()
    run.text = "Traffic Monitoring System Using Minikube, Kubernetes, Prometheus, and Grafana"
    run.font.size = Pt(18)
    run.font.color.rgb = TEXT_COLOR

    info = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(3.2), Inches(4.9), Inches(1.9))
    info.fill.solid()
    info.fill.fore_color.rgb = RGBColor(248, 252, 249)
    info.line.color.rgb = ACCENT_COLOR
    tf = info.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = "Prepared for project presentation"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = TITLE_COLOR
    for line in ["Frontend: HTML + JavaScript", "Backend: Flask + YOLOv8", "Monitoring: Prometheus + Grafana"]:
        p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_COLOR
        p.space_before = Pt(8)

    if SAMPLE_IMAGE.exists():
        slide.shapes.add_picture(str(SAMPLE_IMAGE), Inches(6.1), Inches(2.0), width=Inches(3.0), height=Inches(3.0))

    add_footer(slide, "TrafficVision Project Presentation")

    make_slide(
        prs,
        "1. Problem Statement",
        "Need for automated road traffic analysis",
        [
            "Manual traffic monitoring takes time and is difficult to scale.",
            "Traffic authorities need quick vehicle counts and traffic classification.",
            "The project aims to detect vehicles from an uploaded road image automatically.",
            "It also monitors backend performance using a DevOps stack."
        ],
        "Goal",
        ["Detect vehicles", "Classify traffic", "Monitor system health"],
    )

    make_slide(
        prs,
        "2. Project Objective",
        "What the system is designed to do",
        [
            "Upload a traffic image through a clean web portal.",
            "Run vehicle detection using YOLOv8 backend inference.",
            "Show total vehicles and per-class counts for cars, trucks, buses, and motorcycles.",
            "Classify road condition as Low, Moderate, or High Traffic.",
            "Track requests and performance through Prometheus and Grafana."
        ],
        "Traffic Logic",
        ["0-6 vehicles: Low", "7-15 vehicles: Moderate", "16 or more: High"],
    )

    make_slide(
        prs,
        "3. System Architecture",
        "Main components and data flow",
        [
            "Frontend portal accepts image input and displays detection results.",
            "Flask backend exposes /health, /detect, and /metrics endpoints.",
            "YOLOv8 model performs vehicle detection on the backend.",
            "Prometheus scrapes backend metrics from /metrics.",
            "Grafana visualizes those metrics in dashboard form.",
            "All services run locally on Kubernetes through Minikube."
        ],
        "Flow",
        ["User -> Frontend", "Frontend -> Backend", "Backend -> Prometheus", "Prometheus -> Grafana"],
    )

    make_slide(
        prs,
        "4. Project Structure",
        "Important files and folders",
        [
            "Frontend.html: user interface for upload, preview, and result display.",
            "backend.py: Flask API, YOLOv8 inference, and Prometheus metrics.",
            "Dockerfile.frontend / Dockerfile.backend: container builds.",
            "k8s/: Kubernetes deployment and service manifests.",
            "k8s/prometheus/: Prometheus scrape configuration and deployment.",
            "k8s/grafana/: Grafana deployment, datasource, and dashboard provisioning.",
            "picture/: sample traffic images for testing."
        ],
        "Stack",
        ["Frontend", "Backend", "Containers", "Kubernetes", "Monitoring"],
    )

    make_slide(
        prs,
        "5. Working of the Website",
        "User-facing behavior of the portal",
        [
            "User opens the TrafficVision web portal.",
            "An image is uploaded through the interface.",
            "Frontend sends the image to the backend detect API.",
            "Backend returns detected objects with bounding boxes and confidence scores.",
            "Portal displays total vehicles, per-type counts, and traffic level.",
            "If backend is unavailable, browser fallback detection can still work."
        ],
        "Output",
        ["Image preview", "Detection boxes", "Vehicle count", "Traffic status"],
        image_path=SAMPLE_IMAGE,
    )

    make_slide(
        prs,
        "6. Kubernetes Deployment",
        "How the application is run locally using Minikube",
        [
            "Minikube creates a local Kubernetes cluster on the system.",
            "Frontend, backend, Prometheus, and Grafana run as separate pods.",
            "Services expose communication between components.",
            "Frontend uses Nginx and proxies API calls to the backend service.",
            "Deployment scripts automate image build and manifest application."
        ],
        "Commands",
        ["minikube start", ".\\deploy.ps1", "kubectl get pods -n traffic-app"],
    )

    make_slide(
        prs,
        "7. Monitoring with Prometheus",
        "Metrics collected from the backend",
        [
            "Prometheus scrapes the backend metrics endpoint periodically.",
            "It confirms whether targets are healthy and reachable.",
            "Important metrics include total requests and latest inference time.",
            "It also tracks latest detected vehicles and traffic level counts.",
            "This helps validate both functionality and performance."
        ],
        "Sample Metrics",
        [
            "traffic_requests_total",
            "traffic_last_detected_vehicles",
            "traffic_last_inference_seconds",
            "traffic_level_total",
        ],
    )

    make_slide(
        prs,
        "8. Dashboard with Grafana",
        "Visualization of backend behavior",
        [
            "Grafana connects to Prometheus as a datasource.",
            "A dashboard is provisioned automatically in the Traffic Monitoring folder.",
            "It displays latest vehicle count, request rate, and inference time.",
            "It also shows vehicle detection trends and traffic level events.",
            "This makes the project easier to present and monitor live."
        ],
        "Visual Outputs",
        ["Latest vehicle count", "Inference chart", "Vehicle class totals", "Traffic events"],
    )

    make_slide(
        prs,
        "9. Conclusion and Future Scope",
        "Project outcome and possible improvements",
        [
            "The project successfully combines AI-based image analysis with Kubernetes monitoring.",
            "TrafficVision provides both traffic detection and system observability in one solution.",
            "Prometheus and Grafana make the backend measurable and demo-friendly.",
            "Future work can include live CCTV input, database storage, alerting, and cloud deployment."
        ],
        "Result",
        ["Traffic portal working", "Monitoring working", "Ready for demo and extension"],
    )

    prs.save(OUTPUT_PATH)


if __name__ == "__main__":
    build_presentation()
    print(OUTPUT_PATH)
