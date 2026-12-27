# Smart Employee and HR Management System

An HR web app built with Django for attendance and leave management.

## Features
- Login and logout with roles: Admin, HR, Manager, Employee
- Add and deactivate members (HR and Admin)
- Daily check in and check out
- HR attendance page showing who is present or on leave
- Apply for leave, with no overlapping requests
- Approve or reject leave (Manager, HR for escalated requests, and Admin)
- Leave requests unanswered for 2 days move to HR
- Smart Leave Advisor: warns if others are on approved leave on the same dates
- Manager assigns tasks and employees mark them done
- Activity log showing who did what, and when
- Greeting and daily motivation based on the time of day
- Announcements from HR

## Tech used
Python, Django, SQLite, HTML, CSS

## How to run (Windows)
```bash
git clone https://github.com/sujideveloper/smart-hr.git
cd smart-hr
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -c "from django.core.management.utils import get_random_secret_key as k; open('secret_key.txt','w').write(k())"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000, and set your user's role to Admin at /admin.

## Planned
MySQL, tests and deployment.

## Screenshots
![Login page](screenshots/login.png)
![Home page](screenshots/home.png)
![Smart Leave Advisor](screenshots/risky.png)