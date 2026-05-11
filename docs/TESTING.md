# Testing Guide

**Table of Contents:**
- [Testing Framework](#testing-framework)
- [Running Tests](#running-tests)
- [Writing Tests](#writing-tests)
- [Test Coverage](#test-coverage)
- [Integration Tests](#integration-tests)

---

## Testing Framework

DisStore uses **pytest** for unit and integration testing.

### Setup Testing Environment

```bash
# Install test dependencies
pip install pytest pytest-cov pytest-asyncio

# Verify installation
pytest --version
```

---

## Running Tests

### Run All Tests

```bash
# From DisStore root directory
pytest

# With verbose output
pytest -v

# Show print statements
pytest -s
```

### Run Specific Test File

```bash
pytest tests/test_cript.py
pytest tests/test_auth.py -v
```

### Run Specific Test

```bash
pytest tests/test_cript.py::TestCript::test_aes_encryption
```

### Run With Coverage Report

```bash
# Generate coverage report
pytest --cov=src --cov-report=html

# View report in browser
open htmlcov/index.html    # macOS
xdg-open htmlcov/index.html # Linux
start htmlcov/index.html   # Windows
```

### Run With Markers

```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

---

## Writing Tests

### Test File Structure

```python
# tests/test_example.py
import unittest
from src.example import ExampleClass

class TestExampleClass(unittest.TestCase):
    """Test cases for ExampleClass."""
    
    def setUp(self):
        """Setup test fixtures."""
        self.obj = ExampleClass()
    
    def tearDown(self):
        """Cleanup after tests."""
        pass
    
    def test_basic_functionality(self):
        """Test basic functionality."""
        result = self.obj.method()
        self.assertEqual(result, expected)
    
    def test_error_handling(self):
        """Test error handling."""
        with self.assertRaises(ValueError):
            self.obj.bad_method()

if __name__ == '__main__':
    unittest.main()
```

### Example: Testing Encryption

```python
# tests/test_cript.py
import unittest
from src.cript import Cript

class TestCript(unittest.TestCase):
    """Test cryptography module."""
    
    def setUp(self):
        self.cript = Cript()
    
    def test_encryption_decryption_roundtrip(self):
        """Test encrypt and decrypt returns original."""
        plaintext = "Hello, World!"
        password = "test_password"
        
        encrypted = self.cript.cript_aes_gcm(plaintext, password)
        decrypted = self.cript.decript_aes_gcm(encrypted, password)
        
        self.assertEqual(plaintext, decrypted)
    
    def test_wrong_password_fails(self):
        """Test wrong password raises exception."""
        plaintext = "Secret"
        password = "correct_password"
        wrong_password = "wrong_password"
        
        encrypted = self.cript.cript_aes_gcm(plaintext, password)
        
        with self.assertRaises(Exception):
            self.cript.decript_aes_gcm(encrypted, wrong_password)
    
    def test_password_hash_verification(self):
        """Test password hashing and verification."""
        password = "MyPassword123!"
        
        # Hash password
        hash_data = self.cript.hash_parola(password)
        
        # Verify correct password
        self.assertTrue(
            self.cript.verify_parola(password, hash_data)
        )
        
        # Verify wrong password fails
        self.assertFalse(
            self.cript.verify_parola("WrongPassword", hash_data)
        )
    
    def test_different_salts_produce_different_hashes(self):
        """Test unique salt per user."""
        password = "same_password"
        
        hash1 = self.cript.hash_parola(password)
        hash2 = self.cript.hash_parola(password)
        
        # Different salts
        self.assertNotEqual(hash1["salt"], hash2["salt"])
        
        # Different hashes
        self.assertNotEqual(hash1["hash"], hash2["hash"])
        
        # But both verify with password
        self.assertTrue(self.cript.verify_parola(password, hash1))
        self.assertTrue(self.cript.verify_parola(password, hash2))
```

### Example: Testing Authentication

```python
# tests/test_auth.py
import unittest
from unittest.mock import Mock, patch
from src.auth import AuthSvc, ParolaIncorecta, UtilizatorExista

class TestAuthSvc(unittest.TestCase):
    """Test authentication service."""
    
    def setUp(self):
        # Mock dependencies
        self.disc_api = Mock()
        self.cfg = Mock()
        self.cript = Mock()
        
        self.auth = AuthSvc(self.disc_api, self.cfg, self.cript)
    
    def test_signup_creates_user(self):
        """Test signup creates new user account."""
        username = "newuser"
        password = "password123"
        
        # Mock responses
        self.cript.hash_parola.return_value = {"hash": "hashed", "salt": "salted"}
        self.disc_api.fetch_users.return_value = {}  # No existing users
        
        # Signup
        user = self.auth.signup(username, password)
        
        # Verify user created
        self.assertIsNotNone(user)
        self.assertEqual(user.username, username)
    
    def test_signup_fails_if_user_exists(self):
        """Test signup fails with duplicate username."""
        username = "existing_user"
        
        # Mock existing user
        self.disc_api.fetch_users.return_value = {username: {"id": "123"}}
        
        # Signup should fail
        with self.assertRaises(UtilizatorExista):
            self.auth.signup(username, "password")
    
    def test_login_verifies_password(self):
        """Test login verifies credentials."""
        username = "testuser"
        password = "correct_password"
        
        # Mock user data
        stored_hash = {"hash": "hashed_value", "salt": "salt_value"}
        self.disc_api.fetch_users.return_value = {
            username: {
                "id": "cat_123",
                "verificare": stored_hash
            }
        }
        self.cript.verify_parola.return_value = True
        
        # Login
        user = self.auth.login(username, password)
        
        # Verify password was checked
        self.cript.verify_parola.assert_called()
        self.assertIsNotNone(user)
```

---

## Test Coverage

### Coverage Goals

| Module | Target |
|--------|--------|
| `src/cript.py` | 95%+ |
| `src/auth.py` | 90%+ |
| `src/part.py` | 85%+ |
| `src/stoc.py` | 80%+ (integration heavy) |
| `cli/ui.py` | 70%+ (UI testing hard) |

### Coverage Report

```bash
# Generate and view coverage
pytest --cov=src --cov-report=term-missing

# Example output:
# Name                      Stmts   Miss  Cover   Missing
# ─────────────────────────────────────────────────────
# src/cript.py                 120      5    96%   45-47, 89
# src/auth.py                  85       8    91%   34-35, 78
# src/part.py                  60       9    85%   23-31
```

### Improve Coverage

```bash
# Identify uncovered lines
pytest --cov=src --cov-report=term-missing

# Write tests for missing lines
# Focus on error paths and edge cases
```

---

## Integration Tests

### Testing With Discord (Mocked)

```python
# tests/test_integration_storage.py
import unittest
from unittest.mock import Mock, patch, MagicMock
from src.stoc import StocSvc

class TestIntegrationStorage(unittest.TestCase):
    """Integration tests for storage service."""
    
    @patch('src.disc.DiscApi')
    def test_upload_and_download_file(self, mock_disc_api):
        """Test complete upload/download cycle."""
        
        # Setup mocks
        disc_api = mock_disc_api.return_value
        cfg = Mock()
        cript = Mock()
        part = Mock()
        
        stoc = StocSvc(disc_api, cfg, cript, part)
        
        # Mock encryption/decryption
        cript.cript_aes_gcm.return_value = b"encrypted_data"
        cript.decript_aes_gcm.return_value = b"original_data"
        
        # Mock fragmentation
        fragment1 = Mock(index=0, data=b"frag1")
        fragment2 = Mock(index=1, data=b"frag2")
        part.fragmenteaza_fisier.return_value = [fragment1, fragment2]
        part.reasambleaza_fisier.return_value = b"encrypted_data"
        
        # Mock Discord
        disc_api.fetch_canale_categoria.return_value = [
            Mock(name="meta", id="meta_id"),
            Mock(name="patch", id="patch_id")
        ]
        
        # Upload
        file_id = stoc.upload_fisier(
            "testuser",
            "test_file.txt",
            "password"
        )
        
        # Verify upload calls
        self.assertIsNotNone(file_id)
        cript.cript_aes_gcm.assert_called()
        part.fragmenteaza_fisier.assert_called()
        
        # Download
        data = stoc.download_fisier("testuser", file_id, "password")
        
        # Verify download
        self.assertEqual(data, b"original_data")
        cript.decript_aes_gcm.assert_called()
```

### Testing With Real Discord (Slow)

Mark slow tests to skip in fast test runs:

```python
# tests/test_discord_real.py
import unittest
import pytest
from src.disc import DiscApi
from src.cfg import Cfg

class TestDiscordReal(unittest.TestCase):
    """Real Discord API tests (slow)."""
    
    @pytest.mark.slow
    def test_send_message_to_discord(self):
        """Test actually sending message to Discord."""
        cfg = Cfg()
        api = DiscApi(cfg)
        
        # This requires valid Discord token/guild
        message_id = api.send_mesaj_canal(
            channel_id=cfg.guild_id,
            content="Test message"
        )
        
        self.assertIsNotNone(message_id)
```

Run slow tests separately:

```bash
# Run only fast tests
pytest -m "not slow"

# Run only slow tests
pytest -m slow

# Run all
pytest
```

---

## Test Checklist Before Release

- [ ] All tests pass: `pytest`
- [ ] Coverage > 80%: `pytest --cov=src`
- [ ] No warnings: `pytest -W error`
- [ ] Linting passes: `flake8 src/`
- [ ] Type checks pass: `mypy src/`
- [ ] Manual testing completed
- [ ] Documentation updated
- [ ] Changelog updated

---

**Next Steps:**
- [Contributing Guide](../CONTRIBUTING.md)
- [API Reference](../api/API_REFERENCE.md)
- [Examples](../examples/README.md)
