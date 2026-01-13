import concurrent.futures
import threading

from argostranslate import translate


def _process_translate(text: str, target: str) -> str:
    if not text:
        return ""
    try:
        from argostranslate import translate as _translate
        from argostranslate import package as _package

        langs = _translate.get_installed_languages()
        if len(langs) < 2:
            _package.install_from_path('assets/translate-en_zh-1_9.argosmodel')
            _package.install_from_path('assets/translate-zh_en-1_9.argosmodel')
            langs = _translate.get_installed_languages()

        en_lang = next((x for x in langs if x.code == 'en'), None)
        zh_lang = next((x for x in langs if x.code == 'zh'), None)
        if en_lang is None or zh_lang is None:
            return ""

        if target == "zh":
            t = en_lang.get_translation(zh_lang)
        elif target == "en":
            t = zh_lang.get_translation(en_lang)
        else:
            return ""

        return t.translate(text) if t else ""
    except Exception:
        return ""


class ProcessTrans:
    def __init__(self, max_workers: int = 1, timeout_seconds: float = 4.0):
        self._timeout_seconds = float(timeout_seconds)
        self._lock = threading.Lock()
        self._executor = concurrent.futures.ProcessPoolExecutor(max_workers=max_workers)

    def _restart_executor(self):
        try:
            self._executor.shutdown(wait=False, cancel_futures=True)
        except Exception:
            pass
        self._executor = concurrent.futures.ProcessPoolExecutor(max_workers=1)

    def translate(self, text: str, target: str = "zh", timeout_seconds: float | None = None) -> str:
        timeout = self._timeout_seconds if timeout_seconds is None else float(timeout_seconds)
        if not text:
            return ""
        with self._lock:
            future = self._executor.submit(_process_translate, text, target)
        try:
            return future.result(timeout=timeout) or ""
        except concurrent.futures.TimeoutError:
            self._restart_executor()
            return ""
        except Exception:
            return ""

class Trans():
    """Argos 离线翻译器，支持中英互译（单例模式）"""
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(Trans, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(self):
        if hasattr(self, '_initialized') and self._initialized:
            return
        self._en_zh = None
        self._zh_en = None
        self._init_translators()
        self._initialized = True

    def _init_translators(self):
        """初始化翻译器"""
        langs = translate.get_installed_languages()
        if len(langs) < 2:
            from argostranslate import package
            # 安装英→中模型
            package.install_from_path('assets/translate-en_zh-1_9.argosmodel')
            # 安装中→英模型
            package.install_from_path('assets/translate-zh_en-1_9.argosmodel')
            langs = translate.get_installed_languages()
        
        en_lang = next((x for x in langs if x.code == 'en'), None)
        zh_lang = next((x for x in langs if x.code == 'zh'), None)
        if en_lang and zh_lang:
            self._en_zh = en_lang.get_translation(zh_lang)
            self._zh_en = zh_lang.get_translation(en_lang)

    def translate(self, text: str, target: str = "zh") -> str:
        """
        翻译文本
        :param text: 要翻译的文本
        :param target: 目标语言 "zh"(中文) 或 "en"(英文)
        """
        try:
            if target == "zh" and self._en_zh:
                return self._en_zh.translate(text)
            elif target == "en" and self._zh_en:
                return self._zh_en.translate(text)
            return ""
        except:
            return ""
