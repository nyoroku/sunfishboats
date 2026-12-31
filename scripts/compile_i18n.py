"""Compile 10-language Sunfish Boat Rides Naivasha UI translations (.po + .mo) using polib."""
from pathlib import Path
import polib

ROOT = Path(__file__).resolve().parent.parent
LOCALE_DIR = ROOT / 'locale'
LANGS = ['sw', 'de', 'fr', 'es', 'it', 'pt', 'nl', 'zh_Hans', 'ar']

# English -> [sw, de, fr, es, it, pt, nl, zh-hans, ar]
TRANSLATIONS = [
    ('Boat Rides', ['Safari za Boti', 'Bootsfahrten', 'Balades en bateau', 'Paseos en barco', 'Gite in barca', 'Passeios de barco', 'Boottochten', '游船行程', 'رحلات القارب']),
    ('Crescent Island', ['Crescent Island', 'Crescent Island', 'Crescent Island', 'Crescent Island', 'Crescent Island', 'Crescent Island', 'Crescent Island', '新月岛', 'جزيرة كريسنت']),
    ('Prices', ['Bei', 'Preise', 'Tarifs', 'Precios', 'Prezzi', 'Preços', 'Prijzen', '价格', 'الأسعار']),
    ('Lake Guide', ['Mwongozo wa Ziwa', 'Seeratgeber', 'Guide du lac', 'Guía del lago', 'Guida al lago', 'Guia do lago', 'Meergids', '湖泊指南', 'دليل البحيرة']),
    ('About', ['Kuhusu', 'Über uns', 'À propos', 'Acerca de', 'Chi siamo', 'Sobre nós', 'Over ons', '关于我们', 'من نحن']),
    ('Contact', ['Wasiliana', 'Kontakt', 'Contact', 'Contacto', 'Contatti', 'Contato', 'Contact', '联系我们', 'تواصل معنا']),
    ('Book a Ride', ['Weka Nafasi', 'Fahrt buchen', 'Réserver', 'Reservar', 'Prenota', 'Reservar', 'Boek een tocht', '预订游船', 'احجز رحلة']),
    ('Menu', ['Menyu', 'Menü', 'Menu', 'Menú', 'Menu', 'Menu', 'Menu', '菜单', 'القائمة']),
    ('Language', ['Lugha', 'Sprache', 'Langue', 'Idioma', 'Lingua', 'Idioma', 'Taal', '语言', 'اللغة']),
    ('Skip to main content', ['Nenda kwenye maudhui makuu', 'Zum Hauptinhalt', 'Aller au contenu principal', 'Ir al contenido principal', 'Vai al contenuto principale', 'Ir para o conteúdo principal', 'Naar hoofdinhoud', '跳转到主要内容', 'انتقل إلى المحتوى الرئيسي']),
    ('WhatsApp to Book', ['Weka Nafasi kwa WhatsApp', 'Per WhatsApp buchen', 'Réserver sur WhatsApp', 'Reservar por WhatsApp', 'Prenota su WhatsApp', 'Reservar no WhatsApp', 'Boek via WhatsApp', 'WhatsApp 立即预订', 'احجز عبر واتساب']),
    ('Explore boat rides', ['Gundua safari za boti', 'Bootsfahrten entdecken', 'Découvrir les balades', 'Explorar paseos en barco', 'Esplora le gite in barca', 'Explorar passeios de barco', 'Ontdek boottochten', '探索游船体验', 'استكشف رحلات القارب']),
    ('Plan your visit', ['Panga ziara yako', 'Besuch planen', 'Planifier votre visite', 'Planifica tu visita', 'Organizza la visita', 'Planeje sua visita', 'Plan je bezoek', '规划行程', 'خطط لزيارتك']),
    ('Find a ride', ['Tafuta safari', 'Fahrt finden', 'Trouver une sortie', 'Buscar paseo', 'Trova una gita', 'Encontrar passeio', 'Vind een tocht', '查找游船', 'ابحث عن رحلة']),
    ('Choose experience', ['Chagua tukio', 'Erlebnis wählen', 'Choisir une expérience', 'Elegir experiencia', 'Scegli esperienza', 'Escolher experiência', 'Kies ervaring', '选择体验', 'اختر التجربة']),
    ('Preferred date (optional)', ['Tarehe unayopendelea', 'Wunschdatum (optional)', 'Date souhaitée (optionnel)', 'Fecha preferida (opcional)', 'Data preferita (opzionale)', 'Data preferida (opcional)', 'Gewenste datum (optioneel)', '首选日期（可选）', 'التاريخ المفضل (اختياري)']),
    ('Guests (optional)', ['Wageni (hiari)', 'Gäste (optional)', 'Invités (optionnel)', 'Personas (opcional)', 'Ospiti (opzionale)', 'Pessoas (opcional)', 'Gasten (optioneel)', '人数（可选）', 'عدد الضيوف (اختياري)']),
    ('Find your kind of lake escape', ['Pata safari yako ya ziwa', 'Finde deine perfekte Bootstour', 'Trouvez votre escapade sur le lac', 'Encuentra tu paseo ideal en el lago', 'Trova la tua gita ideale sul lago', 'Encontre seu passeio ideal no lago', 'Vind jouw ideale boottocht', '寻找属于你的湖上之旅', 'اختر رحلتك المثالية على البحيرة']),
    ('View all experiences', ['Tazama matukio yote', 'Alle Erlebnisse ansehen', 'Voir toutes les expériences', 'Ver todas las experiencias', 'Vedi tutte le esperienze', 'Ver todas as experiências', 'Bekijk alle ervaringen', '查看全部体验', 'عرض جميع التجارب']),
    ('View experience', ['Tazama tukio', 'Erlebnis ansehen', 'Voir l’expérience', 'Ver experiencia', 'Vedi esperienza', 'Ver experiência', 'Bekijk ervaring', '查看详情', 'عرض التجربة']),
    ('Request a quote', ['Omba bei', 'Angebot anfordern', 'Demander un devis', 'Solicitar presupuesto', 'Richiedi preventivo', 'Solicitar orçamento', 'Vraag offerte aan', '获取报价', 'اطلب عرض سعر']),
    ('The lake is yours to discover.', ['Ziwa ni lako kugundua.', 'Der See gehört dir zum Entdecken.', 'Le lac n’attend que vous.', 'El lago es tuyo para descubrir.', 'Il lago è tutto da scoprire.', 'O lago é seu para descobrir.', 'Het meer ligt voor je open.', '奈瓦沙湖待你探索。', 'البحيرة بانتظارك لتكتشفها.']),
    ('Explore Lake Naivasha', ['Gundua Ziwa Naivasha', 'Lake Naivasha entdecken', 'Explorer le lac Naivasha', 'Explorar el lago Naivasha', 'Esplora il lago Naivasha', 'Explorar o lago Naivasha', 'Ontdek Lake Naivasha', '探索奈瓦沙湖', 'استكشف بحيرة نايفاشا']),
    ('Beyond the boat ride', ['Zaidi ya safari ya boti', 'Mehr als nur eine Bootsfahrt', 'Au-delà de la balade en bateau', 'Más allá del paseo en barco', 'Oltre la gita in barca', 'Além do passeio de barco', 'Meer dan alleen een boottocht', '超越游船本身', 'أكثر من مجرد رحلة قارب']),
    ('Plan your day on the lake', ['Panga siku yako ziwani', 'Plane deinen Tag am See', 'Organisez votre journée au lac', 'Planifica tu día en el lago', 'Organizza la tua giornata sul lago', 'Planeje seu dia no lago', 'Plan jouw dag op het meer', '规划你的湖上一日游', 'خطط ليومك على البحيرة']),
    ('Ready for a Lake Naivasha boat ride?', ['Uko tayari kwa safari ya boti Ziwa Naivasha?', 'Bereit für eine Bootsfahrt auf dem Naivashasee?', 'Prêt pour une balade sur le lac Naivasha ?', '¿Listo para un paseo en barco en el lago Naivasha?', 'Pronto per una gita sul lago Naivasha?', 'Pronto para um passeio no lago Naivasha?', 'Klaar voor een boottocht op Lake Naivasha?', '准备好体验奈瓦沙湖游船了吗？', 'هل أنت مستعد لرحلة بالقارب في بحيرة نايفاشا؟']),
    ('Book your boat ride', ['Weka nafasi ya boti yako', 'Bootsfahrt buchen', 'Réserver votre bateau', 'Reserva tu paseo en barco', 'Prenota la tua barca', 'Reserve seu passeio', 'Boek jouw boottocht', '预订你的游船', 'احجز رحلتك بالقارب']),
    ('Plan your ride', ['Panga safari yako', 'Fahrt planen', 'Planifier votre sortie', 'Planifica tu paseo', 'Pianifica la gita', 'Planeje seu passeio', 'Plan je tocht', '规划你的行程', 'خطط لرحلتك']),
    ('Check prices', ['Angalia bei', 'Preise prüfen', 'Voir les tarifs', 'Ver precios', 'Controlla i prezzi', 'Ver preços', 'Bekijk prijzen', '查看价格', 'تحقق من الأسعار']),
    ('WhatsApp / Book', ['WhatsApp / Weka Nafasi', 'WhatsApp / Buchen', 'WhatsApp / Réserver', 'WhatsApp / Reservar', 'WhatsApp / Prenota', 'WhatsApp / Reservar', 'WhatsApp / Boeken', 'WhatsApp 预订', 'واتساب / احجز']),
    ('Travel Agency Partnerships', ['Ushirikiano wa Mawakala wa Usafiri', 'Reisebüro-Partnerschaften', 'Partenariats agences de voyage', 'Alianzas para agencias de viaje', 'Partnership agenzie di viaggio', 'Parcerias para agências de viagens', 'Samenwerking reisbureaus', '旅行社合作', 'شراكات وكالات السفر']),
    ("Captain's Journal", ['Jarida la Nahodha', 'Kapitänsjournal', 'Journal du capitaine', 'Diario del capitán', 'Diario del capitano', 'Diário do capitão', 'Kapiteinsjournaal', '船长手记', 'يوميات القبطان']),
    ('Hotel Pickup Directory', ['Mwongozo wa Kuchukuliwa Hotelini', 'Hotel-Abholverzeichnis', 'Départs depuis votre hôtel', 'Recogida en hoteles', 'Partenze dagli hotel', 'Embarque em hotéis', 'Hotel-ophaalservice', '酒店接船指南', 'دليل الانطلاق من الفنادق']),
    ('What are the typical times for a boat ride at Lake Naivasha?', ['Saa za kawaida za safari ya boti Ziwa Naivasha ni zipi?', 'Was sind die typischen Zeiten für eine Lake Naivasha Bootstour?', 'Quels sont les horaires habituels des balades au lac Naivasha ?', '¿Cuáles son los horarios habituales en el lago Naivasha?', 'Quali sono gli orari tipici sul lago Naivasha?', 'Quais são os horários habituais no lago Naivasha?', 'Wat zijn de gebruikelijke tijden voor een boottocht op Lake Naivasha?', '奈瓦沙湖游船的发船时间是什么时候？', 'ما هي المواعيد المعتادة لرحلات القارب في بحيرة نايفاشا؟']),
    ('Frequently Asked Questions', ['Maswali Yanayoulizwa Mara kwa Mara', 'Häufig gestellte Fragen', 'Questions fréquentes', 'Preguntas frecuentes', 'Domande frequenti', 'Perguntas frequentes', 'Veelgestelde vragen', '常见问题', 'الأسئلة الشائعة']),
]


def main():
    for idx, lang in enumerate(LANGS):
        out_dir = LOCALE_DIR / lang / 'LC_MESSAGES'
        out_dir.mkdir(parents=True, exist_ok=True)
        po = polib.POFile()
        po.metadata = {
            'Project-Id-Version': 'Sunfish Boat Rides Naivasha 2027',
            'Language': lang,
            'MIME-Version': '1.0',
            'Content-Type': 'text/plain; charset=utf-8',
            'Content-Transfer-Encoding': '8bit',
        }
        for msgid, values in TRANSLATIONS:
            po.append(polib.POEntry(msgid=msgid, msgstr=values[idx]))
        po_path = out_dir / 'django.po'
        mo_path = out_dir / 'django.mo'
        po.save(str(po_path))
        po.save_as_mofile(str(mo_path))
    print(f'Compiled {len(LANGS)} locale catalogs ({len(TRANSLATIONS)} UI strings each) for Sunfish Boat Rides Naivasha.')


if __name__ == '__main__':
    main()
