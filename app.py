from flask import Flask, render_template, request, redirect, session
from db_config import get_db_connection

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template('index.html')


# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s,%s,%s)",
            (name, email, password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')


# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT user_id, email FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session['user_id'] = user[0]
            session['user_email'] = user[1]
            return redirect('/movies')

    return render_template('login.html')


# ---------------- MOVIES ----------------
@app.route('/movies')
def movies():
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM movies")
    data = cursor.fetchall()
    conn.close()

    return render_template('movies.html', movies=data)


# ---------------- SEATS ----------------
@app.route('/seats/<int:movie_id>')
def seats(movie_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM seats WHERE movie_id=%s", (movie_id,))
    data = cursor.fetchall()

    conn.close()

    return render_template('seats.html', seats=data, movie_id=movie_id)


# ---------------- TICKET PREVIEW ----------------
@app.route('/ticket/<int:seat_id>/<int:movie_id>')
def ticket(seat_id, movie_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT title FROM movies WHERE movie_id=%s", (movie_id,))
    movie = cursor.fetchone()

    cursor.execute("SELECT seat_number FROM seats WHERE seat_id=%s", (seat_id,))
    seat = cursor.fetchone()

    conn.close()

    return render_template(
        'ticket.html',
        movie_name=movie[0],
        seat_number=seat[0],
        user_email=session['user_email'],
        seat_id=seat_id,
        movie_id=movie_id
    )


# ---------------- CONFIRM BOOKING ----------------
@app.route('/confirm_booking/<int:seat_id>/<int:movie_id>')
def confirm_booking(seat_id, movie_id):
    user_id = session['user_id']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO bookings (user_id, movie_id, seat_id) VALUES (%s,%s,%s)",
        (user_id, movie_id, seat_id)
    )

    cursor.execute(
        "UPDATE seats SET status='booked' WHERE seat_id=%s",
        (seat_id,)
    )

    conn.commit()
    conn.close()

    return redirect('/booking_success')


# ---------------- BOOKING SUCCESS ----------------
@app.route('/booking_success')
def booking_success():
    return render_template('booking_success.html')


# ---------------- FEEDBACK ----------------
@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        message = request.form['message']
        rating = request.form['rating']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO feedback (message, rating) VALUES (%s,%s)",
            (message, rating)
        )

        conn.commit()
        conn.close()

        return redirect('/movies')

    return render_template('feedback.html')


# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    user_id = session['user_id']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT movies.title, seats.seat_number, bookings.booking_id
        FROM bookings
        JOIN movies ON bookings.movie_id = movies.movie_id
        JOIN seats ON bookings.seat_id = seats.seat_id
        WHERE bookings.user_id = %s
    """, (user_id,))

    data = cursor.fetchall()
    conn.close()

    return render_template('dashboard.html', bookings=data)


# ---------------- CANCEL BOOKING ----------------
@app.route('/cancel/<int:booking_id>')
def cancel_booking(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT seat_id FROM bookings WHERE booking_id=%s", (booking_id,))
    seat = cursor.fetchone()

    if seat:
        seat_id = seat[0]

        cursor.execute("DELETE FROM bookings WHERE booking_id=%s", (booking_id,))
        cursor.execute("UPDATE seats SET status='available' WHERE seat_id=%s", (seat_id,))

    conn.commit()
    conn.close()

    return redirect('/dashboard')


# ---------------- ADMIN LOGIN ----------------
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "123":
            session['admin'] = True
            return redirect('/admin')

    return render_template('admin_login.html')


# ---------------- ADMIN DASHBOARD ----------------
@app.route('/admin')
def admin():
    if not session.get('admin'):
        return redirect('/admin_login')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT movies.title, COUNT(bookings.booking_id)
        FROM movies
        LEFT JOIN bookings ON movies.movie_id = bookings.movie_id
        GROUP BY movies.movie_id
    """)

    data = cursor.fetchall()
    conn.close()

    return render_template('admin.html', data=data)


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


if __name__ == "__main__":
    app.run(debug=True)