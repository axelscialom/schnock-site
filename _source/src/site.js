// Contact and quote requests are emailed through FormSubmit (no account, no server).
// The hashed key FormSubmit gave for schnock.resto@gmail.com: it hides the address from spam bots
// and stops the repeated activation emails. Left empty, forms only show the thank-you message.
var SCHNOCK_FORM_ENDPOINT = 'https://formsubmit.co/ajax/bd66bd1e31e4cf72497d86a96694b581'
// Web3Forms access key (sent by web3forms.com to schnock.resto@gmail.com). When set, it replaces FormSubmit.
var SCHNOCK_WEB3FORMS_KEY = '13c2e587-e9cd-4c79-8222-5a76e0585e2f'

//-- Messages in the page language (the site exists in fr, en, es, it, zh, ja)
var SCHNOCK_LANG = (document.documentElement.lang || 'fr').slice(0, 2)
var SCHNOCK_TEXTS = {
	fr: { recap: '{guests} personnes · {date}', invalid: 'Votre demande n\'est pas partie : corrigez les champs signalés en rouge', sending: 'Envoi en cours…', required: 'Ce champ est obligatoire.', email: 'Veuillez saisir un email valide.', min: 'Veuillez saisir une valeur supérieure ou égale à {0}.', max: 'Veuillez saisir une valeur inférieure ou égale à {0}.', failed: "L'envoi n'a pas fonctionné. Envoyez-nous votre demande par email ou appelez-nous :" },
	en: { recap: '{guests} guests · {date}', invalid: 'Your request was not sent: please fix the fields marked in red', sending: 'Sending…', required: 'This field is required.', email: 'Please enter a valid email address.', min: 'Please enter a value of at least {0}.', max: 'Please enter a value no greater than {0}.', failed: 'Your message could not be sent. Please email or call us:' },
	es: { recap: '{guests} personas · {date}', invalid: 'Su solicitud no se ha enviado: corrija los campos marcados en rojo', sending: 'Enviando…', required: 'Este campo es obligatorio.', email: 'Introduzca un correo electrónico válido.', min: 'Introduzca un valor igual o superior a {0}.', max: 'Introduzca un valor igual o inferior a {0}.', failed: 'No se pudo enviar. Escríbanos o llámenos:' },
	it: { recap: '{guests} persone · {date}', invalid: 'La richiesta non è partita: correggete i campi segnalati in rosso', sending: 'Invio in corso…', required: 'Questo campo è obbligatorio.', email: 'Inserite un indirizzo email valido.', min: 'Inserite un valore pari o superiore a {0}.', max: 'Inserite un valore pari o inferiore a {0}.', failed: "L'invio non è riuscito. Scriveteci o chiamateci:" },
	zh: { recap: '{guests} 人 · {date}', invalid: '请求未发送：请修改标红的字段', sending: '正在发送…', required: '此项为必填项。', email: '请输入有效的电子邮箱。', min: '请输入不小于 {0} 的数值。', max: '请输入不大于 {0} 的数值。', failed: '发送失败，请发邮件或致电：' },
	ja: { recap: '{guests}名 · {date}', invalid: '送信されていません：赤で示された項目を修正してください', sending: '送信中…', required: 'この項目は必須です。', email: '有効なメールアドレスを入力してください。', min: '{0} 以上の値を入力してください。', max: '{0} 以下の値を入力してください。', failed: '送信できませんでした。メールまたはお電話でご連絡ください：' },
}
var SCHNOCK_TEXT = SCHNOCK_TEXTS[SCHNOCK_LANG] || SCHNOCK_TEXTS.fr
if (window.jQuery && $.validator) {
	$.extend($.validator.messages, {
		required: SCHNOCK_TEXT.required,
		email: SCHNOCK_TEXT.email,
		min: $.validator.format(SCHNOCK_TEXT.min),
		max: $.validator.format(SCHNOCK_TEXT.max),
	})
}

// Shown under the form when FormSubmit fails: the visitor can still send the same request by email
function schnockShowFallback(form, data) {
	var to = 'schnock.resto' + '@' + 'gmail.com'
	var lines = []
	Object.keys(data).forEach(function (k) {
		if (k.charAt(0) !== '_' && data[k]) lines.push(k + ' : ' + data[k])
	})
	var href = 'mailto:' + to + '?subject=' + encodeURIComponent(data._subject) + '&body=' + encodeURIComponent(lines.join('\n'))
	var $box = $(form).find('.schnock-fallback')
	if (!$box.length) $box = $('<div class="schnock-fallback" role="alert" style="margin:16px 0;padding:14px 16px;background:#fff;color:#1d2b3a;border-radius:6px;line-height:1.5"></div>').appendTo(form)
	$box.html('')
		.append($('<p style="margin:0 0 10px;color:#1d2b3a"></p>').text(SCHNOCK_TEXT.failed))
		.append($('<a class="btn btn--std" style="margin:0 8px 8px 0;display:inline-block"></a>').attr('href', href).text('✉ ' + to))
		.append($('<a class="btn btn--std" style="margin:0 0 8px;display:inline-block" href="tel:+33147648604"></a>').text('☎ 01 47 64 86 04'))
}

// Animated confirmation: gold check drawn in a white card, short recap, scrolled into view
function schnockShowSent(form, data) {
	var $box = $(form).find('.step2')
	if (!$box.length || $box.hasClass('is-sent')) return
	$box.prepend('<svg class="schnock-sent__check" viewBox="0 0 56 56" aria-hidden="true"><circle cx="28" cy="28" r="25"/><path d="M17 29l8 8 15-17"/></svg>')
	if (data.guests && data.date) {
		var d = data.date
		try {
			d = new Date(data.date + 'T12:00:00').toLocaleDateString(document.documentElement.lang || 'fr', { weekday: 'long', day: 'numeric', month: 'long' })
		} catch (e) {}
		$box.append($('<span class="schnock-sent__recap"></span>').text(SCHNOCK_TEXT.recap.replace('{guests}', data.guests).replace('{date}', d)))
	}
	$box.attr({ role: 'status', tabindex: '-1' }).addClass('is-sent')
	var top = $box.offset().top - Math.max(0, ($(window).height() - $box.outerHeight()) / 2)
	$('html, body').animate({ scrollTop: Math.max(0, top) }, 500)
	$box[0].focus({ preventScroll: true })
}

function schnockSendForm(form, subject, done) {
	var data = {}
	$(form).serializeArray().forEach(function (field) {
		data[field.name] = field.value
	})
	data._subject = subject + ' - ' + (data.firstname || '') + ' ' + (data.lastname || '')
	data._template = 'table'
	data._captcha = 'false'
	if (!SCHNOCK_FORM_ENDPOINT) {
		done()
		return
	}
	// Show that something is happening (FormSubmit can take a few seconds) and block double clicks
	var $btn = $(form).find('[type=submit]')
	var label = $btn.val()
	if ($btn.prop('disabled')) return
	$btn.prop('disabled', true).val(SCHNOCK_TEXT.sending || '…')
	var fail = function () {
		$btn.prop('disabled', false).val(label)
		schnockShowFallback(form, data)
	}
	// Services tried in order: Web3Forms first when its key is set, then FormSubmit. The fallback box only shows if all fail.
	var services = []
	if (SCHNOCK_WEB3FORMS_KEY)
		services.push({
			url: 'https://api.web3forms.com/submit',
			method: 'POST',
			contentType: 'application/json',
			data: JSON.stringify($.extend({}, data, { access_key: SCHNOCK_WEB3FORMS_KEY, subject: data._subject, from_name: 'Site Schnock', replyto: data.email })),
		})
	services.push({ url: SCHNOCK_FORM_ENDPOINT, method: 'POST', data: data })
	var attempt = function (i) {
		if (i >= services.length) return fail()
		$.ajax(
			$.extend(services[i], {
				dataType: 'json',
				timeout: 10000,
				headers: { Accept: 'application/json' },
			})
		)
			.done(function (res) {
				// Both services can answer 200 while refusing: check the flag
				if (!res || String(res.success) !== 'true') return attempt(i + 1)
				$btn.prop('disabled', false).val(label)
				$(form).find('.schnock-fallback').remove()
				done(res)
				schnockShowSent(form, data)
			})
			.fail(function () {
				attempt(i + 1)
			})
	}
	attempt(0)
}

//-- Slow zoom on the hero photo (the photo moves to its own layer so only it scales)
document.querySelectorAll('.hero-picture').forEach(function (hero) {
	var bg = hero.style.backgroundImage
	if (!bg) return
	var layer = document.createElement('div')
	layer.className = 'hero-picture__zoom'
	layer.style.backgroundImage = bg
	hero.style.backgroundImage = 'none'
	hero.insertBefore(layer, hero.firstChild)
})

//-- Fish & Chips video: loads and plays (muted, looped) only once it is on screen
document.querySelectorAll('video[data-src]').forEach(function (video) {
	function start() {
		if (!video.src) video.src = video.getAttribute('data-src')
		var p = video.play()
		if (p && p.catch) p.catch(function () {})
	}
	if (!('IntersectionObserver' in window)) return start()
	new IntersectionObserver(function (entries) {
		entries.forEach(function (e) {
			if (e.isIntersecting) start()
			else if (video.src) video.pause()
		})
	}).observe(video)
})

//-- Season's greetings pop-up: "Joyeuses fêtes" until 31 Dec, then "Bonne année" until 10 Jan 2027 (Paris time).
// Shown once per visitor and per message, never over the cookie banner. Preview with ?fetes=noel or ?fetes=annee
;(function () {
	var TEXTS = {
		fr: {
			noel: { kicker: "Toute l'équipe de Schnock", title: 'Joyeuses fêtes', text: "Merci d'avoir partagé cette année à nos tables. Nous vous souhaitons de très belles fêtes, et vous attendons le 31 décembre pour fêter ensemble le passage à 2027.", cta: 'Découvrir le menu du Réveillon' },
			annee: { kicker: "Toute l'équipe de Schnock", title: 'Bonne année 2027', text: 'Nous vous souhaitons une belle et heureuse année, et nous réjouissons de vous retrouver très vite rue Guillaume Tell.' },
			book: 'Réserver une table', close: 'Fermer',
		},
		en: {
			noel: { kicker: 'From all of us at Schnock', title: 'Happy holidays', text: 'Thank you for sharing this year at our tables. We wish you a wonderful festive season, and look forward to seeing in 2027 with you on 31 December.', cta: "Discover the New Year's Eve menu" },
			annee: { kicker: 'From all of us at Schnock', title: 'Happy New Year 2027', text: 'We wish you a happy and joyful year, and look forward to welcoming you back on rue Guillaume Tell very soon.' },
			book: 'Book a table', close: 'Close',
		},
		es: {
			noel: { kicker: 'Todo el equipo de Schnock', title: 'Felices fiestas', text: 'Gracias por compartir este año en nuestras mesas. Les deseamos unas fiestas maravillosas y les esperamos el 31 de diciembre para celebrar juntos la llegada de 2027.', cta: 'Descubrir el menú de Nochevieja' },
			annee: { kicker: 'Todo el equipo de Schnock', title: 'Feliz año 2027', text: 'Les deseamos un año feliz y lleno de alegría, y esperamos volver a verles muy pronto en la rue Guillaume Tell.' },
			book: 'Reservar mesa', close: 'Cerrar',
		},
		it: {
			noel: { kicker: 'Tutto il team di Schnock', title: 'Buone feste', text: "Grazie per aver condiviso quest'anno alle nostre tavole. Vi auguriamo delle feste meravigliose e vi aspettiamo il 31 dicembre per festeggiare insieme l'arrivo del 2027.", cta: 'Scoprite il menù di Capodanno' },
			annee: { kicker: 'Tutto il team di Schnock', title: 'Buon anno 2027', text: 'Vi auguriamo un anno sereno e felice, e speriamo di ritrovarvi molto presto in rue Guillaume Tell.' },
			book: 'Prenota un tavolo', close: 'Chiudi',
		},
		zh: {
			noel: { kicker: 'Schnock 全体团队', title: '节日快乐', text: '感谢您今年光临我们的餐桌。祝您节日愉快，12 月 31 日期待与您一起迎接 2027 年。', cta: '查看跨年夜菜单' },
			annee: { kicker: 'Schnock 全体团队', title: '2027 新年快乐', text: '祝您新年幸福美满，期待早日在 Guillaume Tell 街与您再见。' },
			book: '预订餐位', close: '关闭',
		},
		ja: {
			noel: { kicker: 'Schnock スタッフ一同', title: '素敵なホリデーを', text: '今年もご来店いただき、ありがとうございました。素敵な年末をお過ごしください。12月31日は、ご一緒に2027年を迎えましょう。', cta: '大晦日のメニューを見る' },
			annee: { kicker: 'Schnock スタッフ一同', title: '2027年 あけましておめでとうございます', text: '皆さまにとって幸せな一年となりますように。ギヨーム・テル通りで、またお会いできるのを楽しみにしております。' },
			book: '席を予約する', close: '閉じる',
		},
	}
	var params = new URLSearchParams(location.search)
	var forced = params.get('fetes')
	// Today's date in Paris, as YYYY-MM-DD
	var today = new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Paris' })
	var season = forced === 'noel' || forced === 'annee' ? forced : today <= '2026-12-31' ? 'noel' : today <= '2027-01-10' ? 'annee' : ''
	if (!season || /\/(mentions-legales|politique|accessibilit|acces|access)/.test(location.pathname)) return
	var key = 'schnock-voeux-' + season + '-2026'
	try {
		if (!forced && localStorage.getItem(key)) return
	} catch (e) {}

	var t = TEXTS[SCHNOCK_LANG] || TEXTS.fr
	var msg = t[season]
	var script = document.currentScript || document.querySelector('script[src*="site.js"]')
	var img = function (name) {
		return new URL('../images/' + name, script.src).href
	}
	// The Réveillon link comes from the menu, so it is right in every language; no link once the page is gone
	var reveillon = season === 'noel' && !/\/reveillon\/?$/.test(location.pathname) && document.querySelector('a[href$="reveillon/"]')

	function build() {
		var box = document.createElement('div')
		box.className = 'schnock-voeux'
		box.innerHTML =
			'<div class="schnock-voeux__card" role="dialog" aria-modal="true" aria-labelledby="schnock-voeux-title" tabindex="-1">' +
			'<button type="button" class="schnock-voeux__close"><span aria-hidden="true">×</span></button>' +
			'<img class="schnock-voeux__flowers" src="' + img('fleurs-or.png') + '" alt="" aria-hidden="true">' +
			'<img class="schnock-voeux__logo" src="' + img('logo-schnock-blanc.png') + '" alt="Schnock">' +
			'<p class="schnock-voeux__kicker"></p>' +
			'<h2 class="schnock-voeux__title" id="schnock-voeux-title"></h2>' +
			'<span class="schnock-voeux__divider" aria-hidden="true"></span>' +
			'<p class="schnock-voeux__text"></p>' +
			'<div class="schnock-voeux__actions"></div>' +
			'</div>'
		var card = box.firstChild
		card.querySelector('.schnock-voeux__close').setAttribute('aria-label', t.close)
		card.querySelector('.schnock-voeux__kicker').textContent = msg.kicker
		card.querySelector('.schnock-voeux__title').textContent = msg.title
		card.querySelector('.schnock-voeux__text').textContent = msg.text
		var actions = card.querySelector('.schnock-voeux__actions')
		if (reveillon) {
			var a = document.createElement('a')
			a.className = 'schnock-voeux__btn schnock-voeux__btn--gold'
			a.href = reveillon.href
			a.textContent = msg.cta
			actions.appendChild(a)
		}
		var book = document.createElement('button')
		book.type = 'button'
		book.className = 'schnock-voeux__btn' + (reveillon ? ' schnock-voeux__btn--link' : ' schnock-voeux__btn--gold')
		book.textContent = t.book
		actions.appendChild(book)

		var lastFocus = document.activeElement
		function close() {
			try {
				localStorage.setItem(key, '1')
			} catch (e) {}
			box.classList.remove('is-open')
			document.removeEventListener('keydown', onKey)
			setTimeout(function () {
				box.remove()
			}, 400)
			if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true })
		}
		function onKey(e) {
			if (e.key === 'Escape') close()
			// Keep keyboard focus inside the card while it is open
			if (e.key === 'Tab') {
				var f = card.querySelectorAll('button, a[href]')
				var first = f[0], last = f[f.length - 1]
				if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus() }
				else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus() }
			}
		}
		box.addEventListener('click', function (e) {
			if (e.target === box) close()
		})
		card.querySelector('.schnock-voeux__close').addEventListener('click', close)
		if (reveillon) actions.firstChild.addEventListener('click', function () {
			try { localStorage.setItem(key, '1') } catch (e) {}
		})
		// Opens the same Zenchef booking window as the site's "Réserver" buttons
		book.addEventListener('click', function () {
			close()
			var opener = document.querySelector('[data-zc-action="open"]')
			if (opener) opener.click()
		})
		document.addEventListener('keydown', onKey)
		document.body.appendChild(box)
		requestAnimationFrame(function () {
			requestAnimationFrame(function () {
				box.classList.add('is-open')
				card.focus({ preventScroll: true })
			})
		})
	}

	// Wait for the cookie banner to be answered: never stack two windows on the visitor
	function cookieBannerOpen() {
		var alert = document.getElementById('tarteaucitronAlertBig')
		var panel = document.getElementById('tarteaucitron')
		var visible = function (el) {
			return el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden'
		}
		return visible(alert) || visible(panel)
	}
	var shown = false
	var waited = 0
	function tryShow() {
		if (shown) return
		// tarteaucitron builds its banner a moment after load: give it up to 8 s to appear
		var notReady = window.tarteaucitron && !document.getElementById('tarteaucitronRoot') && waited < 8000
		if (notReady || cookieBannerOpen()) {
			waited += 500
			return setTimeout(tryShow, 500)
		}
		shown = true
		build()
	}
	setTimeout(tryShow, forced ? 300 : 2500)
})()
