# Improved app.py with proper security and structure
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models_improved import db, User, Room, Message, RoomMembership
from config_improved import Config
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    
    # Flask-Login setup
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
        
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful')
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
            return redirect(url_for('rooms'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/rooms')
@login_required
def rooms():
    all_rooms = Room.query.all()
    return render_template('rooms.html', rooms=all_rooms)

@app.route('/chat/<room_name>')
@login_required
def chat(room_name):
    room = Room.query.filter_by(name=room_name).first_or_404()
    
    # Check if user is member of the room
    membership = RoomMembership.query.filter_by(
        user_id=current_user.id, 
        room_id=room.id
    ).first()
    
    if not membership:
        # Auto-join public rooms
        if not room.is_private:
            membership = RoomMembership(user_id=current_user.id, room_id=room.id)
            db.session.add(membership)
            db.session.commit()
        else:
            flash('You are not a member of this private room')
            return redirect(url_for('rooms'))
    
    # Get recent messages
    messages = Message.query.filter_by(room_id=room.id)\
                          .order_by(Message.timestamp.desc())\
                          .limit(50).all()
    messages.reverse()  # Show oldest first
    
    return render_template('chat.html', room=room, messages=messages)

# Socket Events
@socketio.on('join')
def on_join(data):
    room_name = data['room']
    join_room(room_name)
    emit('status', {
        'msg': f'{current_user.username} has entered the room.'
    }, room=room_name)

@socketio.on('leave')
def on_leave(data):
    room_name = data['room']
    leave_room(room_name)
    emit('status', {
        'msg': f'{current_user.username} has left the room.'
    }, room=room_name)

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
        
        # Create default room if it doesn't exist
        if not Room.query.filter_by(name='general').first():
            default_room = Room(name='general', description='General chat room', created_by=1)
            db.session.add(default_room)
            db.session.commit()
    
    socketio.run(app, debug=True)