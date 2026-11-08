"""MIND-DM Sliding-Window Anti-Abuse Rate Limiter & Brute-Force Guard.

Provides:
1. Thread-safe sliding-window rate limiting per IP / tenant / user.
2. Tiered quotas: AUTH (10 req/min), WRITE (60 req/min), READ (300 req/min).
3. Anti-brute-force account lockout (5 failed attempts within 15 mins -> 15 min lockout).
4. RFC 7807 problem details error format compatibility with Retry-After header.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
import threading
import time
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class RateLimitTier:
    name: str
    max_requests: int
    window_seconds: int


TIER_AUTH = RateLimitTier("AUTH", max_requests=10, window_seconds=60)
TIER_WRITE = RateLimitTier("WRITE", max_requests=60, window_seconds=60)
TIER_READ = RateLimitTier("READ", max_requests=300, window_seconds=60)


class SlidingWindowRateLimiter:
    """In-memory thread-safe sliding window rate limiter."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        # key -> List of request timestamps (epoch floats)
        self._requests: Dict[str, List[float]] = defaultdict(list)
        # username/ip -> List of failed auth timestamps (epoch floats)
        self._failed_auth_attempts: Dict[str, List[float]] = defaultdict(list)
        # username/ip -> lockout expiry timestamp
        self._lockouts: Dict[str, float] = {}

    def check_rate_limit(
        self,
        identifier: str,
        tier: RateLimitTier = TIER_READ,
    ) -> Tuple[bool, int, int]:
        """Evaluate if an identifier is within rate limit for a specific tier.
        
        Returns:
            Tuple[allowed: bool, retry_after_seconds: int, current_count: int]
        """
        now = time.time()
        bucket_key = f"{tier.name}:{identifier.strip().lower()}"

        with self._lock:
            # Check if locked out under brute force guard
            if identifier in self._lockouts:
                expiry = self._lockouts[identifier]
                if now < expiry:
                    remaining_lockout = max(1, int(expiry - now))
                    return False, remaining_lockout, tier.max_requests

                # Lockout expired
                del self._lockouts[identifier]
                self._failed_auth_attempts.pop(identifier, None)

            # Evict timestamps outside the window
            window_start = now - tier.window_seconds
            timestamps = [ts for ts in self._requests[bucket_key] if ts > window_start]
            self._requests[bucket_key] = timestamps

            current_count = len(timestamps)
            if current_count >= tier.max_requests:
                oldest_in_window = timestamps[0]
                retry_after = max(1, int(oldest_in_window + tier.window_seconds - now))
                return False, retry_after, current_count

            # Record this request
            self._requests[bucket_key].append(now)
            return True, 0, current_count + 1

    def record_failed_login(
        self,
        identifier: str,
        max_attempts: int = 5,
        lockout_duration_seconds: int = 900,  # 15 minutes
    ) -> Tuple[bool, int]:
        """Record a failed login attempt; triggers lockout if threshold is exceeded.
        
        Returns:
            Tuple[is_locked: bool, remaining_attempts_or_lockout_seconds: int]
        """
        now = time.time()
        clean_id = identifier.strip().lower()

        with self._lock:
            # Clean attempts older than 15 minutes
            window_start = now - lockout_duration_seconds
            valid_attempts = [ts for ts in self._failed_auth_attempts[clean_id] if ts > window_start]
            valid_attempts.append(now)
            self._failed_auth_attempts[clean_id] = valid_attempts

            if len(valid_attempts) >= max_attempts:
                self._lockouts[clean_id] = now + lockout_duration_seconds
                return True, lockout_duration_seconds

            remaining_attempts = max_attempts - len(valid_attempts)
            return False, remaining_attempts

    def clear_failed_login(self, identifier: str) -> None:
        """Reset failed login counter on successful authentication."""
        clean_id = identifier.strip().lower()
        with self._lock:
            self._failed_auth_attempts.pop(clean_id, None)
            self._lockouts.pop(clean_id, None)

    def is_locked_out(self, identifier: str) -> Tuple[bool, int]:
        """Check if an identifier is actively locked out."""
        now = time.time()
        clean_id = identifier.strip().lower()
        with self._lock:
            if clean_id in self._lockouts:
                expiry = self._lockouts[clean_id]
                if now < expiry:
                    return True, max(1, int(expiry - now))
                del self._lockouts[clean_id]
            return False, 0

    def reset(self) -> None:
        """Reset all rate limit tracking (used for tests and operational resets)."""
        with self._lock:
            self._requests.clear()
            self._failed_auth_attempts.clear()
            self._lockouts.clear()


# Global singleton rate limiter instance
rate_limiter = SlidingWindowRateLimiter()
