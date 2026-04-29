"""
Script chuyển đổi file PDF sang Markdown
Giữ lại toàn bộ thông tin bao gồm text, bảng, và cấu trúc
"""

import pdfplumber
import os
import sys
from pathlib import Path
import re


class PDFToMarkdownConverter:
    """
    Class chuyên chuyển đổi PDF sang Markdown
    """
    
    def __init__(self, pdf_path):
        """
        Khởi tạo converter
        
        Args:
            pdf_path: Đường dẫn đến file PDF
        """
        self.pdf_path = pdf_path
        self.markdown_content = []
        
    def extract_text(self, text):
        """
        Xử lý text và thêm formatting
        
        Args:
            text: Đoạn text cần xử lý
            
        Returns:
            Text đã được xử lý
        """
        if not text:
            return ""
        
        # Xoá khoảng trắng thừa nhưng giữ lại newline
        text = text.strip()
        
        # Thay thế các ký tự đặc biệt
        text = text.replace("→", "→")
        text = text.replace("↔", "↔")
        text = text.replace("▶", "▸")
        
        return text
    
    def detect_heading_level(self, text):
        """
        Phát hiện mức độ heading dựa trên pattern
        
        Args:
            text: Nội dung text
            
        Returns:
            Số level (0 nếu không phải heading)
        """
        if not text:
            return 0
        
        text = text.strip()
        
        # Heading cấp 1: Toàn CAPS, ngắn, hoặc bắt đầu với số chương
        if re.match(r'^[A-Z\s\-—–]{3,}$', text) and len(text) < 60:
            return 1
        
        # Heading cấp 2: Pattern số.cái (1.1, 2.3)
        if re.match(r'^[0-9]+\.[0-9]+\s+', text):
            return 2
        
        # Heading cấp 2: Bắt đầu với symbol hoặc pattern "▸ "
        if text.startswith("▸ ") or text.startswith("▶ "):
            return 2
        
        # Heading cấp 3: Pattern 1.1.1
        if re.match(r'^[0-9]+\.[0-9]+\.[0-9]+\s+', text):
            return 3
        
        # Heading cấp 1: Title case, ngắn (dưới 50 ký tự)
        if re.match(r'^[A-Z][a-z\sàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]+$', text) and len(text) < 50 and len(text) > 5:
            return 1
        
        return 0
    
    def detect_list_item(self, text):
        """
        Phát hiện danh sách
        
        Args:
            text: Nội dung text
            
        Returns:
            True nếu là list item
        """
        if not text:
            return False
        
        text = text.strip()
        # Kiểm tra các ký tự bắt đầu danh sách
        return bool(re.match(r'^[•\-\*•]\s+', text)) or bool(re.match(r'^[0-9]+\)\s+', text))
    
    def table_to_markdown(self, table):
        """
        Chuyển đổi bảng PDF sang định dạng Markdown với formatting tốt hơn
        
        Args:
            table: List chứa dữ liệu bảng từ pdfplumber
            
        Returns:
            String Markdown của bảng
        """
        if not table or len(table) == 0:
            return ""
        
        markdown_table = []
        
        # Tính độ dài tối đa cho mỗi cột
        col_widths = []
        for col_idx in range(len(table[0])):
            max_width = 0
            for row in table:
                if col_idx < len(row) and row[col_idx]:
                    width = len(str(row[col_idx]).strip())
                    max_width = max(max_width, width)
            col_widths.append(max(max_width, 3))  # Tối thiểu 3 ký tự
        
        # Xử lý từng hàng
        for i, row in enumerate(table):
            # Làm sạch các cell
            cleaned_row = []
            for col_idx, cell in enumerate(row):
                if cell is None:
                    cleaned_row.append("")
                else:
                    cell_text = str(cell).strip()
                    # Xoá newline trong cell và thay thế bằng space
                    cell_text = cell_text.replace('\n', ' ')
                    # Xoá khoảng trắng thừa
                    cell_text = ' '.join(cell_text.split())
                    cleaned_row.append(cell_text)
            
            # Tạo dòng Markdown với padding
            markdown_row = "| " + " | ".join(cleaned_row) + " |"
            markdown_table.append(markdown_row)
            
            # Thêm dòng separator sau hàng đầu tiên (header) 
            if i == 0:
                separator = "|" + "|".join(["-" * (width + 2) for width in col_widths]) + "|"
                markdown_table.append(separator)
        
        return "\n".join(markdown_table)
    
    def add_heading(self, text, level=1):
        """
        Thêm heading vào markdown content
        
        Args:
            text: Nội dung heading
            level: Mức độ heading (1-6)
        """
        text = self.extract_text(text)
        if text:
            self.markdown_content.append(f"{'#' * level} {text}\n")
    
    def add_paragraph(self, text):
        """
        Thêm đoạn văn vào markdown content
        
        Args:
            text: Nội dung đoạn văn
        """
        text = self.extract_text(text)
        if text:
            self.markdown_content.append(f"{text}\n")
    
    def add_table(self, table_md):
        """
        Thêm bảng vào markdown content
        
        Args:
            table_md: Nội dung bảng định dạng Markdown
        """
        if table_md:
            self.markdown_content.append(f"{table_md}\n")
    
    def add_code_block(self, text, language=""):
        """
        Thêm code block vào markdown content
        
        Args:
            text: Nội dung code
            language: Ngôn ngữ lập trình
        """
        if text:
            self.markdown_content.append(f"```{language}\n{text}\n```\n")
    
    def add_blank_line(self):
        """Thêm dòng trống"""
        self.markdown_content.append("\n")
    
    def is_heading(self, text, bbox):
        """
        Xác định xem text có phải heading không dựa vào size và position
        
        Args:
            text: Nội dung text
            bbox: Bounding box của text
            
        Returns:
            True nếu là heading
        """
        if not text or not bbox:
            return False
        
        # Kiểm tra based on font size (height)
        height = bbox[3] - bbox[1]
        
        # Các đoạn text có chiều cao lớn và ngắn thường là heading
        return height > 12 and len(text) < 100
    
    def convert(self, output_path=None):
        """
        Chuyển đổi PDF sang Markdown
        
        Args:
            output_path: Đường dẫn lưu file Markdown (optional)
            
        Returns:
            Nội dung Markdown
        """
        print(f"🔄 Đang chuyển đổi: {self.pdf_path}")
        
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                total_pages = len(pdf.pages)
                print(f"📄 Tổng số trang: {total_pages}")
                
                for page_num, page in enumerate(pdf.pages, 1):
                    print(f"⏳ Đang xử lý trang {page_num}/{total_pages}...", end='\r')
                    
                    # Thêm trang break
                    if page_num > 1:
                        self.markdown_content.append(f"\n---\n## Trang {page_num}\n")
                    
                    # Trích xuất text và bảng từ trang
                    self._process_page(page)
                
                print(f"✅ Chuyển đổi hoàn tất!")
        
        except Exception as e:
            print(f"❌ Lỗi khi chuyển đổi: {str(e)}")
            return None
        
        # Lưu file nếu cung cấp output path
        if output_path:
            self.save(output_path)
        
        return self.get_content()
    
    def _process_page(self, page):
        """
        Xử lý một trang PDF - giữ nguyên định dạng
        
        Args:
            page: Trang PDF từ pdfplumber
        """
        # Trích xuất text
        text = page.extract_text()
        if text:
            # Chia thành các dòng
            lines = text.split('\n')
            last_was_blank = False
            
            for line in lines:
                original_line = line
                line = line.strip()
                
                # Giữ nguyên dòng trống (nhưng không lặp nhiều lần)
                if not line:
                    if not last_was_blank:
                        self.markdown_content.append("\n")
                        last_was_blank = True
                    continue
                
                last_was_blank = False
                
                # Phát hiện heading
                heading_level = self.detect_heading_level(line)
                if heading_level > 0:
                    self.add_heading(line, level=heading_level)
                    continue
                
                # Phát hiện danh sách
                if self.detect_list_item(line):
                    self.markdown_content.append(f"{line}\n")
                    continue
                
                # Nội dung bình thường
                self.add_paragraph(line)
        
        # Trích xuất bảng
        tables = page.extract_tables()
        if tables:
            for table in tables:
                table_md = self.table_to_markdown(table)
                if table_md:
                    self.markdown_content.append(f"\n{table_md}\n\n")
    
    def get_content(self):
        """
        Lấy nội dung Markdown đã tạo
        
        Returns:
            String chứa nội dung Markdown
        """
        return "".join(self.markdown_content)
    
    def save(self, output_path):
        """
        Lưu nội dung Markdown vào file
        
        Args:
            output_path: Đường dẫn lưu file
        """
        try:
            # Tạo thư mục nếu chưa tồn tại (chỉ nếu có path)
            dir_path = os.path.dirname(output_path)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(self.get_content())
            
            print(f"✅ Đã lưu file: {output_path}")
            return True
        
        except Exception as e:
            print(f"❌ Lỗi khi lưu file: {str(e)}")
            return False


class AdvancedPDFToMarkdownConverter(PDFToMarkdownConverter):
    """
    Version nâng cao của converter với xử lý tốt hơn
    """
    
    def __init__(self, pdf_path):
        super().__init__(pdf_path)
        self.toc = []  # Table of contents
        
    def convert(self, output_path=None, add_toc=True):
        """
        Chuyển đổi PDF sang Markdown với ToC
        
        Args:
            output_path: Đường dẫn lưu file
            add_toc: Có thêm Table of Contents không
            
        Returns:
            Nội dung Markdown
        """
        print(f"🔄 Đang chuyển đổi (Advanced Mode): {self.pdf_path}")
        
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                total_pages = len(pdf.pages)
                print(f"📄 Tổng số trang: {total_pages}")
                
                # Pass 1: Trích xuất toàn bộ nội dung
                for page_num, page in enumerate(pdf.pages, 1):
                    print(f"⏳ Đang xử lý trang {page_num}/{total_pages}...", end='\r')
                    self._process_page_advanced(page, page_num)
                
                print(f"✅ Chuyển đổi hoàn tất!")
        
        except Exception as e:
            print(f"❌ Lỗi: {str(e)}")
            return None
        
        # Lưu file
        if output_path:
            self.save(output_path)
        
        return self.get_content()
    
    def _process_page_advanced(self, page, page_num):
        """
        Xử lý trang với logic nâng cao - giữ nguyên định dạng
        
        Args:
            page: Trang PDF
            page_num: Số trang
        """
        # Trích xuất text với thông tin chi tiết
        try:
            # Lấy toàn bộ text từ trang
            text = page.extract_text()
            if text:
                # Xử lý từng dòng với phát hiện heading/list
                lines = text.split('\n')
                last_was_blank = False
                
                for line in lines:
                    original_line = line
                    line = line.strip()
                    
                    # Giữ nguyên dòng trống (nhưng không lặp nhiều lần)
                    if not line:
                        if not last_was_blank:
                            self.markdown_content.append("\n")
                            last_was_blank = True
                        continue
                    
                    last_was_blank = False
                    
                    # Phát hiện heading
                    heading_level = self.detect_heading_level(line)
                    if heading_level > 0:
                        self.add_heading(line, level=heading_level)
                        continue
                    
                    # Phát hiện danh sách
                    if self.detect_list_item(line):
                        self.markdown_content.append(f"{line}\n")
                        continue
                    
                    # Phát hiện mục lục
                    if re.match(r'^[0-9]+\s+[A-Z]', line):
                        self.toc.append((line, page_num))
                    
                    # Nội dung bình thường
                    self.add_paragraph(line)
            
            # Trích xuất bảng
            tables = page.extract_tables()
            if tables:
                for table_idx, table in enumerate(tables):
                    table_md = self.table_to_markdown(table)
                    if table_md:
                        self.markdown_content.append(f"\n{table_md}\n\n")
        
        except Exception as e:
            print(f"⚠️  Lỗi xử lý trang {page_num}: {str(e)}")


def main():
    """
    Hàm main để chạy script
    """
    # Configuration
    PDF_FILE = "dethi.pdf"  # Đổi tên file PDF nếu cần
    OUTPUT_FILE = "dethi.md"
    
    # Kiểm tra file PDF có tồn tại không
    if not os.path.exists(PDF_FILE):
        print(f"❌ File PDF không tồn tại: {PDF_FILE}")
        print(f"\n📝 Hãy sao chép file PDF vào workspace với tên: {PDF_FILE}")
        return
    
    # Tạo converter
    print("=" * 60)
    print("🚀 PDF to Markdown Converter")
    print("=" * 60)
    
    converter = AdvancedPDFToMarkdownConverter(PDF_FILE)
    
    # Chuyển đổi
    content = converter.convert(output_path=OUTPUT_FILE)
    
    if content:
        print(f"\n📊 Thống kê:")
        print(f"   - Tổng ký tự: {len(content):,}")
        print(f"   - Tổng dòng: {len(content.splitlines()):,}")
        print(f"\n✨ Chuyển đổi thành công!")
        print(f"📁 File đã lưu: {OUTPUT_FILE}")
    else:
        print("\n❌ Chuyển đổi thất bại!")


if __name__ == "__main__":
    main()
