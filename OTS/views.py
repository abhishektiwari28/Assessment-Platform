from django.shortcuts import render, redirect, get_object_or_404
from django.template import loader
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count, Max
from django.utils import timezone
from OTS.models import *
import random
import uuid
import json
from datetime import datetime, timedelta

def welcome(request):
    # Get some statistics for the welcome page
    total_questions = Question.objects.filter(is_active=True).count()
    total_categories = Category.objects.count()
    total_candidates = Candidate.objects.filter(is_active=True).count()
    
    context = {
        'total_questions': total_questions,
        'total_categories': total_categories,
        'total_candidates': total_candidates,
    }
    return render(request, 'welcome.html', context)

def candidateRegistrationForm(request):
    categories = Category.objects.all()
    return render(request, 'registration_form.html', {'categories': categories})

def candidateRegistration(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        
        # Check if user already exists
        if Candidate.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return render(request, 'registration_form.html', {'userStatus': 1})
        
        if Candidate.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered!')
            return render(request, 'registration_form.html', {'userStatus': 1})
        
        try:
            candidate = Candidate()
            candidate.username = username
            candidate.password = make_password(request.POST['password'])  # Hash password
            candidate.name = request.POST['name']
            candidate.email = email
            candidate.phone = request.POST.get('phone', '')
            candidate.save()
            
            messages.success(request, 'Registration successful! Please login.')
            return render(request, 'registration.html', {'userStatus': 2})
        except Exception as e:
            messages.error(request, 'Registration failed. Please try again.')
            return render(request, 'registration_form.html', {'userStatus': 3})
    else:
        return render(request, 'registration_form.html', {'userStatus': 3})

def loginView(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        
        try:
            candidate = Candidate.objects.get(username=username, is_active=True)
            if check_password(password, candidate.password):
                request.session['username'] = candidate.username
                request.session['name'] = candidate.name
                request.session['email'] = candidate.email
                messages.success(request, f'Welcome back, {candidate.name}!')
                return redirect('OTS:home')
            else:
                messages.error(request, 'Invalid username or password!')
        except Candidate.DoesNotExist:
            messages.error(request, 'Invalid username or password!')
        
        return render(request, 'login.html')
    else:
        return render(request, 'login.html')

def candidateHome(request):
    if 'name' not in request.session:
        return redirect('OTS:login')
    
    try:
        candidate = Candidate.objects.get(username=request.session['username'])
    except Candidate.DoesNotExist:
        messages.error(request, 'User session invalid. Please login again.')
        return redirect('OTS:login')
    
    categories = Category.objects.all().order_by('name')
    recent_results = Result.objects.filter(username=candidate).order_by('-date', '-time')[:3]
    
    # Get performance statistics
    total_tests = candidate.test_attempted
    avg_score = candidate.get_average_score()
    
    # Get progress for each category
    category_progress = []
    for category in categories:
        progress = category.get_user_progress(candidate)
        progress['category'] = category
        progress['percentage'] = (progress['seen'] / progress['total'] * 100) if progress['total'] > 0 else 0
        category_progress.append(progress)
    
    context = {
        'candidate': candidate,
        'categories': categories,
        'category_progress': category_progress,
        'recent_results': recent_results,
        'total_tests': total_tests,
        'avg_score': avg_score,
    }
    return render(request, 'home.html', context)

def testpaper(request):
    if 'name' not in request.session:
        return redirect('OTS:login')
    
    n = int(request.GET.get('n', 10))
    category_id = request.GET.get('category')
    difficulty = request.GET.get('difficulty')
    candidate = Candidate.objects.get(username=request.session['username'])
    
    # Build query filters
    filters = {'is_active': True}
    if category_id:
        filters['category_id'] = category_id
    if difficulty:
        filters['difficulty'] = difficulty
    
    # Get all questions matching criteria
    all_questions = Question.objects.filter(**filters)
    
    # Get questions already attempted by this user
    attempted_question_ids = UserQuestionHistory.objects.filter(
        candidate=candidate
    ).values_list('question_id', flat=True)
    
    # Filter out already attempted questions
    unattempted_questions = all_questions.exclude(qid__in=attempted_question_ids)
    
    # If no unattempted questions, reset history for this filter and start over
    if not unattempted_questions.exists():
        if category_id:
            # Reset only for this category
            UserQuestionHistory.objects.filter(
                candidate=candidate,
                question__category_id=category_id
            ).delete()
        else:
            # Reset all history
            UserQuestionHistory.objects.filter(candidate=candidate).delete()
        
        unattempted_questions = all_questions
        messages.info(request, 'All questions completed! Starting fresh cycle.')
    
    if not unattempted_questions.exists():
        messages.error(request, 'No questions available for the selected criteria.')
        return redirect('OTS:home')
    
    # Convert to list and randomly select questions
    questions_list = list(unattempted_questions)
    import random
    selected_questions = random.sample(questions_list, min(n, len(questions_list)))
    
    # Mark selected questions as attempted
    for question in selected_questions:
        UserQuestionHistory.objects.get_or_create(
            candidate=candidate,
            question=question,
            defaults={'category': question.category}
        )
    
    session_id = str(uuid.uuid4())
    duration = len(selected_questions) * 2
    
    # Get category for session if specified
    category = None
    if category_id:
        category = Category.objects.get(id=category_id)
    
    test_session = TestSession.objects.create(
        session_id=session_id,
        candidate=candidate,
        category=category,
        duration_minutes=duration
    )
    
    test_session.questions.set(selected_questions)
    
    request.session['test_session_id'] = session_id
    request.session['test_start_time'] = timezone.now().isoformat()
    
    context = {
        'questions': selected_questions,
        'session_id': session_id,
        'duration_minutes': duration,
        'category': category,
        'difficulty': difficulty,
    }
    
    return render(request, 'testpaper.html', context)

def calculateTestResult(request):
    if 'name' not in request.session:
        return redirect('OTS:login')
    
    if request.method != 'POST':
        return redirect('OTS:home')
    
    session_id = request.session.get('test_session_id')
    if not session_id:
        messages.error(request, 'Invalid test session.')
        return redirect('OTS:home')
    
    try:
        test_session = TestSession.objects.get(session_id=session_id)
        test_session.end_time = timezone.now()
        test_session.is_completed = True
        test_session.save()
        
        # Get the questions from the session
        questions_list = list(test_session.questions.all())
        candidate = test_session.candidate
        
    except TestSession.DoesNotExist:
        messages.error(request, 'Test session not found.')
        return redirect('OTS:home')
    
    total_attempt = 0
    total_right = 0
    total_wrong = 0
    qid_list = []
    user_answers_data = []
    
    # Extract question IDs from form
    for k in request.POST:
        if k.startswith('qno'):
            try:
                qid_list.append(int(request.POST[k]))
            except (ValueError, TypeError):
                continue
    
    # Calculate results and store user answers
    for qid in qid_list:
        try:
            question = Question.objects.get(qid=qid)
            user_answer = request.POST.get(f'q{qid}', '')
            correct_answer = question.ans.strip().lower()
            is_correct = False
            
            if user_answer:
                total_attempt += 1
                user_answer_clean = user_answer.strip().lower()
                
                if correct_answer == user_answer_clean:
                    total_right += 1
                    is_correct = True
                else:
                    total_wrong += 1
            
            # Store user answer for review (will be saved after result is created)
            user_answers_data.append({
                'question': question,
                'user_answer': user_answer,
                'is_correct': is_correct
            })
            
        except Question.DoesNotExist:
            continue
    
    # Calculate points and percentage
    total_questions = len(qid_list)
    if total_questions > 0:
        points = (total_right / total_questions) * 100
        percentage = (total_right / total_questions) * 100
    else:
        points = 0
        percentage = 0
    
    # Calculate time taken
    start_time = datetime.fromisoformat(request.session.get('test_start_time'))
    end_time = timezone.now()
    time_taken = int((end_time - start_time).total_seconds() / 60)
    
    # Save result
    result = Result.objects.create(
        username=candidate,
        category=test_session.category,
        attempt=total_attempt,
        wrong=total_wrong,
        right=total_right,
        points=max(0, points),
        percentage=percentage,
        time_taken_minutes=time_taken
    )
    
    # Save user answers for detailed review
    for answer_data in user_answers_data:
        UserAnswer.objects.create(
            result=result,
            question=answer_data['question'],
            user_answer=answer_data['user_answer'],
            is_correct=answer_data['is_correct']
        )
    
    # Update candidate statistics
    candidate.test_attempted += 1
    candidate.points = ((candidate.points * (candidate.test_attempted - 1)) + result.points) / candidate.test_attempted
    candidate.save()
    
    # Clean up session
    if 'test_session_id' in request.session:
        del request.session['test_session_id']
    if 'test_start_time' in request.session:
        del request.session['test_start_time']
    
    return redirect('OTS:result')

def testResultHistory(request):
    if 'name' not in request.session:
        return redirect('OTS:login')
    
    try:
        candidate = Candidate.objects.get(username=request.session['username'])
        results_list = Result.objects.filter(username=candidate).order_by('-date', '-time')
        
        # Pagination
        paginator = Paginator(results_list, 10)  # Show 10 results per page
        page_number = request.GET.get('page')
        results = paginator.get_page(page_number)
        
        # Calculate statistics
        total_tests = results_list.count()
        avg_score = results_list.aggregate(Avg('points'))['points__avg'] or 0
        best_score = results_list.aggregate(Max('points'))['points__max'] or 0
        
        context = {
            'candidate': candidate,
            'results': results,
            'total_tests': total_tests,
            'avg_score': round(avg_score, 2),
            'best_score': round(best_score, 2),
        }
        return render(request, 'candidate_history.html', context)
    except Exception as e:
        messages.error(request, 'Error loading test history.')
        return redirect('OTS:home')

def showTestResult(request):
    if 'name' not in request.session:
        return redirect('OTS:login')
    
    try:
        candidate = Candidate.objects.get(username=request.session['username'])
        result = Result.objects.filter(
            username=candidate
        ).latest('resultid')
        
        context = {'result': result}
        return render(request, 'show_result.html', context)
    except Result.DoesNotExist:
        messages.error(request, 'No test results found.')
        return redirect('OTS:home')

def profileView(request):
    if 'name' not in request.session:
        return redirect('OTS:login')
    
    candidate = get_object_or_404(Candidate, username=request.session['username'])
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'update_profile':
            # Update profile information (excluding username and email)
            candidate.name = request.POST.get('name', candidate.name)
            candidate.phone = request.POST.get('phone', candidate.phone)
            candidate.save()
            
            # Update session name if changed
            request.session['name'] = candidate.name
            
            messages.success(request, 'Profile updated successfully!')
        elif request.POST.get('new_password'):
            # Handle password updates
            new_password = request.POST.get('new_password')
            candidate.password = make_password(new_password)
            candidate.save()
            messages.success(request, 'Password updated successfully!')
        else:
            messages.warning(request, 'Please enter a new password.')
        
        return redirect('OTS:profile')
    
    return render(request, 'profile.html', {'candidate': candidate})

def leaderboard(request):
    # Get top performers
    top_candidates = Candidate.objects.filter(
        is_active=True, test_attempted__gt=0
    ).order_by('-points')[:20]
    
    context = {'top_candidates': top_candidates}
    return render(request, 'leaderboard.html', context)

def logoutView(request):
    # Clear all session data
    request.session.flush()
    messages.success(request, 'You have been logged out successfully.')
    return redirect('OTS:login')

def resetQuestionHistory(request):
    """Reset question history for a category or all categories"""
    if 'name' not in request.session:
        return redirect('OTS:login')
    
    if request.method == 'POST':
        candidate = get_object_or_404(Candidate, username=request.session['username'])
        category_id = request.POST.get('category_id')
        
        if category_id:
            category = get_object_or_404(Category, id=category_id)
            candidate.reset_question_history(category)
            messages.success(request, f'Question history reset for {category.name}!')
        else:
            candidate.reset_question_history()
            messages.success(request, 'All question history reset!')
    
    return redirect('OTS:home')

def testReview(request, result_id):
    """Show detailed review of test with all questions and answers"""
    if 'name' not in request.session:
        return redirect('OTS:login')
    
    candidate = get_object_or_404(Candidate, username=request.session['username'])
    result = get_object_or_404(Result, resultid=result_id, username=candidate)
    
    # Get all user answers for this result
    user_answers = UserAnswer.objects.filter(result=result).select_related('question')
    
    # Organize answers for display
    review_data = []
    for user_answer in user_answers:
        question = user_answer.question
        review_data.append({
            'question': question,
            'user_answer': user_answer.user_answer,
            'correct_answer': question.ans,
            'is_correct': user_answer.is_correct,
            'options': {
                'a': question.a,
                'b': question.b,
                'c': question.c,
                'd': question.d
            }
        })
    
    context = {
        'result': result,
        'review_data': review_data,
        'total_questions': len(review_data)
    }
    
    return render(request, 'test_review.html', context)
