#!/usr/bin/env python3
"""Page « Réveillon du Nouvel An » (/reveillon/) + onglet dans le menu + bloc sur l'accueil.

La page est faite à partir de /privatisation/ (même en-tête, pied de page, DA),
seul le contenu change. À lancer sur les pages françaises publiées, avant i18n.py :

    python3 _source/reveillon.py && python3 _source/i18n.py build && python3 _source/seo.py

Relançable sans effet de bord. Pour retirer la page après le 1er janvier :
    python3 _source/reveillon.py remove
"""
import json, os, re, sys

S = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(S)
SITE = 'https://www.schnock-restaurant.fr/'
URL = SITE + 'reveillon/'
# 2026-12-26 : le réveillon affiche complet (axel). Les boutons invitent à réserver un autre soir.
FULL = True

TITLE = 'Réveillon du Nouvel An à Paris 17e | Dîner du 31 décembre & DJ set · Schnock'
DESCR = ("Passez votre réveillon du 31 décembre 2026 chez Schnock, Paris 17e (Pereire) : menu du Nouvel An "
         "en 7 temps à 95 €, huître, foie gras, Saint-Jacques, bœuf Rossini, puis soirée DJ set. Réservez votre table.")
if FULL:
    DESCR = DESCR.replace('Réservez votre table.', 'Le réveillon affiche complet.')

DISHES = [
    ('Huître spéciale', 'Granité citron vert au poivre de Timut'),
    ('Foie gras mi-cuit', 'Chutney et pain d’épices'),
    ('Crudo de noix de Saint-Jacques', 'Poutargue'),
    ('Bœuf Black Angus', 'Sauce Rossini et pommes dauphine'),
    ('Brie de Meaux', 'À la truffe'),
    ('Fraîcheur de clémentine', 'Au champagne'),
    ('Choux en duo', 'Vanille et chocolat'),
]

FAQ = [
    ('Quel est le prix du menu du réveillon chez Schnock ?',
     "Le menu du réveillon du Nouvel An est à 95 € TTC par personne, hors boissons. Il se déroule en sept temps, de l'huître au dessert."),
    ('Que comprend la soirée du 31 décembre ?',
     "Le dîner du réveillon en sept temps (huître, foie gras, crudo de Saint-Jacques, bœuf Black Angus sauce Rossini, brie de Meaux à la truffe, fraîcheur de clémentine au champagne, choux vanille et chocolat), puis une soirée DJ set pour fêter le passage à la nouvelle année."),
    ('Les boissons sont-elles comprises ?',
     "Non, le menu est proposé hors boissons. Les boissons se commandent à la carte, notre équipe vous conseille."),
    ('Comment réserver pour le réveillon ?',
     "Le réveillon 2026 affiche complet, merci à tous ! Vous pouvez dès maintenant réserver une table pour un autre soir avec le bouton Réserver ou au 01 47 64 86 04."),
    ('Où se trouve Schnock ?',
     "Schnock est au 31 rue Guillaume Tell, Paris 17e, à deux pas de la place Pereire : métro Pereire (ligne 3), RER C Pereire-Levallois. Un service de voiturier est disponible."),
]

BOOK = '<a class="btn btn--std btn--booking iframe--widget" data-zc-action="open">%s</a>' % ('Réserver une autre date' if FULL else 'Réserver ma table')
NOTICE = '\n\t\t\t<p class="reveillon__notice">Notre réveillon affiche complet, merci à tous ! Réservez dès maintenant votre table pour la nouvelle année.</p>'
FULL_TAG = ' <span class="reveillon__full">Complet</span>' if FULL else ''


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)


def ld(data):
    return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=1) + '\n</script>'


def head_ld():
    event = {
        '@context': 'https://schema.org',
        '@type': 'Event',
        'name': 'Réveillon du Nouvel An 2027 chez Schnock',
        'description': 'Dîner du réveillon en sept temps et soirée DJ set le 31 décembre 2026 chez Schnock, restaurant de cuisine française à Paris 17e. 95 € TTC par personne, hors boissons.',
        'startDate': '2026-12-31',
        'endDate': '2027-01-01',
        'eventStatus': 'https://schema.org/EventScheduled',
        'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
        'image': [SITE + 'images/menu-reveillon-schnock-2026.jpg', SITE + 'images/privatisation-schnock-grande-table.jpg'],
        'url': URL,
        'inLanguage': 'fr',
        'location': {
            '@type': 'Restaurant',
            '@id': SITE + '#restaurant',
            'name': 'Schnock',
            'telephone': '+33147648604',
            'address': {'@type': 'PostalAddress', 'streetAddress': '31 rue Guillaume Tell', 'postalCode': '75017',
                        'addressLocality': 'Paris', 'addressCountry': 'FR'},
        },
        'organizer': {'@type': 'Organization', 'name': 'Schnock', 'url': SITE},
        'offers': {'@type': 'Offer', 'price': '95', 'priceCurrency': 'EUR', 'availability': 'https://schema.org/SoldOut' if FULL else 'https://schema.org/InStock',
                   'url': URL, 'validFrom': '2026-12-01'},
    }
    faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}
    return ld(event) + '\n' + ld(faq)


def dishes():
    out = []
    for t, d in DISHES:
        out.append('\t\t<div class="dish-no-image"><div class="dish-content-wrap"><div class="dish-title-wrap"><p class="dish__title h4">%s</p></div>'
                   '<p class="dish__descr text--sm text--grey"><em>%s</em></p></div></div>' % (t, d))
    return '\n'.join(out)


def body(reviews):
    faq = '\n'.join('<details class="faq__item"><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in FAQ)
    return '''<div class="page-content-wrap grid grid-1-col grid-gap-md" id="main-content" tabindex="-1">
	<!-- Réveillon -->
	<section class="s--about s--reveillon-teaser page-content page-content--xl grid grid-2-col grid-gap-md reveal">
		<div class="about__picture reveal-1">
			<div class="img-ratio-1_1 img-effect img-effect--sm" role="img" aria-label="Illustration du réveillon de Schnock : palmiers et façade sous un ciel étoilé" style="background-image: url('../images/reveillon-schnock-carre.jpg');"></div>
		</div>

		<div class="about__text reveal-2">
			<p class="reveillon__date">Jeudi 31 décembre 2026%(full)s</p>
			<h2 class="text--grey">
				<span class="restaurant-name">Réveillon du Nouvel An 2027</span>
			</h2>
			<p>Venez fêter le passage à la nouvelle année chez Schnock, à deux pas de la place Pereire dans le 17e. Le 31 décembre, notre cuisine vous sert un dîner de réveillon en sept temps, de l'huître au granité citron vert jusqu'aux choux vanille et chocolat, puis la soirée continue en musique avec un DJ set.<br />
Un réveillon du Nouvel An à Paris, entre amis, en famille ou à deux, dans notre décor de pierres apparentes.</p>
			<ul class="teaser__facts">
				<li>Menu du réveillon en 7 temps <span>95 €</span></li>
				<li>Soirée <span>DJ set</span></li>
				<li>Boissons <span>à la carte</span></li>
			</ul>%(notice)s
			<div class="buttons-wrap">
				%(book)s
				<a href="#menu-reveillon" class="btn btn--light">Voir le menu</a>
			</div>
		</div>
	</section>

	<!-- Menu -->
	<section class="s--menus s--reveillon-menu reveal"><div class="menu-wrap page-content page-content--lg reveal-2" id="menu-reveillon">
	<div class="menu-title-wrap">
		<h2 class="menu__title h2">Le menu du réveillon</h2>
		<p class="menu__descr">Soirée DJ set · Jeudi 31 décembre 2026</p>
		<p class="menu__prices"><span class="menu__price">95 € TTC par personne, hors boissons</span></p>
		<div class="divider-vertical divider--color"></div>
	</div>
	<div class="dishes-wrap">
%(dishes)s
	</div>
	<p class="menu__note">Une allergie ou un régime particulier ? Prévenez-nous à la réservation.</p>
	<p class="menu__note"><a href="../images/menu-reveillon-schnock-2026.jpg" target="_blank" rel="noopener">Voir le menu du réveillon en image</a></p>
	<div class="buttons-wrap">
		%(book)s
	</div>
</div></section>

%(reviews)s

	<!-- FAQ -->
	<section class="s--faq page-content page-content--lg reveal" id="faq">
		<h2 class="text--center reveal-1">Questions fréquentes</h2>
		<hr class="divider--big divider--color reveal-1">
		<div class="faq reveal-2">
			%(faq)s
		</div>
	</section>

	<!-- Privatisation -->
	<section class="s--about page-content page-content--lg text--center reveal">
		<p>Vous préparez une soirée de fin d'année en groupe ? Découvrez aussi <a href="../privatisation/">la privatisation de nos salons</a>, dès 8 personnes.</p>
	</section>

</div>
''' % {'book': BOOK, 'dishes': dishes(), 'reviews': reviews, 'faq': faq, 'full': FULL_TAG,
       'notice': NOTICE if FULL else ''}


def make_page():
    s = read(os.path.join(ROOT, 'privatisation', 'index.html'))
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % TITLE, s, count=1)
    for pat in (r'(<meta name="description" content=")[^"]*', r'(<meta property="og:description" content=")[^"]*'):
        s = re.sub(pat, lambda m: m.group(1) + DESCR, s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + TITLE, s, count=1)
    s = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + SITE + 'images/menu-reveillon-schnock-2026.jpg', s, count=1)
    s = s.replace('https://www.schnock-restaurant.fr/privatisation/', URL)
    # données structurées de la page (FAQ privatisation) -> Event + FAQ réveillon
    s = re.sub(r'<script type="application/ld\+json">\s*\{\s*"@context": "https://schema.org",\s*"@type": "FAQPage".*?</script>\n',
               lambda m: head_ld() + '\n', s, count=1, flags=re.S)
    s = s.replace('class="current-page-privatisation"', 'class="current-page-reveillon"')
    hero = '''<!-- Hero Picture -->
<div class="hero-picture hero-picture--small reveal" style="background-image: url('../images/privatisation-schnock-grande-table.jpg');">
	<div class="hero-picture__content page-content page-content--xl">
		<p class="hero-picture__caption text--center reveal-1">
			<span>31 décembre 2026</span>
			<span class="separator-cercle">•</span>
			<span>Soirée DJ set</span>
'''+('\t\t\t<span class="separator-cercle">•</span>\n\t\t\t<span>Complet</span>\n' if FULL else '')+'''		</p>
		<h1 class="hero-picture__title text--center reveal-2">Passez votre réveillon avec Schnock</h1>
	</div>
</div>
'''
    s = re.sub(r'<!-- Hero Picture -->.*?</div>\n</div>\n', lambda m: hero, s, count=1, flags=re.S)
    reviews = re.search(r'\t<!-- Reviews -->\n\t<section class="s--reviews.*?</section>\n', s, re.S).group(0)
    s = re.sub(r'<div class="page-content-wrap grid grid-1-col grid-gap-md" id="main-content".*?\n</div>\n\n<footer>',
               lambda m: body(reviews) + '\n<footer>', s, count=1, flags=re.S)
    assert s.count('<!-- Hero Picture -->') == 1 and s.count('id="main-content"') == 1
    assert 'Passez votre réveillon' in s and '"@type": "Event"' in s and 'menu-reveillon' in s
    write(os.path.join(ROOT, 'reveillon', 'index.html'), s)


NAV = '''	<!-- Réveillon -->
	<li class="nav__item nav__item--reveillon">
		<a title="Réveillon du Nouvel An" href="%sreveillon/">Réveillon</a>
	</li>

'''
BURGER = '''			<!-- Réveillon -->
			<li class="burger-menu__item burger-menu__item--reveillon">
				<a title="Réveillon du Nouvel An" href="%sreveillon/">Réveillon</a>
			</li>

'''

TEASER = '''	<!-- Réveillon teaser -->
	<section class="s--about s--reveillon-teaser page-content page-content--xl grid grid-2-col grid-gap-md reveal">
		<div class="about__picture reveal-1">
			<div class="img-ratio-1_1 img-effect img-effect--sm" role="img" aria-label="Illustration du réveillon de Schnock : palmiers et façade sous un ciel étoilé" style="background-image: url('images/reveillon-schnock-carre.jpg');"></div>
		</div>

		<div class="about__text reveal-2">
			<p class="reveillon__date">Jeudi 31 décembre 2026'''+FULL_TAG+'''</p>
			<h2 class="text--grey">
				<span class="restaurant-name">Réveillon du Nouvel An</span>
			</h2>
			<p>Passez votre réveillon avec Schnock&nbsp;: un dîner du 31 décembre en sept temps, de l'huître spéciale au bœuf Black Angus sauce Rossini, puis une soirée DJ set pour fêter la nouvelle année.</p>
			<ul class="teaser__facts">
				<li>Menu du réveillon en 7 temps <span>95 €</span></li>
				<li>Soirée <span>DJ set</span></li>
			</ul>
			<div class="buttons-wrap">
				<a href="./reveillon/" class="btn btn--light">Découvrir le menu du réveillon</a>
			</div>
		</div>
	</section>

'''


def fr_pages():
    for d in ['', 'menus-carte', 'photos', 'privatisation', 'informations-contact', 'reveillon']:
        yield d, os.path.join(ROOT, d, 'index.html')


def clean(s):
    s = re.sub(r'\t<!-- Réveillon -->\n\t<li class="nav__item nav__item--reveillon">.*?</li>\n\n', '', s, flags=re.S)
    s = re.sub(r'\t\t\t<!-- Réveillon -->\n\t\t\t<li class="burger-menu__item burger-menu__item--reveillon">.*?</li>\n\n', '', s, flags=re.S)
    s = re.sub(r'\t<!-- Réveillon teaser -->\n.*?</section>\n\n', '', s, flags=re.S)
    return s


def add_nav():
    for d, f in fr_pages():
        s = clean(read(f))
        up = '../' if d else './'
        s, n1 = re.subn(r'(\t<!-- Privatisation -->\n\t<li class="nav__item nav__item--privatisation">)', lambda m: NAV % up + m.group(1), s, count=1)
        s, n2 = re.subn(r'(\t\t\t<!-- Privatisation -->\n\t\t\t<li class="burger-menu__item burger-menu__item--privatisation">)', lambda m: BURGER % up + m.group(1), s, count=1)
        assert n1 == n2 == 1, f
        if d == '':
            s, n3 = re.subn(r'(\t<!-- Privatisation teaser -->)', lambda m: TEASER + m.group(1), s, count=1)
            assert n3 == 1
        write(f, s)


def remove():
    import shutil
    for d, f in fr_pages():
        if d != 'reveillon':
            write(f, clean(read(f)))
    shutil.rmtree(os.path.join(ROOT, 'reveillon'), ignore_errors=True)
    for l in ['en', 'es', 'it', 'zh', 'ja']:
        shutil.rmtree(os.path.join(ROOT, l, 'reveillon'), ignore_errors=True)
    print('réveillon retiré : enlever aussi "reveillon/" de PAGES dans i18n.py, puis i18n.py build et seo.py')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'remove':
        remove()
    else:
        make_page()
        add_nav()
        print('ok: /reveillon/ + onglet + bloc accueil')
