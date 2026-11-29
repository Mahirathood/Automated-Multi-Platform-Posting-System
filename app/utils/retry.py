import asyncio
import logging
from functools import wraps
from typing import Callable, TypeVar, Tuple, Type

logger = logging.getLogger(__name__)

T = TypeVar("T")

DEFAULT_RETRIABLE_EXCEPTIONS: Tuple[Type[Exception], ...] = (
    ConnectionError,
    TimeoutError,
    IOError,
)


def async_retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    retriable_exceptions: Tuple[Type[Exception], ...] = DEFAULT_RETRIABLE_EXCEPTIONS,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            last_exception = None
            delay = base_delay

            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except retriable_exceptions as e:
                    last_exception = e
                    if attempt == max_attempts:
                        logger.warning(
                            f"All {max_attempts} retry attempts exhausted for {func.__name__}: {e}"
                        )
                        raise
                    
                    actual_delay = delay
                    if jitter:
                        import random
                        actual_delay = delay * (0.5 + random.random())
                    
                    logger.debug(
                        f"Attempt {attempt}/{max_attempts} failed for {func.__name__}: {e}. "
                        f"Retrying in {actual_delay:.2f}s"
                    )
                    await asyncio.sleep(actual_delay)
                    delay = min(delay * exponential_base, max_delay)
                except Exception as e:
                    logger.error(f"Non-retriable error in {func.__name__}: {e}")
                    raise

            raise last_exception
        return wrapper
    return decorator