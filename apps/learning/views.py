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
        
        # 1. Khởi tạo bộ đếm điểm cho từng phần
        # Cấu trúc: {'GEN': [số câu đúng, tổng số câu], ...}
        stats = {
            'GEN': {'correct': 0, 'total': 0},
            'NET': {'correct': 0, 'total': 0},
            'DB': {'correct': 0, 'total': 0},
            'CODE': {'correct': 0, 'total': 0}
        }
        
        total_correct = 0
        total_questions = 0
        
        # 2. HÀM CON: Cập nhật điểm vào stats
        def update_stats(field, is_correct):
            nonlocal total_correct, total_questions
            stats[field]['total'] += 1
            total_questions += 1
            if is_correct:
                stats[field]['correct'] += 1
                total_correct += 1

        # --- CHẤM TRẮC NGHIỆM (MCQ) ---
        mcq_questions = Question.objects.filter(q_type='MCQ')
        for q in mcq_questions:
            user_ans = request.POST.get(f'q_{q.id}')
            if user_ans: # Nếu user có trả lời
                is_correct = (user_ans == q.correct_option)
                update_stats(q.field, is_correct)

        # --- CHẤM CODE (AUTO-GRADER) ---
        code_questions = Question.objects.filter(q_type='CODE')
        for q in code_questions:
            user_code = request.POST.get(f'q_{q.id}')
            if user_code:
                passed_all = True
                test_cases = q.get_test_cases()
                
                try:
                    local_scope = {}
                    if q.allowed_libs:
                        for lib in q.allowed_libs.split(','):
                            exec(f"import {lib.strip()}", {}, local_scope)
                    
                    exec(user_code, {}, local_scope)
                    func_name = [k for k, v in local_scope.items() if callable(v)][-1]
                    user_func = local_scope[func_name]

                    for case in test_cases:
                        input_str = case['input']
                        if ',' in input_str: args = ast.literal_eval(f"({input_str})")
                        else: args = (ast.literal_eval(input_str),)

                        result = user_func(*args)
                        expected = str(case['output']).strip().replace("'", '"')
                        actual = str(result).strip().replace("'", '"')
                        
                        if actual != expected:
                            passed_all = False
                            break
                except Exception:
                    passed_all = False

                update_stats(q.field, passed_all)

        # 3. TÍNH ĐIỂM QUY ĐỔI (HỆ 10) CHO TỪNG PHẦN
        def calc_score(field_key):
            data = stats[field_key]
            if data['total'] == 0: return 0.0
            return round((data['correct'] / data['total']) * 10, 2)

        submission.score_gen = calc_score('GEN')
        submission.score_net = calc_score('NET')
        submission.score_db = calc_score('DB')
        submission.score_code = calc_score('CODE')

        # Tính điểm tổng (Trung bình cộng các kỹ năng hoặc chia tổng câu)
        # Cách 1: Chia tổng câu (như cũ)
        if total_questions > 0:
            submission.score = round((total_correct / total_questions) * 10, 2)
        else:
            submission.score = 0

        submission.is_completed = True
        submission.save()
        
        return redirect('dashboard')
        
    return redirect('dashboard')