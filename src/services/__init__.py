from .translate import Translator, data_cleaning
from . import tencent

# 全局翻译器实例（单例模式）
_translator_instance = None


def get_translator():
    """获取全局翻译器实例"""
    global _translator_instance
    if _translator_instance is None:
        _translator_instance = Translator()
    return _translator_instance
