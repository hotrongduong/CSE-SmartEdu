import json
from django.core.management.base import BaseCommand
from apps.learning.models import Question

class Command(BaseCommand):
    help = 'Tạo bộ câu hỏi nâng cao (Hard Mode)'

    def handle(self, *args, **kwargs):
        self.stdout.write("Đang xóa dữ liệu cũ...")
        Question.objects.all().delete()

        questions = [
            # =================================================
            # 1. KIẾN THỨC MÁY TÍNH & HỆ ĐIỀU HÀNH (HARD)
            # =================================================
            {
                'field': 'GEN', 'q_type': 'MCQ',
                'content': 'Trong kiến trúc máy tính, hiện tượng "Race Condition" xảy ra khi nào?',
                'a': 'Hai tiến trình cùng đọc một vùng nhớ nhưng không ghi.', 
                'b': 'Nhiều tiến trình cùng truy cập và thay đổi dữ liệu chia sẻ mà không có cơ chế đồng bộ.', 
                'c': 'CPU hoạt động quá tải dẫn đến nóng máy.', 
                'd': 'Bộ nhớ RAM bị đầy và hệ thống chuyển sang dùng Swap.', 
                'correct': 'B'
            },
            {
                'field': 'GEN', 'q_type': 'MCQ',
                'content': 'Cơ chế nào giúp CPU thực hiện nhiều lệnh cùng lúc để tăng tốc độ xử lý (Instruction Level Parallelism)?',
                'a': 'Paging', 'b': 'Pipelining', 'c': 'Swapping', 'd': 'Polling', 'correct': 'B'
            },
            {
                'field': 'GEN', 'q_type': 'MCQ',
                'content': 'Trong hệ điều hành Linux, quyền hạn "755" (chmod 755 file) có ý nghĩa gì?',
                'a': 'Owner: Full, Group: Read/Exec, Others: Read/Exec', 
                'b': 'Owner: Read/Write, Group: Read, Others: Read', 
                'c': 'Tất cả mọi người đều có quyền ghi xóa.', 
                'd': 'Chỉ có Root mới được truy cập.', 
                'correct': 'A'
            },
            {
                'field': 'GEN', 'q_type': 'MCQ',
                'content': 'Khái niệm "Virtual Memory" (Bộ nhớ ảo) giải quyết vấn đề gì?',
                'a': 'Tăng tốc độ xung nhịp của CPU.', 
                'b': 'Cho phép chạy chương trình lớn hơn kích thước RAM vật lý.', 
                'c': 'Lưu trữ dữ liệu vĩnh viễn khi tắt máy.', 
                'd': 'Ảo hóa phần cứng để chạy máy ảo.', 
                'correct': 'B'
            },
            {
                'field': 'GEN', 'q_type': 'MCQ',
                'content': 'Mã bù 2 (Two\'s Complement) của số nhị phân 8-bit `00001101` (dương 13) để biểu diễn số âm -13 là gì?',
                'a': '11110010', 'b': '11110011', 'c': '10001101', 'd': '11111101', 'correct': 'B'
            },

            # =================================================
            # 2. MẠNG MÁY TÍNH (HARD)
            # =================================================
            {
                'field': 'NET', 'q_type': 'MCQ',
                'content': 'Giao thức TCP sử dụng cơ chế nào để đảm bảo độ tin cậy và kiểm soát luồng?',
                'a': 'Three-way Handshake & Sliding Window', 'b': 'Broadcasting', 'c': 'CSMA/CD', 'd': 'User Datagram Protocol', 'correct': 'A'
            },
            {
                'field': 'NET', 'q_type': 'MCQ',
                'content': 'Với subnet mask /27 (255.255.255.224), một mạng con có thể chứa tối đa bao nhiêu host sử dụng được?',
                'a': '32', 'b': '30', 'c': '14', 'd': '62', 'correct': 'B'
            },
            {
                'field': 'NET', 'q_type': 'MCQ',
                'content': 'Trong mô hình OSI, Router hoạt động chủ yếu ở tầng nào?',
                'a': 'Data Link Layer (L2)', 'b': 'Network Layer (L3)', 'c': 'Transport Layer (L4)', 'd': 'Physical Layer (L1)', 'correct': 'B'
            },
            {
                'field': 'NET', 'q_type': 'MCQ',
                'content': 'Tấn công DDoS dạng "SYN Flood" khai thác điểm yếu nào?',
                'a': 'Làm tràn bộ đệm của web server.', 
                'b': 'Gửi quá nhiều yêu cầu kết nối TCP (SYN) mà không hoàn tất bắt tay (ACK).', 
                'c': 'Gửi gói tin ICMP kích thước lớn.', 
                'd': 'Chiếm quyền điều khiển DNS.', 
                'correct': 'B'
            },
            {
                'field': 'NET', 'q_type': 'MCQ',
                'content': 'Cổng (Port) nào thường được sử dụng cho giao thức SSH?',
                'a': '21', 'b': '23', 'c': '22', 'd': '3389', 'correct': 'C'
            },

            # =================================================
            # 3. CƠ SỞ DỮ LIỆU (HARD)
            # =================================================
            {
                'field': 'DB', 'q_type': 'MCQ',
                'content': 'Để tối ưu hóa truy vấn tìm kiếm trên một cột thường xuyên được filter, ta nên làm gì?',
                'a': 'Tạo Index (Chỉ mục) trên cột đó.', 'b': 'Dùng lệnh SELECT DISTINCT.', 'c': 'Chuẩn hóa bảng lên dạng 3NF.', 'd': 'Chuyển cột đó sang bảng khác.', 'correct': 'A'
            },
            {
                'field': 'DB', 'q_type': 'MCQ',
                'content': 'ACID trong Database Transaction là viết tắt của?',
                'a': 'Automatic, Consistent, Isolated, Durable', 
                'b': 'Atomicity, Consistency, Isolation, Durability', 
                'c': 'Availability, Consistency, Integrity, Durability', 
                'd': 'Access, Control, Interface, Data', 
                'correct': 'B'
            },
            {
                'field': 'DB', 'q_type': 'MCQ',
                'content': 'Sự khác biệt chính giữa `INNER JOIN` và `LEFT JOIN` là gì?',
                'a': 'INNER JOIN nhanh hơn LEFT JOIN.', 
                'b': 'INNER JOIN chỉ lấy bản ghi khớp ở cả 2 bảng, LEFT JOIN lấy tất cả từ bảng trái.', 
                'c': 'LEFT JOIN chỉ dùng cho bảng có khóa ngoại.', 
                'd': 'Không có sự khác biệt.', 
                'correct': 'B'
            },
            {
                'field': 'DB', 'q_type': 'MCQ',
                'content': 'Mệnh đề `HAVING` khác gì với `WHERE`?',
                'a': 'HAVING dùng để lọc dữ liệu SAU khi đã GROUP BY (trên các hàm tổng hợp).', 
                'b': 'HAVING dùng cho số, WHERE dùng cho chuỗi.', 
                'c': 'WHERE nhanh hơn HAVING.', 
                'd': 'HAVING là cú pháp cũ của WHERE.', 
                'correct': 'A'
            },
            {
                'field': 'DB', 'q_type': 'MCQ',
                'content': 'Hiện tượng "Dirty Read" xảy ra khi nào?',
                'a': 'Khi đọc dữ liệu đã bị xóa.', 
                'b': 'Khi một transaction đọc dữ liệu chưa được commit bởi một transaction khác.', 
                'c': 'Khi ổ cứng bị lỗi sector.', 
                'd': 'Khi dữ liệu không được chuẩn hóa.', 
                'correct': 'B'
            },

            # =================================================
            # 4. LẬP TRÌNH & THUẬT TOÁN (HARD - Kèm Test Case)
            # =================================================
            {
                'field': 'CODE', 'q_type': 'CODE',
                'content': 'Bài toán: Kiểm tra Email hợp lệ.\nViết hàm `is_valid_email(email)` trả về True nếu email hợp lệ, False nếu không.\n\nYêu cầu: Sử dụng thư viện `re` (Regular Expression). Email phải có dạng `user@domain.com`.',
                'cases': [
                    {'input': '"test@gmail.com"', 'output': 'True'},
                    {'input': '"invalid-email"', 'output': 'False'},
                    {'input': '"user.name@domain.co.vn"', 'output': 'True'},
                    {'input': '"@domain.com"', 'output': 'False'}
                ],
                'lib': 're'
            },
            {
                'field': 'CODE', 'q_type': 'CODE',
                'content': 'Bài toán: Số Fibonacci.\nViết hàm `fibo(n)` trả về số Fibonacci thứ n (bắt đầu từ 0, 1).\n\nYêu cầu: Tối ưu hóa (Khuyến khích dùng Đệ quy có nhớ hoặc Vòng lặp).',
                'cases': [
                    {'input': '0', 'output': '0'},
                    {'input': '1', 'output': '1'},
                    {'input': '10', 'output': '55'},
                    {'input': '19', 'output': '4181'}
                ],
                'lib': ''
            },
            {
                'field': 'CODE', 'q_type': 'CODE',
                'content': 'Bài toán: Đếm từ trong chuỗi.\nViết hàm `count_words(text)` trả về một Dictionary đếm số lần xuất hiện của mỗi từ. Không phân biệt hoa thường.',
                'cases': [
                    {'input': '"Hello world hello"', 'output': "{'hello': 2, 'world': 1}"},
                    {'input': '"Python is fun"', 'output': "{'python': 1, 'is': 1, 'fun': 1}"},
                    {'input': '""', 'output': "{}"}
                ],
                'lib': ''
            },
            {
                'field': 'CODE', 'q_type': 'CODE',
                'content': 'Bài toán: Xử lý ngày tháng.\nViết hàm `days_between(d1, d2)` trả về số ngày chênh lệch (giá trị tuyệt đối) giữa hai chuỗi ngày dạng "YYYY-MM-DD".\n\nYêu cầu: Sử dụng thư viện `datetime`.',
                'cases': [
                    {'input': '"2024-01-01", "2024-01-05"', 'output': '4'},
                    {'input': '"2024-02-28", "2024-03-01"', 'output': '2'}, # Năm nhuận
                    {'input': '"2023-12-31", "2024-01-01"', 'output': '1'}
                ],
                'lib': 'datetime'
            },
            {
                'field': 'CODE', 'q_type': 'CODE',
                'content': 'Bài toán: Sắp xếp danh sách Dictionary.\nCho một list các dict sinh viên `[{"name": "A", "score": 8}, ...]`. Viết hàm `sort_students(students)` sắp xếp list này theo `score` giảm dần.',
                'cases': [
                    {'input': '[{"name":"A","score":5}, {"name":"B","score":9}]', 'output': '[{"name": "B", "score": 9}, {"name": "A", "score": 5}]'},
                    {'input': '[]', 'output': '[]'}
                ],
                'lib': ''
            },
        ]

        for q in questions:
            if q['q_type'] == 'MCQ':
                Question.objects.create(
                    field=q['field'], q_type='MCQ', content=q['content'],
                    option_a=q['a'], option_b=q['b'], option_c=q['c'], option_d=q['d'],
                    correct_option=q['correct']
                )
            else:
                Question.objects.create(
                    field=q['field'], q_type='CODE', content=q['content'],
                    test_cases=json.dumps(q['cases']),
                    allowed_libs=q['lib']
                )

        self.stdout.write(self.style.SUCCESS('Đã nạp bộ câu hỏi HARD MODE thành công!'))