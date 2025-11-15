"""
重试和错误处理模块
实现自动重试机制和错误处理
"""

import time
import logging
from typing import Callable, TypeVar, Optional, List, Type
from functools import wraps

T = TypeVar('T')

logger = logging.getLogger(__name__)


class RetryError(Exception):
    """重试失败异常"""
    pass


def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple = (Exception,),
    on_retry: Optional[Callable] = None,
):
    """
    重试装饰器
    
    Args:
        max_attempts: 最大重试次数
        delay: 初始延迟时间（秒）
        backoff: 退避倍数
        exceptions: 需要重试的异常类型
        on_retry: 重试时的回调函数
    
    Example:
        @retry(max_attempts=3, delay=1.0, exceptions=(ValueError, ConnectionError))
        def fetch_data():
            ...
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args, **kwargs) -> T:
            current_delay = delay
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt < max_attempts:
                        if on_retry:
                            try:
                                on_retry(attempt, e, current_delay)
                            except:
                                pass
                        
                        logger.warning(
                            f"{func.__name__} 失败 (尝试 {attempt}/{max_attempts}): {str(e)}. "
                            f"{current_delay:.2f}秒后重试..."
                        )
                        
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(
                            f"{func.__name__} 在 {max_attempts} 次尝试后仍然失败: {str(e)}"
                        )
            
            raise RetryError(
                f"{func.__name__} 在 {max_attempts} 次尝试后失败"
            ) from last_exception
        
        return wrapper
    return decorator


class RetryHandler:
    """重试处理器"""
    
    def __init__(
        self,
        max_attempts: int = 3,
        delay: float = 1.0,
        backoff: float = 2.0,
        exceptions: tuple = (Exception,),
    ):
        """
        初始化重试处理器
        
        Args:
            max_attempts: 最大重试次数
            delay: 初始延迟时间（秒）
            backoff: 退避倍数
            exceptions: 需要重试的异常类型
        """
        self.max_attempts = max_attempts
        self.delay = delay
        self.backoff = backoff
        self.exceptions = exceptions
    
    def execute(self, func: Callable[..., T], *args, **kwargs) -> T:
        """
        执行函数并自动重试
        
        Args:
            func: 要执行的函数
            *args: 函数位置参数
            **kwargs: 函数关键字参数
        
        Returns:
            函数返回值
        
        Raises:
            RetryError: 如果所有重试都失败
        """
        current_delay = self.delay
        last_exception = None
        
        for attempt in range(1, self.max_attempts + 1):
            try:
                return func(*args, **kwargs)
            except self.exceptions as e:
                last_exception = e
                
                if attempt < self.max_attempts:
                    logger.warning(
                        f"执行失败 (尝试 {attempt}/{self.max_attempts}): {str(e)}. "
                        f"{current_delay:.2f}秒后重试..."
                    )
                    time.sleep(current_delay)
                    current_delay *= self.backoff
                else:
                    logger.error(
                        f"执行在 {self.max_attempts} 次尝试后仍然失败: {str(e)}"
                    )
        
        raise RetryError(
            f"函数在 {self.max_attempts} 次尝试后失败"
        ) from last_exception

