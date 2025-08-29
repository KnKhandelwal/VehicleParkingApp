import datetime
from functools import wraps
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from sqlalchemy import func

from backend.models.parking import ParkingLot, ParkingSpot, Reservation
from backend.models.user import User
from backend.app import db

admin_bp = Blueprint('admin_bp', __name__)

def admin_required():
    """
    decorator to verify that the JWT belongs to an admin.
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            claims = get_jwt()
            if claims.get("role") == "admin":
                return fn(*args, **kwargs)
            else:
                return jsonify(msg="Admin access required"), 403
        return decorator
    return wrapper

#  to retrieve a list of all registered users 
@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@admin_required()
def get_all_users():
    """Fetches all users with the 'user' role."""
    users = User.query.filter_by(role='user').all()
    output = [{'id': user.id, 'username': user.username, 'email': user.email} for user in users]
    return jsonify(output), 200

# to create a new parking lot and its associated spots
@admin_bp.route('/lots', methods=['POST'])
@jwt_required()
@admin_required()
def create_parking_lot():
    
    data = request.get_json()
    name = data.get('name')
    address = data.get('address')
    pin_code = data.get('pin_code')
    price_per_hour = data.get('price_per_hour')
    number_of_spots = data.get('number_of_spots')

    # Validate that all required fields are present in the request
    if not all([name, address, pin_code, price_per_hour, number_of_spots]):
        return jsonify({"msg": "Missing required fields"}), 400

    new_lot = ParkingLot(name=name, address=address, pin_code=pin_code, price_per_hour=price_per_hour)
    db.session.add(new_lot)
    # Flush the session to obtain the primary key (ID) of the new lot
    # before committing. This ID is needed to associate the spots
    db.session.flush() 

    # Create the parking spots in bulk for this new lot
    for i in range(1, int(number_of_spots) + 1):
        spot = ParkingSpot(spot_number=i, lot_id=new_lot.id)
        db.session.add(spot)
    
    db.session.commit()
    return jsonify({"msg": f"Parking lot '{name}' and {number_of_spots} spots created successfully"}), 201

#  to get a list of all parking lots with summary data
@admin_bp.route('/lots', methods=['GET'])
@jwt_required()
@admin_required()
def get_all_parking_lots():
    lots = ParkingLot.query.all()
    output = []
    for lot in lots:
        lot_data = {
            'id': lot.id,
            'name': lot.name,
            'address': lot.address,
            'pin_code': lot.pin_code,
            'price_per_hour': lot.price_per_hour,
            'total_spots': len(lot.spots),
            'occupied_spots': ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
        }
        output.append(lot_data)
        
    return jsonify(output), 200

#  to update the details of a specific parking lot
@admin_bp.route('/lots/<int:lot_id>', methods=['PUT'])
@jwt_required()
@admin_required()
def update_lot(lot_id):
    """Updates attributes of an existing ParkingLot."""
    lot = ParkingLot.query.get_or_404(lot_id)
    data = request.get_json()
    lot.name = data.get('name', lot.name)
    lot.address = data.get('address', lot.address)
    lot.pin_code = data.get('pin_code', lot.pin_code)
    lot.price_per_hour = data.get('price_per_hour', lot.price_per_hour)
    db.session.commit()
    return jsonify({"msg": "Parking lot updated successfully"}), 200

# to delete a parking lot
@admin_bp.route('/lots/<int:lot_id>', methods=['DELETE'])
@jwt_required()
@admin_required()
def delete_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    occupied_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
    if occupied_spots > 0:
        return jsonify({"msg": "Cannot delete lot with occupied spots"}), 409
    
    db.session.delete(lot)
    db.session.commit()
    return jsonify({"msg": "Parking lot deleted successfully"}), 200

# to get the status of all spots within a specific lot
@admin_bp.route('/lots/<int:lot_id>/spots', methods=['GET'])
@jwt_required()
@admin_required()
def get_spots_in_lot(lot_id):
    spots = ParkingSpot.query.filter_by(lot_id=lot_id).order_by(ParkingSpot.spot_number).all()
    if not spots:
        return jsonify({"msg": "No spots found for this lot"}), 404

    output = []
    for spot in spots:
        spot_data = {
            'spot_id': spot.id,
            'spot_number': spot.spot_number,
            'status': 'Available' if spot.status == 'A' else 'Occupied'
        }
        output.append(spot_data)
        
    return jsonify(output), 200

# to get detailed information for a single occupied spot
@admin_bp.route('/spots/<int:spot_id>', methods=['GET'])
@jwt_required()
@admin_required()
def get_spot_details(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    if spot.status == 'A':
        return jsonify({"msg": "This spot is currently available."}), 200

    reservation = Reservation.query.filter_by(spot_id=spot.id, leaving_timestamp=None).first()
    if not reservation:
        return jsonify({"msg": "Could not find active reservation for this spot."}), 404

    user = User.query.get(reservation.user_id)
    lot = ParkingLot.query.get(spot.lot_id)

    duration_seconds = (datetime.datetime.utcnow() - reservation.parking_timestamp).total_seconds()
    duration_hours = duration_seconds / 3600
    estimated_cost = round(duration_hours * lot.price_per_hour, 2)

    details = {
        'spot_id': spot.id,
        'spot_number': spot.spot_number,
        'lot_name': lot.name,
        'parked_by_user': user.username,
        'user_id': user.id,
        'parked_at': reservation.parking_timestamp.isoformat(),
        'estimated_cost': estimated_cost,
    }
    return jsonify(details), 200

# to delete a single, available parking spot
@admin_bp.route('/spots/<int:spot_id>', methods=['DELETE'])
@jwt_required()
@admin_required()
def delete_spot(spot_id):
    """Deletes an individual parking spot, provided it is not occupied."""
    spot = ParkingSpot.query.get_or_404(spot_id)
    
    if spot.status == 'O':
        return jsonify({"msg": "Cannot delete an occupied spot"}), 409
        
    db.session.delete(spot)
    db.session.commit()
    return jsonify({"msg": "Spot deleted successfully"}), 200

# for the Summary Dashboard statistics
@admin_bp.route('/summary', methods=['GET'])
@jwt_required()
@admin_required()
def summary():
    total_revenue = db.session.query(func.sum(Reservation.parking_cost)).scalar() or 0
    total_occupied_spots = ParkingSpot.query.filter_by(status='O').count()
    total_spots = ParkingSpot.query.count()
    total_available_spots = total_spots - total_occupied_spots
    total_lots = ParkingLot.query.count()
    
    occupancy_rate = (total_occupied_spots / total_spots * 100) if total_spots > 0 else 0

    revenue_by_lot = db.session.query(
        ParkingLot.name,
        func.sum(Reservation.parking_cost)
    ).outerjoin(ParkingSpot, ParkingLot.id == ParkingSpot.lot_id)\
     .outerjoin(Reservation, ParkingSpot.id == Reservation.spot_id)\
     .group_by(ParkingLot.name).all()

    summary_data = {
        'total_revenue': round(total_revenue, 2),
        'total_occupied_spots': total_occupied_spots,
        'total_available_spots': total_available_spots,
        'total_lots': total_lots,
        'occupancy_rate': round(occupancy_rate, 2),
        'revenue_by_lot': [{'lot_name': name, 'revenue': round(rev, 2) if rev else 0} for name, rev in revenue_by_lot]
    }
    
    return jsonify(summary_data), 200
