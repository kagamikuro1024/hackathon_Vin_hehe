"""
Script tạo file DOCX kế hoạch phân công chi tiết cho Datathon 2026.
Chạy: python tao_ke_hoach.py
Output: ke_hoach_datathon_2026.docx
"""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import datetime

doc = Document()

# ── Styles ──────────────────────────────────────────────────────────────
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(12)
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.line_spacing = 1.15

def set_cell_shading(cell, color):
    """Tô màu nền cho ô trong bảng."""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def add_styled_table(doc, headers, rows, col_widths=None, header_color="1F4E79"):
    """Tạo bảng có header màu và viền."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    # Header
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.size = Pt(11)
        set_cell_shading(cell, header_color)

    # Data rows
    for r_idx, row_data in enumerate(rows):
        for c_idx, val in enumerate(row_data):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = str(val)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(11)
            if r_idx % 2 == 1:
                set_cell_shading(cell, "DAEEF3")

    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)
    return table


# ══════════════════════════════════════════════════════════════════════════
# TRANG BÌA
# ══════════════════════════════════════════════════════════════════════════
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("\n\n\n\n")

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("KẾ HOẠCH PHÂN CÔNG CÔNG VIỆC")
run.bold = True
run.font.size = Pt(26)
run.font.color.rgb = RGBColor(31, 78, 121)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run("DATATHON 2026 — THE GRIDBREAKERS\nVòng 1")
run.font.size = Pt(18)
run.font.color.rgb = RGBColor(89, 89, 89)

doc.add_paragraph()
info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = info.add_run("Tổ chức bởi: VinTelligence — VinUni DS&AI Club")
run.font.size = Pt(13)
run.font.italic = True

doc.add_paragraph()
date_p = doc.add_paragraph()
date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = date_p.add_run(f"Ngày lập: {datetime.date.today().strftime('%d/%m/%Y')}")
run.font.size = Pt(13)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════
# MỤC LỤC
# ══════════════════════════════════════════════════════════════════════════
doc.add_heading("MỤC LỤC", level=1)
toc_items = [
    "1. Tổng quan cuộc thi",
    "2. Thành viên nhóm & Thế mạnh",
    "3. Cấu trúc đề thi & Thang điểm",
    "4. Dữ liệu được cung cấp",
    "5. Phân công chi tiết theo Phần thi",
    "   5.1 Phần 1 — Trắc nghiệm (20đ)",
    "   5.2 Phần 2 — Trực quan hoá & Phân tích EDA (60đ)",
    "   5.3 Phần 3 — Mô hình Dự báo Doanh thu (20đ)",
    "6. Timeline tổng thể (Gantt Chart)",
    "7. Bảng phân công theo từng thành viên",
    "8. Deliverables & Checklist nộp bài",
    "9. Quy tắc phối hợp & Giao tiếp",
]
for item in toc_items:
    p = doc.add_paragraph(item)
    p.paragraph_format.space_after = Pt(2)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════
# 1. TỔNG QUAN CUỘC THI
# ══════════════════════════════════════════════════════════════════════════
doc.add_heading("1. Tổng quan cuộc thi", level=1)
doc.add_paragraph(
    "DATATHON 2026 — The Gridbreakers là cuộc thi khoa học dữ liệu đầu tiên tại VinUniversity, "
    "do VinTelligence (VinUni DS&AI Club) tổ chức. Cuộc thi tập trung vào việc phân tích dữ liệu "
    "kinh doanh thương mại điện tử thời trang tại Việt Nam (2012–2022) và dự báo doanh thu tương lai."
)
doc.add_paragraph(
    "Bộ dữ liệu bao gồm 15 file CSV, chia thành 4 lớp: Master (sản phẩm, khách hàng, khuyến mãi, "
    "địa lý), Transaction (đơn hàng, chi tiết, thanh toán, vận chuyển, trả hàng, đánh giá), "
    "Analytical (doanh thu) và Operational (tồn kho, lưu lượng web)."
)

doc.add_heading("Mục tiêu:", level=2)
bullets = [
    "Phần 1: Trả lời 10 câu hỏi trắc nghiệm bằng tính toán từ dữ liệu (20 điểm)",
    "Phần 2: Trực quan hoá và phân tích EDA chuyên sâu (60 điểm — TRỌNG ĐIỂM)",
    "Phần 3: Xây dựng mô hình dự báo Revenue & COGS (20 điểm)",
]
for b in bullets:
    doc.add_paragraph(b, style='List Bullet')

# ══════════════════════════════════════════════════════════════════════════
# 2. THÀNH VIÊN NHÓM
# ══════════════════════════════════════════════════════════════════════════
doc.add_heading("2. Thành viên nhóm & Thế mạnh", level=1)
add_styled_table(doc,
    ["STT", "Tên", "Vai trò chính", "Thế mạnh", "Phần phụ trách chính"],
    [
        ["1", "Khải", "Data Explorer", "Chuyên gia data + Khám phá dữ liệu", "Phần 1 (MCQ) + EDA khám phá"],
        ["2", "Trung", "Visualizer & Reporter", "Làm sạch, trực quan hoá dữ liệu & báo cáo", "Phần 2 (EDA) + Báo cáo NeurIPS"],
        ["3", "Đạt", "ML Engineer", "Mô hình học máy + Dự đoán", "Phần 3 (Forecasting Model)"],
        ["4", "Hùng", "Business Analyst", "Chuyên gia kinh tế", "Phần 2 (Insight kinh doanh) + Đề xuất"],
    ],
    col_widths=[1.5, 2.5, 3.5, 5, 5],
)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════
# 3. CẤU TRÚC ĐỀ THI
# ══════════════════════════════════════════════════════════════════════════
doc.add_heading("3. Cấu trúc đề thi & Thang điểm", level=1)
add_styled_table(doc,
    ["Phần", "Nội dung", "Điểm", "Tỷ trọng", "Ưu tiên"],
    [
        ["1", "Câu hỏi Trắc nghiệm (10 câu)", "20", "20%", "★★★"],
        ["2", "Trực quan hoá & Phân tích EDA", "60", "60%", "★★★★★"],
        ["3", "Mô hình Dự báo Doanh thu", "20", "20%", "★★★★"],
    ],
    col_widths=[1.5, 6, 2, 2.5, 3],
)
doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run("⚠ LƯU Ý CHIẾN LƯỢC: ")
run.bold = True
run.font.color.rgb = RGBColor(192, 0, 0)
p.add_run("Phần 2 chiếm 60% tổng điểm → Đây là phần TRỌNG ĐIỂM cần đầu tư nhiều nhất. "
           "Cần đạt cấp độ Prescriptive nhất quán để điểm cao nhất.")

# ══════════════════════════════════════════════════════════════════════════
# 4. DỮ LIỆU
# ══════════════════════════════════════════════════════════════════════════
doc.add_heading("4. Dữ liệu được cung cấp", level=1)
add_styled_table(doc,
    ["#", "File", "Lớp", "Mô tả", "Dung lượng"],
    [
        ["1", "products.csv", "Master", "Danh mục sản phẩm (id, name, category, segment, size, color, price, cogs)", "~190 KB"],
        ["2", "customers.csv", "Master", "Thông tin khách hàng (id, zip, city, signup_date, gender, age_group, channel)", "~7 MB"],
        ["3", "promotions.csv", "Master", "Chương trình khuyến mãi (promo_id, type, discount, dates, channel...)", "~4 KB"],
        ["4", "geography.csv", "Master", "Mã bưu chính, thành phố, vùng, quận/huyện", "~1.4 MB"],
        ["5", "orders.csv", "Transaction", "Đơn hàng (order_id, date, customer, status, payment_method, device, source)", "~46 MB"],
        ["6", "order_items.csv", "Transaction", "Chi tiết đơn hàng (order_id, product_id, qty, unit_price, discount, promo)", "~24 MB"],
        ["7", "payments.csv", "Transaction", "Thanh toán 1:1 với đơn hàng (method, value, installments)", "~18 MB"],
        ["8", "shipments.csv", "Transaction", "Vận chuyển (ship_date, delivery_date, shipping_fee)", "~20 MB"],
        ["9", "returns.csv", "Transaction", "Trả hàng (return_date, reason, quantity, refund)", "~2.3 MB"],
        ["10", "reviews.csv", "Transaction", "Đánh giá sản phẩm (rating 1-5, review_title)", "~6.8 MB"],
        ["11", "sales.csv", "Analytical", "Doanh thu train: 04/07/2012 – 31/12/2022", "~130 KB"],
        ["12", "sample_submission.csv", "Analytical", "Mẫu nộp bài: 01/01/2023 – 01/07/2024", "~19 KB"],
        ["13", "inventory.csv", "Operational", "Tồn kho cuối tháng (stock, received, sold, stockout...)", "~5.7 MB"],
        ["14", "web_traffic.csv", "Operational", "Lưu lượng truy cập web (sessions, visitors, bounce_rate...)", "~209 KB"],
    ],
    col_widths=[1, 3.5, 2.5, 7, 2],
)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════
# 5. PHÂN CÔNG CHI TIẾT
# ══════════════════════════════════════════════════════════════════════════
doc.add_heading("5. Phân công chi tiết theo Phần thi", level=1)

# ─── 5.1 Phần 1 ───
doc.add_heading("5.1 Phần 1 — Trắc nghiệm (20 điểm, 2đ/câu)", level=2)
doc.add_paragraph(
    "Mỗi câu yêu cầu tính toán trực tiếp từ dữ liệu. KHÔNG trừ điểm câu sai → trả lời TẤT CẢ."
)

p = doc.add_paragraph()
run = p.add_run("Người phụ trách chính: Khải")
run.bold = True
p.add_run(" (Trung review lại kết quả)")

doc.add_heading("Chi tiết từng câu hỏi:", level=3)

mcq_tasks = [
    ["Q1", "Trung vị inter-order gap (khách > 1 đơn)", "orders.csv", "Khải",
     "1. Lọc customer có >1 đơn\n2. Sort theo customer_id, order_date\n3. Tính gap giữa 2 đơn liên tiếp\n4. Tính median toàn bộ gap"],
    ["Q2", "Segment có tỷ suất lợi nhuận gộp TB cao nhất", "products.csv", "Khải",
     "1. Tính margin = (price - cogs) / price cho mỗi SP\n2. Groupby segment → mean margin\n3. Chọn segment max"],
    ["Q3", "Lý do trả hàng nhiều nhất cho Streetwear", "returns + products", "Khải",
     "1. Join returns với products ON product_id\n2. Lọc category == 'Streetwear'\n3. value_counts('return_reason')"],
    ["Q4", "Traffic source có bounce_rate TB thấp nhất", "web_traffic.csv", "Khải",
     "1. Groupby traffic_source → mean bounce_rate\n2. Chọn source có min"],
    ["Q5", "Tỷ lệ % dòng order_items có promo", "order_items.csv", "Khải",
     "1. Đếm dòng promo_id != null\n2. Chia cho tổng số dòng * 100"],
    ["Q6", "Age group có avg orders/customer cao nhất", "customers + orders", "Trung",
     "1. Join customers với orders (count per customer)\n2. Lọc age_group != null\n3. Groupby age_group → mean(order_count)"],
    ["Q7", "Region có tổng Revenue cao nhất", "orders + order_items + geography", "Trung",
     "1. Tính revenue per order từ order_items\n2. Join orders → geography lấy region\n3. Groupby region → sum revenue"],
    ["Q8", "Payment method phổ biến nhất cho cancelled orders", "orders.csv", "Trung",
     "1. Lọc order_status == 'cancelled'\n2. value_counts('payment_method')"],
    ["Q9", "Size có tỷ lệ trả hàng cao nhất", "returns + order_items + products", "Hùng",
     "1. Join products để lấy size\n2. Đếm returns theo size / đếm order_items theo size"],
    ["Q10", "Installment có avg payment_value cao nhất", "payments.csv", "Hùng",
     "1. Groupby installments → mean payment_value\n2. Chọn max"],
]

add_styled_table(doc,
    ["Câu", "Nội dung", "Dữ liệu cần", "Người làm", "Các bước thực hiện"],
    mcq_tasks,
    col_widths=[1, 4, 3, 2, 7],
)

doc.add_page_break()

# ─── 5.2 Phần 2 ───
doc.add_heading("5.2 Phần 2 — Trực quan hoá & Phân tích EDA (60 điểm)", level=2)

p = doc.add_paragraph()
run = p.add_run("ĐÂY LÀ PHẦN QUAN TRỌNG NHẤT (60% TỔNG ĐIỂM)")
run.bold = True
run.font.color.rgb = RGBColor(192, 0, 0)
run.font.size = Pt(13)

doc.add_heading("Tiêu chí đánh giá:", level=3)
add_styled_table(doc,
    ["Tiêu chí", "Điểm tối đa", "Yêu cầu chính"],
    [
        ["Chất lượng trực quan hoá", "15", "Biểu đồ có title, label, chú thích đầy đủ; loại chart phù hợp; thẩm mỹ tốt"],
        ["Chiều sâu phân tích", "25", "Bao phủ 4 cấp: Descriptive → Diagnostic → Predictive → Prescriptive"],
        ["Insight kinh doanh", "15", "Phát hiện có giá trị thực tiễn; đề xuất hành động cụ thể & định lượng"],
        ["Tính sáng tạo & kể chuyện", "5", "Góc nhìn độc đáo; kết hợp nhiều bảng dữ liệu; mạch trình bày coherent"],
    ],
    col_widths=[4, 2.5, 10],
)

doc.add_paragraph()
doc.add_heading("A. Góc phân tích đề xuất & Phân công:", level=3)

eda_blocks = [
    {
        "title": "Phân tích 1: Tổng quan Doanh thu & Xu hướng tăng trưởng",
        "level": "Descriptive → Predictive",
        "owner": "Trung (lead) + Hùng (insight kinh tế)",
        "tasks": [
            "Biểu đồ Revenue theo thời gian (daily, monthly, yearly) — nhận diện trend & mùa vụ",
            "Heatmap Revenue theo tháng × năm: phát hiện mùa cao/thấp điểm",
            "Phân tích YoY growth rate — xác định giai đoạn tăng trưởng/đình trệ",
            "Tỷ suất lợi nhuận gộp (Revenue - COGS)/Revenue theo thời gian",
            "Ngoại suy xu hướng Revenue cho 2023–2024 (dùng moving average + trend)",
            "→ Hùng: Giải thích nguyên nhân kinh tế (COVID, mùa lễ, inflation...)",
        ],
    },
    {
        "title": "Phân tích 2: Phân khúc Khách hàng & Hành vi mua sắm",
        "level": "Descriptive → Diagnostic → Prescriptive",
        "owner": "Khải (lead) + Hùng (insight)",
        "tasks": [
            "Phân bổ khách hàng theo: gender, age_group, acquisition_channel, region",
            "Phân tích RFM (Recency, Frequency, Monetary) theo nhóm khách hàng",
            "Customer Lifetime Value (CLV) theo phân khúc → đâu là nhóm KH giá trị nhất?",
            "Tỷ lệ churn: khách không quay lại sau X tháng — theo channel, age_group",
            "Cohort analysis: Retention rate theo tháng đăng ký",
            "→ Hùng: Đề xuất chiến lược giữ chân KH, phân bổ ngân sách marketing",
        ],
    },
    {
        "title": "Phân tích 3: Hiệu quả Sản phẩm & Danh mục",
        "level": "Descriptive → Diagnostic → Prescriptive",
        "owner": "Khải (lead) + Trung (visualization)",
        "tasks": [
            "Top 10 sản phẩm/danh mục bán chạy nhất (theo doanh thu & số lượng)",
            "Scatter plot: Price vs. Quantity sold → phát hiện elasticity",
            "Phân tích tỷ lệ trả hàng theo category, size, price range → root cause",
            "Rating trung bình theo category → sản phẩm nào cần cải thiện?",
            "Cross-sell analysis: sản phẩm nào thường mua cùng nhau?",
            "→ Đề xuất: Optimize product mix, pricing strategy, size recommendation",
        ],
    },
    {
        "title": "Phân tích 4: Hiệu quả Khuyến mãi & Marketing",
        "level": "Diagnostic → Prescriptive",
        "owner": "Hùng (lead) + Khải (data)",
        "tasks": [
            "So sánh doanh thu đơn có promo vs. không promo → ROI khuyến mãi",
            "Phân tích Discount depth vs. Revenue uplift vs. Return rate",
            "Hiệu quả từng kênh marketing (order_source): conversion rate, avg order value",
            "Web traffic analysis: sessions → orders conversion funnel",
            "Bounce rate theo traffic_source → kênh nào quality traffic tốt nhất?",
            "→ Đề xuất: Phân bổ ngân sách marketing tối ưu, chiến lược promo",
        ],
    },
    {
        "title": "Phân tích 5: Vận hành — Tồn kho & Logistics",
        "level": "Diagnostic → Prescriptive",
        "owner": "Trung (lead) + Hùng (insight)",
        "tasks": [
            "Phân tích stockout frequency theo category → sản phẩm nào hay hết hàng?",
            "Mối quan hệ stockout_days vs. Revenue (mất doanh thu do hết hàng)",
            "Overstock analysis: chi phí tồn kho dư thừa theo segment",
            "Thời gian giao hàng: delivery_time = delivery_date - ship_date theo region",
            "Tỷ lệ trả hàng theo thời gian giao hàng → giao chậm = trả hàng nhiều hơn?",
            "→ Đề xuất: Tối ưu inventory reorder, giảm stockout & overstock, cải thiện delivery",
        ],
    },
    {
        "title": "Phân tích 6: Phân tích Địa lý & Kênh bán hàng",
        "level": "Descriptive → Prescriptive",
        "owner": "Trung (visualization) + Hùng (insight)",
        "tasks": [
            "Bản đồ nhiệt doanh thu theo region/city",
            "So sánh hiệu suất kênh: mobile vs. desktop vs. tablet",
            "Payment method preferences theo region → phát hiện khác biệt vùng miền",
            "→ Đề xuất: Mở rộng thị trường, tùy chỉnh chiến lược theo khu vực",
        ],
    },
]

for block in eda_blocks:
    p = doc.add_paragraph()
    run = p.add_run(f"▸ {block['title']}")
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(31, 78, 121)
    
    p = doc.add_paragraph()
    p.add_run(f"Cấp độ phân tích: ").bold = True
    p.add_run(block["level"])
    
    p = doc.add_paragraph()
    p.add_run(f"Người phụ trách: ").bold = True
    p.add_run(block["owner"])
    
    for task in block["tasks"]:
        doc.add_paragraph(task, style='List Bullet')

doc.add_page_break()

doc.add_heading("B. Quy cách trình bày Biểu đồ (Trung phụ trách):", level=3)
vis_rules = [
    "Mỗi biểu đồ PHẢI có: Title rõ ràng, nhãn trục X/Y, legend, chú thích (annotation)",
    "Font chữ: min 10pt cho label, 12pt cho title",
    "Color palette: sử dụng palette nhất quán (khuyến nghị: seaborn 'husl' hoặc 'Set2')",
    "Mỗi biểu đồ kèm 1 đoạn phân tích (3–5 câu): What → Why → So what → Action",
    "Export định dạng: PNG 300dpi hoặc SVG cho báo cáo NeurIPS",
    "Tổng cộng: tối thiểu 15–20 biểu đồ chất lượng cao",
]
for r in vis_rules:
    doc.add_paragraph(r, style='List Bullet')

doc.add_page_break()

# ─── 5.3 Phần 3 ───
doc.add_heading("5.3 Phần 3 — Mô hình Dự báo Doanh thu (20 điểm)", level=2)

p = doc.add_paragraph()
run = p.add_run("Người phụ trách chính: Đạt")
run.bold = True
p.add_run(" (Khải hỗ trợ feature engineering, Hùng hỗ trợ business interpretation)")

doc.add_heading("Bối cảnh:", level=3)
doc.add_paragraph(
    "Dự báo cột Revenue và COGS cho giai đoạn 01/01/2023 – 01/07/2024 (548 ngày). "
    "Đánh giá bằng 3 metrics: MAE, RMSE, R². Nộp file submission.csv trên Kaggle."
)

doc.add_heading("Ràng buộc bắt buộc:", level=3)
constraints = [
    "KHÔNG được dùng Revenue/COGS từ tập test làm đặc trưng (data leakage → bị LOẠI)",
    "KHÔNG dùng dữ liệu ngoài bộ dữ liệu cung cấp",
    "Phải đính kèm toàn bộ mã nguồn, đặt random seed → tái lập được kết quả",
    "Báo cáo phải có: SHAP values / feature importances + giải thích bằng ngôn ngữ kinh doanh",
]
for c in constraints:
    doc.add_paragraph(c, style='List Bullet')

doc.add_heading("Pipeline đề xuất (Đạt thực hiện):", level=3)

pipeline_steps = [
    ["Bước 1", "Chuẩn bị dữ liệu", "Đạt + Khải",
     "• Load sales.csv (train) và sample_submission.csv (test template)\n"
     "• Kiểm tra missing values, outliers\n"
     "• Merge với các bảng phụ: inventory, web_traffic, orders aggregation..."],
    ["Bước 2", "Feature Engineering", "Đạt + Khải",
     "• Time features: year, month, day, day_of_week, day_of_year, is_weekend, quarter\n"
     "• Lag features: Revenue t-1, t-7, t-30, t-365\n"
     "• Rolling features: rolling_mean_7d, rolling_mean_30d, rolling_std_7d\n"
     "• Seasonal decomposition features\n"
     "• External: inventory aggregation (total stock, stockout count), web_traffic aggregation\n"
     "• Promo indicators: có khuyến mãi đang diễn ra không?\n"
     "• Holiday/event dummies: Tết, Black Friday, 11/11, etc."],
    ["Bước 3", "Baseline Models", "Đạt",
     "• Model 1: Seasonal Average + Trend (đã có baseline)\n"
     "• Model 2: ARIMA / SARIMA\n"
     "• Model 3: Prophet (Facebook)\n"
     "• Model 4: LightGBM / XGBoost regression\n"
     "• Model 5: LSTM / Neural Network (nếu đủ thời gian)"],
    ["Bước 4", "Cross-Validation", "Đạt",
     "• Time Series Split (KHÔNG dùng random split → tránh leakage)\n"
     "• Expanding window hoặc sliding window CV\n"
     "• Đánh giá trên: MAE, RMSE, R²\n"
     "• So sánh các model → chọn champion model"],
    ["Bước 5", "Ensemble & Tuning", "Đạt",
     "• Stacking/Blending các model tốt nhất\n"
     "• Hyperparameter tuning (Optuna / GridSearch)\n"
     "• Post-processing: smooth predictions, clip negative values"],
    ["Bước 6", "Explainability", "Đạt + Hùng",
     "• SHAP values cho feature importance\n"
     "• Partial Dependence Plots cho các features quan trọng\n"
     "• Hùng: Diễn giải kết quả bằng ngôn ngữ kinh doanh trong báo cáo"],
    ["Bước 7", "Submit & Iterate", "Đạt",
     "• Tạo submission.csv đúng format (Date, Revenue, COGS)\n"
     "• Giữ nguyên thứ tự như sample_submission.csv\n"
     "• Submit lên Kaggle → kiểm tra score\n"
     "• Iterate: cải thiện features / model based on leaderboard feedback"],
]

add_styled_table(doc,
    ["Bước", "Công việc", "Người thực hiện", "Chi tiết"],
    pipeline_steps,
    col_widths=[1.5, 3, 3, 9],
)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════
# 6. TIMELINE
# ══════════════════════════════════════════════════════════════════════════
doc.add_heading("6. Timeline tổng thể", level=1)
doc.add_paragraph(
    "Giả sử có 7-10 ngày để hoàn thành. Dưới đây là timeline đề xuất:"
)

timeline = [
    ["Ngày 1–2", "Setup & Khám phá", "Tất cả",
     "• Clone repo, setup môi trường Python\n"
     "• Load tất cả CSV, kiểm tra shape, dtypes, nulls\n"
     "• Khải: Khám phá sơ bộ tất cả bảng, ghi chú data quality issues\n"
     "• Trung: Bắt đầu data cleaning pipeline"],
    ["Ngày 2–3", "Phần 1: MCQ", "Khải + Trung + Hùng",
     "• Khải: Tính toán Q1–Q5\n"
     "• Trung: Tính toán Q6–Q8\n"
     "• Hùng: Tính toán Q9–Q10\n"
     "• Cross-verify đáp án với nhau"],
    ["Ngày 3–5", "Phần 2: EDA", "Trung + Khải + Hùng",
     "• Khải: Phân tích 2 (Khách hàng) + Phân tích 3 (Sản phẩm)\n"
     "• Trung: Phân tích 1 (Doanh thu) + Phân tích 5 (Vận hành) + Phân tích 6 (Địa lý)\n"
     "• Hùng: Phân tích 4 (Marketing) + Viết insight kinh doanh cho TẤT CẢ\n"
     "• Polish: Đảm bảo mỗi chart có annotation, narrative"],
    ["Ngày 3–6", "Phần 3: Model", "Đạt (+ Khải hỗ trợ)",
     "• Đạt: Feature engineering + baseline models\n"
     "• Đạt: Cross-validation + model comparison\n"
     "• Đạt: Ensemble + tuning\n"
     "• Submit Kaggle lần đầu vào Ngày 4–5"],
    ["Ngày 6–7", "Báo cáo NeurIPS", "Trung (lead) + Hùng + Đạt",
     "• Trung: Layout báo cáo LaTeX NeurIPS (max 4 trang)\n"
     "• Trung: Insert biểu đồ EDA chất lượng nhất\n"
     "• Hùng: Viết phần insight kinh doanh + đề xuất\n"
     "• Đạt: Viết phần methodology + kết quả model + SHAP"],
    ["Ngày 7–8", "Review & Submit", "Tất cả",
     "• Cross-review toàn bộ bài nộp\n"
     "• Đạt: Submit Kaggle cuối cùng (cải thiện thêm nếu có thể)\n"
     "• Trung: Finalize PDF báo cáo\n"
     "• Nộp form chính thức: Kaggle link + PDF + GitHub link + thẻ SV"],
]

add_styled_table(doc,
    ["Thời gian", "Mốc công việc", "Người thực hiện", "Chi tiết"],
    timeline,
    col_widths=[2.5, 3, 3, 8.5],
)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════
# 7. BẢNG PHÂN CÔNG THEO TỪNG THÀNH VIÊN
# ══════════════════════════════════════════════════════════════════════════
doc.add_heading("7. Bảng phân công theo từng thành viên", level=1)

# ─── KHẢI ───
doc.add_heading("7.1 Khải — Data Explorer", level=2)
khai_tasks = [
    ["1", "Khám phá dữ liệu tổng quan", "Ngày 1-2", "Cao",
     "Load 15 CSV, kiểm tra shape/dtypes/nulls/duplicates; viết data profile report"],
    ["2", "Giải MCQ Q1–Q5", "Ngày 2-3", "Cao",
     "Code tính toán từng câu MCQ, document kết quả + code rõ ràng"],
    ["3", "EDA: Phân khúc khách hàng", "Ngày 3-5", "Rất cao",
     "Phân tích RFM, CLV, Cohort Analysis; visualization cho báo cáo"],
    ["4", "EDA: Hiệu quả sản phẩm", "Ngày 3-5", "Rất cao",
     "Top products/categories, price elasticity, return rate analysis, cross-sell"],
    ["5", "Hỗ trợ Đạt: Feature Engineering", "Ngày 3-5", "Cao",
     "Aggregate daily-level features từ orders, inventory, web_traffic cho model"],
    ["6", "Review MCQ & cross-verify", "Ngày 3", "Trung bình",
     "So sánh kết quả MCQ với Trung và Hùng"],
]
add_styled_table(doc,
    ["#", "Công việc", "Timeline", "Mức ưu tiên", "Chi tiết"],
    khai_tasks,
    col_widths=[0.8, 4, 2, 2, 8],
)

doc.add_paragraph()

# ─── TRUNG ───
doc.add_heading("7.2 Trung — Visualizer & Reporter", level=2)
trung_tasks = [
    ["1", "Data Cleaning Pipeline", "Ngày 1-2", "Cao",
     "Xử lý nulls, duplicates, dtypes; standardize date formats; merge key lookups"],
    ["2", "Giải MCQ Q6–Q8", "Ngày 2-3", "Cao",
     "Code tính toán, cross-verify với Khải"],
    ["3", "EDA: Doanh thu & Xu hướng", "Ngày 3-5", "Rất cao",
     "Time series plots, heatmaps, YoY growth, margin analysis; annotation đầy đủ"],
    ["4", "EDA: Vận hành & Logistics", "Ngày 3-5", "Rất cao",
     "Stockout analysis, delivery time, return correlation"],
    ["5", "EDA: Phân tích Địa lý", "Ngày 4-5", "Cao",
     "Regional heatmap, device comparison, payment preferences by region"],
    ["6", "Viết báo cáo NeurIPS (LaTeX)", "Ngày 6-7", "Rất cao",
     "Layout 4 trang: EDA (2 trang) + Model (1.5 trang) + Conclusion (0.5 trang)"],
    ["7", "Polish tất cả biểu đồ", "Ngày 5-6", "Cao",
     "Thống nhất style, font, color palette; export 300dpi"],
    ["8", "Finalize & Submit", "Ngày 7-8", "Rất cao",
     "PDF final, GitHub README, form nộp bài"],
]
add_styled_table(doc,
    ["#", "Công việc", "Timeline", "Mức ưu tiên", "Chi tiết"],
    trung_tasks,
    col_widths=[0.8, 4, 2, 2, 8],
)

doc.add_paragraph()

# ─── ĐẠT ───
doc.add_heading("7.3 Đạt — ML Engineer", level=2)
dat_tasks = [
    ["1", "Setup pipeline & load data", "Ngày 1-2", "Cao",
     "Load sales.csv, sample_submission.csv; EDA sơ bộ time series"],
    ["2", "Feature Engineering", "Ngày 3-4", "Rất cao",
     "Time features, lag/rolling features, external features (inventory, web_traffic, promo)"],
    ["3", "Baseline Models", "Ngày 3-4", "Rất cao",
     "ARIMA/SARIMA, Prophet, LightGBM/XGBoost; Revenue & COGS riêng biệt"],
    ["4", "Cross-Validation (Time Series)", "Ngày 4-5", "Rất cao",
     "Expanding/sliding window; compute MAE, RMSE, R² cho mỗi fold"],
    ["5", "Ensemble & Hyperparameter Tuning", "Ngày 5-6", "Cao",
     "Stacking/blending; Optuna tuning; post-processing (clip negatives, smoothing)"],
    ["6", "SHAP & Feature Importance", "Ngày 6", "Cao",
     "SHAP summary plot, dependence plots cho top features; gửi Hùng diễn giải"],
    ["7", "Submit Kaggle (nhiều lần)", "Ngày 4-7", "Rất cao",
     "Tạo submission.csv đúng format → submit → iterate based on leaderboard"],
    ["8", "Viết phần Model trong báo cáo", "Ngày 6-7", "Cao",
     "Methodology, experiment results, comparison table, SHAP interpretation"],
]
add_styled_table(doc,
    ["#", "Công việc", "Timeline", "Mức ưu tiên", "Chi tiết"],
    dat_tasks,
    col_widths=[0.8, 4, 2, 2, 8],
)

doc.add_paragraph()

# ─── HÙNG ───
doc.add_heading("7.4 Hùng — Business Analyst / Chuyên gia Kinh tế", level=2)
hung_tasks = [
    ["1", "Giải MCQ Q9–Q10", "Ngày 2-3", "Cao",
     "Tính toán từ returns + products + payments"],
    ["2", "EDA: Phân tích Marketing & Khuyến mãi", "Ngày 3-5", "Rất cao",
     "Promo ROI, discount analysis, channel performance, web traffic conversion"],
    ["3", "Viết insight kinh doanh cho TẤT CẢ phân tích", "Ngày 4-6", "Rất cao",
     "Mỗi biểu đồ kèm: Key findings + Business implications + Actionable recommendations"],
    ["4", "Phân tích Prescriptive (đề xuất hành động)", "Ngày 5-6", "Rất cao",
     "Đề xuất cụ thể, định lượng: tăng ngân sách kênh X%, giảm tồn kho Y category..."],
    ["5", "Diễn giải SHAP / Feature Importance", "Ngày 6-7", "Cao",
     "Giải thích kết quả model bằng ngôn ngữ kinh doanh cho báo cáo"],
    ["6", "Review toàn bộ báo cáo — góc nhìn kinh tế", "Ngày 7", "Cao",
     "Đảm bảo tất cả insight & đề xuất đều khả thi và có logic kinh tế"],
]
add_styled_table(doc,
    ["#", "Công việc", "Timeline", "Mức ưu tiên", "Chi tiết"],
    hung_tasks,
    col_widths=[0.8, 5, 2, 2, 8],
)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════
# 8. DELIVERABLES
# ══════════════════════════════════════════════════════════════════════════
doc.add_heading("8. Deliverables & Checklist nộp bài", level=1)

deliverables = [
    ["1", "submission.csv", "Đạt", "File dự báo nộp Kaggle — đúng format sample_submission.csv"],
    ["2", "Kaggle submission", "Đạt", "Submit trên: kaggle.com/competitions/datathon-2026-round-1"],
    ["3", "Báo cáo NeurIPS (PDF)", "Trung", "Max 4 trang + references/appendix; template NeurIPS 2025"],
    ["4", "GitHub Repository", "Trung", "Chứa: notebooks, code, submission, README.md — public hoặc cấp quyền BTC"],
    ["5", "Form nộp bài", "Trung", "Đáp án MCQ + PDF + GitHub link + Kaggle link + ảnh thẻ SV"],
    ["6", "Ảnh thẻ sinh viên", "Tất cả", "Mỗi thành viên gửi ảnh thẻ SV cho Trung compile"],
]
add_styled_table(doc,
    ["#", "Deliverable", "Người nộp", "Mô tả"],
    deliverables,
    col_widths=[1, 4, 2.5, 9],
)

doc.add_paragraph()

doc.add_heading("Checklist trước khi nộp:", level=3)
checklist = [
    "☐ 10 đáp án MCQ đã cross-verify",
    "☐ Notebook EDA clean, chạy được từ đầu đến cuối",
    "☐ Tối thiểu 15 biểu đồ chất lượng cao với annotation",
    "☐ Mỗi phân tích có đủ 4 cấp: Descriptive → Diagnostic → Predictive → Prescriptive",
    "☐ submission.csv đúng format, đúng số dòng, đúng thứ tự",
    "☐ Model code có random seed, reproducible",
    "☐ SHAP/feature importance có trong báo cáo + giải thích kinh doanh",
    "☐ Báo cáo NeurIPS ≤ 4 trang (không tính ref/appendix)",
    "☐ GitHub repo public + README.md mô tả cấu trúc",
    "☐ Kaggle submission link hoạt động",
    "☐ Ảnh thẻ SV đầy đủ 4 thành viên",
    "☐ Xác nhận tham gia Vòng Chung kết 23/05/2026 tại VinUni",
]
for c in checklist:
    doc.add_paragraph(c, style='List Bullet')

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════
# 9. QUY TẮC PHỐI HỢP
# ══════════════════════════════════════════════════════════════════════════
doc.add_heading("9. Quy tắc phối hợp & Giao tiếp", level=1)

rules = [
    ("Version Control", "Sử dụng GitHub — mỗi người làm trên branch riêng, merge vào main khi hoàn thành."),
    ("Naming Convention", "Đặt tên file: phan1_mcq.ipynb, phan2_eda.ipynb, phan3_model.ipynb, report.pdf"),
    ("Communication", "Group chat cập nhật tiến độ hàng ngày. Nếu bị stuck → báo ngay, không chờ deadline."),
    ("Code Review", "Mỗi phần hoàn thành → ít nhất 1 người khác review trước khi merge."),
    ("Data Handling", "KHÔNG sửa file CSV gốc. Mọi biến đổi thực hiện trong code."),
    ("Consistency", "Sử dụng chung color palette, font, figure size trong tất cả biểu đồ."),
    ("Daily Standup", "Mỗi tối: Báo cáo 3 điều: (1) Hôm nay làm gì? (2) Ngày mai làm gì? (3) Có vướng mắc gì?"),
]
for title, desc in rules:
    p = doc.add_paragraph()
    run = p.add_run(f"▸ {title}: ")
    run.bold = True
    p.add_run(desc)

doc.add_paragraph()
doc.add_paragraph()

# ── Footer ──
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("— HẾT —")
run.bold = True
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(31, 78, 121)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run(f"Tài liệu được tạo ngày {datetime.date.today().strftime('%d/%m/%Y')}")
run.font.italic = True

# ── Save ──
output_path = r"d:\gitHub\hakathon_Vin_AI\ke_hoach_datathon_2026.docx"
doc.save(output_path)
print(f"Done! Da tao file: {output_path}")
