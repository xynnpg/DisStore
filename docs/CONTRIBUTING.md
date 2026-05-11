# Contributing Guide

**Table of Contents:**
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Code Standards](#code-standards)
- [Making Changes](#making-changes)
- [Submitting Changes](#submitting-changes)
- [Project Structure](#project-structure)

---

## Getting Started

### Prerequisites

- Python 3.10+
- Git
- Discord developer account (for testing)
- Basic understanding of Python, encryption, and APIs

### Code of Conduct

We are committed to providing a welcoming environment. Please:
- Be respectful to other contributors
- Provide constructive feedback
- Report issues responsibly
- Celebrate diverse perspectives

---

## Development Setup

### 1. Fork & Clone

```bash
# Fork the repository on GitHub
# Then clone your fork
git clone https://github.com/YOUR_USERNAME/DisStore.git
cd DisStore

# Add upstream remote for syncing
git remote add upstream https://github.com/xynnpg/DisStore.git
```

### 2. Create Development Branch

```bash
# Update main branch
git fetch upstream
git checkout main
git merge upstream/main

# Create feature branch
git checkout -b feature/your-feature-name
```

### 3. Create Virtual Environment

```bash
# Linux/macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 4. Install Dependencies & Dev Tools

```bash
# Install project dependencies
pip install -r requirements.txt

# Install development tools
pip install pytest pytest-cov black flake8 mypy
```

### 5. Configure Discord Testing

Create a `.env` file for testing:

```env
DISCORD_TOKEN=your_test_bot_token
DISCORD_GUILD_ID=your_test_guild_id
DISSTORE_MASTER_KEY=your_test_master_key_32_chars
DISSTORE_INDEX_CHANNEL=disstore-index-test
DISSTORE_MAX_USERS=5
DISSTORE_CHUNK_SIZE=1500
```

---

## Code Standards

### Python Style Guide

Follow **PEP 8** with these specific rules:

```python
# ✅ CORRECT: Clear naming, type hints
def upload_fisier(self, path: str, password: str) -> str:
    """
    Upload and encrypt file to Discord backend.
    
    Args:
        path: Local file path
        password: Encryption password
        
    Returns:
        File ID for later retrieval
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ParolaIncorecta: If password verification fails
    """
    # Implementation here
    pass

# ❌ WRONG: Unclear naming, no type hints, no docstring
def upload(self, p, pw):
    # upload file
    pass
```

### Code Formatting

```bash
# Auto-format code with Black
black src/ cli/ gui/ --line-length=100

# Check PEP 8 compliance
flake8 src/ cli/ gui/ --max-line-length=100

# Type checking
mypy src/ cli/ gui/
```

### Docstring Format

Use Google-style docstrings:

```python
def fragmenteaza_fisier(self, data: bytes, chunk_size: int = 1500) -> list:
    """
    Split file data into encrypted fragments.
    
    This function takes encrypted file data and splits it into
    smaller chunks suitable for Discord message storage. Each
    fragment is tagged with its index for reassembly.
    
    Args:
        data: Encrypted file data as bytes
        chunk_size: Size of each fragment in bytes (default: 1500)
        
    Returns:
        List of Fragment objects with data and index
        
    Raises:
        ValueError: If data is empty or chunk_size < 100
        MemoryError: If file is too large for available memory
        
    Example:
        >>> data = encrypt_file(b"hello world")
        >>> fragments = storage.fragmenteaza_fisier(data)
        >>> len(fragments)
        1
        >>> fragments[0].data
        b'<encrypted>'
    """
```

### Import Organization

```python
# Standard library
import os
import sys
from datetime import datetime
from typing import Optional, List

# Third-party libraries
import discord
from cryptography.hazmat.primitives import hashes
from pydantic import BaseModel

# Local imports
from src.cfg import Cfg
from src.disc import DiscApi
from src.modele import Utilizator
```

### Naming Conventions

| Type | Convention | Example |
|------|-----------|---------|
| Functions | snake_case | `upload_fisier()`, `get_user()` |
| Classes | PascalCase | `Utilizator`, `DiscApi` |
| Constants | UPPER_SNAKE_CASE | `MAX_CHUNK_SIZE`, `PBKDF2_ITERATIONS` |
| Private | _leading_underscore | `_validate_password()` |
| Module | lowercase_snake | `auth.py`, `cript.py` |

---

## Making Changes

### Types of Changes

#### Bug Fixes 🐛

```bash
# Branch name
git checkout -b fix/issue-description

# Example
git checkout -b fix/upload-timeout-discord
```

**Template:**
```markdown
## Fix for: [Issue Title]

**Problem:** Describe the bug
**Solution:** Describe the fix
**Testing:** How to verify the fix works
```

#### Features ✨

```bash
# Branch name
git checkout -b feature/feature-name

# Example
git checkout -b feature/batch-download
```

**Template:**
```markdown
## Feature: [Feature Title]

**Description:** What does it do?
**Use Cases:** Who benefits and how?
**Implementation:** Technical approach
**Testing:** Test scenarios
```

#### Documentation 📚

```bash
# Branch name
git checkout -b docs/documentation-topic

# Example
git checkout -b docs/cryptography-details
```

### Testing Requirements

Every change must include tests:

```python
# tests/test_cript.py
import unittest
from src.cript import Cript

class TestCript(unittest.TestCase):
    def setUp(self):
        self.cript = Cript()
        
    def test_aes_gcm_encryption_decryption(self):
        """Test that encrypted data can be decrypted."""
        plaintext = "Hello, World!"
        password = "test_password_12345"
        
        # Encrypt
        encrypted = self.cript.cript_aes_gcm(plaintext, password)
        
        # Decrypt
        decrypted = self.cript.decript_aes_gcm(encrypted, password)
        
        # Verify
        self.assertEqual(plaintext, decrypted)
        
    def test_wrong_password_fails(self):
        """Test that wrong password raises exception."""
        plaintext = "Secret"
        encrypted = self.cript.cript_aes_gcm(plaintext, "password1")
        
        with self.assertRaises(Exception):
            self.cript.decript_aes_gcm(encrypted, "wrong_password")
```

### Running Tests

```bash
# Run all tests
python -m pytest

# Run specific test file
python -m pytest tests/test_cript.py

# Run with coverage
pytest --cov=src --cov-report=html

# Generate coverage report
# Open htmlcov/index.html in browser
```

### Git Workflow

```bash
# Make changes
vim src/file.py

# Add changes
git add src/file.py

# Commit with clear message
git commit -m "feat: add batch upload feature

- Implements uploading multiple files in sequence
- Shows progress for each file
- Handles partial failures gracefully

Fixes #123"
```

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code formatting
- `refactor:` Code restructuring
- `test:` Test additions/changes
- `chore:` Build/dependencies

**Example:**
```
feat(upload): add automatic file fragmentation

Implements CHUNK_SIZE configuration for flexible fragment sizing.
Improves upload performance for large files.

Closes #456
```

---

## Submitting Changes

### Before Submitting

```bash
# Update your branch with latest main
git fetch upstream
git rebase upstream/main

# Run all tests
pytest --cov=src

# Format code
black src/ cli/ gui/

# Check types
mypy src/

# Check style
flake8 src/ cli/ gui/
```

### Create Pull Request

1. **Push your branch to your fork:**
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Open PR on GitHub:**
   - Clear title: `feat: add feature description`
   - Description of what and why
   - Link related issues: `Closes #123`
   - Screenshots for UI changes

3. **PR Template:**
   ```markdown
   ## What does this PR do?
   Describe the feature or fix
   
   ## Why?
   Explain the motivation and context
   
   ## Testing
   How can reviewers test this?
   
   ## Checklist
   - [ ] Tests added/updated
   - [ ] Documentation updated
   - [ ] Code formatted with black
   - [ ] Type hints added
   - [ ] No breaking changes
   ```

### Code Review Process

1. **Maintainer reviews** changes
2. **Automated tests** must pass
3. **Documentation** must be updated
4. **Conflicts resolved** if any
5. **PR merged** to main branch

### Review Feedback

- Be open to suggestions
- Ask questions if unclear
- Make requested changes promptly
- Tag reviewer when ready for re-review

---

## Project Structure

### Adding New Module

1. **Create file in appropriate folder:**
   ```
   src/new_module.py          # Core logic
   cli/new_feature.py         # CLI implementation
   gui/new_window.py          # GUI implementation
   tests/test_new_module.py   # Tests
   docs/guides/NEW_TOPIC.md   # Documentation
   ```

2. **Add docstrings and type hints**

3. **Update imports in `__init__.py`:**
   ```python
   from src.new_module import NewClass
   ```

4. **Document in API reference**

5. **Add example in `docs/examples/`**

### Updating Dependencies

To add a new dependency:

1. **Install locally:**
   ```bash
   pip install new_package==1.2.3
   ```

2. **Update `requirements.txt`:**
   ```bash
   pip freeze | grep new_package >> requirements.txt
   ```

3. **Update `pyproject.toml`**

4. **Test installation:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Document in installation guide**

---

## Getting Help

- **Discord Issues?** Check [Discord.py docs](https://discordpy.readthedocs.io)
- **Crypto Questions?** See [cryptography library docs](https://cryptography.io)
- **Python Help?** Visit [Python docs](https://docs.python.org/3.10)
- **Questions?** Open GitHub discussion

---

**Next Steps:**
- [Testing Guide](../TESTING.md)
- [Architecture](../ARCHITECTURE.md)
- [Code Examples](../examples/README.md)
