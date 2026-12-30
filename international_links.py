"""Local-language descriptions of the English and Arabic collections."""
from html import escape as e

# Each group starts with its heading. Keep the same destinations and order in every short edition.
GROUPS = (
    (("procurement-journey", "compass"), ("templates", "bid"), ("sourcing-studio", "case"),
     ("procurement-decisions", "fork"), ("procurement-agent", "play")),
    (("dashboard", "chart"), ("procurement-maturity", "check"), ("toolkit", "grid"),
     ("procurement-principles", "shield"), ("excellence", "book")),
    (("contact", "chat"), ("portfolio", "person"), ("research", "note"),
     ("privacy", "shield"), ("accessibility", "eye")),
)

CAPTIONS = {
    "de": (
        "Einkaufspraxis|Einkauf in 17 Schritten|Richtlinien und Vorlagen|Ausschreibungen|Entscheidungen prüfen|KI im Einkauf · Film",
        "Analyse und Lernen|Dashboards|Reifegrad ermitteln|Analysewerkzeuge|Grundsätze des Einkaufs|Fachbibliothek",
        "Über SS Sphere|Kontakt|Portfolio|Studien|Datenschutz|Barrierefreiheit"),
    "fr": (
        "Pratique des achats|Le parcours en 17 étapes|Politique et modèles|Appels d’offres|Tester une décision|L’IA dans les achats · film",
        "Analyse et formation|Tableaux de bord|Évaluer sa maturité|Outils d’analyse|Principes des achats|Bibliothèque",
        "À propos de SS Sphere|Contact|Portfolio|Études|Confidentialité|Accessibilité"),
    "es": (
        "Compras en la práctica|Proceso en 17 etapas|Política y plantillas|Licitaciones|Poner a prueba decisiones|IA en compras · vídeo",
        "Análisis y aprendizaje|Paneles de control|Evaluar la madurez|Herramientas de análisis|Principios de compras|Biblioteca",
        "Sobre SS Sphere|Contacto|Trayectoria|Estudios|Privacidad|Accesibilidad"),
    "pt-BR": (
        "Compras na prática|Processo em 17 etapas|Política e modelos|Concorrências|Testar decisões|IA em compras · vídeo",
        "Análise e aprendizagem|Painéis|Avaliar a maturidade|Ferramentas de análise|Princípios de compras|Biblioteca",
        "Sobre a SS Sphere|Contato|Portfólio|Estudos|Privacidade|Acessibilidade"),
    "zh-Hans": (
        "采购实务|采购全流程：17 个阶段|采购制度与模板|招标工具|决策情景测试|视频：AI 如何改变采购",
        "分析与学习|数据看板|成熟度评估|分析工具|采购原则|采购知识库",
        "关于 SS Sphere|联系我|项目与成果|研究报告|隐私政策|无障碍说明"),
    "hi": (
        "खरीद का काम|खरीद के 17 चरण|नीति और प्रारूप|निविदा के साधन|फ़ैसलों की जाँच|खरीद में एआई · फ़िल्म",
        "विश्लेषण और सीख|डैशबोर्ड|परिपक्वता का आकलन|विश्लेषण के साधन|खरीद के सिद्धांत|पुस्तकालय",
        "SS Sphere के बारे में|संपर्क करें|काम की झलक|शोध|गोपनीयता|सुलभता"),
    "ja": (
        "調達の実務|調達の全17段階|調達方針と書式|入札ツール|意思決定の検証|動画：AIと調達",
        "分析と学習|ダッシュボード|成熟度の評価|分析ツール|調達の原則|資料ライブラリ",
        "SS Sphere について|お問い合わせ|実績|調査・研究|プライバシー|アクセシビリティ"),
}

def destinations(lang, route, svg):
    result = []
    assert len(CAPTIONS[lang]) == len(GROUPS)
    for captions, group in zip(CAPTIONS[lang], GROUPS):
        heading, *items = captions.split("|")
        rows = []
        assert len(items) == len(group)
        for label, (target, icon) in zip(items, group):
            name = "il-" + target
            links = "".join(
                f'<a href="{route(locale, target)}" lang="{locale}" dir="{direction}" hreflang="{locale}" '
                f'id="{name}-{locale}" aria-labelledby="{name} {name}-{locale}">{native}</a>'
                for locale, direction, native in (("en", "ltr", "English"), ("ar", "rtl", "العربية")))
            rows.append(f'<li>{svg(icon, 19)}<span id="{name}">{e(label)}</span><div>{links}</div></li>')
        result.append(f'<div><h3>{e(heading)}</h3><ul>{"".join(rows)}</ul></div>')
    return '<div class="il-groups">' + ''.join(result) + '</div>'
