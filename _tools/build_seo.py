#!/usr/bin/env python3
"""SEO build for kipplyapp.com.  python3 _tools/build_seo.py <legal fragments dir>

The English pages in the site root are the source. This script
  1. rewrites each page's <head> (title, description, canonical, hreflang, Open Graph,
     Twitter, preloads, JSON-LD) and adds the EN/RO switch + the Visto Apps footer link,
  2. generates the real Romanian pages in ro/ (index, support, privacy, terms) from the
     English body (text nodes through RO_TEXT), _tools/ro_support_body.html and the
     Romanian legal fragments (visto-apps/tools/legal/adapters/fragments.py),
  3. builds the guides in guides/ from _tools/guides/<slug>.html (body fragments) and their
     translations in /<lang>/guides/ from _tools/guides/<lang>/ + _tools/guides/i18n/<lang>.json
     (KIPPLY_LANGS=ro,de limits the build to some languages, KIPPLY_NO_I18N=1 skips them),
     with the site header and footer cut from the home page, their JSON-LD
     (Article, BreadcrumbList, FAQPage from the visible FAQ, HowTo from the visible
     <ol class="guide-steps" data-howto>) and the guides index,
  4. rewrites sitemap.xml and robots.txt.
Re-run after every edit of an English page or a guide fragment.
"""
import html
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRAG = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else None
BASE = "https://kipplyapp.com"
ASSET_V = "20261221a"
LASTMOD = "2026-12-10"
APP_ID = "6756061280"
STORE = f"https://apps.apple.com/app/id{APP_ID}"
STORE_TRACK = "pt=127986706"
STORE_LINK_RE = re.compile(r'href="https://apps\.apple\.com/app/(?:apple-store/)?id' + APP_ID + r'(?:\?([^"]*))?"')
SCREENS = ["home", "swipe", "smart", "deleted", "cleaner"]
# the one contact address already published on the site
MAIL = re.search(r'mailto:([^"]+)"', (ROOT / "support.html").read_text()).group(1)

PAGES = {
    "index": {
        "path": {"en": "/", "ro": "/ro/"},
        "title": {"en": "Kipply: Phone Cleaner, Delete Duplicate Photos", "ro": "Kipply: Curățare Poze Telefon, Șterge Duplicate"},
        "desc": {
            "en": "Phone cleaner for iPhone: find duplicate and similar photos, shrink big videos, merge duplicate contacts and free up storage, all on your device.",
            "ro": "Kipply curăță telefonul: găsește poze duplicate și similare, micșorează clipurile mari, unește contactele duplicate și eliberează spațiu pe iPhone.",
        },
        "og_desc": {
            "en": "Free up storage on your iPhone. Kipply finds duplicate photos, similar shots and screenshots, compresses big videos and merges duplicate contacts, on your device.",
            "ro": "Eliberează spațiu pe iPhone. Kipply găsește poze duplicate, poze similare și capturi de ecran, comprimă clipurile mari și unește contactele duplicate, pe dispozitiv.",
        },
    },
    "support": {
        "path": {"en": "/support.html", "ro": "/ro/support.html"},
        "title": {"en": "Kipply Help Center: Phone Cleaner Support and FAQ", "ro": "Asistență Kipply: ajutor pentru curățarea pozelor"},
        "desc": {
            "en": "Help for the Kipply phone cleaner: duplicate photos, the Cleaner tab, free limits, subscriptions and the free trial, restore purchases, privacy choices.",
            "ro": "Ajutor pentru Kipply: poze duplicate, fila Curățare, limitele gratuite, abonamente și perioada de probă, restaurarea achizițiilor, confidențialitate.",
        },
        "crumb": {"en": "Support", "ro": "Asistență"},
    },
    "privacy": {
        "path": {"en": "/privacy.html", "ro": "/ro/privacy.html"},
        "title": {"en": "Privacy Policy: Kipply Phone Cleaner", "ro": "Politica de confidențialitate: Kipply"},
        "desc": {
            "en": "Kipply privacy policy: your photos stay on your device, there is no account, and ads and analytics wait for your consent where the law requires it.",
            "ro": "Politica de confidențialitate Kipply: pozele rămân pe dispozitiv, nu există cont, iar reclamele și statisticile așteaptă consimțământul tău, unde legea o cere.",
        },
        "crumb": {"en": "Privacy Policy", "ro": "Politica de confidențialitate"},
    },
    "terms": {
        "path": {"en": "/terms.html", "ro": "/ro/terms.html"},
        "title": {"en": "Terms of Use: Kipply Phone Cleaner", "ro": "Termeni de utilizare: Kipply"},
        "desc": {
            "en": "Kipply terms of use: what the phone cleaner does, the free version, subscriptions and lifetime purchase, ads, and your responsibility when deleting.",
            "ro": "Termenii de utilizare Kipply: ce face aplicația, versiunea gratuită, abonamentele și achiziția pe viață, reclamele și responsabilitatea ta când ștergi.",
        },
        "crumb": {"en": "Terms of Use", "ro": "Termeni de utilizare"},
    },
}
LOCALE = {"en": "en_US", "ro": "ro_RO", "de": "de_DE", "fr": "fr_FR", "es": "es_ES", "it": "it_IT", "pt-BR": "pt_BR",
          "ja": "ja_JP", "ko": "ko_KR", "nl": "nl_NL", "pl": "pl_PL", "tr": "tr_TR"}

OG_ALT = {
    "en": "The Kipply phone cleaner Home tab on an iPhone, beside the words Free up space on your iPhone.",
    "ro": "Ecranul principal Kipply pe un iPhone, lângă textul Eliberează spațiu pe iPhone.",
}
APP_DESC = {
    "en": "Phone cleaner for iPhone and iPad. Finds duplicate and similar photos, screenshots and big videos, turns Live Photos into stills, compresses videos, merges duplicate contacts and keeps private photos in a Face ID vault, all on your device.",
    "ro": "Aplicație de curățare pentru iPhone și iPad. Găsește poze duplicate și similare, capturi de ecran și clipuri mari, transformă Live Photos în poze statice, comprimă clipuri, unește contactele duplicate și păstrează pozele private într-un seif cu Face ID, totul pe dispozitiv.",
}

RO_TEXT = {
    "Skip to content": "Sari la conținut",
    "Features": "Funcții",
    "Privacy": "Confidențialitate",
    "FAQ": "Întrebări",
    "Support": "Asistență",
    "Download": "Descarcă",
    "Download on the App Store": "Descarcă din App Store",
    "See how it works": "Vezi cum funcționează",
    "Photos stay on your device": "Pozele rămân pe telefon",
    "Scanning runs on your iPhone": "Scanarea rulează pe iPhone",
    "No account": "Fără cont",
    "Nothing to sign up for": "Nu te înregistrezi nicăieri",
    "Duplicates": "Duplicate",
    "Videos": "Clipuri video",
    "Screenshots": "Capturi de ecran",
    "Similar": "Similare",
    "How Kipply works": "Cum funcționează Kipply",
    "Five tabs.": "Cinci file.",
    "Swipe": "Glisare",
    "One photo": "O poză",
    "at a time.": "pe rând.",
    "Go through your library one photo at a time. Swipe left to delete, right to keep, or up to skip, and sort the pile newest, oldest or largest first.": "Treci prin galerie poză cu poză. Glisezi la stânga ca să ștergi, la dreapta ca să păstrezi sau în sus ca să sari peste, iar grămada o sortezi după cele mai noi, cele mai vechi sau cele mai mari.",
    "Undo takes back your last swipe": "Anulează ultima glisare",
    "Changed your mind? One tap.": "Te-ai răzgândit? O atingere.",
    "Newest, oldest or largest first": "Cele mai noi, vechi sau mari întâi",
    "Start where the space is.": "Începe de unde e spațiul.",
    "Videos too": "Și clipuri video",
    "Kipply works on photos and videos.": "Kipply lucrează cu poze și clipuri video.",
    "Smart Clean": "Curățare inteligentă",
    "Smart Clean finds": "Curățarea inteligentă găsește",
    "the clutter.": "dezordinea.",
    "Smart Clean scans your whole library on your device and gathers what you can clear. In each group of duplicates or similar shots, Kipply marks one to keep, and you can choose a different one with a tap.": "Curățarea inteligentă scanează toată galeria pe telefon și strânge ce poți șterge. În fiecare grup de duplicate sau poze similare, Kipply marchează una de păstrat, iar tu poți alege alta cu o atingere.",
    "Duplicates and similar photos": "Duplicate și poze similare",
    "Exact copies, and shots that look alike.": "Copii exacte și poze care seamănă între ele.",
    "Similar videos, and all your videos in one place": "Clipuri video similare și toate clipurile într-un singur loc",
    "Similar screenshots, and all your screenshots in one place": "Capturi de ecran similare și toate capturile într-un singur loc",
    "Deleted tab": "Fila Șterse",
    "You decide": "Tu decizi",
    "what goes.": "ce pleacă.",
    "Restore with one tap": "Restaurezi dintr-o atingere",
    "Or swipe right on an item to bring it back.": "Sau glisezi la dreapta pe un element ca să-l readuci.",
    "Delete all, or just a selection": "Ștergi tot sau doar o selecție",
    "Nothing goes until you confirm": "Nimic nu pleacă până nu confirmi",
    "iOS asks before anything is removed.": "iOS cere acordul înainte să elimine ceva.",
    "Memories": "Amintiri",
    "worth keeping.": "care merită păstrate.",
    "On This Date": "În această zi",
    "Photos from this day in past years.": "Poze din această zi, din anii trecuți.",
    "Month by month": "Lună de lună",
    "Browse your library and clear what you no longer need.": "Răsfoiești galeria și ștergi ce nu mai ai nevoie.",
    "Memory of the Day": "Amintirea zilei",
    "Statistics and streak": "Statistici și serie",
    "Cleaning that feels": "O curățenie care se simte",
    "like a game.": "ca un joc.",
    "Daily streak": "Serie zilnică",
    "Keep it going one session at a time.": "Ține-o vie, o sesiune pe rând.",
    "This week, this month, all time": "Săptămâna aceasta, luna aceasta, de la început",
    "What you have freed, reviewed, kept and deleted.": "Ce ai eliberat, verificat, păstrat și șters.",
    "Private by design": "Confidențială prin construcție",
    "Your photos never": "Pozele tale nu",
    "leave your device.": "părăsesc telefonul.",
    "Read the Privacy Policy": "Citește Politica de confidențialitate",
    "On-device scanning": "Scanare pe dispozitiv",
    "Duplicates, similar shots and screenshots are found on your iPhone.": "Duplicatele, pozele similare și capturile de ecran sunt găsite pe iPhone.",
    "No account, no sign-in": "Fără cont, fără autentificare",
    "We never ask for your name or email address.": "Nu îți cerem niciodată numele sau adresa de email.",
    "Consent first": "Mai întâi consimțământul",
    "Where the law requires it, ads and analytics wait for your answer.": "Unde legea o cere, reclamele și statisticile așteaptă răspunsul tău.",
    "Questions,": "Întrebări,",
    "answered.": "cu răspunsuri.",
    "Is Kipply free?": "Este Kipply gratuită?",
    "Do my photos leave my device?": "Pozele mele părăsesc telefonul?",
    "No. Scanning, comparing and deleting all happen on your iPhone or iPad. Kipply has no account, and we have no access to your photos or videos.": "Nu. Scanarea, compararea și ștergerea se fac pe iPhone sau iPad. Kipply nu are cont, iar noi nu avem acces la pozele sau clipurile tale.",
    "What happens when I delete something?": "Ce se întâmplă când șterg ceva?",
    "After that they are gone for good, so back up anything you want to keep first.": "După aceea dispar definitiv, așa că salvează mai întâi ce vrei să păstrezi.",
    "Does Kipply clean caches, app data or system storage?": "Curăță Kipply memoria cache, datele aplicațiilor sau spațiul de sistem?",
    "No. iOS does not let any app clear caches, other apps' data or system storage. Kipply works on your Photos library and, if you allow it, your contacts.": "Nu. iOS nu permite niciunei aplicații să șteargă memoria cache, datele altor aplicații sau spațiul de sistem. Kipply lucrează cu biblioteca Poze și, dacă îi permiți, cu contactele tale.",
    "Phone cleaner for iPhone and iPad: duplicate photos, big videos and clutter, cleaned up on your device.": "Curățare pentru iPhone și iPad: poze duplicate, clipuri mari și dezordine, curățate direct pe dispozitiv.",
    "Which devices does Kipply support?": "Ce dispozitive suportă Kipply?",
    "Does Kipply work offline?": "Merge Kipply fără internet?",
    "More answers in the Help Center": "Mai multe răspunsuri în Centrul de ajutor",
    "Free to download": "Descărcare gratuită",
    "Get your": "Recapătă-ți",
    "space back.": "spațiul.",
    "Photo and video cleaner for iPhone and iPad. Swipe to delete, on your device.": "Curățare poze și video pentru iPhone și iPad. Glisezi ca să ștergi, direct pe dispozitiv.",
    "App Store": "App Store",
    "Legal": "Informații juridice",
    "Privacy Policy": "Politica de confidențialitate",
    "Terms of Service": "Termeni de utilizare",
    "Help Center": "Centrul de ajutor",
    "More apps by Visto Apps": "Mai multe aplicații Visto Apps",
    "&copy; 2026 Visto Apps, the brand of Darius Cirjan": "&copy; 2026 Visto Apps, brandul lui Darius Cirjan",
    "Made by": "Creat de",
    "Kipply home": "Kipply, pagina principală",
    "Primary": "Principal",
    "Open menu": "Deschide meniul",
    "Kipply": "Kipply",
    "Visto Apps": "Visto Apps",
    "Contents": "Cuprins",
    "Phone cleaner for iPhone and iPad": "Curățare telefon pentru iPhone și iPad",
    "Free up space": "Eliberează spațiu",
    "on your iPhone.": "pe iPhone.",
    "Kipply finds duplicates, similar photos, screenshots and videos in one scan. Its Cleaner tools turn Live Photos into stills, compress videos, merge duplicate contacts and lock private photos in a vault. Everything runs on your device.": "Kipply găsește duplicate, poze similare, capturi de ecran și clipuri video dintr-o singură scanare. Instrumentele din fila Curățare transformă Live Photos în poze statice, comprimă videoclipurile, unesc contactele duplicate și încuie pozele private într-un seif. Totul rulează pe dispozitiv.",
    "With ads in the free version": "Cu reclame în versiunea gratuită",
    "One lighter iPhone.": "Un iPhone mai ușor.",
    "Home, Swipe, Smart, Cleaner and Deleted: Smart finds the clutter, Cleaner holds the tools, Swipe lets you review by hand, and Deleted waits for your OK.": "Acasă, Glisare, Smart, Curățare și Șterse: Smart găsește dezordinea, Curățare are instrumentele, Glisare te lasă să verifici manual, iar Șterse așteaptă acordul tău.",
    "Everything you remove in Kipply waits in the Deleted tab until you decide to restore it or delete it for good. Once you confirm, it moves to Recently Deleted in the Photos app, where iOS keeps it for 30 days.": "Tot ce elimini în Kipply așteaptă în fila Șterse până decizi să restaurezi sau să ștergi definitiv. După ce confirmi, ajunge în Șterse recent din aplicația Poze, unde iOS îl păstrează 30 de zile.",
    "On Home": "Pe ecranul Acasă",
    "Below your storage, Home brings back a Memory of the Day, shows the photos you took on this date in past years and lets you browse your library month by month.": "Sub spațiul de stocare, ecranul Acasă îți aduce Amintirea zilei, îți arată pozele făcute în această zi în anii trecuți și te lasă să răsfoiești galeria lună de lună.",
    "One older photo, every day.": "O poză mai veche, în fiecare zi.",
    "Kipply showing an On This Date card and photos grouped by month.": "Kipply cu un card În această zi și poze grupate pe luni.",
    "The Cleaner tab": "Fila Curățare",
    "Also in Kipply": "Tot în Kipply",
    "The Cleaner tab in Kipply: a Storage card with the phone's capacity and free space, and the Live Photos, Compress Videos, Duplicate Contacts and Private Vault tools.": "Fila Curățare din Kipply: cardul Stocare cu capacitatea telefonului și spațiul liber, plus instrumentele Live Photos, Comprimă videoclipurile, Contacte duplicate și Seif privat.",
    "Library Insights": "Analiza bibliotecii",
    "In Settings, counts your blurry photos, screenshots, Live Photos and photos without people, and takes you straight into a swipe session for any of them.": "Din Setări, numără pozele neclare, capturile de ecran, Live Photos și pozele fără oameni și te duce direct într-o sesiune de glisare pentru oricare dintre ele.",
    "Siri and Control Center": "Siri și Centrul de control",
    "Ask Siri to clean your photos or scan your library, or add the Free Up Space control to Control Center.": "Cere-i lui Siri să-ți curețe pozele sau să-ți scaneze biblioteca, ori adaugă controlul Eliberează spațiu în Centrul de control.",
    "Earn XP as you review your photos, level up and keep your daily streak going. Statistics show what you have freed, reviewed, kept and deleted.": "Primești XP pe măsură ce îți verifici pozele, urci în niveluri și îți ții seria zilnică. Statisticile arată ce ai eliberat, verificat, păstrat și șters.",
    "Levels and XP": "Niveluri și XP",
    "Every session counts toward the next level.": "Fiecare sesiune te apropie de nivelul următor.",
    "Your daily streak, your level and what you have reviewed, as Kipply tracks them.": "Seria zilnică, nivelul și ce ai revizuit, așa cum le urmărește Kipply.",
    "Cleaner tab": "Fila Curățare",
    "Four tools.": "Patru instrumente.",
    "One tab.": "O singură filă.",
    "Next to a Storage card with your capacity and free space, the Cleaner tab holds the tools for the clutter a scan cannot clear on its own.": "Lângă cardul Stocare, cu capacitatea și spațiul liber, fila Curățare are instrumentele pentru dezordinea pe care o scanare nu o rezolvă singură.",
    "Live Photos": "Live Photos",
    "Turns the Live Photos you pick into stills and shows how much each one saves. The stills keep their date, place, favorite and albums.": "Transformă în poze statice Live Photos alese de tine și îți arată cât economisește fiecare. Pozele statice își păstrează data, locul, marcajul de favorită și albumele.",
    "Compress Videos": "Comprimă videoclipurile",
    "Makes a smaller High Efficiency copy of a big video and keeps its date, place and albums. The original waits in the Deleted tab.": "Face o copie mai mică, în format Eficiență înaltă, a unui clip mare și îi păstrează data, locul și albumele. Originalul așteaptă în fila Șterse.",
    "Duplicate Contacts": "Contacte duplicate",
    "Merges cards for the same person into one and keeps every number and email, with Undo last merge. Matches under different names are listed for you to review.": "Unește fișele aceleiași persoane într-una singură și păstrează toate numerele și adresele de email, cu Anulează ultima comasare. Potrivirile cu nume diferite sunt listate ca să le verifici tu.",
    "Private Vault": "Seif privat",
    "Keeps photos and videos inside Kipply, apart from your library, locked with Face ID or Touch ID and a PIN of its own if you set one.": "Păstrează poze și clipuri video în Kipply, separat de bibliotecă, încuiate cu Face ID sau Touch ID și cu un PIN propriu, dacă setezi unul.",
    "Kipply analyzes your photos on your device. Your photos, videos and contacts never leave it, and there is no account to create. Where the law requires consent, ads and analytics wait for your answer.": "Kipply îți analizează pozele pe dispozitiv. Pozele, clipurile video și contactele tale nu îl părăsesc și nu trebuie să îți faci niciun cont. Unde legea cere consimțământ, reclamele și statisticile așteaptă răspunsul tău.",
    "Kipply is free to download and use, with ads and a free allowance on some features. Upgrading in the app, with a subscription or a one-time purchase, unlocks everything and removes the ads.": "Kipply se descarcă și se folosește gratuit, cu reclame și cu o cotă gratuită pentru unele funcții. Varianta completă, cumpărată în aplicație printr-un abonament sau printr-o achiziție unică, deblochează tot și elimină reclamele.",
    "Prices for your region are shown in the app before you buy. If your Apple Account is eligible for a free trial, its length is shown there too.": "Prețurile pentru regiunea ta apar în aplicație înainte să cumperi. Dacă contul tău Apple este eligibil pentru o perioadă de probă gratuită, durata ei apare tot acolo.",
    "Items you delete in Kipply wait in the Deleted tab, still in your Photos library, until you confirm. When you confirm, iOS asks for your permission and moves them to the Recently Deleted album in the Photos app, where Apple keeps them for 30 days.": "Elementele șterse în Kipply așteaptă în fila Șterse, încă în biblioteca Poze, până confirmi. Când confirmi, iOS îți cere acordul și le mută în albumul Șterse recent din aplicația Poze, unde Apple le păstrează 30 de zile.",
    "Kipply requires iOS 18 or later and works on iPhone and iPad.": "Kipply necesită iOS 18 sau o versiune ulterioară și funcționează pe iPhone și iPad.",
    "Yes, for photos and videos stored on your device. Swiping, scanning and deleting work without an internet connection. You need a connection to load photos stored only in iCloud, to buy or restore a purchase, and for ads to load.": "Da, pentru pozele și clipurile stocate pe dispozitiv. Glisarea, scanarea și ștergerea merg fără conexiune la internet. Ai nevoie de conexiune ca să încarci pozele stocate doar în iCloud, ca să cumperi sau să restaurezi o achiziție și ca să se încarce reclamele.",
    "How do I cancel my subscription?": "Cum îmi anulez abonamentul?",
    "Subscriptions are managed by Apple. Open the Settings app, tap your name, then Subscriptions, then Kipply. If you cancel, your subscription stays active until the end of the period you have already paid for. Deleting the app does not cancel a subscription.": "Abonamentele sunt gestionate de Apple. Deschide aplicația Configurări, atinge numele tău, apoi Abonamente, apoi Kipply. Dacă anulezi, abonamentul rămâne activ până la sfârșitul perioadei deja plătite. Ștergerea aplicației nu anulează abonamentul.",
    "Start with a scan of your library. Your photos stay on your device the whole time.": "Începe cu o scanare a galeriei. Pozele tale rămân tot timpul pe telefon.",
    "Requires iOS 18 or later. iPhone and iPad.": "Necesită iOS 18 sau o versiune ulterioară. iPhone și iPad.",
    "Guides": "Ghiduri",
    "The Kipply phone cleaner Home tab on an iPhone: a day streak and level card, how much storage you can free up with links to duplicates, videos and screenshots, a Clean Now button, and a Memory of the Day.": "Fila Acasă din Kipply pe un iPhone: cardul cu seria zilnică și nivelul, cât spațiu poți elibera, cu legături spre duplicate, clipuri video și capturi de ecran, butonul Curăță acum și Amintirea zilei.",
    "The Swipe tab in Kipply: a photo card being dragged to the left with a Delete label, and Delete, Skip and Keep buttons below it.": "Fila Glisare din Kipply: o poză trasă spre stânga cu eticheta Șterge, și butoanele Șterge, Omite și Păstrează dedesubt.",
    "Smart Clean in Kipply showing groups of similar photos, with one photo in each group marked Best and the others selected for deletion.": "Curățarea inteligentă din Kipply cu grupuri de poze similare: o poză din fiecare grup e marcată Recomandat, iar celelalte sunt selectate pentru ștergere.",
    "The Deleted tab in Kipply with three items selected and Restore 3 and Delete 3 buttons at the bottom.": "Fila Șterse din Kipply cu trei elemente selectate și butoanele Restaurează 3 și Șterge 3 în partea de jos.",
    "Kipply's streak card: a 1 day streak, Level 2 with 160 XP, and a progress bar reading 40 XP to Level 3.": "Cardul cu seria din Kipply: o serie de 1 zi, nivelul 2 cu 160 XP și o bară de progres cu 40 XP până la nivelul 3.",
    "Kipply's Statistics: 35 photos reviewed, 30 deleted and 5 kept.": "Statisticile Kipply: 35 de poze revizuite, 30 șterse și 5 păstrate.",
}


def esc(s):
    return html.escape(s, quote=True)


def lang_url(page, lang):
    return BASE + PAGES[page]["path"][lang]


def faq_from_html(doc):
    """FAQPage built only from the visible <details> FAQ of the page."""
    items = []
    for m in re.finditer(r'<details class="glass faq">\s*<summary>(.*?)</summary>\s*<div class="faq-body">(.*?)</div>\s*</details>', doc, re.S):
        q = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        a = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2)))).strip()
        items.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
    return {"@type": "FAQPage", "mainEntity": items}


def head_for(page, lang, body_html):
    p = PAGES[page]
    other = "ro" if lang == "en" else "en"
    url = lang_url(page, lang)
    title = p["title"][lang]
    desc = p["desc"][lang]
    og_desc = p.get("og_desc", p["desc"])[lang]
    assert len(title) <= 60, (page, lang, title, len(title))
    assert 120 <= len(desc) <= 160, (page, lang, len(desc))
    pre = []
    if page == "index":
        pre.append('<link rel="preload" as="image" href="/img/screens/home-720.webp" imagesrcset="/img/screens/home-360.webp 360w, /img/screens/home-540.webp 540w, /img/screens/home-720.webp 720w" imagesizes="(min-width: 900px) 340px, 70vw" fetchpriority="high">')
    pre.append('<link rel="preload" href="/assets/fonts/instrument-serif.woff2" as="font" type="font/woff2" crossorigin>')
    pre.append('<link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>')

    org = {"@type": "Organization", "@id": "https://vistoapps.com/#org", "name": "Visto Apps", "url": "https://vistoapps.com",
           "email": MAIL, "founder": {"@type": "Person", "name": "Darius Cirjan"}}
    site = {"@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": "Kipply",
            "publisher": {"@id": "https://vistoapps.com/#org"}, "inLanguage": ["en", "ro"]}
    graph = []
    if page == "index":
        # No aggregateRating: the App Store lookup returns a single rating, not representative.
        graph.append({
            "@type": "MobileApplication", "@id": BASE + "/#app", "name": "Kipply",
            "alternateName": "Kipply: Phone Cleaner",
            "description": APP_DESC[lang], "operatingSystem": "iOS 18.0 or later",
            "applicationCategory": "UtilitiesApplication", "url": url,
            "image": BASE + "/img/icon.webp",
            "screenshot": [f"{BASE}/img/screens/{s}-720.webp" for s in SCREENS],
            "installUrl": STORE, "downloadUrl": STORE,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "inLanguage": lang,
            "author": {"@id": "https://vistoapps.com/#org"}, "publisher": {"@id": "https://vistoapps.com/#org"},
        })
        graph += [org, site, faq_from_html(body_html)]
    else:
        home = BASE + PAGES["index"]["path"][lang]
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Kipply", "item": home},
            {"@type": "ListItem", "position": 2, "name": p["crumb"][lang], "item": url}]})
        graph.append({"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "inLanguage": lang,
                      "isPartOf": {"@id": BASE + "/#site"}, "publisher": {"@id": "https://vistoapps.com/#org"}})
        graph += [org, site]
    alternates = [("en", lang_url(page, "en")), ("ro", lang_url(page, "ro")), ("x-default", lang_url(page, "en"))]
    return render_head(title, desc, og_desc, url, alternates, lang, OG_ALT[lang], pre, graph)


def render_head(title, desc, og_desc, url, alternates, lang, og_alt, pre, graph, og_type="website"):
    """The one <head> template of the site, for the home, legal, support and guide pages."""
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1).replace("</", "<\\/")
    pre_html = "\n    ".join(pre)
    alt_html = "\n    ".join(f'<link rel="alternate" hreflang="{h}" href="{u}">' for h, u in alternates)
    locales = [f'<meta property="og:locale" content="{LOCALE[lang]}">']
    locales += [f'<meta property="og:locale:alternate" content="{LOCALE[h]}">' for h, _ in alternates if h in LOCALE and h != lang]
    locale_html = "\n    ".join(locales)

    return f"""<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
    <meta name="apple-itunes-app" content="app-id={APP_ID}">
    <title>{esc(title)}</title>
    <meta name="description" content="{esc(desc)}">
    <meta name="color-scheme" content="dark">
    <meta name="theme-color" content="#153464" data-scrolled="#050b1c">
    <link rel="canonical" href="{url}">
    {alt_html}

    <!-- Social -->
    <meta property="og:type" content="{og_type}">
    <meta property="og:site_name" content="Kipply">
    <meta property="og:url" content="{url}">
    <meta property="og:title" content="{esc(title)}">
    <meta property="og:description" content="{esc(og_desc)}">
    <meta property="og:image" content="{BASE}/og-image.png">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:image:alt" content="{esc(og_alt)}">
    {locale_html}
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{esc(title)}">
    <meta name="twitter:description" content="{esc(og_desc)}">
    <meta name="twitter:image" content="{BASE}/og-image.png">

    <!-- Icons -->
    <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
    <link rel="apple-touch-icon" href="/apple-touch-icon.png">

    <!-- Same-origin only: self-hosted fonts, no third-party scripts. -->
    {pre_html}
    <link rel="stylesheet" href="/styles.css?v={ASSET_V}">
    <script>document.documentElement.classList.add('js');</script>

    <script type="application/ld+json">
{ld}
    </script>
</head>"""


def switch_link(page, lang):
    other = "ro" if lang == "en" else "en"
    label = {"ro": ("RO", "Română (RO)"), "en": ("EN", "English (EN)")}[other]
    return (f'<a class="lang-switch" href="{PAGES[page]["path"][other]}" hreflang="{other}" lang="{other}" '
            f'aria-label="{label[1]}">{label[0]}</a>')


def track_store_links(doc, page, lang):
    """App Store Connect campaign links: <page>-<lang>-<placement>, rewritten on every build (idempotent).
    Placements: nav (header Download), hero / cta (the two buttons on the home page, cta alone elsewhere),
    foot (footer list), review (support page). Structured data and llms.txt keep the plain STORE."""
    ctas = []

    def one(m):
        tag_start = doc.rfind("<", 0, m.start())
        tag = doc[tag_start:m.start()]
        extra = [q for q in re.split(r"&(?:amp;)?", m.group(1) or "") if q.startswith("action=")]
        if "btn-solid" in tag:
            place = "nav"
        elif "btn-cta" in tag:
            ctas.append(1)
            place = "hero" if page == "home" and len(ctas) == 1 else "cta"
        elif extra:
            place = "review"
        else:
            place = "foot"
        ct = f"{page}-{lang}-{place}" if page != "404" else f"404-{place}"
        assert len(ct) <= 40 and re.fullmatch(r"[a-z0-9-]+", ct), ct
        query = "&amp;".join(dict.fromkeys(extra[:1] + [STORE_TRACK, f"ct={ct}", "mt=8"]))
        return f'href="https://apps.apple.com/app/apple-store/id{APP_ID}?{query}"'

    return STORE_LINK_RE.sub(one, doc)


def patch_en_body(doc, page):
    """Idempotent English body edits: switch link, toggle labels, footer link, keyword copy."""
    if 'class="lang-switch"' not in doc:
        doc = doc.replace('<div class="nav-actions">', '<div class="nav-actions">\n                    ' + switch_link(page, "en"), 1)
    if "data-label-open" not in doc:
        doc = doc.replace('aria-controls="navmenu">', 'aria-controls="navmenu" data-label-open="Open menu" data-label-close="Close menu">', 1)
    if "vistoapps.com/apps.html" not in doc:
        anchor = f'<li><a href="mailto:{MAIL}">{MAIL}</a></li>'
        doc = doc.replace(anchor, anchor + '\n                        <li><a href="https://vistoapps.com/apps.html">More apps by Visto Apps</a></li>', 1)
    doc = doc.replace("Photo and video cleaner for iPhone and iPad\n                    </p>", "Phone cleaner for photos and videos on iPhone and iPad\n                    </p>")
    doc = doc.replace('alt="The Kipply Home tab on an iPhone:', 'alt="The Kipply phone cleaner Home tab on an iPhone:')
    doc = doc.replace("<p>Photo and video cleaner for iPhone and iPad. Swipe to delete, on your device.</p>", f"<p>{FOOTER_BLURB}</p>")
    doc = doc.replace("No. Kipply works only on the photos and videos in your Photos library.", "No. iOS does not let any app clear caches, other apps' data or system storage. Kipply works on your Photos library and, if you allow it, your contacts.")
    # Guides: English only, so a link in the header menu and the footer of the English pages
    if 'href="/guides/">Guides</a>' not in doc:
        doc = re.sub(r'(<li><a href="[^"]*#faq">FAQ</a></li>)', r'\1\n                        <li><a href="/guides/">Guides</a></li>', doc)
    return doc


FOOTER_BLURB = "Phone cleaner for iPhone and iPad: duplicate photos, big videos and clutter, cleaned up on your device."


def strip_guides(doc):
    """The guides exist in English only: the Romanian pages carry no link to them."""
    doc = re.sub(r'\n\s*<li><a href="/guides/[^"]*">[^<]*</a></li>', "", doc)
    return re.sub(r"<!--guides:start-->.*?<!--guides:end-->\n\s*", "", doc, flags=re.S)


def translate_body(doc):
    """Translate text nodes and alt/aria-label values with RO_TEXT; report leftovers."""
    missing = []

    def tr_text(m):
        raw = m.group(1)
        s = raw.strip()
        if not s or not re.search(r"[A-Za-z]", s) or "@" in s or s in ("RO", "EN"):
            return m.group(0)
        if s in RO_TEXT:
            return ">" + raw.replace(s, RO_TEXT[s]) + "<"
        missing.append(s)
        return m.group(0)

    def tr_attr(m):
        name, val = m.group(1), m.group(2)
        if val in RO_TEXT:
            return f'{name}="{RO_TEXT[val]}"'
        if name == "alt" and re.search(r"[A-Za-z]{3}", val):
            missing.append(val)
        return m.group(0)

    b0 = doc.index("<body>")
    body = re.sub(r">([^<>]+)<", tr_text, doc[b0:])
    body = re.sub(r'\b(alt|aria-label)="([^"]*)"', tr_attr, body)
    return doc[:b0] + body, missing


def ro_paths(doc):
    """RO pages live in /ro/: make asset URLs root-absolute, use RO toggle labels."""
    def fix(m):
        attr, val = m.group(1), m.group(2)
        val = re.sub(r"(^|(?<=, ))img/", "/img/", val)
        if re.match(r"(styles\.css|script\.js|favicon|apple-touch)", val):
            val = "/" + val
        return f'{attr}="{val}"'
    doc = re.sub(r'\b(src|srcset|imagesrcset|href)="([^"]*)"', fix, doc)
    return doc.replace('data-label-open="Open menu" data-label-close="Close menu"', 'data-label-open="Deschide meniul" data-label-close="Închide meniul"')


def build_page(page):
    src_path = ROOT / f"{page}.html"
    en = patch_en_body(src_path.read_text(), page)
    if page == "index":
        en = re.sub(r"<!--guides:start-->.*?<!--guides:end-->\n\s*", "", en, flags=re.S)
        anchor = "<!-- ======================= FAQ ======================= -->"
        en = en.replace(anchor, home_guides_section() + "\n\n        " + anchor, 1)
    m = re.search(r"<head>.*?</head>", en, re.S)
    en = en[:m.start()] + head_for(page, "en", en[m.end():]) + en[m.end():]
    en = re.sub(r'(<script src=")/?script\.js[^"]*"', rf'\1/script.js?v={ASSET_V}"', en)
    src_path.write_text(track_store_links(en, "home" if page == "index" else page, "en"))

    ro_guides = page == "index" and has_guide(next(iter(GUIDES)), "ro")
    if ro_guides:
        # the Romanian guides block goes in after translation; the menu links point at /ro/guides/
        ro = re.sub(r"<!--guides:start-->.*?<!--guides:end-->", "@@GUIDES@@", en, flags=re.S)
        ro = ro.replace('<a href="/guides/">', '<a href="/ro/guides/">').replace('<html lang="en">', '<html lang="ro">')
    elif "ro" in I18N:
        ro = en.replace('<a href="/guides/">', '<a href="/ro/guides/">').replace('<html lang="en">', '<html lang="ro">')
    else:
        ro = strip_guides(en).replace('<html lang="en">', '<html lang="ro">')
    region = None
    if page == "support":
        a = ro.index("<h1>Support &amp; Help Center</h1>")
        b = ro.index("        </div>\n        </div>\n    </main>")
        region = (a, b, (ROOT / "_tools" / "ro_support_body.html").read_text().replace("@@MAIL@@", MAIL))
    elif page in ("privacy", "terms"):
        a = ro.index("<!--legal:start-->")
        b = ro.index("<!--legal:end-->") + len("<!--legal:end-->")
        region = (a, b, (FRAG / f"{page}.ro.html").read_text().strip())
    if region:
        ro = ro[:region[0]] + "@@REGION@@" + ro[region[1]:]
    ro, missing = translate_body(ro)
    if region:
        ro = ro.replace("@@REGION@@", region[2])
    if ro_guides:
        ro = ro.replace("@@GUIDES@@", home_guides_section("ro"))
    ro = re.sub(r'<a class="lang-switch"[^>]*>[^<]*</a>', switch_link(page, "ro"), ro, 1)
    ro = ro_paths(ro)
    m = re.search(r"<head>.*?</head>", ro, re.S)
    ro = ro[:m.start()] + head_for(page, "ro", ro[m.end():]) + ro[m.end():]
    ro = ro.replace('<a class="skip-link" href="#main">Skip to content</a>', '<a class="skip-link" href="#main">Sari la conținut</a>')
    ro = track_store_links(ro, "home" if page == "index" else page, "ro")
    (ROOT / "ro").mkdir(exist_ok=True)
    (ROOT / "ro" / ("index.html" if page == "index" else f"{page}.html")).write_text(ro)
    return missing


# ---------- guides (English source, translations in _tools/guides/i18n) ----------
GUIDES_LASTMOD = "2026-12-09"
GUIDES_INDEX = {
    "title": "iPhone Cleaning Guides: Storage, Photos, Contacts",
    "desc": "Step by step guides to free up iPhone storage: delete duplicate photos, compress videos, merge contacts, hide photos and turn Live Photos into stills.",
    "h1": "iPhone cleaning guides",
    "lede": "Plain, step by step answers to the storage and clutter problems people search for most. Each guide starts with what iOS can already do for free, then shows the faster way with Kipply when there is one.",
}
# order = order on the guides index and the home page
GUIDES = {
    "iphone-storage-full": {
        "title": "iPhone Storage Full? What to Do, Step by Step",
        "desc": "Why your iPhone says storage is full, what System Data is, why buying iCloud space does not fix it, and how to get space back, even after an update.",
        "h1": "iPhone storage full: what to do",
        "card": "What fills an iPhone, what System Data is, and why more iCloud space does not free the phone.",
    },
    "delete-duplicate-photos-iphone": {
        "title": "How to Delete Duplicate Photos on iPhone",
        "desc": "Use the free Duplicates album in Photos to merge exact copies, then clear the similar shots, blurry photos and old screenshots it leaves behind.",
        "h1": "How to delete duplicate photos on iPhone",
        "card": "The free Duplicates album in Photos, and what to do about near copies it does not catch.",
    },
    "free-up-space-iphone": {
        "title": "How to Free Up Space on iPhone (and for an Update)",
        "desc": "A practical order for freeing space on iPhone: photos and videos first, then messages, apps and downloads, plus what to do when an update will not fit.",
        "h1": "How to free up space on iPhone",
        "card": "A practical order of attack, plus what to do when an iOS update needs more room.",
    },
    "compress-video-iphone": {
        "title": "How to Compress a Video on iPhone (and for Email)",
        "desc": "Make a video smaller on iPhone without losing the moment: trim it, record smaller next time, compress it, and send big files by email with Mail Drop.",
        "h1": "How to compress a video on iPhone",
        "card": "Shrink big clips you want to keep, and send large videos by email without a size error.",
    },
    "merge-duplicate-contacts-iphone": {
        "title": "Merge Duplicate Contacts on iPhone (Not Showing?)",
        "desc": "Merge duplicate contacts on iPhone with the built-in Duplicates option, and what to do when it does not show up or misses cards with different names.",
        "h1": "How to merge duplicate contacts on iPhone",
        "card": "The built-in merge in Contacts, and why some duplicates never show up there.",
    },
    "hide-photos-iphone": {
        "title": "How to Hide Photos on iPhone (Hidden Album vs Vault)",
        "desc": "Hide photos on iPhone with the Hidden album and Face ID, what it does not protect against, and when a separate vault with its own PIN makes sense.",
        "h1": "How to hide photos on iPhone",
        "card": "The Hidden album, how it is locked, and when a separate vault with its own PIN is the better fit.",
    },
    "live-photo-to-still": {
        "title": "How to Turn a Live Photo Into a Still Photo",
        "desc": "Turn a Live Photo into a normal still on iPhone, why switching Live off does not save space, and how to convert many Live Photos at once to free storage.",
        "h1": "How to turn a Live Photo into a still photo",
        "card": "Switch Live off for one photo, or convert many at once to actually get the space back.",
    },
}
ORG = {"@type": "Organization", "@id": "https://vistoapps.com/#org", "name": "Visto Apps", "url": "https://vistoapps.com"}
STORE_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.71 19.5C17.88 20.74 17 21.95 15.66 21.97C14.32 22 13.89 21.18 12.37 21.18C10.84 21.18 10.37 21.95 9.09997 22C7.78997 22.05 6.79997 20.68 5.95997 19.47C4.24997 17 2.93997 12.45 4.69997 9.39C5.56997 7.87 7.12997 6.91 8.81997 6.88C10.1 6.86 11.32 7.75 12.11 7.75C12.89 7.75 14.37 6.68 15.92 6.84C16.57 6.87 18.39 7.1 19.56 8.82C19.47 8.88 17.39 10.1 17.41 12.63C17.44 15.65 20.06 16.66 20.09 16.67C20.06 16.74 19.67 18.11 18.71 19.5ZM13 3.5C13.73 2.67 14.94 2.04 15.94 2C16.07 3.17 15.6 4.35 14.9 5.19C14.21 6.04 13.07 6.7 11.95 6.61C11.8 5.46 12.36 4.26 13 3.5Z"/></svg>'
ARROW = '<span class="btn-arrow" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg></span>'


# ---------- guide translations ----------
# _tools/guides/i18n/<lang>.json holds a language's guide metadata (slug, title, desc, h1,
# card per English slug), its guides index, the template strings ("ui") and the header and
# footer labels ("chrome"); _tools/guides/<lang>/<english-slug>.html holds the body.
# A guide missing from a language is simply not built there; hreflang, the language
# switcher and the sitemap only list the translations that exist.
LANG_ORDER = ["en", "ro", "de", "fr", "es", "it", "pt-BR", "ja", "ko", "nl", "pl", "tr"]
LANG_NAME = {"en": "English", "ro": "Română", "de": "Deutsch", "fr": "Français", "es": "Español", "it": "Italiano",
             "pt-BR": "Português (Brasil)", "ja": "日本語", "ko": "한국어", "nl": "Nederlands", "pl": "Polski", "tr": "Türkçe"}
CJK = ("ja", "ko")
EN_UI = {
    "skip": "Skip to content",
    "updated": "Updated",
    "date": "December 9, 2026",
    "cta_h2": "Get your <em>space back.</em>",
    "cta_lede": "Kipply is a phone cleaner for iPhone and iPad. Free to download, and your photos are checked on your device.",
    "download": "Download on the App Store",
    "more_guides": "More guides",
    "read_guide": "Read the guide",
    "crumb_guides": "Guides",
    "crumb_aria": "Breadcrumb",
    "langs_label": "Also in",
    "langs_aria": "Languages",
    "og_alt": "The Kipply phone cleaner app on an iPhone.",
}


def load_i18n():
    out = {}
    d = ROOT / "_tools" / "guides" / "i18n"
    only = os.environ.get("KIPPLY_LANGS", "").split(",") if os.environ.get("KIPPLY_LANGS") else None
    for lang in LANG_ORDER[1:]:
        if only and lang not in only:
            continue
        f = d / f"{lang}.json"
        if f.exists():
            out[lang] = json.loads(f.read_text())
    return out


I18N = {}


def lang_dir(lang):
    return "" if lang == "en" else "/" + lang.lower()


def gslug(slug, lang):
    return slug if lang == "en" else I18N[lang]["guides"][slug]["slug"]


def has_guide(slug, lang):
    if lang == "en":
        return True
    return slug in I18N.get(lang, {}).get("guides", {}) and (ROOT / "_tools" / "guides" / lang / f"{slug}.html").exists()


def guide_langs(slug=None):
    """Languages that have this guide (or, with no slug, a guides index)."""
    return [l for l in LANG_ORDER if (l == "en" or l in I18N) and (slug is None and (l == "en" or any(has_guide(s, l) for s in GUIDES)) or slug is not None and has_guide(slug, l))]


def guide_path(slug=None, lang="en"):
    return f"{lang_dir(lang)}/guides/" + (f"{gslug(slug, lang)}/" if slug else "")


def guide_url(slug=None, lang="en"):
    return BASE + guide_path(slug, lang)


def gmeta(slug, lang):
    return GUIDES[slug] if lang == "en" else I18N[lang]["guides"][slug]


def ui(lang):
    return EN_UI if lang == "en" else {**EN_UI, **I18N[lang]["ui"]}


def home_path(lang):
    """The Kipply home a guide's crumbs and brand point to: RO has its own, the rest use English."""
    return "/ro/" if lang == "ro" else "/"


def localize_chrome(block, lang):
    """Translate the header/footer text nodes and labels of the English chrome."""
    tr = I18N[lang].get("chrome", {})
    def text(m):
        raw = m.group(1)
        t = raw.strip()
        return ">" + raw.replace(t, tr[t]) + "<" if t in tr else m.group(0)
    block = re.sub(r">([^<>]+)<", text, block)
    def attr(m):
        return f'{m.group(1)}="{tr.get(m.group(2), m.group(2))}"'
    return re.sub(r'\b(alt|aria-label|data-label-open|data-label-close)="([^"]*)"', attr, block)


def site_chrome(current, lang="en"):
    """Header and footer of the built home page (the RO home for Romanian), with
    root-absolute links, no EN/RO switch, and the Guides link pointing at this language."""
    src = ROOT / ("ro/index.html" if lang == "ro" else "index.html")
    home = src.read_text()
    parts = []
    gp = guide_path(None, lang)
    for name in ("header", "footer"):
        block = home[home.index(f"<!-- @@{name} -->"):home.index(f"<!-- @@/{name} -->") + len(f"<!-- @@/{name} -->")]
        block = re.sub(r'\s*<a class="lang-switch"[^>]*>[^<]*</a>', "", block)
        block = re.sub(r'\b(href|src)="(?!https?:|mailto:|/|#)(?:\./)?([^"]*)"', r'\1="/\2"', block)
        block = re.sub(r'<a href="(?:/ro)?/guides/"( aria-current="page")?>', f'<a href="{gp}">', block)
        if lang not in ("en", "ro"):
            block = localize_chrome(block, lang)
        if name == "header" and current:
            block = block.replace(f'<a href="{gp}">', f'<a href="{gp}" aria-current="page">', 1)
        parts.append(block)
    return parts


def howto_from_html(body, url, name_default, lang="en"):
    """HowTo from the first visible <ol class="guide-steps" data-howto="...">."""
    m = re.search(r'<ol class="guide-steps" data-howto="([^"]+)">(.*?)</ol>', body, re.S)
    if not m:
        return None
    steps = []
    for i, li in enumerate(re.findall(r"<li[^>]*>(.*?)</li>", m.group(2), re.S), 1):
        h = re.search(r"<h3>(.*?)</h3>", li, re.S)
        text = re.sub(r"<h3>.*?</h3>", "", li, flags=re.S)
        clean = lambda x: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))).strip()
        steps.append({"@type": "HowToStep", "position": i, "name": clean(h.group(1)) if h else f"Step {i}", "text": clean(text)})
    return {"@type": "HowTo", "@id": url + "#howto", "name": html.unescape(m.group(1)), "inLanguage": lang, "step": steps}


def guide_cards(slugs, heading_level="h3", lang="en"):
    cards = []
    u = ui(lang)
    for slug in slugs:
        g = gmeta(slug, lang)
        cards.append(f'<a class="glass guide-card" href="{guide_path(slug, lang)}"><{heading_level}>{esc(g["h1"])}</{heading_level}><p>{esc(g["card"])}</p><span class="more" aria-hidden="true">{esc(u["read_guide"])}</span></a>')
    return '<div class="guide-cards">\n                    ' + "\n                    ".join(cards) + "\n                </div>"


def lang_switcher(slug, lang):
    """Links to the same guide (or guides index) in the other languages."""
    u = ui(lang)
    items = []
    for l in guide_langs(slug):
        if l == lang:
            continue
        items.append(f'<li><a href="{guide_path(slug, l)}" hreflang="{l}" lang="{l}">{esc(LANG_NAME[l])}</a></li>')
    if not items:
        return ""
    return (f'<nav class="guide-langs" aria-label="{esc(u["langs_aria"])}"><span>{esc(u["langs_label"])}</span>'
            f'<ul>{"".join(items)}</ul></nav>')


def guide_alternates(slug):
    alts = [(l, guide_url(slug, l)) for l in guide_langs(slug)]
    return alts + [("x-default", guide_url(slug, "en"))]


def check_meta(title, desc, lang):
    if lang in CJK:
        assert len(title) <= 40, (lang, title, len(title))
        assert 45 <= len(desc) <= 125, (lang, title, len(desc))
    else:
        assert len(title) <= 60, (lang, title, len(title))
        assert 100 <= len(desc) < 155, (lang, title, len(desc))


def guide_page(title, desc, url, crumbs, article_html, graph, current=True, og_type="article", lang="en", alternates=None):
    header, footer = site_chrome(current, lang)
    check_meta(title, desc, lang)
    pre = ['<link rel="preload" href="/assets/fonts/instrument-serif.woff2" as="font" type="font/woff2" crossorigin>',
           '<link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>']
    crumb_items = [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]
    graph = graph + [{"@type": "BreadcrumbList", "itemListElement": crumb_items}, ORG]
    head = render_head(title, desc, desc, url, alternates or [(lang, url), ("x-default", url)], lang,
                       ui(lang)["og_alt"], pre, graph, og_type)
    crumb_html = "".join(
        f'<li><a href="{u.replace(BASE, "")}">{esc(n)}</a></li>' if i < len(crumbs) - 1 else f'<li aria-current="page">{esc(n)}</li>'
        for i, (n, u) in enumerate(crumbs))
    return f"""<!DOCTYPE html>
<html lang="{lang}">
{head}
<body>
    <a class="skip-link" href="#main">{esc(ui(lang)["skip"])}</a>

    {header}

    <main id="main">
        <div class="container legal-wrap">
        <article class="glass legal-page guide">
            <nav class="crumbs" aria-label="{esc(ui(lang)["crumb_aria"])}"><ol>{crumb_html}</ol></nav>
{article_html}
        </article>
        </div>
    </main>

    {footer}

    <script src="/script.js?v={ASSET_V}" defer></script>
</body>
</html>
"""


def localize_links(body, lang):
    """In-body links to English guides point at this language's guide when it exists."""
    def fix(m):
        slug, rest = m.group(1), m.group(2) or ""
        if slug in GUIDES and has_guide(slug, lang):
            return f'href="{guide_path(slug, lang)}{rest}"'
        return m.group(0)
    return re.sub(r'href="/guides/([a-z0-9-]+)/(#[^"]*)?"', fix, body)


def build_guides():
    for lang in guide_langs():
        build_guides_lang(lang)


def build_guides_lang(lang):
    src_dir = ROOT / "_tools" / "guides" / ("" if lang == "en" else lang)
    out_dir = ROOT / lang_dir(lang).lstrip("/") / "guides"
    slugs = [s for s in GUIDES if has_guide(s, lang)]
    u = ui(lang)
    home = BASE + home_path(lang)
    updated = '{u} <time datetime="{d}">{h}</time>'.format(u=esc(u["updated"]), d=GUIDES_LASTMOD, h=esc(u["date"]))
    cta = f"""
            <section class="cta-card guide-cta" aria-labelledby="cta-title">
                <h2 id="cta-title">{u["cta_h2"]}</h2>
                <p class="lede">{esc(u["cta_lede"])}</p>
                <a class="btn btn-cta" href="{STORE}">
                    {STORE_ICON}
                    {esc(u["download"])}
                    {ARROW}
                </a>
            </section>"""
    for i, slug in enumerate(slugs):
        g = gmeta(slug, lang)
        url = guide_url(slug, lang)
        body = localize_links((src_dir / f"{slug}.html").read_text().strip(), lang)
        others = slugs[i + 1:] + slugs[:i]
        more = f"""
            <section aria-labelledby="more-title">
                <h2 id="more-title">{esc(u["more_guides"])}</h2>
                {guide_cards(others[:6], "h3", lang)}
            </section>"""
        article = f"""            <h1>{esc(g["h1"])}</h1>
            <p class="last-updated">{updated}</p>
            {lang_switcher(slug, lang)}
            {body}
{cta}
{more}"""
        graph = [{"@type": "Article", "@id": url + "#article", "headline": g["h1"], "description": g["desc"], "inLanguage": lang,
                  "datePublished": GUIDES_LASTMOD, "dateModified": GUIDES_LASTMOD, "mainEntityOfPage": url,
                  "image": BASE + "/og-image.png",
                  "author": {"@id": "https://vistoapps.com/#org"}, "publisher": {"@id": "https://vistoapps.com/#org"},
                  "about": {"@type": "MobileApplication", "@id": BASE + "/#app", "name": "Kipply", "url": BASE + "/",
                            "operatingSystem": "iOS", "applicationCategory": "UtilitiesApplication", "installUrl": STORE}}]
        howto = howto_from_html(body, url, g["h1"], lang)
        if howto:
            graph.append(howto)
        faq = faq_from_html(body)
        if faq["mainEntity"]:
            graph.append(faq)
        crumbs = [("Kipply", home), (u["crumb_guides"], guide_url(None, lang)), (g["h1"], url)]
        (out_dir / gslug(slug, lang)).mkdir(parents=True, exist_ok=True)
        (out_dir / gslug(slug, lang) / "index.html").write_text(
            track_store_links(guide_page(g["title"], g["desc"], url, crumbs, article, graph, lang=lang, alternates=guide_alternates(slug)),
                              "g-" + re.sub(r"-iphone$", "", slug), lang.lower()))

    gi = GUIDES_INDEX if lang == "en" else I18N[lang]["index"]
    url = guide_url(None, lang)
    article = f"""            <h1>{esc(gi["h1"])}</h1>
            {lang_switcher(None, lang)}
            <p class="lede">{esc(gi["lede"])}</p>
            {guide_cards(slugs, "h2", lang)}
{cta}"""
    graph = [{"@type": "CollectionPage", "@id": url + "#page", "url": url, "name": gi["title"], "inLanguage": lang,
              "isPartOf": {"@id": BASE + "/#site"}, "publisher": {"@id": "https://vistoapps.com/#org"},
              "mainEntity": {"@type": "ItemList", "itemListElement": [
                  {"@type": "ListItem", "position": i + 1, "url": guide_url(s, lang), "name": gmeta(s, lang)["h1"]} for i, s in enumerate(slugs)]}}]
    page = guide_page(gi["title"], gi["desc"], url, [("Kipply", home), (u["crumb_guides"], url)], article, graph,
                      og_type="website", lang=lang, alternates=guide_alternates(None))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(track_store_links(page, "guides", lang.lower()))


def home_guides_section(lang="en"):
    """The guides block on the home page: English on /, Romanian on /ro/."""
    h = {"eyebrow": "Guides", "h2": "Storage full? <em>Start here.</em>",
         "lede": "Step by step help for the most common iPhone clutter problems, with the free built-in fix first.",
         "all": "All guides"} if lang == "en" else I18N[lang]["home_section"]
    slugs = [s for s in GUIDES if has_guide(s, lang)]
    return f"""<!--guides:start-->
        <section class="section" id="guides" aria-labelledby="guides-title">
            <div class="container">
                <div class="section-head">
                    <span class="eyebrow">{esc(h["eyebrow"])}</span>
                    <h2 id="guides-title">{h["h2"]}</h2>
                    <p class="lede">{esc(h["lede"])}</p>
                </div>
                {guide_cards(slugs, "h3", lang)}
                <a class="privacy-link" href="{guide_path(None, lang)}">{esc(h["all"])} <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg></a>
            </div>
        </section>
        <!--guides:end-->"""


def write_sitemap():
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for page in PAGES:
        for lang in ("en", "ro"):
            rows += ["  <url>", f"    <loc>{lang_url(page, lang)}</loc>", f"    <lastmod>{LASTMOD}</lastmod>",
                     f'    <xhtml:link rel="alternate" hreflang="en" href="{lang_url(page, "en")}"/>',
                     f'    <xhtml:link rel="alternate" hreflang="ro" href="{lang_url(page, "ro")}"/>',
                     f'    <xhtml:link rel="alternate" hreflang="x-default" href="{lang_url(page, "en")}"/>', "  </url>"]
    for slug in [None] + list(GUIDES):
        alts = guide_alternates(slug)
        for lang, url in alts[:-1]:
            rows += ["  <url>", f"    <loc>{url}</loc>", f"    <lastmod>{GUIDES_LASTMOD}</lastmod>"]
            rows += [f'    <xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>' for h, u in alts]
            rows.append("  </url>")
    rows.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(rows) + "\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")


def main():
    if FRAG is None:
        sys.exit("usage: build_seo.py <fragments dir>")
    if not os.environ.get("KIPPLY_NO_I18N"):
        I18N.update(load_i18n())
    for page in PAGES:
        missing = build_page(page)
        if missing:
            print("UNTRANSLATED in", page)
            for s in sorted(set(missing)):
                print("   ", repr(s[:100]))
    build_guides()
    write_sitemap()
    print("done")


if __name__ == "__main__":
    main()
