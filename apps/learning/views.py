import json
import ast # Dùng để chuyển đổi string input thành tham số Python an toàn
import traceback
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from .models import Question, ExamSubmission, ProctoringLog
from services.vision_engine.face_detection import FaceProctoring

# --- 1. BẮT ĐẦU LÀM BÀI ---
@login_required
def start_exam(request):
    # Tạo phiên làm bài mới
    submission = ExamSubmission.objects.create(user=request.user)
    
    # Lấy câu hỏi theo từng lĩnh vực (Mỗi loại 5 câu)
    # Lưu ý: Trong thực tế nên dùng .order_by('?') để random, ở đây để mặc định cho dễ test
    questions = list(Question.objects.filter(field='GEN')[:5]) + \
                list(Question.objects.filter(field='NET')[:5]) + \
                list(Question.objects.filter(field='DB')[:5]) + \
                list(Question.objects.filter(field='CODE')[:5])
    
    return render(request, 'pages/exam/take_exam.html', {
        'submission': submission,
        'questions': questions
    })

# --- 2. API GIÁM SÁT (AI PROCTORING) ---
@csrf_exempt
def api_proctoring(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            image_data = data.get('image')
            submission_id = data.get('submission_id')
            
            # Gọi Service AI xử lý ảnh
            ai_engine = FaceProctoring()
            status = ai_engine.detect_violation(image_data)
            
            # Nếu có vi phạm -> Ghi log ngay lập tức
            if status != "AN TOÀN":
                ProctoringLog.objects.create(
                    submission_id=submission_id,
                    violation_type=status,
                    image_evidence=image_data[:100] + "..." # Lưu tắt để tiết kiệm DB demo
                )
                return JsonResponse({'status': 'WARNING', 'message': status})
            
            return JsonResponse({'status': 'OK'})
        except Exception as e:
            return JsonResponse({'status': 'ERROR', 'message': str(e)})
    return JsonResponse({'status': 'BAD_REQUEST'})

# --- 3. NỘP BÀI & CHẤM ĐIỂM TỰ ĐỘNG ---
@login_required
def submit_exam(request):
    if request.method == 'POST':
        submission_id = request.POST.get('submission_id')
        submission = ExamSubmission.objects.get(id=submission_id)
        
        score = 0
        total_questions = 0
        
        # --- CHẤM PHẦN TRẮC NGHIỆM (MCQ) ---
        mcq_questions = Question.objects.filter(q_type='MCQ')
        for q in mcq_questions:
            # Kiểm tra xem câu hỏi này có nằm trong đề thi của user không (Logic đơn giản hóa)
            # Trong thực tế cần lưu danh sách câu hỏi vào bảng ExamSubmission
            user_ans = request.POST.get(f'q_{q.id}')
            if user_ans: # Chỉ chấm nếu có nằm trong form gửi lên
                total_questions += 1
                if user_ans == q.correct_option:
                    score += 1

        # --- CHẤM PHẦN CODE (AUTO-GRADER) ---
        code_questions = Question.objects.filter(q_type='CODE')
        for q in code_questions:
            user_code = request.POST.get(f'q_{q.id}')
            
            # Chỉ chấm nếu user có nộp code cho câu này
            if user_code:
                total_questions += 1
                test_cases = q.get_test_cases()
                passed_all = True
                
                try:
                    # 1. Tạo môi trường Sandbox (Hạn chế quyền truy cập hệ thống)
                    local_scope = {}
                    
                    # 2. Import thư viện cho phép (nếu đề bài yêu cầu)
                    if q.allowed_libs:
                        for lib in q.allowed_libs.split(','):
                            exec(f"import {lib.strip()}", {}, local_scope)
                    
                    # 3. Thực thi code định nghĩa hàm của User
                    # Lưu ý: exec() nguy hiểm, trong Production cần chạy trong Docker Container riêng biệt
                    exec(user_code, {}, local_scope)
                    
                    # 4. Tìm hàm user vừa viết (Lấy object function cuối cùng trong scope)
                    func_name = [k for k, v in local_scope.items() if callable(v)][-1]
                    user_func = local_scope[func_name]

                    # 5. Chạy Loop kiểm thử từng Test Case
                    for case in test_cases:
                        # Parse Input: "5, 10" -> (5, 10)
                        input_str = case['input']
                        if ',' in input_str:
                             # Xử lý input nhiều tham số
                            args = ast.literal_eval(f"({input_str})")
                        else:
                            # Xử lý input 1 tham số
                            args = (ast.literal_eval(input_str),)

                        # Gọi hàm
                        result = user_func(*args)
                        
                        # So sánh Output (Chuyển về string để so sánh tương đối)
                        expected = str(case['output']).strip().replace("'", '"')
                        actual = str(result).strip().replace("'", '"')
                        
                        # Debug log (xem trong terminal docker)
                        print(f"Câu {q.id} | In: {args} | Out: {actual} | Exp: {expected}")

                        if actual != expected:
                            passed_all = False
                            break # Sai 1 case là toạch luôn câu này
                            
                except Exception as e:
                    print(f"Runtime Error câu {q.id}: {traceback.format_exc()}")
                    passed_all = False

                if passed_all:
                    score += 1

        # Tính điểm hệ số 10
        if total_questions > 0:
            final_score = round((score / total_questions) * 10, 2)
        else:
            final_score = 0
            
        submission.score = final_score
        submission.is_completed = True
        submission.save()
        
        return redirect('dashboard')
        
    return redirect('dashboard')