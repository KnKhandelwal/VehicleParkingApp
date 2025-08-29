import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func

from backend.models.parking import ParkingLot, ParkingSpot, Reservation
from backend.app import db, cache

user_bp = Blueprint('user_bp', __name__)

# view available lots
@user_bp.route('/lots', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60) # Cache this response for 60 seconds
def get_available_lots():
    """Gets all parking lots that have available spots."""
    lots = ParkingLot.query.all()
    output = []
    for lot in lots:
        available_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
        if available_spots > 0:
            lot_data = {
                'id': lot.id,
                'name': lot.name,
                'address': lot.address,
                'pin_code': lot.pin_code,
                'price_per_hour': lot.price_per_hour,
                'available_spots': available_spots
            }
            output.append(lot_data)
    return jsonify(output), 200

# user to book a spot 
@user_bp.route('/book', methods=['POST'])
@jwt_required()
def book_spot():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    lot_id = data.get('lot_id')

    if not lot_id:
        return jsonify({"msg": "lot_id is required"}), 400

    spot = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').first()
    if not spot:
        return jsonify({"msg": "No available spots in this lot"}), 404
    
    active_reservation = Reservation.query.filter_by(user_id=user_id, leaving_timestamp=None).first()
    if active_reservation:
        return jsonify({"msg": "You already have an active reservation"}), 409

    spot.status = 'O'
    new_reservation = Reservation(user_id=user_id, spot_id=spot.id)
    db.session.add(new_reservation)
    db.session.commit()

    # Clear the cache because the list of available lots has now changed.
    cache.delete_memoized(get_available_lots)
    
    lot = ParkingLot.query.get(spot.lot_id)

    return jsonify({
        "msg": f"Spot {spot.spot_number} in lot {lot.name} booked successfully",
        "reservation_id": new_reservation.id
    }), 201

#  user to release their spot
@user_bp.route('/release', methods=['POST'])
@jwt_required()
def release_spot():
    """Releases a user's spot and calculates the final cost."""
    user_id = int(get_jwt_identity())
    
    # Find the user's current active reservation
    reservation = Reservation.query.filter_by(user_id=user_id, leaving_timestamp=None).first()
    if not reservation:
        return jsonify({"msg": "No active reservation found"}), 404

    spot = ParkingSpot.query.get(reservation.spot_id)
    spot.status = 'A' # Free up the spot.
    
    # Record the leaving time and calculate the final cost
    reservation.leaving_timestamp = datetime.datetime.utcnow()
    
    lot = ParkingLot.query.get(spot.lot_id)
    duration_seconds = (reservation.leaving_timestamp - reservation.parking_timestamp).total_seconds()
    duration_hours = duration_seconds / 3600
    reservation.parking_cost = round(duration_hours * lot.price_per_hour, 2)
    
    db.session.commit()

    # Clear the cache because a spot has become available.
    cache.delete_memoized(get_available_lots)
    
    return jsonify({
        "msg": f"Spot {spot.spot_number} released successfully",
        "cost": reservation.parking_cost
    }), 200

# user to get their parking history
@user_bp.route('/reservations', methods=['GET'])
@jwt_required()
def get_reservation_history():
    user_id = int(get_jwt_identity())
    reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.parking_timestamp.desc()).all()
    
    output = []
    for res in reservations:
        spot = ParkingSpot.query.get(res.spot_id)
        
        if not spot:
            continue

        lot = ParkingLot.query.get(spot.lot_id)
        if not lot:
            continue

        output.append({
            'reservation_id': res.id,
            'lot_name': lot.name,
            'spot_number': spot.spot_number,
            'parked_at': res.parking_timestamp.isoformat(),
            'left_at': res.leaving_timestamp.isoformat() if res.leaving_timestamp else 'Still Parked',
            'cost': res.parking_cost
        })
    
    return jsonify(output), 200

# trigger the async CSV export job
@user_bp.route('/export-csv', methods=['POST'])
@jwt_required()
def trigger_csv_export():
    from backend.tasks import export_parking_history

    user_id = int(get_jwt_identity())
    
    export_parking_history.delay(user_id)
    
    return jsonify({
        "msg": "Your parking history export has been started."
    }), 202

# user-specific summary stats
@user_bp.route('/summary', methods=['GET'])
@jwt_required()
def user_summary():
    user_id = int(get_jwt_identity())
    
    total_spent = db.session.query(func.sum(Reservation.parking_cost))\
        .filter(Reservation.user_id == user_id).scalar() or 0
        
    most_used_lot_query = db.session.query(
        ParkingLot.name,
        func.count(Reservation.id).label('visit_count')
    ).join(ParkingSpot, ParkingLot.id == ParkingSpot.lot_id)\
     .join(Reservation, ParkingSpot.id == Reservation.spot_id)\
     .filter(Reservation.user_id == user_id)\
     .group_by(ParkingLot.name)\
     .order_by(func.count(Reservation.id).desc())\
     .first()

    summary_data = {
        'total_reservations': Reservation.query.filter_by(user_id=user_id).count(),
        'total_spent': round(total_spent, 2),
        'most_used_lot': most_used_lot_query.name if most_used_lot_query else "N/A"
    }
    
    return jsonify(summary_data), 200