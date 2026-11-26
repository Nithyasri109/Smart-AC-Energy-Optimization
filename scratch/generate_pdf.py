import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

PDF_OUTPUT_PATH = "/Users/Guest_1/Documents/iot+Dnn/Smart_AC_Optimization_System_Flow.pdf"

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        
        # Header (Pages > 1)
        if self._pageNumber > 1:
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor("#64748B"))
            self.drawString(54, 750, "SMART AC ENERGY OPTIMIZATION — COMPLETE SYSTEM FLOW")
            self.setStrokeColor(colors.HexColor("#E2E8F0"))
            self.setLineWidth(0.75)
            self.line(54, 742, 612 - 54, 742)
            
        # Footer
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(54, 36, "IoT & Deep Neural Network (DNN) Academic Project Documentation")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(612 - 54, 36, page_str)
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.75)
        self.line(54, 48, 612 - 54, 48)
        
        self.restoreState()

def create_pdf(filename=PDF_OUTPUT_PATH):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom Color Palette
    PRIMARY = colors.HexColor("#0F172A")    # Dark slate
    SECONDARY = colors.HexColor("#0D9488")  # Teal / Emerald
    ACCENT = colors.HexColor("#2563EB")     # Royal Blue
    TEXT_DARK = colors.HexColor("#1E293B")  # Charcoal body
    BG_LIGHT = colors.HexColor("#F8FAFC")   # Light blue gray tint
    BORDER_COLOR = colors.HexColor("#CBD5E1")

    # Custom Paragraph Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=PRIMARY,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=SECONDARY,
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=ACCENT,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=TEXT_DARK,
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#0F172A"),
        backColor=colors.HexColor("#F1F5F9"),
        borderColor=colors.HexColor("#E2E8F0"),
        borderWidth=0.5,
        borderPadding=6,
        spaceAfter=8
    )

    story = []

    # Title Block
    story.append(Paragraph("Smart AC Energy Optimization using IoT & Deep Neural Network", title_style))
    story.append(Paragraph("<b>Comprehensive Architecture & System Flow Documentation</b>", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=SECONDARY, spaceAfter=15))

    # 1. Executive Summary
    story.append(Paragraph("1. Executive Summary & Project Objectives", h1_style))
    exec_summary = (
        "This project delivers an end-to-end full-stack IoT and Deep Learning solution designed to monitor indoor climate metrics "
        "and AC electrical power consumption, predict real-time energy usage using a trained Keras Deep Neural Network (DNN), "
        "and dynamically calculate comfort-constrained setpoint optimization recommendations. The primary goal is to minimize energy "
        "consumption (kWh) while maintaining occupant thermal comfort between <b>23°C – 26°C</b>."
    )
    story.append(Paragraph(exec_summary, body_style))
    story.append(Spacer(1, 8))

    # 2. Complete End-to-End Data Flow
    story.append(Paragraph("2. Complete End-to-End Execution Flow", h1_style))
    
    flow_steps = [
        "<b>Stage 1 — Data Acquisition & Telemetry Ingestion:</b> Climate metrics are gathered from ESP32 sensors (DHT22, PIR, PZEM-004T) or the Python IoT Simulator. Telemetry JSON payloads are transmitted via HTTP POST every 4-5 seconds.",
        "<b>Stage 2 — FastAPI Ingestion Endpoint:</b> The backend router (<code>/api/sensor/data</code>) receives telemetry, validates values, and writes a raw reading record to SQLite DB via SQLAlchemy (<code>SensorReadingDB</code>).",
        "<b>Stage 3 — Preprocessing & Feature Scaling:</b> The 13 input features are assembled and normalized using a pre-trained <code>StandardScaler</code> artifact (<code>models/scaler.pkl</code>).",
        "<b>Stage 4 — DNN Model Inference:</b> Normalized inputs are passed into the Keras Deep Neural Network (<code>models/ac_energy_model.keras</code>) to compute current predicted energy consumption (kWh).",
        "<b>Stage 5 — AI Setpoint Optimization:</b> Candidate setpoints within [23.0°C, 26.0°C] are evaluated against the DNN model. The optimal setpoint <i>S_opt</i> yielding minimum predicted energy consumption is selected, and potential % energy savings are calculated.",
        "<b>Stage 6 — Database Storage & Dashboard Polling:</b> Predictions and optimization recommendations are saved in <code>PredictionDB</code> and <code>RecommendationDB</code>. The React.js dashboard polls <code>/api/sensor/latest</code> every 4 seconds to update UI gauges, charts, and recommendations."
    ]

    for step in flow_steps:
        story.append(Paragraph(f"• {step}", bullet_style))

    story.append(Spacer(1, 10))

    # 3. Layer Specifications Table
    story.append(Paragraph("3. Technology Stack & Layer Summary", h1_style))

    table_data = [
        [Paragraph("<b>Layer</b>", body_style), Paragraph("<b>Technologies Used</b>", body_style), Paragraph("<b>Key Responsibilities</b>", body_style)],
        [Paragraph("<b>IoT / Hardware</b>", body_style), Paragraph("ESP32, DHT22, PIR, PZEM-004T, Python Simulator", body_style), Paragraph("Measure temp, humidity, occupancy, power draw & transmit HTTP telemetry.", body_style)],
        [Paragraph("<b>Backend API</b>", body_style), Paragraph("Python 3.12, FastAPI, Uvicorn, SQLAlchemy", body_style), Paragraph("REST API endpoints, DB ORM management, ML pipeline integration.", body_style)],
        [Paragraph("<b>Machine Learning</b>", body_style), Paragraph("TensorFlow / Keras, NumPy, Pandas, Scikit-learn", body_style), Paragraph("Preprocess payload, 4-layer DNN regression, setpoint optimization math.", body_style)],
        [Paragraph("<b>Database</b>", body_style), Paragraph("SQLite (ORM structured for PostgreSQL/MongoDB)", body_style), Paragraph("Store historical sensor readings, predictions, and recommendations.", body_style)],
        [Paragraph("<b>Frontend UI</b>", body_style), Paragraph("React.js (v18), Vite, Glassmorphism CSS, Recharts", body_style), Paragraph("Live sensor gauges, prediction cards, energy savings chart, setpoint apply.", body_style)]
    ]

    t = Table(table_data, colWidths=[1.1*inch, 2.3*inch, 3.4*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BG_LIGHT),
        ('TEXTCOLOR', (0, 0), (-1, 0), PRIMARY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    # 4. DNN Model Architecture & Metrics
    story.append(Paragraph("4. Deep Neural Network (DNN) Model Architecture", h1_style))
    dnn_desc = (
        "The energy prediction regression model is trained on 2,500 physics-grounded synthetic records with 13 features: "
        "<code>room_temperature</code>, <code>room_humidity</code>, <code>outside_temperature</code>, <code>outside_humidity</code>, "
        "<code>occupancy</code>, <code>ac_setpoint</code>, <code>ac_mode</code>, <code>fan_speed</code>, <code>time_of_day</code>, "
        "<code>day_of_week</code>, <code>previous_power</code>, <code>ac_runtime</code>, and <code>power_consumption</code>."
    )
    story.append(Paragraph(dnn_desc, body_style))
    story.append(Spacer(1, 4))

    dnn_layers = (
        "Input Layer (13 Features)\n"
        "   ↓\n"
        "Dense Layer 1 (64 Neurons, ReLU Activation)\n"
        "   ↓\n"
        "Dense Layer 2 (32 Neurons, ReLU Activation)\n"
        "   ↓\n"
        "Dense Layer 3 (16 Neurons, ReLU Activation)\n"
        "   ↓\n"
        "Output Layer (1 Neuron, Linear Activation -> Predicted Energy in kWh)"
    )
    story.append(Paragraph(dnn_layers.replace("\n", "<br/>"), code_style))

    metrics_data = [
        [Paragraph("<b>Metric</b>", body_style), Paragraph("<b>Value</b>", body_style), Paragraph("<b>Interpretation</b>", body_style)],
        [Paragraph("<b>R² Score</b>", body_style), Paragraph("<b>0.9931</b>", body_style), Paragraph("High precision (99.31% energy variance explained)", body_style)],
        [Paragraph("<b>MAE</b>", body_style), Paragraph("0.4265 kWh", body_style), Paragraph("Mean Absolute Error across validation set", body_style)],
        [Paragraph("<b>RMSE</b>", body_style), Paragraph("0.5631 kWh", body_style), Paragraph("Root Mean Squared Error penalty for outliers", body_style)],
        [Paragraph("<b>MSE</b>", body_style), Paragraph("0.3171", body_style), Paragraph("Mean Squared Error loss function outcome", body_style)]
    ]
    t_metrics = Table(metrics_data, colWidths=[1.5*inch, 1.8*inch, 3.5*inch])
    t_metrics.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BG_LIGHT),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_metrics)
    story.append(Spacer(1, 12))

    # 5. Optimization Setpoint Algorithm
    story.append(Paragraph("5. AC Optimization Setpoint Logic & Mathematics", h1_style))
    opt_math = (
        "For candidate setpoints S_i in comfort range [23.0°C, 26.0°C]:<br/>"
        "1. Substitute candidate setpoint S_i into the telemetry feature payload.<br/>"
        "2. Compute dynamic compressor power draw adjustment (~0.12 kW per °C setpoint delta).<br/>"
        "3. Run DNN forward pass inference: Pred_i = DNN(Payload(S_i)).<br/>"
        "4. Optimal setpoint S_opt = argmin(Pred_i).<br/>"
        "5. Estimated Energy Savings: <b>Saving (kWh) = Pred_current - Pred_opt</b>, "
        "<b>Saving (%) = (Saving (kWh) / Pred_current) × 100</b>."
    )
    story.append(Paragraph(opt_math, body_style))
    story.append(Spacer(1, 10))

    # 6. API Endpoints Reference
    story.append(Paragraph("6. Backend API Endpoints Reference", h1_style))
    api_data = [
        [Paragraph("<b>Method</b>", body_style), Paragraph("<b>Endpoint</b>", body_style), Paragraph("<b>Description</b>", body_style)],
        [Paragraph("<code>GET</code>", body_style), Paragraph("<code>/api/sensor/latest</code>", body_style), Paragraph("Fetch latest sensor data, DNN prediction & recommendation.", body_style)],
        [Paragraph("<code>POST</code>", body_style), Paragraph("<code>/api/sensor/data</code>", body_style), Paragraph("Ingest telemetry payload from ESP32 or Simulator.", body_style)],
        [Paragraph("<code>POST</code>", body_style), Paragraph("<code>/api/predict</code>", body_style), Paragraph("Direct DNN inference endpoint for raw payload.", body_style)],
        [Paragraph("<code>GET</code>", body_style), Paragraph("<code>/api/recommendation</code>", body_style), Paragraph("Retrieve latest optimization recommendation object.", body_style)],
        [Paragraph("<code>POST</code>", body_style), Paragraph("<code>/api/recommendation/apply</code>", body_style), Paragraph("Simulate setting recommended target back to AC thermostat.", body_style)],
        [Paragraph("<code>GET</code>", body_style), Paragraph("<code>/api/history</code>", body_style), Paragraph("Retrieve time-series history (today, 7d, 30d).", body_style)],
        [Paragraph("<code>GET</code>", body_style), Paragraph("<code>/api/model/metrics</code>", body_style), Paragraph("Fetch trained Keras DNN evaluation metrics & loss plots.", body_style)]
    ]
    t_api = Table(api_data, colWidths=[0.8*inch, 2.4*inch, 3.6*inch])
    t_api.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BG_LIGHT),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_api)
    story.append(Spacer(1, 12))

    # 7. How to Run Instructions
    story.append(Paragraph("7. How to Run the Project", h1_style))
    run_cmd = (
        "# 1. Start FastAPI Backend (Terminal 1)\n"
        "source venv/bin/activate\n"
        "uvicorn backend.main:app --reload --port 8000\n\n"
        "# 2. Start IoT Telemetry Simulator (Terminal 2)\n"
        "source venv/bin/activate\n"
        "python iot/simulator.py\n\n"
        "# 3. Start React Frontend Dashboard (Terminal 3)\n"
        "cd frontend\n"
        "npm run dev"
    )
    story.append(Paragraph(run_cmd.replace("\n", "<br/>").replace(" ", "&nbsp;"), code_style))

    # Build Document with custom canvas
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully generated at: {filename}")

if __name__ == "__main__":
    create_pdf()
