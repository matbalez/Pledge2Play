# Contributing to Pledge2Play

Thank you for your interest in contributing to Pledge2Play! We welcome contributions from the community.

## How to Contribute

### Reporting Issues

If you find a bug or have a feature request, please open an issue on GitHub with:
- A clear title and description
- Steps to reproduce (for bugs)
- Expected vs actual behavior
- Your environment details (OS, Python version, etc.)

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Test your changes thoroughly
5. Commit with clear messages (`git commit -m 'Add amazing feature'`)
6. Push to your branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Development Setup

1. Clone your fork:
```bash
git clone https://github.com/yourusername/pledge2play.git
cd pledge2play
```

2. Install dependencies:
```bash
pip install Flask Flask-SQLAlchemy gunicorn psycopg2-binary requests SQLAlchemy Werkzeug
```

3. Set up development environment:
```bash
export DATABASE_URL="postgresql://localhost/pledge2play_dev"
export LEXE_CLIENT_CREDENTIALS="your_test_credentials"
export SESSION_SECRET="development_secret"
```

4. Run tests (when available):
```bash
python -m pytest
```

### Code Style

- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add comments for complex logic
- Keep functions small and focused
- Write docstrings for classes and functions

### Testing

- Test your changes thoroughly
- Add tests for new features
- Ensure existing tests pass
- Test with both SQLite and PostgreSQL

### Documentation

- Update README.md if needed
- Document new features or API changes
- Keep documentation clear and concise

## Code of Conduct

Please be respectful and constructive in all interactions. We want Pledge2Play to be welcoming to all contributors.

## Questions?

Feel free to open an issue for any questions about contributing.