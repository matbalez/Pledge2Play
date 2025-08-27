# Overview

Pledge2Play is an open-source Bitcoin Lightning Network gaming application where two players compete by staking Bitcoin. Players join game rooms, each stakes 1,000 satoshis, and the winner (determined by a random number generator - even numbers favor Player 1, odd numbers favor Player 2) receives the full 2,000 satoshi prize via Lightning Network payment.

The application provides a simple web interface for creating and joining games, handles Bitcoin staking through Lightning invoices, manages game state progression, and facilitates instant Bitcoin payouts to winners.

## License

This project is released under the MIT License, making it free and open source for anyone to use, modify, and distribute.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Web Framework Architecture
The application uses Flask as the primary web framework with a traditional MVC pattern. The main application is initialized in `app.py` with SQLAlchemy ORM for database operations. Routes are separated into `routes.py` for clean code organization, and game logic is abstracted into service classes.

## Database Design
Uses SQLAlchemy ORM with a flexible database configuration supporting both SQLite (development) and PostgreSQL (production) through environment variables. The main entity is the `Game` model which tracks game state, player information, staking status, and payout details. Game states are managed through a comprehensive enum system covering the entire game lifecycle from creation to completion.

## Bitcoin Lightning Integration
Integrates with Lexe Lightning Network sidecar for Bitcoin payment processing. The `LexeService` class manages the sidecar binary lifecycle including automatic download, extraction, and process management. Lightning invoices are used for both staking (players pay in) and payouts (winners receive payments). The service provides methods for creating invoices, checking payment status, and sending payments.

## Game State Management
Implements a robust state machine through the `GameService` class that handles game creation, player joining, staking verification, and result processing. Game states progress from waiting for players → waiting for stakes → tracking individual player stakes → game completion → payout. Each state transition includes validation and error handling.

## Session and Player Management
Uses Flask sessions to maintain player identity across requests. Each player receives a unique UUID that persists throughout their session, allowing them to participate in games without requiring user registration or authentication.

## Frontend Architecture
Bootstrap-based responsive UI with custom CSS theming. Templates use Jinja2 inheritance for consistent layout. JavaScript provides interactive features like URL copying, auto-dismissing alerts, and real-time UI updates. The interface guides users through the complete game flow from creation to payout.

## Service Initialization
Implements a startup system that handles service initialization and graceful shutdown. The Lexe sidecar is automatically downloaded, started, and managed as a background process. Cleanup handlers ensure proper resource disposal when the application terminates.

# External Dependencies

## Lightning Network Integration
- **Lexe Sidecar**: External binary for Lightning Network operations, automatically downloaded from GitHub releases
- **Lightning Network**: Underlying payment infrastructure for Bitcoin transactions

## Database Systems
- **SQLAlchemy**: ORM for database operations with support for multiple database backends
- **SQLite**: Default development database
- **PostgreSQL**: Production database option via environment configuration

## Frontend Libraries
- **Bootstrap 5**: UI framework with dark theme support
- **Font Awesome**: Icon library for enhanced visual design
- **Custom CSS**: Application-specific styling and animations

## Python Runtime Dependencies
- **Flask**: Core web framework
- **Flask-SQLAlchemy**: Database integration
- **Werkzeug ProxyFix**: Production deployment middleware for handling reverse proxy headers

## External Services
- **GitHub Releases**: Source for Lexe sidecar binary downloads
- **Lightning Network**: Decentralized payment network for Bitcoin transactions