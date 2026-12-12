# IT Helpdesk Ticketing System

A web app where users report IT issues and support agents track and resolve them,
with role-based access, SLA deadlines and an admin dashboard.

**Live demo:** <your Render link>
**Demo logins:** see the table below

## Features
- Register and login with hashed passwords and role-based access (User, Agent, Admin)
- Create tickets with category and priority; status flow Open > In Progress > Resolved > Closed
- Ticket history (audit trail) of every status change
- Comments on tickets
- Search and filter by title, ID, status, priority, date and overdue
- SLA deadlines (High 4h, Medium 24h, Low 72h) with automatic overdue detection
- Admin dashboard: ticket counts, priority chart, agent workload, average resolution time
- Security: password hashing, CSRF protection, parameterized SQL, server-side permission checks

## Tech stack
Python, Flask, MySQL, HTML, CSS, JavaScript, Chart.js, Postman, Git/GitHub

## Screenshots
![Login_page](screenshots/login_page.png)
![Admin_Dashboard](screenshots/Admin_dashboard.png)
![User's_My_Tickets](screenshots/User's_My_Tickets.png)
![Create New Ticket](screenshots/Create_New_Ticket.png)
![Ticket detail](screenshots/Ticket_detail.png)
![All Tickets](screenshots/All_Tickets.png)

## Database design
Four tables: `users`, `tickets`, `comments`, `ticket_history`. See `schema.sql`.

## Run it locally
1. Install Python 3 and MySQL.
2. `git clone <your repo link>` and open the folder.
3. `python -m venv venv` then activate it, then `pip install -r requirements.txt`
4. Run `schema.sql` in MySQL Workbench.
5. Create a `.env` file:
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=helpdesk
   SECRET_KEY=any-long-random-text
   FLASK_DEBUG=1
   ```
6. `python app.py` and open http://127.0.0.1:5000

## Demo accounts
| Role | Email | Password |
|---|---|---|
| User | tanmay@example.com | User@123 |
| Agent | priya@example.com | Agent@123 |
| Admin | admin@example.com | Admin@123 |


