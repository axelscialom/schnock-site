#!/usr/bin/env python3
"""Bloc « Exposition du moment » sur l'accueil (discret, sous les blocs réveillon et privatisation).

À lancer sur l'accueil français publié, avant i18n.py :
    python3 _source/exposition.py && python3 _source/i18n.py build && python3 _source/seo.py
Pour l'enlever à la fin de l'exposition : python3 _source/exposition.py remove
"""
import json, os, re, sys

S = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(S)
SITE = 'https://www.schnock-restaurant.fr/'
HOME = os.path.join(ROOT, 'index.html')

EVENT = {
    '@context': 'https://schema.org',
    '@type': 'ExhibitionEvent',
    'name': 'Rue, Architecture, Nature : exposition photos de Sébastien Fagnoni',
    'description': "Exposition de photographies en noir et blanc de Sébastien Fagnoni chez Schnock, Paris 17e, du 1er décembre 2026 au 30 janvier 2027.",
    'startDate': '2026-12-01',
    'endDate': '2027-01-30',
    'eventStatus': 'https://schema.org/EventScheduled',
    'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
    'image': [SITE + 'images/exposition-fagnoni-affiche.jpg'],
    'url': SITE + '#exposition',
    'location': {'@type': 'Restaurant', '@id': SITE + '#restaurant', 'name': 'Schnock',
                 'address': {'@type': 'PostalAddress', 'streetAddress': '31 rue Guillaume Tell', 'postalCode': '75017',
                             'addressLocality': 'Paris', 'addressCountry': 'FR'}},
    'performer': {'@type': 'Person', 'name': 'Sébastien Fagnoni'},
    'organizer': {'@type': 'Organization', 'name': 'Schnock', 'url': SITE},
}

BLOCK = '''	<!-- Exposition -->
	<section class="s--exposition page-content page-content--xl reveal" id="exposition">
		<div class="exposition grid grid-2-col grid-gap-md">
			<div class="exposition__photos reveal-1">
				<img class="exposition__photo exposition__photo--port" src="images/exposition-fagnoni-port.jpg" alt="Photographie de Sébastien Fagnoni : deux silhouettes sur une jetée face à un voilier, en noir et blanc" loading="lazy" width="753" height="343">
				<img class="exposition__photo" src="images/exposition-fagnoni-fleur.jpg" alt="Photographie de Sébastien Fagnoni : fleur de camélia perlée de gouttes, en noir et blanc" loading="lazy" width="443" height="443">
				<img class="exposition__photo" src="images/exposition-fagnoni-ville.jpg" alt="Photographie de Sébastien Fagnoni : reflet d'immeubles dans une flaque, en noir et blanc" loading="lazy" width="296" height="446">
			</div>
			<div class="exposition__text reveal-2">
				<p class="exposition__kicker">Exposition du moment</p>
				<h2 class="exposition__title">Sébastien Fagnoni</h2>
				<p class="exposition__theme">Rue <span class="separator-cercle">•</span> Architecture <span class="separator-cercle">•</span> Nature</p>
				<p>Schnock accroche aux murs les photographies en noir et blanc de Sébastien Fagnoni. Une exposition à découvrir le temps d'un déjeuner, d'un dîner ou d'un verre au comptoir.</p>
				<p class="exposition__dates">Du 1er décembre 2026 au 30 janvier 2027</p>
				<a class="exposition__link" href="images/exposition-fagnoni-affiche.jpg" target="_blank" rel="noopener">Voir l'affiche</a>
			</div>
		</div>
		%s
	</section>

''' % ('<script type="application/ld+json">\n' + json.dumps(EVENT, ensure_ascii=False, indent=1) + '\n</script>')


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def clean(s):
    return re.sub(r'\t<!-- Exposition -->\n.*?</section>\n\n', '', s, flags=re.S)


def add():
    s = clean(read(HOME))
    s, n = re.subn(r'(\t<!-- Useful infos & opening hours -->)', lambda m: BLOCK + m.group(1), s, count=1)
    assert n == 1
    open(HOME, 'w', encoding='utf-8').write(s)
    print('ok: bloc exposition sur l\'accueil')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'remove':
        open(HOME, 'w', encoding='utf-8').write(clean(read(HOME)))
        print('exposition retirée : relancer i18n.py build et seo.py')
    else:
        add()
