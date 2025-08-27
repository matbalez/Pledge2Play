import random
import logging
from datetime import datetime, timedelta
from app import db
from models import Game, GameState

logger = logging.getLogger(__name__)

class GameService:
    @staticmethod
    def create_game(player1_id, player1_name):
        """Create a new game room"""
        game = Game(
            player1_id=player1_id,
            player1_name=player1_name,
            state=GameState.WAITING_FOR_PLAYER,
            expires_at=datetime.utcnow() + timedelta(hours=2)  # Games expire after 2 hours
        )
        db.session.add(game)
        db.session.commit()
        
        logger.info(f"Created new game {game.game_id} for player {player1_name} (ID: {player1_id})")
        return game
    
    @staticmethod
    def join_game(game_id, player2_id, player2_name):
        """Player 2 joins the game"""
        game = Game.query.filter_by(game_id=game_id).first()
        
        if not game:
            raise ValueError("Game not found")
        
        if game.state != GameState.WAITING_FOR_PLAYER:
            raise ValueError("Game is not accepting new players")
        
        if game.expires_at and datetime.utcnow() > game.expires_at:
            game.state = GameState.EXPIRED
            db.session.commit()
            raise ValueError("Game has expired")
        
        game.player2_id = player2_id
        game.player2_name = player2_name
        game.state = GameState.WAITING_FOR_STAKES
        db.session.commit()
        
        logger.info(f"Player {player2_name} (ID: {player2_id}) joined game {game_id}")
        return game
    
    @staticmethod
    def mark_player_staked(game_id, player_num, payment_index):
        """Mark a player as having staked their bitcoin"""
        game = Game.query.filter_by(game_id=game_id).first()
        
        if not game:
            raise ValueError("Game not found")
        
        if player_num == 1:
            game.player1_staked = True
            game.player1_invoice_index = payment_index
        elif player_num == 2:
            game.player2_staked = True
            game.player2_invoice_index = payment_index
        else:
            raise ValueError("Invalid player number")
        
        # Update game state based on staking status
        if game.player1_staked and game.player2_staked:
            game.state = GameState.BOTH_STAKED
        elif game.player1_staked:
            game.state = GameState.PLAYER1_STAKED
        elif game.player2_staked:
            game.state = GameState.PLAYER2_STAKED
        
        db.session.commit()
        
        logger.info(f"Player {player_num} staked in game {game_id}")
        return game
    
    @staticmethod
    def play_game(game_id):
        """Execute the game logic and determine winner"""
        game = Game.query.filter_by(game_id=game_id).first()
        
        if not game:
            raise ValueError("Game not found")
        
        if game.state != GameState.BOTH_STAKED:
            raise ValueError("Game is not ready to play")
        
        # Generate random number
        random_number = random.randint(1, 100)
        
        # Determine winner (even = player 1, odd = player 2)
        winner = 1 if random_number % 2 == 0 else 2
        
        game.random_number = random_number
        game.winner_player = winner
        game.state = GameState.GAME_COMPLETE
        
        db.session.commit()
        
        logger.info(f"Game {game_id} completed. Random number: {random_number}, Winner: Player {winner}")
        return game
    
    @staticmethod
    def process_payout(game_id, payout_invoice):
        """Process the payout for the winner"""
        game = Game.query.filter_by(game_id=game_id).first()
        
        if not game:
            raise ValueError("Game not found")
        
        if game.state != GameState.GAME_COMPLETE:
            raise ValueError("Game is not complete")
        
        if game.payout_completed:
            raise ValueError("Payout already completed")
        
        game.payout_invoice = payout_invoice
        db.session.commit()
        
        logger.info(f"Payout invoice set for game {game_id}")
        return game
    
    @staticmethod
    def mark_payout_complete(game_id, payment_index):
        """Mark the payout as completed"""
        game = Game.query.filter_by(game_id=game_id).first()
        
        if not game:
            raise ValueError("Game not found")
        
        game.payout_completed = True
        game.payout_payment_index = payment_index
        db.session.commit()
        
        logger.info(f"Payout completed for game {game_id}")
        return game
    
    @staticmethod
    def get_game(game_id):
        """Get game by ID"""
        return Game.query.filter_by(game_id=game_id).first()
    
    @staticmethod
    def get_active_games():
        """Get all active games (not completed or expired)"""
        games = Game.query.filter(
            Game.state != GameState.GAME_COMPLETE,
            Game.expires_at > datetime.utcnow()
        ).order_by(Game.created_at.desc()).limit(20).all()
        return games
    
    @staticmethod
    def cleanup_expired_games():
        """Clean up expired games"""
        expired_games = Game.query.filter(
            Game.expires_at < datetime.utcnow(),
            Game.state.in_([
                GameState.WAITING_FOR_PLAYER,
                GameState.WAITING_FOR_STAKES,
                GameState.PLAYER1_STAKED,
                GameState.PLAYER2_STAKED
            ])
        ).all()
        
        for game in expired_games:
            game.state = GameState.EXPIRED
        
        db.session.commit()
        logger.info(f"Cleaned up {len(expired_games)} expired games")
