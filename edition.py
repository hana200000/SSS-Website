"""Localized metadata for the nine-language pages and the procurement collections."""
from pathlib import Path
from html import escape
ROOT=Path(__file__).parent
LOCALES={'en':'en_US','ar':'ar_SA','de':'de_DE','zh-Hans':'zh_CN','es':'es_ES','fr':'fr_FR','pt-BR':'pt_BR','hi':'hi_IN','ja':'ja_JP'}
ART={}
# Artwork descriptors follow the text printed on each share card.
ALT={
 'en':('Container ship at sea','Abdulmajeed Al Sheraim','A delivery van arriving at a facility','A robotic arm in a factory'),
 'ar':('سفينة حاويات في البحر','عبدالمجيد آل شريم','وصول مركبة توصيل إلى موقع العمل','ذراع آلية داخل مصنع'),
 'de':('Containerschiff auf See','Abdulmajeed Al Sheraim','Ein Lieferwagen erreicht das Werk','Roboterarm in einer Fabrik'),
 'zh-Hans':('海上的集装箱船','Abdulmajeed Al Sheraim','货车抵达厂区','工厂里的机械臂'),
 'es':('Buque portacontenedores en el mar','Abdulmajeed Al Sheraim','Una furgoneta de reparto llega a una planta','Brazo robótico en una fábrica'),
 'fr':('Porte-conteneurs en mer','Abdulmajeed Al Sheraim','Une camionnette de livraison arrive sur le site','Bras robotisé en usine'),
 'pt-BR':('Navio porta-contêineres no mar','Abdulmajeed Al Sheraim','Uma van de entregas chega à fábrica','Braço robótico em uma fábrica'),
 'hi':('समुद्र में कंटेनर जहाज़','Abdulmajeed Al Sheraim','कारखाने में पहुँचती डिलीवरी वैन','कारखाने में रोबोटिक आर्म'),
 'ja':('海を進むコンテナ船','Abdulmajeed Al Sheraim','工場に到着する配送車','工場のロボットアーム')
}
def art(lang,key,title):
    ar=lang=='ar'
    line=title.split(' | ')[0]
    if key in ('','about','compare','field-guide'):
        return line+' · '+ALT[lang][('','about','compare','field-guide').index(key)]
    if key=='explore':return line+' · '+('ألواح شمسية عند الشروق' if ar else 'Solar farm at sunrise')
    if key=='procurement-journey':return line+' · '+('مضخة صناعية تظهر أجزاؤها الداخلية' if ar else 'Exploded view of an industrial pump')
    if key=='procurement-agent':return line+' · '+('توجيه واحد و17 قرارًا' if ar else 'One instruction, 17 decisions')
    if key=='procurement-decisions':return line+' · '+('اختبار افتراضات الشراء' if ar else 'Test the assumptions behind a purchase')
    return title
def install(stage,asset,langs,shared):
    ART.clear()
    for lang in langs:
        for key in (('compare','field-guide','explore') if lang in ('en','ar') else shared):
            name='edition-'+lang.lower()+'-'+(key or 'home')+'.jpg'
            ART[lang,key]=asset(stage,name,(ROOT/'cards'/name).read_bytes())
    assert len(ART)==34 and set(langs)==set(LOCALES)
def meta(lang,key,group,brand,title,description,image):
    alt=escape(art(lang,key,title))
    fields=[('og:locale',LOCALES[lang])]+[('og:locale:alternate',LOCALES[l]) for l in group if l!=lang]+[
      ('og:site_name',brand),('og:image:secure_url',image),('og:image:type','image/jpeg'),
      ('og:image:width','1200'),('og:image:height','630'),('og:image:alt',alt),
      ('twitter:image',image),('twitter:image:alt',alt),('twitter:title',escape(title)),('twitter:description',escape(description))]
    return ''.join(f'<meta {"name" if tag.startswith("twitter:") else "property"}="{tag}" content="{value}">' for tag,value in fields)
def organization(site,brand):
    return {'@type':'Organization','@id':site+'/#sphere','name':brand,'url':site+'/','logo':site+'/assets/identity/SS-Sphere-Header.svg'}
