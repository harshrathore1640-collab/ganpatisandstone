"""Generate standalone HTML for Cloudflare Pages."""
from pathlib import Path
from html import escape
from urllib.parse import quote
import json, os, shutil

root = Path(__file__).resolve().parent
out = root / 'public'
out.mkdir(exist_ok=True)
shutil.copytree(root/'assets', out/'assets', dirs_exist_ok=True)
base = os.getenv('SITE_URL', os.getenv('CF_PAGES_URL','https://ganpatisandstone.pages.dev')).rstrip('/')
addresses = [('Ganpati Sandstone','Plot No. H1 28–29'),('Ganpati Granite','F-3')]
town = 'RIICO Industrial Area, Parbatsar, Rajasthan 341512'
numbers = ['+91 70144 70989','+91 94689 14181']
materials = [
('bijoliya','Bijoliya Stone','Bhilwara sandstone','Earthy brown and grey beds with a fine, visibly layered grain.','Bijoliya, in the Bhilwara region of Rajasthan, lends its name to a range of sandstone colours. Split along its bedding, the face has an uneven relief. A sawn sample of the same stone can appear much quieter.','Compare a split face for a boundary wall with a dressed edge for door surrounds. For a shop frontage, lay several pieces together before choosing a blend.','Should every piece match?','Expect shifts in tone. View several dry pieces from the intended lot together in daylight, especially around a single opening.'),
('granite','Granite','Natural granite','Interlocking crystals give granite its distinctive flecked surface.','Granite forms as molten rock cools slowly below ground. The mineral mix and crystal size change how a slab reflects light. In Parbatsar we work with dark Rajasthan Black and lighter P White options.','For high-use entrances and window sills, consider how the edge will feel and how easily dust shows. Polish emphasises depth. A honed finish softens reflections.','How do I choose between black and white?','Choose Rajasthan Black for a sharp outline against plaster. P White gives a lighter surround that blends with pale walls.'),
('black','Rajasthan Black Granite','Dark granite','A deep charcoal ground with small mineral flecks.','Rajasthan Black is a trade name for dark stone quarried in Rajasthan. Fine flecks become more apparent in side light. Compare a polished face and an exposed edge before specifying the profile.','A narrow dark chaukhat frames a timber door. Repeated upright strips can also define bays on a commercial elevation. Check glare before choosing a polished street frontage.','Will the surface look uniformly black?','Mineral flecks and finish affect the shade. Compare pieces from the same slab against the actual wall colour.'),
('white','P White Granite','Light granite','Small charcoal and grey grains scattered over a white base.','This Rajasthan granite is recognised by its salt-and-pepper pattern. At arm’s length the grains stand out. Seen across a room, they settle into a light grey field.','Try it on window frames, door surrounds and steps. A light frame suits a shaded entrance. For walking surfaces, ask about a finish suited to the expected wet conditions.','What should I check on a pale frame?','Compare the grain density of both uprights and the top piece. Check how they look next to the flooring in daylight.'),
('jodhpur','Jodhpur Sandstone','Jodhpuri stone','Warm peach, buff and pink tones with fine sedimentary lines.','The sandstone of the Jodhpur region appears throughout the city’s forts, courtyards and houses. A recessed carving catches shadow while its raised edge picks up warmth from the sun.','Use a broad moulding on a gateway, a repeated border on a pillar or a pierced jali for a window. A dressed face keeps a home elevation quieter than a deeply carved surround.','How can I judge a carved border?','Look at a small section in side light and stand back to the distance of the street. Check whether the depth still reads from there.')]
works = [
('door','Stone Chaukhat','Frames','Frame a timber door with a clean granite reveal. Share the opening width, height, wall depth and preferred edge profile.'),
('window','Window Frames','Frames','A sandstone surround can carry a projecting sill, a carved head or a fine border repeated across windows.'),
('home','Residential Elevations','Elevations','Align window bands with balcony edges to carry a common sandstone line across a home.'),
('shop','Commercial Elevations','Elevations','Dark granite piers give shop entrances a clear rhythm. Allow for shutters and signage when sharing the facade drawing.'),
('gate','Entrance Gates','Architecture','Pair a carved arch with a restrained base. Specify the clear opening and gate swing when discussing the design.'),
('column','Stone Pillars','Architecture','Select a base, shaft and capital together. Repeated motifs tie the columns to the doorway and parapet.'),
('temple','Mandir Stonework','Architecture','Plan the plinth, carved pillars, niches and canopy around the available space and the direction of approach.'),
('jali','CNC Carving & Jali','Carving','A scaled drawing helps set the repeat, border and depth of a floral screen. Compare the pattern in light and shade.')]
stages = [
('yard','Select the block','Check bedding, grain direction, colour and visible flaws. Set aside matching lengths for the jambs and head of the chaukhat.'),
('measure','Set out the opening','Record width at several heights, both upright dimensions and wall depth. Mark the finished floor level and confirm the profile before cutting.'),
('saw','Cut and shape','Cut the head and uprights to the agreed schedule. Machine the rebate that receives the door and shape the exposed edges.'),
('cnc','Carve the pattern','For carved frames, translate a drawing into tool paths. CNC machining removes the larger areas before finer passes define borders, lettering and floral relief.'),
('hand','Refine the details','Hand tools reach into corners and sharpen transitions in carved stone. Check where each border turns across the top of the frame.'),
('polish','Finish and inspect','Dress sandstone or polish granite to the selected finish. Lay out the pieces together, inspect joins and mark the matching parts for collection.')]
projects = [
('home','The courtyard house','Jodhpur Sandstone','window','A deep sandstone entrance anchors a shaded courtyard. The same profile returns at a smaller scale around the upper windows, linking the two floors without repeating a heavy carving.','The window surround pairs a projecting edge with a recessed inner frame. Sunlight draws the outline through the day.'),
('shop','A granite shopfront','Rajasthan Black Granite','door','A dark stone outline brings the shopfront into one composition. The fascia leaves a clear field for signage while narrow side pieces keep the glazed entrance open.','A matching door reveal repeats the upright proportions. Check shutter clearance and the location of fixings with the installer.'),
('gate','The garden gateway','Jodhpur Sandstone','column','A scalloped arch marks the transition from street to garden. Broad piers keep the silhouette legible at a distance. Carved details gather near the threshold.','Repeated bands around the capitals pick up the line of the arch. A simpler base gives the carving room above.')]
faqs = [
('What is Bijoliya stone?', 'A natural sandstone from the Bijoliya area of Bhilwara, Rajasthan. Its colour and surface vary with the stone bed and finish.'),
('What gives Jodhpur sandstone its character?', 'Its warm colour, fine layers and carved details catch the low light on gateways, pillars and window surrounds.'),
('How do sandstone and granite differ?', 'Sandstone consists of cemented grains and often shows layers. Granite has interlocking crystals. Compare carved sandstone for relief work and polished granite for a crisp frame.'),
('Which stone should I choose for a chaukhat?', 'For a carved border, explore Jodhpuri sandstone. For a smooth, straight profile, compare P White and Rajasthan Black beside your door finish.'),
('How do I measure a door opening for a quote?', 'Send the width at the top, middle and bottom, height on both sides and wall depth. Include units, a front photograph and whether flooring is complete. Confirm final measurements before cutting.'),
('Can I share my own CNC pattern?', 'Yes. Share the drawing or a clear photo on WhatsApp, with the panel size and the area you want carved. The team can discuss suitable depth and spacing.'),
('Which stone works for a front elevation?', 'Consider the scale of the facade, sunlight, weight and finish. A stone sample beside the wall helps judge colour. Have the project designer confirm the fixing system.'),
('What does Rajasthan Black look like?', 'It ranges from deep charcoal to near-black with subtle flecks, especially visible on a polished face.'),
('What is P White granite?', 'A light granite with fine grey and black mineral specks, often chosen for window frames, thresholds and stairs.'),
('How do I care for natural stone?', 'Remove loose grit with a soft brush. Use a pH-neutral stone cleaner, test a hidden area first and avoid abrasive pads.'),
('Can I enquire about one frame or a bulk order?', 'Both retail and wholesale enquiries are welcome. For multiple openings, group matching sizes and include the number of pieces in each group.'),
('What affects the quotation?', 'Material, dimensions, thickness, profile, carving and quantity all affect the estimate. Include your city and a design reference with your enquiry.'),
('Where can I visit in Parbatsar?', 'Both firms are in RIICO Industrial Area. Ganpati Sandstone is at H1 28–29 and Ganpati Granite is at F-3. Call ahead to check the samples you wish to see.')]

catalog = [(s,n,d) for s,n,_,d,*_ in materials] + [(s,n,d) for s,n,_,d in works]
labels = {s:n for s,n,_ in catalog+stages}
labels.update(hero='Carved Jodhpuri arch and projecting balconies',slabs='Cut granite slab edges',steps='Pale speckled granite steps',wall='Split sandstone courtyard wall')
(out/'assets/catalog.json').write_text(json.dumps(catalog))
def img(s, eager=False):
    return f'<img src="/assets/{s}.webp" alt="{escape(labels[s])}" '+('fetchpriority="high"' if eager else 'loading="lazy"')+'>'
def link(url,title):
    return f'<a class="btn" href="{url}">{title} <span aria-hidden="true">→</span></a>'
def ask(s):
    return link('/enquiry/?design='+s,'Enquire about this design')
def title(kicker,name,url=''):
    heading = f'<a href="{url}">{name}</a>' if url else name
    return f'<small>{kicker}</small><h2>{heading}</h2>'
def faq(pairs):
    return ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in pairs)
def panel(s,k,n,d,action='',flip=False):
    return f'<section class="split {"flip" if flip else ""}"><figure>{img(s)}</figure><div>{title(k,n)}<p>{d}</p>{action}</div></section>'
def cover(name,lead):
    return f'<section class="cover"><a href="/">Home</a> / {name}<h1>{name}</h1><p>{lead}</p></section>'
def tiles(items):
    return ''.join(f'<a class="tile" href="/stones/{s}/">{img(s)}<b>{n} →</b></a>' for s,n,*_ in items)
def gallery(items):
    return ''.join(f'<article data-group="{group}"><button class="photo" data-item="{s}" aria-label="View {n}">{img(s)}</button><h3>{n}</h3><p>{d}</p>{ask(s)}</article>' for s,n,group,d in items)
def contacts():
    return ' · '.join(f'<a href="tel:{n.replace(" ","")}">{n}</a>' for n in numbers)
def directions(n,plot):
    return 'https://www.google.com/maps/dir/?api=1&amp;destination='+quote(plot+', '+town)
brand = '<a class="brand" href="/"><img alt="" src="/assets/mark.svg"><span>Ganpati<em>Sandstone</em></span></a>'
nav = f'''<header>{brand}<nav id="nav"><a href="/story/">Our Story</a>
<a href="/#stones">Collection</a><a href="/craft/">Craftsmanship</a><a href="/projects/">Projects</a>
<a href="/#catalog">Catalog</a><a href="/#visit">Visit Us</a></nav>{link('/enquiry/','Get a Quote')}
<button class="menu" aria-label="Menu" aria-controls="nav" aria-expanded="false">☰</button></header>'''
footer = f'''<footer>{brand}<div><a href="/process/">Workshop</a> · <a href="/#faq">FAQs</a> · <a href="/privacy/">Privacy</a></div><div>{contacts()}</div>
<div>© Ganpati Sandstone · Parbatsar</div><div>Designed &amp; Developed by Marwar Infotech</div></footer>
<dialog aria-label="Stone viewer"><button id="close" aria-label="Close">×</button><div class="viewport"><img alt=""></div>
<div class="controls"><button id="prev" aria-label="Previous">←</button><button id="zoom">Zoom</button><button id="full">Full screen</button><button id="next" aria-label="Next">→</button></div>
<h3></h3><p></p><a class="btn">Enquire about this design →</a></dialog>'''
schema = [{'@type':'LocalBusiness','name':name,'@id':base+'/#firm'+str(i),'url':base+'/#visit','telephone':numbers,'address':{'@type':'PostalAddress','streetAddress':plot+', RIICO Industrial Area','addressLocality':'Parbatsar','addressRegion':'Rajasthan','postalCode':'341512','addressCountry':'IN'}} for i,(name,plot) in enumerate(addresses)]
urls = []
def page(path,name,desc,body):
    url = base+'/'+path
    graph = schema if not path else [{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Home','item':base+'/'},{'@type':'ListItem','position':2,'name':name,'item':url}]}]
    if path!='404.html':
        urls.append(url)
    destination = out/path if path.endswith('.html') else out/path/'index.html'
    destination.parent.mkdir(exist_ok=True,parents=True)
    destination.write_text(f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | Ganpati Sandstone</title><meta name="description" content="{escape(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{name} | Ganpati Sandstone"><meta property="og:type" content="website"><meta property="og:url" content="{url}">
<meta property="og:image" content="{base}/assets/hero.webp"><meta property="og:description" content="{escape(desc)}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/mark.svg"><link rel="stylesheet" href="/assets/site.css"><script defer src="/assets/site.js"></script>
<script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@graph':graph})}</script></head>
<body>{nav}<main>{body}</main>{footer}</body></html>''')
locations = ''.join(f'<article><h3>{n}</h3><p>{plot}, {town}</p>{contacts()}<br>{link(directions(n,plot),"Get Directions")}</article>' for n,plot in addresses)
hero = f'''<section class="hero">{img('hero',True)}
<div><small>Parbatsar &nbsp; · &nbsp; Rajasthan</small><h1>Sandstone &amp; Granite,<br><i>Crafted in Parbatsar</i></h1>
<p>Stone door frames, carved entrances and architectural façades for homes and businesses.</p>
{link('#stones','Explore Collection')}<a class="sub" href="/enquiry/">Enquire Now →</a></div>
<aside><button aria-label="Previous image">←</button><button aria-label="Next image">→</button><span>01</span><u></u>03<strong>Jodhpur Sandstone</strong></aside></section>'''
story = 'For around 10–15 years, Ganpati Sandstone and Ganpati Granite have worked in Parbatsar. From a single chaukhat for a family home to a series of shopfronts, each conversation starts with the opening, the stone and the detail you want to see.'
home = hero+panel('column','Ganpati Sandstone','Our Story in Stone',story,link('/story/','Discover Our Story'))
home += f'''<section id="stones">{title('Materials','The Stone Collection')}<div class="tiles">{tiles(materials)}</div></section>
<section>{title('Architectural stonework','Explore Our Craftsmanship','/craft/')}<p>From a smooth granite chaukhat to a carved mandir. Explore frames, elevations, gates, pillars and pierced screens.</p>
<div class="grid">{gallery([works[i] for i in (0,1,7)])}</div>{link('/craft/','All stonework')}</section>'''
home += panel('hand','Inside the workshop','The Art of Shaping Stone','Follow the making of a door surround, from matching the stone grain to refining each turn of a carved border.',link('/process/','Discover the Process'),True)
home += f'''<section>{title('Architectural concepts','Signature Projects','/projects/')}<div class="grid">
{''.join(f'<a href="/projects/#{s}">{img(s)}<h3>{n} →</h3>{stone}</a>' for s,n,stone,*_ in projects)}</div></section>'''
home += panel('measure','Project & Trade Enquiries','Stone for Your Project','Planning a home, a commercial entrance or a wholesale order? Share a sketch, your measurements and quantities for a tailored quotation.',link('/enquiry/','Discuss Your Project'))
home += f'''<section class="reviews">{title('Reviews from Google','Customer Reviews')}<div id="reviews"><p>Have you visited our workshop? Find Ganpati Sandstone on Google Maps to share your experience.</p>{link('https://www.google.com/maps/search/?api=1&amp;query=Ganpati+Sandstone+RIICO+Parbatsar','Find us on Google')}</div></section>
<section id="faq">{title('Buying guide','Stonework FAQs')}{faq(faqs)}</section>
<section id="catalog" class="split flip"><figure>{img('jali')}</figure><div>{title('Materials & designs','Stone Catalog')}<p>Browse five stone selections and eight architectural designs. Each has a reference number to use when you enquire.</p><button class="btn" data-item="bijoliya">View Our Catalog →</button></div></section>
<section id="visit">{title('Our two locations','Visit Us in Parbatsar')}<div class="locations">{locations}</div></section>'''
page('','Sandstone & Granite in Parbatsar','Explore Jodhpur and Bijoliya sandstone, granite chaukhat, CNC carving and stone elevations at Ganpati Sandstone and Ganpati Granite in Parbatsar.',home)

page('story/','Our Story in Stone',story,cover('Our Story in Stone',story)+
    panel('yard','H1 28–29','Ganpati Sandstone','A gate and a window can share a carved border, yet the scale of the carving has to change. In Parbatsar, the sandstone side of our work brings those decisions together, from choosing Bijoliya or Jodhpuri stone to discussing the depth of a reveal.',link('/process/','Inside the workshop'))+
    panel('slabs','F-3','Ganpati Granite','Our second firm works with stone for door jambs, sills and architectural surfaces. Bring a floor tile or photograph of your walls to compare the sharper contrast of Rajasthan Black with the softer grain of P White.',link('/stones/granite/','Compare granite'),True)+
    panel('measure','Working together','From one opening to a full elevation','For a single frame, a dimensioned drawing gives the discussion a starting point. On larger schedules, group identical openings and note changes in profile. We can then discuss matching the colour, checking edge details and planning the order.',link('/#visit','Visit both firms')))
for i,(s,n,k,lead,origin,uses,q,a) in enumerate(materials):
    app = ['wall','slabs','door','steps','window'][i]
    care = 'Clear grit from the textured face with a soft brush. Test a stone-safe neutral cleaner in an inconspicuous place.' if i in (0,4) else 'Wipe spills promptly and clean with a soft cloth and a pH-neutral product. Avoid abrasive pads on polished edges.'
    related = [materials[j] for j in [[4,1],[2,3],[3,1],[2,1],[0,1]][i]]
    page('stones/'+s+'/',n,lead+' Explore finishes and uses in Parbatsar.',cover(n,lead)+
        panel(s,k,'Grain & colour',origin,link('/enquiry/?design='+s,'Ask about '+n))+
        panel(app,'Design reference','Where to use it',uses,link('/craft/','Explore stonework'),True)+
        '<section>'+title('Stone guide','Selection & care')+faq([(q,a),('How do I care for this stone?',care)])+
        '<div class="grid pair">'+tiles(related)+'</div></section>')
filters = ''.join(f'<button aria-pressed="{str(i==0).lower()}">{x}</button>' for i,x in enumerate(['All','Frames','Elevations','Architecture','Carving']))
intro = 'Explore design references for पत्थर की चौखट, architectural frames, façades and carved elements. Select a photograph for a closer look or send its reference with your measurements.'
page('craft/','Explore Our Craftsmanship',intro,cover('Explore Our Craftsmanship',intro)+f'<section><div class="filters">{filters}</div><div class="grid">{gallery(works)}</div></section>')
intro = 'How a stone door frame takes shape, from the first layout marks to the final check. This illustrated guide follows a typical carved chaukhat.'
page('process/','The Art of Shaping Stone',intro,cover('The Art of Shaping Stone',intro)+''.join(panel(s,'Step 0'+str(i+1),n,d,flip=bool(i%2)) for i,(s,n,d) in enumerate(stages))+
    '<section>'+title('Workshop guide','Choosing the depth of a design')+faq([('Etching or engraving?','Etching traces a shallow surface pattern. Engraving cuts a line into the stone so it catches shadow. Discuss scale and viewing distance before choosing.'),('How does sculpting differ from profiling?','Profiling repeats a controlled shape along an edge. Relief carving removes material around raised forms. Digital shaping can rough out a repeated ornament before the final details are refined by hand.')])+link('/enquiry/?design=jali','Discuss CNC work')+'</section>')
intro = 'Three architectural design studies for sandstone and granite. Each pairs a facade with a detail you can use to discuss your own project.'
page('projects/','Signature Projects',intro,cover('Signature Projects',intro)+''.join(f'<section id="{s}">{title("Design concept · "+stone,n)}<div class="grid pair"><article>{img(s)}<p>{d}</p></article><article>{img(detail)}<p>{note}</p></article></div>{ask(s)}</section>' for s,n,stone,detail,d,note in projects))
intro = 'For a single frame, share your opening dimensions. For wholesale pricing, list matching sizes and quantities together. We will use these details to discuss a quote.'
options = ''.join(f'<option>{m[1]}</option>' for m in materials)
page('enquiry/','Project & Trade Enquiries',intro,cover('Stone for Your Project',intro)+f'''<section class="form">{title('Retail & wholesale supply','Project & Trade Enquiries')}
<form><label>Full name<input name="Name" autocomplete="name" required maxlength="70" pattern=".*\\S.*"></label>
<label>Mobile number<input name="Phone" type="tel" autocomplete="tel" required pattern="[+]?[0-9 ]{{10,18}}" maxlength="18"></label>
<label>Email (optional)<input type="email" name="Email" autocomplete="email"></label>
<label>City<input name="City" required maxlength="60"></label>
<label>Customer type<select name="Customer"><option>Homeowner</option><option>Architect or designer</option><option>Builder or contractor</option><option>Dealer / wholesale</option></select></label>
<label>Stone<select name="Stone"><option>Help me choose</option>{options}</select></label>
<label>Required stonework<input name="Work" placeholder="e.g. Door frame" required></label>
<label>Design reference<input name="Reference" placeholder="GS number or drawing name"></label>
<label>Approximate size with units<input name="Size" placeholder="e.g. 3 ft × 7 ft"></label>
<label>Quantity<input name="Quantity" type="number" min="1" value="1" required></label>
<label class="wide">Project details<textarea name="Details" rows="4" maxlength="600"></textarea></label>
<div class="wide">Review your message in WhatsApp and press Send there. Attach drawings directly in the chat. <a href="/privacy/">Privacy</a></div>
<button class="btn">Continue to WhatsApp →</button><button type="button" id="copy">Copy enquiry</button><output class="wide" aria-live="polite"></output></form>
<p>Prefer to call? {contacts()}</p></section>''')
page('privacy/','Privacy','How this website handles your enquiry.',cover('Privacy','The enquiry form prepares your message in this browser. Copying it places the text on your clipboard. Continuing opens WhatsApp with the details you entered. You choose whether to send the message.')+
    '<section><h2>Contact and external links</h2><p>This form does not store your details on our website. WhatsApp and Google Maps process information under their own privacy policies. Your hosting provider may process ordinary access logs. For questions about a message you sent, contact '+contacts()+'.</p></section>')
page('404.html','Page unavailable','Return to Ganpati Sandstone.',cover('Page unavailable','The address may have changed.')+'<section>'+link('/','Return home')+'</section>')
(out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'/sitemap.xml\n')
(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+url+'</loc></url>' for url in urls)+'</urlset>')

