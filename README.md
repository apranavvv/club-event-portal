# Club Event Portal
**Live demo:** https://apranavvv.pythonanywhere.com

A Django web app for running college club events, from publishing an event to marking attendance at the door.

## Features

- Sign up and login, with student, club organiser and admin roles
- Organisers create events with a date, venue, seat limit and poster
- Admin approval before an event goes public
- Search and registration for students
- Automatic waitlist that promotes the next student when a seat is freed
- QR code for each confirmed registration, used for check-in

## Screenshots
<img width="784" height="363" alt="home page" src="https://github.com/user-attachments/assets/2ca42d16-8258-40cb-b47c-0525fc59488e" />
<img width="785" height="362" alt="event page" src="https://github.com/user-attachments/assets/4f3ca377-aaef-43eb-a917-9b07bd67d017" />


## Tech stack

Django, SQLite, Django templates, Bootstrap 5

## Run it locally

```bash
git clone https://github.com/apranavvv/club-event-portal.git
cd club-event-portal
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000. In `/admin/`, create a club, give a user the organiser role and add them to the club.

## Design note

Registration locks the event row with `select_for_update()` so that two students can't take the last seat at once. The lock takes effect on databases such as PostgreSQL; SQLite ignores it.


