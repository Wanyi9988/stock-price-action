"""
辅助工具函数
"""

from typing import Union
from datetime import datetime, date
import pandas as pd


def format_date(date_input: Union[str, datetime, date], format: str = '%Y-%m-%d') -> str:
    """
    格式化日期为字符串
    
    Args:
        date_input: 日期输入（字符串、datetime或date对象）
        format: 输出格式
    
    Returns:
        格式化后的日期字符串
    """
    if isinstance(date_input, str):
        try:
            dt = pd.to_datetime(date_input)
            return dt.strftime(format)
        except:
            return date_input
    elif isinstance(date_input, (datetime, date)):
        return date_input.strftime(format)
    else:
        raise ValueError(f"不支持的日期类型: {type(date_input)}")


def validate_symbol(symbol: str, market: str = 'US') -> bool:
    """
    验证股票代码格式
    
    Args:
        symbol: 股票代码
        market: 市场类型 ('US' 或 'CN')
    
    Returns:
        是否有效
    """
    if not symbol or not isinstance(symbol, str):
        return False
    
    if market == 'US':
        # 美股代码：通常是1-5个大写字母
        return symbol.isupper() and symbol.isalpha() and 1 <= len(symbol) <= 5
    elif market == 'CN':
        # A股代码：6位数字
        return symbol.replace('.', '').replace('SZ', '').replace('SH', '').isdigit()
    else:
        return True  # 未知市场，不验证

