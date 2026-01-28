import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'OnlineTestingSystem.settings')
django.setup()

from OTS.models import Category, Question, Candidate
from django.contrib.auth.hashers import make_password

def create_sample_data():
    print("Creating sample data...")
    
    # Create Categories
    categories_data = [
        {
            'name': 'Python Programming',
            'description': 'Test your Python programming knowledge with questions covering basics to advanced concepts.'
        },
        {
            'name': 'Web Development',
            'description': 'HTML, CSS, JavaScript, and web development frameworks questions.'
        },
        {
            'name': 'Database Management',
            'description': 'SQL, database design, and database management system questions.'
        },
        {
            'name': 'Data Structures',
            'description': 'Arrays, linked lists, trees, graphs, and algorithm questions.'
        },
        {
            'name': 'General Knowledge',
            'description': 'General knowledge questions covering various topics.'
        }
    ]
    
    categories = {}
    for cat_data in categories_data:
        category, created = Category.objects.get_or_create(
            name=cat_data['name'],
            defaults={'description': cat_data['description']}
        )
        categories[cat_data['name']] = category
        if created:
            print(f"Created category: {cat_data['name']}")
    
    # Create Questions
    questions_data = [
        # Python Programming Questions
        {
            'category': 'Python Programming',
            'que': 'What is the output of print(2 ** 3 ** 2)?',
            'a': '64',
            'b': '512',
            'c': '256',
            'd': '128',
            'ans': 'b',
            'difficulty': 'medium',
            'explanation': '2 ** 3 ** 2 is evaluated as 2 ** (3 ** 2) = 2 ** 9 = 512'
        },
        {
            'category': 'Python Programming',
            'que': 'Which of the following is used to define a function in Python?',
            'a': 'function',
            'b': 'def',
            'c': 'define',
            'd': 'func',
            'ans': 'b',
            'difficulty': 'easy',
            'explanation': 'The "def" keyword is used to define functions in Python'
        },
        {
            'category': 'Python Programming',
            'que': 'What is the correct way to create a list in Python?',
            'a': 'list = (1, 2, 3)',
            'b': 'list = [1, 2, 3]',
            'c': 'list = {1, 2, 3}',
            'd': 'list = <1, 2, 3>',
            'ans': 'b',
            'difficulty': 'easy',
            'explanation': 'Square brackets [] are used to create lists in Python'
        },
        {
            'category': 'Python Programming',
            'que': 'What does the len() function do?',
            'a': 'Returns the length of an object',
            'b': 'Creates a new list',
            'c': 'Converts to string',
            'd': 'Sorts a list',
            'ans': 'a',
            'difficulty': 'easy',
            'explanation': 'len() function returns the number of items in an object'
        },
        {
            'category': 'Python Programming',
            'que': 'Which method is used to add an element to the end of a list?',
            'a': 'add()',
            'b': 'append()',
            'c': 'insert()',
            'd': 'extend()',
            'ans': 'b',
            'difficulty': 'easy',
            'explanation': 'append() method adds an element to the end of a list'
        },
        
        # Web Development Questions
        {
            'category': 'Web Development',
            'que': 'What does HTML stand for?',
            'a': 'Hyper Text Markup Language',
            'b': 'High Tech Modern Language',
            'c': 'Home Tool Markup Language',
            'd': 'Hyperlink and Text Markup Language',
            'ans': 'a',
            'difficulty': 'easy',
            'explanation': 'HTML stands for Hyper Text Markup Language'
        },
        {
            'category': 'Web Development',
            'que': 'Which CSS property is used to change the text color?',
            'a': 'text-color',
            'b': 'font-color',
            'c': 'color',
            'd': 'text-style',
            'ans': 'c',
            'difficulty': 'easy',
            'explanation': 'The "color" property is used to set the text color in CSS'
        },
        {
            'category': 'Web Development',
            'que': 'What is the correct HTML element for the largest heading?',
            'a': '<heading>',
            'b': '<h6>',
            'c': '<h1>',
            'd': '<head>',
            'ans': 'c',
            'difficulty': 'easy',
            'explanation': '<h1> is the largest heading element in HTML'
        },
        {
            'category': 'Web Development',
            'que': 'Which JavaScript method is used to write into an HTML element?',
            'a': 'innerHTML',
            'b': 'writeHTML',
            'c': 'write',
            'd': 'writeElement',
            'ans': 'a',
            'difficulty': 'medium',
            'explanation': 'innerHTML property is used to get or set the HTML content inside an element'
        },
        {
            'category': 'Web Development',
            'que': 'What does CSS stand for?',
            'a': 'Computer Style Sheets',
            'b': 'Cascading Style Sheets',
            'c': 'Creative Style Sheets',
            'd': 'Colorful Style Sheets',
            'ans': 'b',
            'difficulty': 'easy',
            'explanation': 'CSS stands for Cascading Style Sheets'
        },
        
        # Database Management Questions
        {
            'category': 'Database Management',
            'que': 'What does SQL stand for?',
            'a': 'Structured Query Language',
            'b': 'Strong Question Language',
            'c': 'Structured Question Language',
            'd': 'Strong Query Language',
            'ans': 'a',
            'difficulty': 'easy',
            'explanation': 'SQL stands for Structured Query Language'
        },
        {
            'category': 'Database Management',
            'que': 'Which SQL statement is used to extract data from a database?',
            'a': 'EXTRACT',
            'b': 'GET',
            'c': 'SELECT',
            'd': 'OPEN',
            'ans': 'c',
            'difficulty': 'easy',
            'explanation': 'SELECT statement is used to query and retrieve data from a database'
        },
        {
            'category': 'Database Management',
            'que': 'Which SQL clause is used to filter records?',
            'a': 'FILTER',
            'b': 'WHERE',
            'c': 'SELECT',
            'd': 'FROM',
            'ans': 'b',
            'difficulty': 'easy',
            'explanation': 'WHERE clause is used to filter records based on specified conditions'
        },
        {
            'category': 'Database Management',
            'que': 'What is a primary key?',
            'a': 'A key that opens the database',
            'b': 'A unique identifier for each record',
            'c': 'The first key in a table',
            'd': 'A password for the database',
            'ans': 'b',
            'difficulty': 'medium',
            'explanation': 'A primary key uniquely identifies each record in a database table'
        },
        {
            'category': 'Database Management',
            'que': 'Which SQL command is used to add new data to a database?',
            'a': 'ADD',
            'b': 'INSERT',
            'c': 'CREATE',
            'd': 'NEW',
            'ans': 'b',
            'difficulty': 'easy',
            'explanation': 'INSERT statement is used to add new records to a database table'
        },
        
        # Data Structures Questions
        {
            'category': 'Data Structures',
            'que': 'What is the time complexity of accessing an element in an array by index?',
            'a': 'O(n)',
            'b': 'O(log n)',
            'c': 'O(1)',
            'd': 'O(n²)',
            'ans': 'c',
            'difficulty': 'medium',
            'explanation': 'Array access by index is O(1) - constant time'
        },
        {
            'category': 'Data Structures',
            'que': 'Which data structure follows LIFO (Last In First Out) principle?',
            'a': 'Queue',
            'b': 'Stack',
            'c': 'Array',
            'd': 'Linked List',
            'ans': 'b',
            'difficulty': 'easy',
            'explanation': 'Stack follows LIFO principle - last element added is first to be removed'
        },
        {
            'category': 'Data Structures',
            'que': 'What is the worst-case time complexity of binary search?',
            'a': 'O(n)',
            'b': 'O(log n)',
            'c': 'O(1)',
            'd': 'O(n²)',
            'ans': 'b',
            'difficulty': 'medium',
            'explanation': 'Binary search has O(log n) time complexity in worst case'
        },
        {
            'category': 'Data Structures',
            'que': 'Which data structure is used to implement recursion?',
            'a': 'Queue',
            'b': 'Array',
            'c': 'Stack',
            'd': 'Tree',
            'ans': 'c',
            'difficulty': 'medium',
            'explanation': 'Stack is used to implement recursion by storing function calls'
        },
        {
            'category': 'Data Structures',
            'que': 'What is a binary tree?',
            'a': 'A tree with exactly two nodes',
            'b': 'A tree where each node has at most two children',
            'c': 'A tree with binary data',
            'd': 'A tree with two roots',
            'ans': 'b',
            'difficulty': 'easy',
            'explanation': 'Binary tree is a tree data structure where each node has at most two children'
        },
        
        # General Knowledge Questions
        {
            'category': 'General Knowledge',
            'que': 'What is the capital of France?',
            'a': 'London',
            'b': 'Berlin',
            'c': 'Paris',
            'd': 'Madrid',
            'ans': 'c',
            'difficulty': 'easy',
            'explanation': 'Paris is the capital city of France'
        },
        {
            'category': 'General Knowledge',
            'que': 'Which planet is known as the Red Planet?',
            'a': 'Venus',
            'b': 'Mars',
            'c': 'Jupiter',
            'd': 'Saturn',
            'ans': 'b',
            'difficulty': 'easy',
            'explanation': 'Mars is called the Red Planet due to its reddish appearance'
        },
        {
            'category': 'General Knowledge',
            'que': 'Who wrote "Romeo and Juliet"?',
            'a': 'Charles Dickens',
            'b': 'William Shakespeare',
            'c': 'Jane Austen',
            'd': 'Mark Twain',
            'ans': 'b',
            'difficulty': 'easy',
            'explanation': 'William Shakespeare wrote the famous play "Romeo and Juliet"'
        },
        {
            'category': 'General Knowledge',
            'que': 'What is the largest ocean on Earth?',
            'a': 'Atlantic Ocean',
            'b': 'Indian Ocean',
            'c': 'Arctic Ocean',
            'd': 'Pacific Ocean',
            'ans': 'd',
            'difficulty': 'easy',
            'explanation': 'Pacific Ocean is the largest ocean covering about 1/3 of Earth\'s surface'
        },
        {
            'category': 'General Knowledge',
            'que': 'In which year did World War II end?',
            'a': '1944',
            'b': '1945',
            'c': '1946',
            'd': '1947',
            'ans': 'b',
            'difficulty': 'medium',
            'explanation': 'World War II ended in 1945'
        }
    ]
    
    for q_data in questions_data:
        category = categories[q_data['category']]
        question, created = Question.objects.get_or_create(
            que=q_data['que'],
            defaults={
                'category': category,
                'a': q_data['a'],
                'b': q_data['b'],
                'c': q_data['c'],
                'd': q_data['d'],
                'ans': q_data['ans'],
                'difficulty': q_data['difficulty'],
                'explanation': q_data['explanation']
            }
        )
        if created:
            print(f"Created question: {q_data['que'][:50]}...")
    
    # Create sample candidates
    sample_candidates = [
        {
            'username': 'demo_user',
            'password': 'demo123',
            'name': 'Demo User',
            'email': 'demo@example.com',
            'phone': '+1234567890'
        },
        {
            'username': 'test_user',
            'password': 'test123',
            'name': 'Test User',
            'email': 'test@example.com',
            'phone': '+1234567891'
        }
    ]
    
    for candidate_data in sample_candidates:
        candidate, created = Candidate.objects.get_or_create(
            username=candidate_data['username'],
            defaults={
                'password': make_password(candidate_data['password']),
                'name': candidate_data['name'],
                'email': candidate_data['email'],
                'phone': candidate_data['phone']
            }
        )
        if created:
            print(f"Created candidate: {candidate_data['name']}")
    
    print("\nSample data creation completed!")
    print(f"Categories created: {Category.objects.count()}")
    print(f"Questions created: {Question.objects.count()}")
    print(f"Candidates created: {Candidate.objects.count()}")
    print("\nDemo login credentials:")
    print("Username: demo_user")
    print("Password: demo123")

if __name__ == '__main__':
    create_sample_data()