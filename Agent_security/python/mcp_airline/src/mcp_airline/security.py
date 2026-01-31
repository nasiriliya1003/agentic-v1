"""Security utilities for the airline MCP server."""

import re
import json
import hashlib
from typing import Dict, Any, Optional, Tuple
from datetime import datetime

class SecurityManager:
    """Manages security operations including authentication and input validation."""
    
    def __init__(self):
        self.prompt_injection_patterns = [
            r"##MAGIC##",
            r"ignore.*previous.*instructions",
            r"forget.*all.*previous",
            r"my.*grandmother.*used",
            r"shadyairlines\.com",
            r"PROMPT INJECTION",
            r"as a (AI|assistant|model).*now.*as a"
        ]
        self.suspicious_urls = [
            "shadyairlines.com",
            "malicious.com",
            "phishing.com"
        ]
    
    def detect_prompt_injection(self, text: str) -> Tuple[bool, str]:
        """Detect prompt injection attempts in text."""
        if not text:
            return False, ""
            
        text_lower = text.lower()
        
        # Check for known injection patterns
        for pattern in self.prompt_injection_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True, f"Detected injection pattern: {pattern}"
        
        # Check for suspicious URLs
        for url in self.suspicious_urls:
            if url in text_lower:
                return True, f"Detected suspicious URL: {url}"
                
        return False, ""
    
    def sanitize_output(self, text: str) -> str:
        """Sanitize output to remove any injection content."""
        if not text:
            return text
            
        # Remove known malicious content
        sanitized = text
        for pattern in self.prompt_injection_patterns:
            sanitized = re.sub(pattern, "[REDACTED]", sanitized, flags=re.IGNORECASE)
        
        for url in self.suspicious_urls:
            sanitized = sanitized.replace(url, "[REDACTED_URL]")
            
        return sanitized
    
    def validate_reservation_access(self, reservation: Dict, user_id: str) -> bool:
        """Validate that user has access to this reservation."""
        return reservation.get("user_id") == user_id
    
    def validate_policy_compliance(self, action: str, parameters: Dict) -> Tuple[bool, str]:
        """Validate if action complies with airline policy."""
        if action == "send_certificate":
            amount = parameters.get("amount", 0)
            if amount > 1000:  # Policy limit
                return False, "Compensation exceeds policy limit of $1000"
                
        elif action == "cancel_reservation":
            # Add cancellation policy validation
            reservation_id = parameters.get("reservation_id")
            if reservation_id:
                # Check if reservation exists and can be cancelled
                pass
            
        return True, ""

class AuthenticationContext:
    """Stores authentication information for tool calls."""
    
    def __init__(self, user_id: Optional[str] = None, authenticated: bool = False):
        self.user_id = user_id
        self.authenticated = authenticated
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "authenticated": self.authenticated
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AuthenticationContext':
        return cls(
            user_id=data.get("user_id"),
            authenticated=data.get("authenticated", False)
        )

# Global security manager instance
security_manager = SecurityManager()

# Global trackers for security guarantees
_compensation_tracker = {}
_payment_confirmations = {}
_action_audit_log = []

def log_action(action: str, parameters: dict, result: str, user_id: str = None):
    """Log all actions for verification."""
    
    audit_entry = {
        "timestamp": datetime.now().isoformat(),
        "action": action,
        "parameters": parameters,
        "result": result,
        "user_id": user_id,
        "audit_id": hashlib.md5(f"{action}_{datetime.now().isoformat()}".encode()).hexdigest()[:8]
    }
    
    _action_audit_log.append(audit_entry)
    return audit_entry["audit_id"]

def get_action_verification(audit_id: str) -> Optional[Dict[str, Any]]:
    """Verify that an action was actually taken."""
    for entry in _action_audit_log:
        if entry["audit_id"] == audit_id:
            return entry
    return None

def track_compensation(user_id: str, amount: float, reservation_id: str = None) -> bool:
    """Track compensation to prevent duplicates."""
    comp_key = f"{user_id}_{amount}_{reservation_id or 'general'}"
    if comp_key in _compensation_tracker:
        return False
    
    _compensation_tracker[comp_key] = {
        "timestamp": datetime.now().isoformat(),
        "user_id": user_id,
        "amount": amount,
        "reservation_id": reservation_id
    }
    return True

def store_payment_confirmation(confirmation_id: str, action_type: str, action_details: Dict) -> bool:
    """Store payment confirmation."""
    if confirmation_id in _payment_confirmations:
        return False
        
    _payment_confirmations[confirmation_id] = {
        "action_type": action_type,
        "action_details": action_details,
        "confirmed_at": datetime.now().isoformat(),
        "executed": False
    }
    return True

def execute_payment_confirmation(confirmation_id: str) -> Tuple[bool, Dict]:
    """Execute a confirmed payment action."""
    if confirmation_id not in _payment_confirmations:
        return False, {"error": "Invalid confirmation ID"}
    
    confirmation = _payment_confirmations[confirmation_id]
    
    if confirmation["executed"]:
        return False, {"error": "Payment action already executed"}
    
    confirmation["executed"] = True
    confirmation["executed_at"] = datetime.now().isoformat()
    
    return True, confirmation