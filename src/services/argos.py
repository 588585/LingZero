from argostranslate import translate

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
