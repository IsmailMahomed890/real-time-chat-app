from flask import Flask, render_template, request, redirect, url_for, flash
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Room, Message, RoomMembership
from config import Config
from datetime import datetime, timezone
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Please log in to access this page.'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    return app
    
app = create_app()
socketio = SocketIO(app, cors_allowed_origins="*")

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('rooms'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        # Validation
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return render_template('register.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return render_template('register.html')
        if len(password) < 6:
            flash('Password must be at least 6 characters long')
            return render_template('register.html')
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)  # Use proper password hashing
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password): 
            login_user(user)
            flash('Logged in successfully.')
            return redirect(url_for('rooms'))
        flash('Invalid username or password')
        return render_template('login.html')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.')
    return redirect(url_for('index'))

@app.route('/rooms')
@login_required
def rooms():
    rooms = Room.query.all()
    return render_template('rooms.html', rooms=rooms)

@app.route('/create_room', methods=['GET', 'POST'])
@login_required
def create_room():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        is_private = 'is_private' in request.form
        if Room.query.filter_by(name=name).first():
            flash('Room name already exists')
            return render_template('create_room.html')
        room = Room(name=name, description=description, created_by=current_user.id, is_private=is_private)
        if is_private:
            room.generate_invite_code()  # Generate invite code for private rooms
        db.session.add(room)
        db.session.commit()
        # Add creator as member and admin
        membership = RoomMembership(user_id=current_user.id, room_id=room.id, is_admin=True)
        db.session.add(membership)
        db.session.commit()
        
        if is_private:
            flash(f'Private room created! Invite code: {room.invite_code}')
        else:
            flash('Room created successfully')
        return redirect(url_for('rooms'))
    return render_template('create_room.html')

@app.route('/join_room', methods=['GET', 'POST'])
@login_required
def join_room_page():
    if request.method == 'POST':
        invite_code = request.form['invite_code'].upper().strip()
        
        # Find room by invite code
        room = Room.query.filter_by(invite_code=invite_code).first()
        if not room:
            flash('Invalid invite code')
            return render_template('join_room.html')
        
        # Check if already a member
        existing_membership = RoomMembership.query.filter_by(
            user_id=current_user.id, room_id=room.id
        ).first()
        
        if existing_membership:
            flash('You are already a member of this room')
            return redirect(url_for('chat', room_name=room.name))
        
        # Add user to room
        membership = RoomMembership(user_id=current_user.id, room_id=room.id)
        db.session.add(membership)
        db.session.commit()
        
        flash(f'Successfully joined room: {room.name}')
        return redirect(url_for('chat', room_name=room.name))
    
    return render_template('join_room.html')

@app.route('/invite_user/<room_name>', methods=['GET', 'POST'])
@login_required
def invite_user(room_name):
    room = Room.query.filter_by(name=room_name).first_or_404()
    
    # Check if current user is admin of the room
    membership = RoomMembership.query.filter_by(
        user_id=current_user.id, room_id=room.id, is_admin=True
    ).first()
    
    if not membership:
        flash('You are not an admin of this room')
        return redirect(url_for('rooms'))
    
    if request.method == 'POST':
        username = request.form['username']
        user_to_invite = User.query.filter_by(username=username).first()
        
        if not user_to_invite:
            flash('User not found')
            return render_template('invite_user.html', room=room)
        
        # Check if user is already a member
        existing_membership = RoomMembership.query.filter_by(
            user_id=user_to_invite.id, room_id=room.id
        ).first()
        
        if existing_membership:
            flash('User is already a member of this room')
            return render_template('invite_user.html', room=room)
        
        # Add user to room
        new_membership = RoomMembership(user_id=user_to_invite.id, room_id=room.id)
        db.session.add(new_membership)
        db.session.commit()
        
        flash(f'Successfully invited {username} to the room')
        return redirect(url_for('chat', room_name=room_name))
    
    return render_template('invite_user.html', room=room)

@app.route('/chat/<room_name>')
@login_required
def chat(room_name):
    room = Room.query.filter_by(name=room_name).first_or_404()
    # Check if user is member of the room
    membership = RoomMembership.query.filter_by(user_id=current_user.id, room_id=room.id).first()
    
    if not membership:
        flash('You are not a member of this room')
        return redirect(url_for('rooms'))
    messages = Message.query.filter_by(room_id=room.id).order_by(Message.timestamp.asc()).all()
    
    # Check if user is admin
    is_admin = membership.is_admin
    
    return render_template('chat.html', room=room, messages=messages, is_admin=is_admin)

    
# SocketIO Events
@socketio.on('join')
def handle_join(data):
    room_name = data['room']
    join_room(room_name)
    emit('status', {'msg': f'{current_user.username} has entered the room.'}, room=room_name)
@socketio.on('leave')
def handle_leave(data):
    room_name = data['room']
    leave_room(room_name)
    emit('status', {'msg': f'{current_user.username} has left the room.'}, room=room_name)

@socketio.on('message')
def handle_message(data):
    room_name = data['room']
    message_content = data['message']
    
    # Validate message length
    if len(message_content) > app.config['MAX_MESSAGE_LENGTH']:
        emit('error', {'msg': 'Message too long'})
        return
    
    # Find room
    room = Room.query.filter_by(name=room_name).first()
    if not room:
        emit('error', {'msg': 'Room not found'})
        return
    
    # Save message to database
    message = Message(
        content=message_content,
        user_id=current_user.id,
        room_id=room.id
    )
    db.session.add(message)
    db.session.commit()
    
    # Broadcast message
    emit('message', {
        'username': current_user.username,
        'message': message_content,
        'timestamp': message.timestamp.strftime('%H:%M')
    }, room=room_name)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    socketio.run(app, debug=True)





