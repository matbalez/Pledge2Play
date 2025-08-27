from app import db
from datetime import datetime
from enum import Enum
import uuid

class GameState(Enum):
    WAITING_FOR_PLAYER = "waiting_for_player"
    WAITING_FOR_STAKES = "waiting_for_stakes" 
    PLAYER1_STAKED = "player1_staked"
    PLAYER2_STAKED = "player2_staked"
    BOTH_STAKED = "both_staked"
    GAME_COMPLETE = "game_complete"
    EXPIRED = "expired"

class Game(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=True)
    
    # Game state
    state = db.Column(db.Enum(GameState), default=GameState.WAITING_FOR_PLAYER)
    
    # Players
    player1_id = db.Column(db.String(100), nullable=True)
    player2_id = db.Column(db.String(100), nullable=True)
    player1_name = db.Column(db.String(100), nullable=True)
    player2_name = db.Column(db.String(100), nullable=True)
    
    # Staking information
    player1_invoice_index = db.Column(db.String(200), nullable=True)
    player2_invoice_index = db.Column(db.String(200), nullable=True)
    player1_staked = db.Column(db.Boolean, default=False)
    player2_staked = db.Column(db.Boolean, default=False)
    
    # Game result
    random_number = db.Column(db.Integer, nullable=True)
    winner_player = db.Column(db.Integer, nullable=True)  # 1 or 2
    payout_invoice = db.Column(db.String(500), nullable=True)
    payout_completed = db.Column(db.Boolean, default=False)
    payout_payment_index = db.Column(db.String(200), nullable=True)
    
    def to_dict(self):
        return {
            'game_id': self.game_id,
            'state': self.state.value,
            'player1_id': self.player1_id,
            'player2_id': self.player2_id,
            'player1_staked': self.player1_staked,
            'player2_staked': self.player2_staked,
            'random_number': self.random_number,
            'winner_player': self.winner_player,
            'payout_completed': self.payout_completed,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
