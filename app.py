from datetime import datetime
from flask import Flask, render_template, request, redirect, session, flash, abort
from flask_wtf.csrf import CSRFProtect, CSRFError
from werkzeug.security import generate_password_hash, check_password_hash
import config
from db import get_db
from auth_utils import login_required, roles_required

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
csrf = CSRFProtect(app)

# app = Flask(__name__)
# app.secret_key = config.SECRET_KEY
SLA_HOURS_SQL = "CASE t.priority WHEN 'High' THEN 4 WHEN 'Medium' THEN 24 ELSE 72 END"
OVERDUE_SQL = (
    "(t.status IN ('Open','In Progress') AND "
    f"NOW() > DATE_ADD(t.created_at, INTERVAL {SLA_HOURS_SQL} HOUR))"
)

def go_home_by_role():
    role = session.get("role")
    if role == "user":
        return redirect("/tickets")
    if role == "admin":
        return redirect("/dashboard")
    return redirect("/admin/tickets")

@app.route("/")
def home():
    if "user_id" in session:
        return go_home_by_role()
    return redirect("/login")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if (not name or len(name) > 100 or "@" not in email or len(email) > 100
                or len(password) < 6):
            flash("Fill all fields. Password must be at least 6 characters.")
            return render_template("register.html")

        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            cur.close(); conn.close()
            flash("This email is already registered.")
            return render_template("register.html")

        # new accounts are always normal users
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (%s, %s, %s, 'user')",
            (name, email, generate_password_hash(password)),
        )
        conn.commit()
        cur.close(); conn.close()
        flash("Account created. Please log in.")
        return redirect("/login")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close(); conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return go_home_by_role()

        flash("Wrong email or password.")
    return render_template("login.html")

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/login")

# @app.route("/tickets")
# @login_required
# @roles_required("user")
# def my_tickets():
#     return render_template("page.html", title="My Tickets")


# @app.route("/admin/tickets")
# @login_required
# @roles_required("agent", "admin")
# def all_tickets():
#     return render_template("page.html", title="All Tickets")

CATEGORIES = ["Login", "Software", "Hardware", "Network", "Email", "Server", "Other"]
PRIORITIES = ["Low", "Medium", "High"]


def valid_date(value):
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return value
    except ValueError:
        return ""
    
@app.route("/tickets")
@login_required
@roles_required("user")
def my_tickets():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT id, title, priority, status, created_at FROM tickets "
        "WHERE created_by = %s ORDER BY created_at DESC",
        (session["user_id"],),
    )
    tickets = cur.fetchall()
    cur.close(); conn.close()
    return render_template("my_tickets.html", tickets=tickets)


@app.route("/tickets/new", methods=["GET", "POST"])
@login_required
@roles_required("user")
def new_ticket():
    if request.method == "POST":
        title = request.form["title"].strip()
        description = request.form["description"].strip()
        category = request.form["category"]
        priority = request.form["priority"]

        if (not title or not description or len(title) > 150 or len(description) > 5000
                or category not in CATEGORIES or priority not in PRIORITIES):
            flash("Please fill all fields correctly.")
            return render_template("new_ticket.html", categories=CATEGORIES, priorities=PRIORITIES)

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO tickets (title, description, category, priority, status, created_by) "
            "VALUES (%s, %s, %s, %s, 'Open', %s)",
            (title, description, category, priority, session["user_id"]),
        )
        ticket_id = cur.lastrowid
        # first row of the audit trail
        cur.execute(
            "INSERT INTO ticket_history (ticket_id, changed_by, old_status, new_status) "
            "VALUES (%s, %s, NULL, 'Open')",
            (ticket_id, session["user_id"]),
        )
        conn.commit()
        cur.close(); conn.close()
        flash("Ticket created.")
        return redirect(f"/tickets/{ticket_id}")

    return render_template("new_ticket.html", categories=CATEGORIES, priorities=PRIORITIES)

@app.route("/tickets/<int:ticket_id>")
@login_required
def ticket_detail(ticket_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT t.*, c.name AS creator, a.name AS agent, "
        f"DATE_ADD(t.created_at, INTERVAL {SLA_HOURS_SQL} HOUR) AS deadline, "
        f"{OVERDUE_SQL} AS overdue "
        "FROM tickets t JOIN users c ON t.created_by = c.id "
        "LEFT JOIN users a ON t.assigned_to = a.id WHERE t.id = %s",
        (ticket_id,),
    )
    ticket = cur.fetchone()
    if not ticket:
        cur.close(); conn.close()
        abort(404)

    # a user can only open their own tickets
    if session["role"] == "user" and ticket["created_by"] != session["user_id"]:
        cur.close(); conn.close()
        abort(403)

    cur.execute(
        "SELECT h.old_status, h.new_status, h.changed_at, u.name "
        "FROM ticket_history h JOIN users u ON h.changed_by = u.id "
        "WHERE h.ticket_id = %s ORDER BY h.changed_at, h.id",
        (ticket_id,),
    )
    history = cur.fetchall()

    cur.execute(
        "SELECT c.message, c.created_at, u.name, u.role "
        "FROM comments c JOIN users u ON c.user_id = u.id "
        "WHERE c.ticket_id = %s ORDER BY c.created_at, c.id",
        (ticket_id,),
    )
    comments = cur.fetchall()

    agents = []
    if session["role"] == "admin":
        cur.execute("SELECT id, name FROM users WHERE role = 'agent' ORDER BY name")
        agents = cur.fetchall()

    cur.close(); conn.close()
    return render_template(
        "ticket_detail.html", ticket=ticket, history=history,
        comments=comments, agents=agents, statuses=STATUSES,
    )

@app.errorhandler(404)
def not_found(e):
    return render_template("page.html", title="Page not found (404)"), 404

STATUSES = ["Open", "In Progress", "Resolved", "Closed"]
@app.route("/admin/tickets")
@login_required
@roles_required("agent", "admin")
def all_tickets():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    priority = request.args.get("priority", "")
    date_from = valid_date(request.args.get("date_from", ""))
    date_to = valid_date(request.args.get("date_to", ""))
    overdue = request.args.get("overdue", "")

    conditions, params = [], []
    if q:
        conditions.append("(t.title LIKE %s OR t.id = %s)")
        params += [f"%{q}%", int(q) if q.isdigit() else 0]
    if status in STATUSES:
        conditions.append("t.status = %s")
        params.append(status)
    if priority in PRIORITIES:
        conditions.append("t.priority = %s")
        params.append(priority)
    if date_from:
        conditions.append("DATE(t.created_at) >= %s")
        params.append(date_from)
    if date_to:
        conditions.append("DATE(t.created_at) <= %s")
        params.append(date_to)
    if overdue == "1":
        conditions.append(OVERDUE_SQL)

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT t.id, t.title, t.priority, t.status, t.created_at, "
        "c.name AS creator, a.name AS agent, "
        f"DATE_ADD(t.created_at, INTERVAL {SLA_HOURS_SQL} HOUR) AS deadline, "
        f"{OVERDUE_SQL} AS overdue "
        "FROM tickets t JOIN users c ON t.created_by = c.id "
        "LEFT JOIN users a ON t.assigned_to = a.id "
        f"{where} ORDER BY overdue DESC, t.created_at DESC",
        params,
    )
    tickets = cur.fetchall()
    cur.close(); conn.close()
    return render_template(
        "all_tickets.html", tickets=tickets, statuses=STATUSES, priorities=PRIORITIES,
        q=q, status=status, priority=priority, date_from=date_from,
        date_to=date_to, overdue=overdue,
    )


@app.route("/tickets/<int:ticket_id>/status", methods=["POST"])
@login_required
@roles_required("agent", "admin")
def update_status(ticket_id):
    new_status = request.form.get("status")
    if new_status not in STATUSES:
        abort(400)

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    # cur.execute("SELECT status FROM tickets WHERE id = %s", (ticket_id,))
    cur.execute(
        f"SELECT t.*, c.name AS creator, a.name AS agent, "
        f"DATE_ADD(t.created_at, INTERVAL {SLA_HOURS_SQL} HOUR) AS deadline, "
        f"{OVERDUE_SQL} AS overdue "
        "FROM tickets t JOIN users c ON t.created_by = c.id "
        "LEFT JOIN users a ON t.assigned_to = a.id WHERE t.id = %s",
        (ticket_id,),
    )
    ticket = cur.fetchone()
    if not ticket:
        cur.close(); conn.close()
        abort(404)

    old_status = ticket["status"]
    if old_status == new_status:
        flash("Status is already " + new_status + ".")
    else:
        if new_status == "Resolved":
            resolved = "NOW()"
        elif new_status == "Closed":
            resolved = "COALESCE(resolved_at, NOW())"
        else:
            resolved = "NULL"
        cur.execute(
            f"UPDATE tickets SET status = %s, resolved_at = {resolved} WHERE id = %s",
            (new_status, ticket_id),
        )
        cur.execute(
            "INSERT INTO ticket_history (ticket_id, changed_by, old_status, new_status) "
            "VALUES (%s, %s, %s, %s)",
            (ticket_id, session["user_id"], old_status, new_status),
        )
        conn.commit()
        flash("Status updated.")
    cur.close(); conn.close()
    return redirect(f"/tickets/{ticket_id}")


@app.route("/tickets/<int:ticket_id>/assign", methods=["POST"])
@login_required
@roles_required("admin")
def assign_ticket(ticket_id):
    agent_id = request.form.get("agent_id", type=int)

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id FROM users WHERE id = %s AND role = 'agent'", (agent_id,))
    if not cur.fetchone():
        cur.close(); conn.close()
        abort(400)

    cur.execute("UPDATE tickets SET assigned_to = %s WHERE id = %s", (agent_id, ticket_id))
    conn.commit()
    cur.close(); conn.close()
    flash("Ticket assigned.")
    return redirect(f"/tickets/{ticket_id}")

@app.route("/tickets/<int:ticket_id>/comments", methods=["POST"])
@login_required
def add_comment(ticket_id):
    message = request.form.get("message", "").strip()

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT created_by FROM tickets WHERE id = %s", (ticket_id,))
    ticket = cur.fetchone()
    if not ticket:
        cur.close(); conn.close()
        abort(404)

    # a user can only comment on their own tickets
    if session["role"] == "user" and ticket["created_by"] != session["user_id"]:
        cur.close(); conn.close()
        abort(403)

    if not message or len(message) > 2000:
        cur.close(); conn.close()
        flash("Comment cannot be empty or longer than 2000 characters.")
        return redirect(f"/tickets/{ticket_id}")

    cur.execute(
        "INSERT INTO comments (ticket_id, user_id, message) VALUES (%s, %s, %s)",
        (ticket_id, session["user_id"], message),
    )
    conn.commit()
    cur.close(); conn.close()
    return redirect(f"/tickets/{ticket_id}")

@app.route("/dashboard")
@login_required
@roles_required("admin")
def dashboard():
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT status, COUNT(*) AS n FROM tickets GROUP BY status")
    by_status = {r["status"]: r["n"] for r in cur.fetchall()}

    cur.execute(f"SELECT COUNT(*) AS n FROM tickets t WHERE {OVERDUE_SQL}")
    overdue_count = cur.fetchone()["n"]

    cur.execute("SELECT priority, COUNT(*) AS n FROM tickets GROUP BY priority")
    p = {r["priority"]: r["n"] for r in cur.fetchall()}
    by_priority = [p.get("High", 0), p.get("Medium", 0), p.get("Low", 0)]

    cur.execute(
        "SELECT AVG(TIMESTAMPDIFF(MINUTE, created_at, resolved_at)) / 60 AS hrs "
        "FROM tickets WHERE resolved_at IS NOT NULL"
    )
    avg = cur.fetchone()["hrs"]
    avg_hours = round(float(avg), 1) if avg is not None else None

    cur.execute(
        "SELECT a.name, COUNT(*) AS n FROM tickets t "
        "JOIN users a ON t.assigned_to = a.id "
        "WHERE t.status IN ('Open','In Progress') "
        "GROUP BY a.name ORDER BY n DESC"
    )
    per_agent = cur.fetchall()

    cur.execute(
        f"SELECT t.id, t.title, t.priority, t.status, t.created_at, {OVERDUE_SQL} AS overdue "
        "FROM tickets t ORDER BY t.created_at DESC LIMIT 5"
    )
    recent = cur.fetchall()
    cur.close(); conn.close()

    return render_template(
        "dashboard.html",
        open_count=by_status.get("Open", 0),
        progress_count=by_status.get("In Progress", 0),
        done_count=by_status.get("Resolved", 0) + by_status.get("Closed", 0),
        overdue_count=overdue_count,
        by_priority=by_priority,
        total=sum(by_priority),
        avg_hours=avg_hours,
        per_agent=per_agent,
        recent=recent,
    )

@app.errorhandler(403)
def forbidden(e):
    return render_template("page.html", title="Access denied (403)"), 403

@app.errorhandler(CSRFError)
def csrf_error(e):
    return render_template("page.html", title="Session expired. Go back, refresh the page and try again."), 400


@app.errorhandler(500)
def server_error(e):
    return render_template("page.html", title="Something went wrong (500)"), 500

if __name__ == "__main__":
    app.run(debug=config.DEBUG)