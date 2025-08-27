import uuid
import logging
from flask import render_template, request, redirect, url_for, flash, jsonify, session
from app import app
from game_service import GameService
from lexe_service import lexe_service
from models import GameState

logger = logging.getLogger(__name__)

def get_player_id():
    """Get or create a unique player ID for the session"""
    if 'player_id' not in session:
        session['player_id'] = str(uuid.uuid4())
        session.permanent = True
        session.modified = True  # Force session to save
        logger.info(f"Created new player_id: {session['player_id']}")
    return session['player_id']

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/games')
def list_games():
    """List active games"""
    try:
        games = GameService.get_active_games()
        return render_template('game_list.html', games=games)
    except Exception as e:
        logger.error(f"Failed to list games: {e}")
        flash('Failed to load games', 'error')
        return redirect(url_for('index'))

@app.route('/create')
def create_game():
    """Show create game page"""
    return render_template('create_game.html')

@app.route('/create', methods=['POST'])
def create_game_post():
    """Create a new game"""
    try:
        player_id = get_player_id()
        player_name = request.form.get('player_name', '').strip()
        
        if not player_name:
            flash('Please enter your name', 'error')
            return redirect(url_for('create_game'))
        
        logger.info(f"Creating game with player_id: {player_id}, name: {player_name}")
        game = GameService.create_game(player_id, player_name)
        
        # Ensure session is saved before redirect
        session['player_id'] = player_id
        session.modified = True
        
        flash(f'Game created! Share this URL with another player: {request.host_url}game/{game.game_id}', 'success')
        return redirect(url_for('game_room', game_id=game.game_id))
        
    except Exception as e:
        logger.error(f"Failed to create game: {e}")
        flash('Failed to create game. Please try again.', 'error')
        return redirect(url_for('create_game'))

@app.route('/game/<game_id>')
def game_room(game_id):
    """Game room page"""
    try:
        game = GameService.get_game(game_id)
        if not game:
            flash('Game not found', 'error')
            return redirect(url_for('index'))
        
        player_id = get_player_id()
        logger.info(f"Game room accessed by player_id: {player_id}, Game player1: {game.player1_id}, Game player2: {game.player2_id}")
        
        # Determine if this player is player 1 or 2
        player_num = None
        if game.player1_id == player_id:
            player_num = 1
        elif game.player2_id == player_id:
            player_num = 2
        elif game.state == GameState.WAITING_FOR_PLAYER:
            # Show join button instead of auto-joining
            logger.info(f"Player {player_id} viewing game {game_id} - not auto-joining")
            player_num = None  # Not a player yet
        else:
            logger.warning(f"Player {player_id} cannot join game {game_id}. Game state: {game.state.value}, Player1: {game.player1_id}, Player2: {game.player2_id}")
            flash(f'Game is full or not accepting new players. Current state: {game.state.value}', 'error')
            return redirect(url_for('index'))
        
        return render_template('game_room.html', game=game, player_num=player_num)
        
    except Exception as e:
        logger.error(f"Error accessing game room {game_id}: {e}")
        flash(str(e), 'error')
        return redirect(url_for('index'))

@app.route('/game/<game_id>/join', methods=['POST'])
def join_game(game_id):
    """Explicitly join a game room"""
    try:
        game = GameService.get_game(game_id)
        if not game:
            flash('Game not found', 'error')
            return redirect(url_for('index'))
        
        if game.state != GameState.WAITING_FOR_PLAYER:
            flash('Game is not accepting new players', 'error')
            return redirect(url_for('index'))
        
        player_id = get_player_id()
        player_name = request.form.get('player_name', '').strip()
        
        if not player_name:
            flash('Please enter your name', 'error')
            return redirect(url_for('game_room', game_id=game_id))
        
        logger.info(f"Player {player_id} ({player_name}) explicitly joining game {game_id}")
        GameService.join_game(game_id, player_id, player_name)
        
        flash('You have joined the game!', 'success')
        return redirect(url_for('game_room', game_id=game_id))
        
    except Exception as e:
        logger.error(f"Failed to join game {game_id}: {e}")
        flash(str(e), 'error')
        return redirect(url_for('index'))

@app.route('/game/<game_id>/stake', methods=['POST'])
def stake_bitcoin(game_id):
    """Create invoice for player to stake bitcoin"""
    try:
        game = GameService.get_game(game_id)
        if not game:
            return jsonify({'error': 'Game not found'}), 404
        
        player_id = get_player_id()
        player_num = None
        
        if game.player1_id == player_id:
            player_num = 1
        elif game.player2_id == player_id:
            player_num = 2
        else:
            return jsonify({'error': 'You are not a player in this game'}), 403
        
        # Check if player already staked
        if (player_num == 1 and game.player1_staked) or (player_num == 2 and game.player2_staked):
            return jsonify({'error': 'You have already staked'}), 400
        
        # Create invoice for 1000 sats
        invoice_data = lexe_service.create_invoice(
            amount_sats=1000,
            description=f"Pledge2Play stake - Game {game_id} - Player {player_num}"
        )
        
        return jsonify({
            'invoice': invoice_data['invoice'],
            'payment_index': invoice_data['index'],
            'amount': invoice_data['amount'],
            'expires_at': invoice_data['expires_at']
        })
        
    except Exception as e:
        logger.error(f"Failed to create stake invoice for game {game_id}: {e}")
        return jsonify({'error': 'Failed to create invoice'}), 500

@app.route('/game/<game_id>/check_stake', methods=['POST'])
def check_stake_payment(game_id):
    """Check if stake payment has been completed"""
    try:
        data = request.get_json()
        payment_index = data.get('payment_index')
        
        if not payment_index:
            return jsonify({'error': 'Payment index required'}), 400
        
        # Check payment status with Lexe
        payment_status = lexe_service.check_payment_status(payment_index)
        
        if payment_status.get('payment', {}).get('status') == 'completed':
            # Mark player as staked
            game = GameService.get_game(game_id)
            player_id = get_player_id()
            
            if game and game.player1_id == player_id:
                player_num = 1
            elif game and game.player2_id == player_id:
                player_num = 2
            else:
                return jsonify({'error': 'Player not found'}), 403
            
            GameService.mark_player_staked(game_id, player_num, payment_index)
            
            return jsonify({'status': 'completed'})
        else:
            return jsonify({'status': payment_status.get('status', 'pending')})
            
    except Exception as e:
        logger.error(f"Failed to check stake payment for game {game_id}: {e}")
        return jsonify({'error': 'Failed to check payment status'}), 500

@app.route('/game/<game_id>/play', methods=['POST'])
def play_game(game_id):
    """Execute the game and determine winner"""
    try:
        game = GameService.get_game(game_id)
        if not game:
            return jsonify({'error': 'Game not found'}), 404
        
        if game.state != GameState.BOTH_STAKED:
            return jsonify({'error': 'Game is not ready to play'}), 400
        
        # Play the game
        game = GameService.play_game(game_id)
        
        return jsonify({
            'random_number': game.random_number,
            'winner_player': game.winner_player,
            'game_complete': True
        })
        
    except Exception as e:
        logger.error(f"Failed to play game {game_id}: {e}")
        return jsonify({'error': 'Failed to play game'}), 500

@app.route('/game/<game_id>/payout')
def payout_page(game_id):
    """Payout page for winner"""
    try:
        game = GameService.get_game(game_id)
        if not game:
            flash('Game not found', 'error')
            return redirect(url_for('index'))
        
        if game.state != GameState.GAME_COMPLETE:
            flash('Game is not complete', 'error')
            return redirect(url_for('game_room', game_id=game_id))
        
        player_id = get_player_id()
        player_num = None
        
        if game.player1_id == player_id:
            player_num = 1
        elif game.player2_id == player_id:
            player_num = 2
        else:
            flash('You are not a player in this game', 'error')
            return redirect(url_for('index'))
        
        # Check if this player is the winner
        if game.winner_player != player_num:
            flash('You did not win this game', 'error')
            return redirect(url_for('game_room', game_id=game_id))
        
        return render_template('payout.html', game=game, player_num=player_num)
        
    except Exception as e:
        logger.error(f"Error accessing payout page for game {game_id}: {e}")
        flash(str(e), 'error')
        return redirect(url_for('index'))

@app.route('/game/<game_id>/payout', methods=['POST'])
def process_payout(game_id):
    """Process payout to winner"""
    try:
        payout_invoice = request.form.get('payout_invoice')
        
        if not payout_invoice:
            flash('Please provide a Lightning invoice', 'error')
            return redirect(url_for('payout_page', game_id=game_id))
        
        game = GameService.get_game(game_id)
        if not game:
            flash('Game not found', 'error')
            return redirect(url_for('index'))
        
        # Verify this player is the winner
        player_id = get_player_id()
        player_num = 1 if game.player1_id == player_id else 2
        
        if game.winner_player != player_num:
            flash('You are not the winner', 'error')
            return redirect(url_for('game_room', game_id=game_id))
        
        # Pay the invoice through Lexe
        payment_result = lexe_service.pay_invoice(payout_invoice)
        
        # Update game with payout info
        GameService.process_payout(game_id, payout_invoice)
        GameService.mark_payout_complete(game_id, payment_result['index'])
        
        flash('Payout completed successfully!', 'success')
        return redirect(url_for('game_room', game_id=game_id))
        
    except Exception as e:
        logger.error(f"Failed to process payout for game {game_id}: {e}")
        flash(f'Payout failed: {str(e)}', 'error')
        return redirect(url_for('payout_page', game_id=game_id))

@app.route('/api/game/<game_id>/status')
def game_status(game_id):
    """API endpoint to get current game status"""
    try:
        game = GameService.get_game(game_id)
        if not game:
            return jsonify({'error': 'Game not found'}), 404
        
        return jsonify(game.to_dict())
        
    except Exception as e:
        logger.error(f"Failed to get game status for {game_id}: {e}")
        return jsonify({'error': 'Failed to get game status'}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    try:
        # Check if Lexe sidecar is running
        lexe_service.get_node_info()
        return jsonify({'status': 'healthy', 'lexe_connected': True})
    except:
        return jsonify({'status': 'unhealthy', 'lexe_connected': False}), 503
