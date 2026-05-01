# Datathon 2026 - Team Khải, Trung, Đạt, Hùng

Repository này chứa toàn bộ mã nguồn, notebook và báo cáo cho cuộc thi **Datathon 2026**.
Dự án tập trung vào phân tích hoạt động kinh doanh (EDA) và dự báo doanh thu, chi phí (COGS) cho một doanh nghiệp thương mại điện tử thời trang tại Việt Nam (2012-2022).

## Cấu trúc thư mục

- `Part2/`: Chứa các phân tích EDA, biểu đồ trực quan và báo cáo insights (`EDA_Report_New.md`, `eda_comprehensive.py`).
- `Work_Flow/`: **[ƯU TIÊN]** Pipeline dự báo chính (Structural EDA-Informed). Đạt điểm cao nhất nhờ kết hợp tri thức kinh doanh và hiệu chỉnh sai số (CV-Tuning).
- `kqua_pt3/`: Chứa mã nguồn dự báo thay thế (Advanced ML) với 100+ features (`part3_enhanced_fixed.py`).
- `Report/`: Báo cáo chi tiết định dạng LaTeX chuẩn NeurIPS (`neurips_report.tex`).

## Hướng dẫn chạy lại kết quả (Reproducibility)

### 1. Cài đặt môi trường
Đảm bảo bạn đã cài đặt Python 3.9+. Cài đặt các thư viện cần thiết bằng lệnh:
```bash
pip install -r Work_Flow/requirements_enhanced.txt
```

### 2. Chạy Phân tích EDA (Part 2)
```bash
cd Part2
python eda_comprehensive.py
```

### 3. Chạy Pipeline Dự báo Sales (Part 3) - Kết quả chính (High Score)
Chúng tôi cung cấp 2 hướng giải quyết, trong đó hướng **Work_Flow** là hướng tối ưu nhất:

**Lựa chọn 1: Structural EDA-Informed Pipeline (Đề xuất)**
Chạy script để thực hiện dự báo dựa trên cấu trúc thống kê và tri thức kinh doanh:
```bash
cd Work_Flow
python forecast_cv_tuned.py
```
*Kết quả sẽ được lưu tại `Work_Flow/outputs/submission_best.csv`.*

**Lựa chọn 2: Advanced ML Pipeline (Tham khảo)**
Nếu muốn kiểm tra hướng tiếp cận Machine Learning thuần túy:
```bash
cd kqua_pt3
python part3_enhanced_fixed.py
```

## Link Kaggle Submission
File kết quả cuối cùng được nộp lên hệ thống là **`Work_Flow/outputs/submission_best.csv`**.
Quá trình đánh giá chi tiết (MAE, RMSE, R²) được ghi nhận tại `Work_Flow/outputs/forecast_cv_tuned_benchmark.md`.
