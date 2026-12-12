# IT Helpdesk Ticketing System

A web application where users report IT issues and support agents track and resolve them. It has role-based access (User, Agent, Admin), SLA deadlines with automatic overdue detection, a full ticket history and an admin dashboard.

![Python](https://img.shields.io/badge/Python-3-blue) ![Flask](https://img.shields.io/badge/Flask-web%20framework-lightgrey) ![MySQL](https://img.shields.io/badge/MySQL-database-orange)

## Screenshots

| Login | Admin dashboard |
|---|---|
| ![Login](screenshots/Login_page.png) | ![Dashboard](screenshots/Admin_dashboard.png) |

| My Tickets (user) | Create ticket |
|---|---|
| ![My Tickets](screenshots/User's_My_Tickets.png) | ![New Ticket](screenshots/Create_New_Ticket.png) |

| Ticket detail | All Tickets (agent / admin) |
|---|---|
| ![Ticket detail](screenshots/Ticket_detail.png) | ![All Tickets](screenshots/All_Tickets.png) |

## Features

- **Accounts and roles:** register and log in as a **User**; **Agent** and **Admin** roles have extra permissions
- **Tickets:** create a ticket with category and priority; status flow Open, In Progress, Resolved, Closed
- **Ticket history:** every status change is saved (who, when, old and new status)
- **Comments:** users and agents discuss inside the ticket
- **Search and filters:** by title or ID, status, priority, date range and overdue
- **SLA tracking:** deadline by priority (High 4h, Medium 24h, Low 72h) and automatic **Overdue** marking
- **Admin dashboard:** ticket counts, priority chart, workload per agent, average resolution time
- **Responsive UI:** works on desktop and mobile

## Who can do what

| Action | User | Agent | Admin |
|---|:---:|:---:|:---:|
| Create a ticket | Yes | | |
| View own tickets | Yes | | |
| View all tickets | | Yes | Yes |
| Comment | Own tickets | Any ticket | Any ticket |
| Change status | | Yes | Yes |
| Assign an agent | | | Yes |
| View dashboard | | | Yes |

## Security

- Passwords are stored as hashes (Werkzeug), never as plain text
- CSRF protection on every form (Flask-WTF); logout is a POST request
- SQL queries use parameters, which prevents SQL injection
- Permissions are checked on the server, not only hidden in the menu. A user cannot open another user's ticket by changing the URL
- Secrets and database settings are read from environment variables, not from the code

## Tech stack

| Part | Tools |
|---|---|
| Backend | Python, Flask, Jinja2 |
| Database | MySQL (`mysql-connector-python`) |
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Tools | Git, GitHub, VS Code, MySQL Workbench |

## Database design

Four tables, created by `schema.sql`:

| Table | Purpose |
|---|---|
| `users` | name, email, password hash, role |
| `tickets` | title, description, category, priority, status, creator, assigned agent, dates |
| `comments` | messages on a ticket |
| `ticket_history` | audit trail of status changes |

Overdue is calculated when a page loads (open ticket past its SLA deadline), so it is never stored and always up to date.

## Project structure

```
helpdesk-ticketing-system/
├── app.py            # routes and logic
├── auth_utils.py     # login and role checks
├── config.py         # settings from environment variables
├── db.py             # database connection
├── schema.sql        # tables and demo data
├── requirements.txt
├── templates/        # HTML pages (Jinja2)
├── static/           # CSS
└── screenshots/
```

## Run it locally

**You need:** Python 3, MySQL Server and MySQL Workbench.

1. Clone the project:
   ```bash
   git clone https://github.com/tanmaypatil0001/helpdesk-ticketing-system.git
   cd helpdesk-ticketing-system
   ```
2. Create a virtual environment and install the packages:
   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows
   # source venv/bin/activate     # Mac / Linux
   pip install -r requirements.txt
   ```
3. Open `schema.sql` in MySQL Workbench and run it. It creates the `helpdesk` database, the tables and the demo data.
   It starts with `DROP TABLE`, so running it again **resets** all data.
4. Create a file named `.env` in the project folder:
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=helpdesk
   SECRET_KEY=any-long-random-text
   FLASK_DEBUG=1
   ```
5. Start the app:
   ```bash
   python app.py
   ```
6. Open http://127.0.0.1:5000

## Demo accounts

Created by `schema.sql` for testing only:

| Role | Email | Password |
|---|---|---|
| User | tanmay@example.com | User@123 |
| Agent | priya@example.com | Agent@123 |
| Admin | admin@example.com | Admin@123 |

Remove these demo accounts before using the system for real.

## How roles are created

- Anyone who registers becomes a **User**.
- Agent and Admin accounts come from `schema.sql`.
- To promote a person, run this in MySQL:
  ```sql
  UPDATE users SET role = 'agent' WHERE email = 'person@example.com';
  ```
  Use `'admin'` for an admin. The change applies at their next login.

## Future improvements

- Admin page to create users and change roles
- Change password and forgot password
- Deactivate users
- Email notifications
- Deployment with a cloud MySQL database

## Author

**Tanmay Patil**, Computer Engineering student
[GitHub](https://github.com/tanmaypatil0001) | [LinkedIn](https://linkedin.com/in/tanmay-patil-a67907321)
