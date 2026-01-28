from django.contrib import admin
from .models import *

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name']
    list_filter = ['created_at']

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ['username', 'name', 'email', 'test_attempted', 'points', 'is_active', 'date_joined']
    list_filter = ['is_active', 'date_joined']
    search_fields = ['username', 'name', 'email']
    readonly_fields = ['date_joined']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('username', 'name', 'email', 'phone')
        }),
        ('Account Status', {
            'fields': ('is_active', 'date_joined')
        }),
        ('Performance', {
            'fields': ('test_attempted', 'points')
        }),
    )

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['qid', 'que_preview', 'category', 'difficulty', 'ans', 'is_active', 'created_at']
    list_filter = ['category', 'difficulty', 'is_active', 'created_at']
    search_fields = ['que', 'category__name']
    list_editable = ['is_active']
    
    def que_preview(self, obj):
        return obj.que[:50] + '...' if len(obj.que) > 50 else obj.que
    que_preview.short_description = 'Question Preview'
    
    fieldsets = (
        ('Question Details', {
            'fields': ('category', 'que', 'difficulty')
        }),
        ('Options', {
            'fields': ('a', 'b', 'c', 'd', 'ans')
        }),
        ('Additional Info', {
            'fields': ('explanation', 'is_active')
        }),
    )

@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'total_questions', 'difficulty', 'duration_minutes', 'is_active']
    list_filter = ['category', 'difficulty', 'is_active']
    search_fields = ['title', 'description']

@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ['username', 'points', 'percentage', 'right', 'wrong', 'date', 'time']
    list_filter = ['date', 'category']
    search_fields = ['username__name', 'username__username']
    readonly_fields = ['date', 'time', 'start_time']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('username')

@admin.register(TestSession)
class TestSessionAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'candidate', 'category', 'start_time', 'end_time', 'is_completed']
    list_filter = ['is_completed', 'start_time', 'category']
    search_fields = ['candidate__name', 'session_id']
    readonly_fields = ['start_time']

@admin.register(UserQuestionHistory)
class UserQuestionHistoryAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'category', 'question_preview', 'seen_at']
    list_filter = ['category', 'seen_at']
    search_fields = ['candidate__name', 'candidate__username', 'question__que']
    readonly_fields = ['seen_at']
    
    def question_preview(self, obj):
        return f"Q{obj.question.qid}: {obj.question.que[:30]}..."
    question_preview.short_description = 'Question'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('candidate', 'category', 'question')

@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ['result_info', 'question_preview', 'user_answer', 'correct_answer', 'is_correct']
    list_filter = ['is_correct', 'created_at', 'result__category']
    search_fields = ['result__username__name', 'question__que']
    readonly_fields = ['created_at']
    
    def result_info(self, obj):
        return f"{obj.result.username.name} - {obj.result.date}"
    result_info.short_description = 'Test Result'
    
    def question_preview(self, obj):
        return f"Q{obj.question.qid}: {obj.question.que[:40]}..."
    question_preview.short_description = 'Question'
    
    def correct_answer(self, obj):
        return obj.question.ans.upper()
    correct_answer.short_description = 'Correct Answer'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('result__username', 'question')
