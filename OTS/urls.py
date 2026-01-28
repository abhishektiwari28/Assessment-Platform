from django.urls import path
from OTS.views import *

app_name = 'OTS'
urlpatterns = [
    path('', welcome, name='welcome'),
    path('new-candidate/', candidateRegistrationForm, name='registrationForm'),
    path('store-candidate/', candidateRegistration, name='storeCandidate'),
    path('login/', loginView, name='login'),
    path('home/', candidateHome, name='home'),
    path('test-paper/', testpaper, name='testpaper'),
    path('calculate-result/', calculateTestResult, name='calculateTest'),
    path('test-history/', testResultHistory, name='testHistory'),
    path('result/', showTestResult, name='result'),
    path('profile/', profileView, name='profile'),
    path('leaderboard/', leaderboard, name='leaderboard'),
    path('reset-history/', resetQuestionHistory, name='resetHistory'),
    path('test-review/<int:result_id>/', testReview, name='testReview'),
    path('logout/', logoutView, name='logout'),
]