from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import datetime

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        verbose_name_plural = "Categories"
    
    def __str__(self):
        return self.name
    
    def get_total_questions(self):
        """Get total active questions in this category"""
        return self.questions.filter(is_active=True).count()
    
    def get_user_progress(self, candidate):
        """Get user's progress in this category"""
        total = self.get_total_questions()
        seen_count = UserQuestionHistory.objects.filter(
            candidate=candidate, category=self
        ).count()
        return {'seen': seen_count, 'total': total, 'remaining': total - seen_count}

class Candidate(models.Model):
    username = models.CharField(primary_key=True, max_length=20)
    password = models.CharField(null=False, max_length=128)
    name = models.CharField(null=False, max_length=100)
    email = models.EmailField(default='user@example.com')
    phone = models.CharField(max_length=15, blank=True)
    date_joined = models.DateTimeField(default=timezone.now)
    test_attempted = models.IntegerField(default=0)
    points = models.FloatField(default=0)
    is_active = models.BooleanField(default=True)
    profile_picture = models.CharField(max_length=200, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.username})"
    
    def get_average_score(self):
        if self.test_attempted > 0:
            return round(self.points, 2)
        return 0
    
    def mark_questions_as_seen(self, questions, category):
        """Mark questions as seen by this user"""
        for question in questions:
            UserQuestionHistory.objects.get_or_create(
                candidate=self,
                category=category,
                question=question
            )
    
    def reset_question_history(self, category=None):
        """Reset question history for category or all categories"""
        if category:
            UserQuestionHistory.objects.filter(candidate=self, category=category).delete()
        else:
            UserQuestionHistory.objects.filter(candidate=self).delete()

class Question(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    qid = models.BigAutoField(primary_key=True, auto_created=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='questions', null=True, blank=True)
    que = models.TextField()
    a = models.CharField(max_length=500)
    b = models.CharField(max_length=500)
    c = models.CharField(max_length=500)
    d = models.CharField(max_length=500)
    ans = models.CharField(max_length=3)  # Keep original to avoid migration issues
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='medium')
    explanation = models.TextField(blank=True, help_text="Explanation for the correct answer")
    created_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Q{self.qid}: {self.que[:50]}..."
    
    class Meta:
        ordering = ['-created_at']

class Test(models.Model):
    test_id = models.BigAutoField(primary_key=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    duration_minutes = models.IntegerField(default=30)
    total_questions = models.IntegerField()
    difficulty = models.CharField(max_length=10, choices=Question.DIFFICULTY_CHOICES, default='medium')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.title

class Result(models.Model):
    resultid = models.BigAutoField(primary_key=True, auto_created=True)
    username = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    test = models.ForeignKey(Test, on_delete=models.CASCADE, null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(auto_now_add=True)
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(null=True, blank=True)
    attempt = models.IntegerField()
    right = models.IntegerField()
    wrong = models.IntegerField()
    points = models.FloatField()
    percentage = models.FloatField(default=0)
    time_taken_minutes = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.username.name} - {self.points} points"
    
    def get_grade(self):
        if self.percentage >= 90:
            return 'A+'
        elif self.percentage >= 80:
            return 'A'
        elif self.percentage >= 70:
            return 'B'
        elif self.percentage >= 60:
            return 'C'
        elif self.percentage >= 50:
            return 'D'
        else:
            return 'F'
    
    class Meta:
        ordering = ['-date', '-time']

class UserAnswer(models.Model):
    """Stores user's answers for detailed review"""
    result = models.ForeignKey(Result, on_delete=models.CASCADE, related_name='user_answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    user_answer = models.CharField(max_length=3, blank=True)  # a, b, c, d or empty
    is_correct = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ['result', 'question']
    
    def __str__(self):
        return f"{self.result.username.username} - Q{self.question.qid} - {self.user_answer}"

class UserQuestionHistory(models.Model):
    """Tracks which questions each user has already seen to prevent repetition"""
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    seen_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ['candidate', 'question']
        ordering = ['-seen_at']
    
    def __str__(self):
        return f"{self.candidate.username} - Q{self.question.qid}"

class TestSession(models.Model):
    session_id = models.CharField(max_length=100, unique=True)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)
    questions = models.ManyToManyField(Question)
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    duration_minutes = models.IntegerField(default=30)
    
    def __str__(self):
        return f"{self.candidate.name} - Session {self.session_id}"