import csv
import os
from io import StringIO
from celery.schedules import crontab
from flask_mail import Message
import datetime
from sqlalchemy import func
from backend.app import celery, mail, db
from .models.user import User
from .models.parking import Reservation, ParkingSpot, ParkingLot


@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(
        crontab(hour=19, minute=0),
        send_daily_reminder.s(),
        name='Send daily reminder every evening'
    )
    sender.add_periodic_task(
        crontab(day_of_month=1, hour=8, minute=0),
        generate_monthly_reports.s(),
        name='Generate monthly reports on the 1st'
    )


@celery.task
def send_daily_reminder():
    seven_days_ago = datetime.datetime.utcnow() - datetime.timedelta(days=7)
    active_user_ids = db.session.query(User.id).join(Reservation).filter(
        Reservation.parking_timestamp >= seven_days_ago
    ).distinct()
    
    inactive_users = User.query.filter(
        User.id.notin_(active_user_ids),
        User.role == 'user'
    ).all()

    for user in inactive_users:
        email_body = f"""Hi {user.username},

We've missed you! Don't forget to book a parking spot with us if you need one.

- The Parking App Team"""
        
        msg = Message(
            subject="A Friendly Reminder from the Parking App",
            recipients=[user.email],
            body=email_body
        )
        try:
            mail.send(msg)
            print(f"Daily reminder sent to {user.email}")
        except Exception as e:
            print(f"Failed to send daily reminder to {user.email}: {e}")
            
    return f"Daily reminder sent to {len(inactive_users)} inactive users."


@celery.task
def generate_monthly_reports():
    users = User.query.filter_by(role='user').all()

    now = datetime.datetime.utcnow()
    first_day_this_month = datetime.datetime(now.year, now.month, 1)
    last_day_prev_month = first_day_this_month - datetime.timedelta(days=1)

    for user in users:
        reservations = Reservation.query.filter_by(user_id=user.id).all()

        total_spent = sum(res.parking_cost or 0 for res in reservations)
        total_bookings = len(reservations)

        lot_usage = {}
        for res in reservations:
            spot = ParkingSpot.query.get(res.spot_id)
            if spot:
                lot = ParkingLot.query.get(spot.lot_id)
                if lot:
                    lot_usage[lot.name] = lot_usage.get(lot.name, 0) + 1

        most_used_lot = max(lot_usage.items(), key=lambda x: x[1])[0] if lot_usage else "N/A"

        html_body = f"""
        <html>
            <body>
                <h2>Your Monthly Parking Summary for {last_day_prev_month.strftime('%B %Y')}</h2>
                <p>Hi {user.username},</p>
                <p>Here is your activity report for the past month:</p>
                <ul>
                    <li><strong>Total Spots Booked:</strong> {total_bookings}</li>
                    <li><strong>Total Amount Spent:</strong> Rs.{total_spent:.2f}</li>
                    <li><strong>Your Most Used Parking Lot:</strong> {most_used_lot}</li>
                </ul>
                <p>Thank you for using the Vehicle Parking App!</p>
            </body>
        </html>
        """

        msg = Message(
            subject=f"Your Monthly Parking Report for {last_day_prev_month.strftime('%B %Y')}",
            recipients=[user.email],
            html=html_body
        )
        try:
            mail.send(msg)
            print(f"Monthly report sent to {user.email}")
        except Exception as e:
            print(f"Failed to send report to {user.email}: {e}")

    return f"Monthly report task finished for {len(users)} users."


@celery.task
def export_parking_history(user_id):
    user = User.query.get(user_id)
    if not user:
        return "User not found."

    reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.parking_timestamp.desc()).all()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Reservation ID', 'Lot Name', 'Spot Number', 'Parked At', 'Left At', 'Cost (Rs.)'])

    for res in reservations:
        spot = ParkingSpot.query.get(res.spot_id)
        if not spot:
            continue
        lot = ParkingLot.query.get(spot.lot_id)
        if not lot:
            continue

        writer.writerow([
            res.id,
            lot.name,
            spot.spot_number,
            res.parking_timestamp.isoformat(),
            res.leaving_timestamp.isoformat() if res.leaving_timestamp else 'Still Parked',
            res.parking_cost
        ])
    
    csv_data = output.getvalue()
    file_path = f"parking_history_{user.username}.csv"
    with open(file_path, 'w', newline='') as f:
        f.write(csv_data)

    print(f"CSV export for user {user.username} has been saved to {file_path}")
    return f"CSV export for user {user.username} completed."
