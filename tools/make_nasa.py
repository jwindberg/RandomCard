"""Write examples/NASA.rcstack: a card for each of NASA's public web services
that answers (api.nasa.gov lists them), and a card for the user's key.

usage: python3 -I tools/make_nasa.py   (from the repository's top folder)

Five services take a key from api.nasa.gov (APOD, Asteroids, DONKI, EPIC,
InSight); the rest are run by other NASA sites and take none. The key
stays in the Settings card's field; each request hands it to the "NASA"
connection (type Key) and takes it back. The others have plain
connections. Not made by NASA: it uses their public APIs.

Checked on 2026-11-29: APOD failed about half the time (NASA's own 500),
DONKI's flares answered 404, and InSight's weather stops in October 2020.
Their cards are here anyway, and say so.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_web_ideas as wi
from make_web_ideas import button, field, label, entry, secure, image, el, connection, picture

WIDTH, HEIGHT = wi.WIDTH, wi.HEIGHT

SESSION = el('Remember', 'This session', 'Default')

CONNECTIONS = [
    connection('NASA', "api.nasa.gov: APOD, Asteroids, DONKI, EPIC and InSight, with each user's own key",
               el('Type', 'Key'), el('URL', 'https://api.nasa.gov'),
               el('Send as', 'Query'), el('Key name', 'api_key'),
               el('Key', '', 'Open', 'A key of your own from api.nasa.gov, or DEMO_KEY'),
               SESSION),
    connection('EPIC Archive', 'The EPIC camera\'s pictures, which need no key',
               el('Type', 'None'), el('URL', 'https://epic.gsfc.nasa.gov/archive')),
    connection('Images', 'The NASA Image and Video Library',
               el('Type', 'None'), el('URL', 'https://images-api.nasa.gov')),
    connection('EONET', 'Natural events, from NASA\'s Earth Observatory',
               el('Type', 'None'), el('URL', 'https://eonet.gsfc.nasa.gov/api/v3')),
    connection('GIBS', 'Pictures of the whole Earth from satellites, by day',
               el('Type', 'None'), el('URL', 'https://wvs.earthdata.nasa.gov/api/v1')),
    connection('Trek', 'Maps of the Moon and Mars, from the Trek portals',
               el('Type', 'None'), el('URL', 'https://trek.nasa.gov/tiles')),
    connection('JPL', 'JPL\'s Solar System Dynamics: fireballs and close approaches',
               el('Type', 'None'), el('URL', 'https://ssd-api.jpl.nasa.gov')),
    connection('Exoplanets', 'The NASA Exoplanet Archive, at Caltech',
               el('Type', 'None'), el('URL', 'https://exoplanetarchive.ipac.caltech.edu')),
    connection('TLE', 'Satellites\' orbits as two-line elements',
               el('Type', 'None'), el('URL', 'https://tle.ivanstanojevic.me/api')),
    connection('Tech Transfer', 'NASA\'s patents, software and spinoffs',
               el('Type', 'None'), el('URL', 'https://technology.nasa.gov/api/api')),
]


STACK_SCRIPT = r'''
-- NASA: a card for each of NASA's public web services. The handlers
-- here are shared by every card.

on openStack
  set the httpTimeout to 30
  pass openStack
end openStack

-- A request that didn't work: say why, in a dialog.
-- Whether the Settings card has a key; if not, say so.
function haveKey
  if field "Key" of card "Settings" is not empty then return true
  answer "This card needs your NASA key: type it on the Settings card." with "Cancel" or "Settings"
  if it is "Settings" then go to card "Settings"
  return false
end haveKey

on problem theResult, reply
  if theResult contains "429" then
    answer "Too many requests with this key in the last hour." && ¬
        "DEMO_KEY is shared by everyone; a key of your own allows many more."
    exit problem
  end if
  answer "That didn't work:" && theResult & nasaSays(reply)
end problem

-- NASA says why in its reply: api.nasa.gov's gateway as error.message
-- (a key it doesn't know), the services behind it as msg or error.
-- Only JSON is read: `json` of anything else is a script error.
function nasaSays body
  if char 1 of word 1 of body is not "{" then return empty
  put key "message" of key "error" of json body into why
  if why is empty then put key "msg" of json body into why
  if why is empty then put key "error" of json body into why
  if why is empty then return empty
  return return & return & "NASA says:" && why
end nasaSays

-- A date as the services want it, 2026-11-29: today, or days before.
function isoDate daysAgo
  put the seconds - daysAgo * 86400 into s
  convert s to dateItems
  return item 1 of s & "-" & twoDigits(item 2 of s) & "-" & twoDigits(item 3 of s)
end isoDate

function twoDigits n
  if n < 10 then return "0" & n
  return n
end twoDigits

-- Text without its HTML tags, as some services send highlights.
function stripTags t
  put empty into out
  repeat
    put offset("<", t) into lt
    if lt is 0 then exit repeat
    put char 1 to lt - 1 of t after out
    delete char 1 to lt of t
    put offset(">", t) into gt
    if gt is 0 then exit repeat
    delete char 1 to gt of t
  end repeat
  return out & t
end stripTags

-- The line of a list field that was clicked, or 0.
function clickedLine
  if the clickLine is empty then return 0
  return word 2 of the clickLine
end clickedLine
'''

CONTENTS_SCRIPT = r'''
-- Click a card's name to go to it: line n is card n + 1.
on mouseUp
  put clickedLine() into n
  if n < 1 or n > the number of lines of me then exit mouseUp
  visual effect dissolve fast
  go to card (n + 1)
end mouseUp
'''

PICTURE_SCRIPT = r'''
on imageLoaded
  put "The picture came." into field "Status"
end imageLoaded

on imageFailed source, why
  put "No picture:" && why into field "Status"
end imageFailed
'''

# ----- Your Key -----

KEY_CARD_SCRIPT = r'''
-- The key stays in this card's Key field, Secure Text: on screen as
-- dots. Each card that asks api.nasa.gov checks it's there (haveKey, in
-- the stack's script) and hands it to the connection with its request.
'''

SAVE_KEY_SCRIPT = r'''
-- Save key is the Key field's own Don't Save, turned around: checked, the
-- field is saved with the stack, the key in it too.
on mouseUp
  set the dontSave of field "Key" to not the hilite of me
end mouseUp
'''

# ----- APOD -----

APOD_CARD_SCRIPT = r'''
on openCard
  if field "Date" is empty then put isoDate(0) into field "Date"
end openCard
'''

APOD_SCRIPT = r'''
on mouseUp
  if not haveKey() then exit mouseUp
  put "/planetary/apod?date=" & field "Date" into path
  put "GET https://api.nasa.gov" & path into field "Sent"
  set setting "Key" of connection "NASA" to field "Key" of card "Settings"
  put url path with connection "NASA" into reply
  put the result into trouble
  set setting "Key" of connection "NASA" to empty
  if trouble is not empty then
    problem trouble, reply
    exit mouseUp
  end if
  put key "title" of json reply & return & key "date" of json reply into info
  if key "copyright" of json reply is not empty then
    put return & "© " & key "copyright" of json reply after info
  end if
  put return & return & key "explanation" of json reply after info
  if key "media_type" of json reply is "image" then
    put key "url" of json reply into image "Picture"
  else
    put empty into image "Picture"
    put return & return & "Not a picture today, but a" && key "media_type" of json reply & ":" && ¬
        key "url" of json reply after info
  end if
  put info into field "Reply"
end mouseUp
'''

# ----- Asteroids -----

ASTEROIDS_CARD_SCRIPT = r'''
on openCard
  if field "Date" is empty then put isoDate(0) into field "Date"
end openCard
'''

ASTEROIDS_SCRIPT = r'''
-- One day's asteroids: their size, and how near they pass, in lunar
-- distances (1 is as far as the Moon).
on mouseUp
  if not haveKey() then exit mouseUp
  put field "Date" into d
  put "/neo/rest/v1/feed?start_date=" & d & "&end_date=" & d into path
  put "GET https://api.nasa.gov" & path into field "Sent"
  set setting "Key" of connection "NASA" to field "Key" of card "Settings"
  put url path with connection "NASA" into reply
  put the result into trouble
  set setting "Key" of connection "NASA" to empty
  if trouble is not empty then
    problem trouble, reply
    exit mouseUp
  end if
  put key d of key "near_earth_objects" of json reply into day
  put empty into out
  repeat with i = 1 to the number of elements of json day
    put element i of json day into a
    put key "estimated_diameter" of json a into sizes
    put round(key "estimated_diameter_max" of key "meters" of json sizes) into across
    put key "close_approach_data" of json a into approaches
    put element 1 of json approaches into nearest
    put round(key "lunar" of key "miss_distance" of json nearest * 10) / 10 into far
    put key "name" of json a & ": up to" && across && "m across, passing at" && far && "lunar distances" into ln
    if key "is_potentially_hazardous_asteroid" of json a is "true" then put " (potentially hazardous)" after ln
    put ln & return after out
  end repeat
  put the number of elements of json day && "asteroids pass Earth on" && d & ":" & return & return & out into field "Reply"
end mouseUp
'''

# ----- Space Weather -----

def donki_script(kind, about):
    return r'''
-- ''' + about + r''' over the last 30 days.
on mouseUp
  if not haveKey() then exit mouseUp
  put "/DONKI/KIND?startDate=" & isoDate(30) & "&endDate=" & isoDate(0) into path
  put "GET https://api.nasa.gov" & path into field "Sent"
  set setting "Key" of connection "NASA" to field "Key" of card "Settings"
  put url path with connection "NASA" into reply
  put the result into trouble
  set setting "Key" of connection "NASA" to empty
  if trouble is not empty then
    problem trouble, reply
    exit mouseUp
  end if
  showEvents "KIND", reply
end mouseUp
'''.replace('KIND', kind)


DONKI_CARD_SCRIPT = r'''
-- Each kind of event says different things: the time, then what matters.
on showEvents kind, reply
  put empty into out
  repeat with i = 1 to the number of elements of json reply
    put element i of json reply into e
    if kind is "CME" then
      put key "startTime" of json e & ": " & key "note" of json e into ln
    else if kind is "GST" then
      put key "allKpIndex" of json e into kps
      put 0 into kp
      repeat with k = 1 to the number of elements of json kps
        put element k of json kps into reading
        put max(kp, key "kpIndex" of json reading) into kp
      end repeat
      put key "startTime" of json e & ": a geomagnetic storm, Kp up to" && kp into ln
    else
      put key "messageIssueTime" of json e & ":" && key "messageType" of json e & return & ¬
          char 1 to 400 of key "messageBody" of json e & "…" & return into ln
    end if
    put ln & return after out
  end repeat
  if out is empty then put "None in the last 30 days." into out
  put out into field "Reply"
end showEvents
'''

# ----- EPIC -----

EPIC_SCRIPT = r'''
-- The latest day's pictures from the EPIC camera, a million miles out
-- where Earth's and the Sun's pulls balance, so it always sees the day
-- side. The list needs the key; the pictures themselves don't.
on mouseUp
  if not haveKey() then exit mouseUp
  put "GET https://api.nasa.gov/EPIC/api/natural" into field "Sent"
  set setting "Key" of connection "NASA" to field "Key" of card "Settings"
  put url "/EPIC/api/natural" with connection "NASA" into reply
  put the result into trouble
  set setting "Key" of connection "NASA" to empty
  if trouble is not empty then
    problem trouble, reply
    exit mouseUp
  end if
  put reply into field "Data"
  put empty into out
  repeat with i = 1 to the number of elements of json reply
    put element i of json reply into p
    put key "date" of json p & return after out
  end repeat
  put out into field "Times"
  showPicture 1
end mouseUp
'''

EPIC_CARD_SCRIPT = r'''
on showPicture n
  put element n of json field "Data" into p
  put key "date" of json p into d -- 2026-11-26 00:03:42
  put "/natural/" & char 1 to 4 of d & "/" & char 6 to 7 of d & "/" & char 9 to 10 of d & ¬
      "/jpg/" & key "image" of json p & ".jpg" into path
  put "GET" && setting "URL" of connection "EPIC Archive" & path into field "Sent"
  put key "caption" of json p into field "Reply"
  put setting "URL" of connection "EPIC Archive" & path into image "Picture"
end showPicture
'''

EPIC_LIST_SCRIPT = r'''
on mouseUp
  if clickedLine() > 0 then showPicture clickedLine()
end mouseUp
'''

# ----- InSight -----

INSIGHT_SCRIPT = r'''
-- InSight's last weather reports. A sol is a Martian day; temperatures
-- are in °C, pressure in pascals, wind in metres a second.
on mouseUp
  if not haveKey() then exit mouseUp
  put "GET https://api.nasa.gov/insight_weather/?feedtype=json&ver=1.0" into field "Sent"
  set setting "Key" of connection "NASA" to field "Key" of card "Settings"
  put url "/insight_weather/?feedtype=json&ver=1.0" with connection "NASA" into reply
  put the result into trouble
  set setting "Key" of connection "NASA" to empty
  if trouble is not empty then
    problem trouble, reply
    exit mouseUp
  end if
  put key "sol_keys" of json reply into sols
  put empty into out
  repeat with i = 1 to the number of elements of json sols
    put element i of json sols into sol
    put key sol of json reply into w
    put "Sol" && sol & ", from" && char 1 to 10 of key "First_UTC" of json w & ":" into ln
    put key "AT" of json w into air
    if air is not empty then
      put return & "  air" && round(key "mn" of json air) && "to" && round(key "mx" of json air) & "°C" after ln
    end if
    put key "PRE" of json w into pres
    if pres is not empty then put return & "  pressure" && round(key "av" of json pres) && "Pa" after ln
    put key "HWS" of json w into wind
    if wind is not empty then put return & "  wind" && round(key "av" of json wind * 10) / 10 && "m/s" after ln
    put ln & return & return after out
  end repeat
  put out into field "Reply"
end mouseUp
'''

# ----- Image Library -----

IMAGES_SCRIPT = r'''
on mouseUp
  put "/search?media_type=image&page_size=25&q=" & urlEncode(field "Search") into path
  put "GET https://images-api.nasa.gov" & path into field "Sent"
  put url path with connection "Images" into reply
  if the result is not empty then
    problem the result, reply
    exit mouseUp
  end if
  put key "items" of key "collection" of json reply into items
  put items into field "Data"
  put empty into out
  repeat with i = 1 to the number of elements of json items
    put element i of json items into found
    put key "data" of json found into about
    put element 1 of json about into d
    put key "title" of json d && "(" & char 1 to 4 of key "date_created" of json d & ")" & return after out
  end repeat
  if out is empty then put "Nothing found." into out
  put out into field "Titles"
  put empty into field "Reply"
  put empty into image "Picture"
end mouseUp
'''

IMAGES_LIST_SCRIPT = r'''
-- A picture's links come in sizes; the small one is enough here.
on mouseUp
  put clickedLine() into n
  if n < 1 then exit mouseUp
  put element n of json field "Data" into found
  put key "data" of json found into about
  put element 1 of json about into d
  put key "links" of json found into links
  put empty into src
  repeat with i = 1 to the number of elements of json links
    put element i of json links into link
    put key "href" of json link into h
    if src is empty or h contains "~small" then put h into src
  end repeat
  put key "description" of json d into field "Reply"
  put src into image "Picture"
end mouseUp
'''

# ----- EONET -----

EONET_SCRIPT = r'''
on mouseUp
  put "/events?status=open&limit=30" into path
  put "GET https://eonet.gsfc.nasa.gov/api/v3" & path into field "Sent"
  put url path with connection "EONET" into reply
  if the result is not empty then
    problem the result, reply
    exit mouseUp
  end if
  put key "events" of json reply into events
  put events into field "Data"
  put empty into out
  repeat with i = 1 to the number of elements of json events
    put element i of json events into e
    put key "categories" of json e into kinds
    put element 1 of json kinds into c
    put key "title" of json c & ":" && key "title" of json e & return after out
  end repeat
  put out into field "Events"
  put empty into field "Reply"
end mouseUp
'''

EONET_LIST_SCRIPT = r'''
-- An event's places and times: one for a fire, a track for a storm.
on mouseUp
  put clickedLine() into n
  if n < 1 then exit mouseUp
  put element n of json field "Data" into e
  put key "title" of json e into info
  if key "description" of json e is not empty then put return & key "description" of json e after info
  put key "geometry" of json e into places
  put element last of json places into latest
  put key "coordinates" of json latest into spot
  put return & return & "Last seen" && key "date" of json latest & ", at longitude" && ¬
      element 1 of json spot & ", latitude" && element 2 of json spot after info
  if key "magnitudeValue" of json latest is not empty then
    put return & key "magnitudeValue" of json latest && key "magnitudeUnit" of json latest after info
  end if
  put return & return & key "link" of json e after info
  put info into field "Reply"
end mouseUp
'''

# ----- GIBS -----

GIBS_CARD_SCRIPT = r'''
-- Yesterday's picture, since today's isn't finished until the day is.
on openCard
  if field "Date" is empty then put isoDate(1) into field "Date"
end openCard

on showEarth layer, theDate
  put "/snapshot?REQUEST=GetSnapshot&LAYERS=" & layer & "&CRS=EPSG:4326&TIME=" & theDate & ¬
      "&BBOX=-90,-180,90,180&FORMAT=image/jpeg&WIDTH=1160&HEIGHT=580" into path
  put setting "URL" of connection "GIBS" & path into src
  put "GET" && src into field "Sent"
  put src into image "Picture"
end showEarth
'''

# ----- Moon and Mars -----

TREK_CARD_SCRIPT = r'''
-- A map's first level is two tiles: the western half and the eastern.
on showMap body, layer
  put "/" & body & "/EQ/" & layer & "/1.0.0/default/default028mm/0/0/" into path
  put setting "URL" of connection "Trek" & path into src
  put "GET" && src & "0.jpg and 1.jpg" into field "Sent"
  put src & "0.jpg" into image "West"
  put src & "1.jpg" into image "East"
end showMap
'''

# ----- Fireballs and close approaches -----

FIREBALLS_SCRIPT = r'''
-- Fireballs: when, where, and the energy that reached the ground, in
-- kilotons of TNT. The data comes as rows, its fields named once.
on mouseUp
  put "/fireball.api?limit=25" into path
  put "GET https://ssd-api.jpl.nasa.gov" & path into field "Sent"
  put url path with connection "JPL" into reply
  if the result is not empty then
    problem the result, reply
    exit mouseUp
  end if
  put key "data" of json reply into rows
  put empty into out
  repeat with i = 1 to the number of elements of json rows
    put element i of json rows into r
    put element 1 of json r & ":" && element 3 of json r && "kt" into ln
    if element 4 of json r is not empty then
      put ", at" && element 4 of json r & element 5 of json r && element 6 of json r & element 7 of json r after ln
    end if
    put ln & return after out
  end repeat
  put "Fireballs, the latest first:" & return & return & out into field "Reply"
end mouseUp
'''

APPROACHES_SCRIPT = r'''
-- Close approaches in the next 60 days, nearer than 0.05 au. An au is
-- the Sun's distance; a lunar distance is about 1/389 of it.
on mouseUp
  put "/cad.api?dist-max=0.05&date-min=now&date-max=%2B60&sort=date" into path
  put "GET https://ssd-api.jpl.nasa.gov" & path into field "Sent"
  put url path with connection "JPL" into reply
  if the result is not empty then
    problem the result, reply
    exit mouseUp
  end if
  put key "data" of json reply into rows
  put empty into out
  repeat with i = 1 to the number of elements of json rows
    put element i of json rows into r
    put round(element 5 of json r * 389.17 * 10) / 10 into far
    put element 4 of json r & ":" && element 1 of json r & ", at" && far && "lunar distances," && ¬
        round(element 8 of json r * 10) / 10 && "km/s" & return after out
  end repeat
  put "Close approaches in the next 60 days:" & return & return & out into field "Reply"
end mouseUp
'''

# ----- Exoplanets -----

EXOPLANETS_SCRIPT = r'''
-- The archive answers queries in ADQL, a kind of SQL: change it and ask.
on mouseUp
  put "/TAP/sync?format=json&query=" & urlEncode(field "Query") into path
  put "GET https://exoplanetarchive.ipac.caltech.edu" & path into field "Sent"
  put url path with connection "Exoplanets" into reply
  if the result is not empty then
    problem the result, reply
    exit mouseUp
  end if
  put empty into out
  repeat with i = 1 to the number of elements of json reply
    put element i of json reply into row
    put empty into ln
    repeat with k = 1 to the number of lines of the keys of json row
      put line k of the keys of json row into col
      put col & "=" & key col of json row & "  " after ln
    end repeat
    put ln & return after out
  end repeat
  put out into field "Reply"
end mouseUp
'''

# ----- Satellites -----

TLE_SCRIPT = r'''
on mouseUp
  put "/tle/?search=" & urlEncode(field "Search") into path
  put "GET https://tle.ivanstanojevic.me/api" & path into field "Sent"
  put url path with connection "TLE" into reply
  if the result is not empty then
    problem the result, reply
    exit mouseUp
  end if
  put key "member" of json reply into sats
  put sats into field "Data"
  put empty into out
  repeat with i = 1 to the number of elements of json sats
    put element i of json sats into sat
    put key "name" of json sat & return after out
  end repeat
  if out is empty then put "Nothing found." into out
  put out into field "Satellites"
  put empty into field "Reply"
end mouseUp
'''

TLE_LIST_SCRIPT = r'''
-- Two lines that describe an orbit at a moment, for a tracking program to
-- work out where the satellite is at any other.
on mouseUp
  put clickedLine() into n
  if n < 1 then exit mouseUp
  put element n of json field "Data" into s
  put key "name" of json s & ", satellite number" && key "satelliteId" of json s & return & ¬
      "As of" && key "date" of json s & ":" & return & return & ¬
      key "line1" of json s & return & key "line2" of json s into field "Reply"
end mouseUp
'''

# ----- Tech Transfer -----

def tech_script(kind):
    return r'''
on mouseUp
  findTech "KIND"
end mouseUp
'''.replace('KIND', kind)


TECH_CARD_SCRIPT = r'''
-- Each result is a row: its id, its code, its title, a description (with
-- the search words marked in HTML) and more.
on findTech kind
  put "/" & kind & "/" & urlEncode(field "Search") into path
  put "GET https://technology.nasa.gov/api/api" & path into field "Sent"
  put url path with connection "Tech Transfer" into reply
  if the result is not empty then
    problem the result, reply
    exit findTech
  end if
  put key "results" of json reply into rows
  put rows into field "Data"
  put empty into out
  repeat with i = 1 to the number of elements of json rows
    put element i of json rows into r
    put element 2 of json r & ":" && stripTags(element 3 of json r) & return after out
  end repeat
  if out is empty then put "Nothing found." into out
  put out into field "Results"
  put empty into field "Reply"
end findTech
'''

TECH_LIST_SCRIPT = r'''
on mouseUp
  put clickedLine() into n
  if n < 1 then exit mouseUp
  put element n of json field "Data" into r
  put stripTags(element 3 of json r) & return & return & stripTags(element 4 of json r) into field "Reply"
end mouseUp
'''


CARDS = [
    'Settings', 'Picture of the Day', 'Asteroids', 'Space Weather', 'Earth from Afar', 'Mars Weather',
    'Image Library', 'Natural Events', 'Earth Today', 'Moon and Mars', 'Fireballs', 'Exoplanets',
    'Satellites', 'Patents and Spinoffs',
]


def build():
    wi.next_id = 1
    new_id = wi.new_id
    main = {'id': new_id(), 'name': 'Main', 'script': '', 'picture': picture(), 'show_pict': True,
            'parts': [
                button('Contents', (20, 446, 110, 470),
                       'on mouseUp\n  visual effect dissolve fast\n  go to card "Contents"\nend mouseUp'),
                button('◀', (120, 446, 160, 470),
                       'on mouseUp\n  visual effect scroll right fast\n  go to previous card\nend mouseUp'),
                button('▶', (166, 446, 206, 470),
                       'on mouseUp\n  visual effect scroll left fast\n  go to next card\nend mouseUp'),
            ]}
    cards = []

    def card(name, script=''):
        c = {'id': new_id(), 'name': name, 'script': script.strip('\n'), 'background': main['id'],
             'picture': picture(), 'show_pict': True, 'parts': []}
        cards.append(c)
        return c['parts']

    def page(name, service, about, script='', about_height=46):
        """A card for one service: its name, where it is and whether it
        needs the key, and what it gives."""
        p = card(name, script)
        p.append(label('Title', (20, 12, 620, 40), name, 20, bold=True))
        p.append(label('Where', (20, 40, 620, 56), service, 11, text_style='italic'))
        p.append(label('About', (20, 60, 620, 60 + about_height), about, 12))
        p.append(label('Status', (220, 448, 620, 468), '', 11, align='Right', dont_save=True))
        return p

    def sent(p, top):
        p.append(label('Sent Label', (20, top, 120, top + 16), 'Sent', 11, bold=True))
        p.append(field('Sent', (20, top + 16, 620, top + 46), '', 10, style='Rectangle', dont_save=True))

    def reply(r, name='Reply'):
        return field(name, r, '', 11, style='Scrolling', dont_save=True)

    def listing(name, r, script):
        """A list to click a line of."""
        return field(name, r, '', 11, style='Scrolling', dont_save=True, auto_select=True, dont_wrap=True,
                     script=script.strip('\n'))

    def data():
        """Where a card keeps the last answer, for its list's clicks."""
        return field('Data', (600, 4, 620, 10), '', 9, dont_save=True, visible=False)

    # ----- Contents: a title card -----
    p = card('Contents')
    p.append(label('Title', (20, 20, 620, 64), 'NASA Open APIs', 34, align='Center', bold=True))
    p.append(label('Subtitle', (20, 66, 620, 88), 'Pictures, asteroids, space weather and more, straight from NASA',
                   14, align='Center', text_style='italic'))
    p.append(label('Welcome', (60, 100, 580, 140),
                   '\u201cThe objective of this site is to make NASA data, including imagery, eminently accessible '
                   'to application developers.\u201d \u2014 api.nasa.gov', 12, align='Center', text_style='italic'))
    p.append(label('Not NASA', (220, 450, 620, 466), 'This stack isn\'t made by NASA: it uses their public APIs.', 10,
                   align='Right'))
    # The Blue Marble, from NASA's Image Library: public domain, credited.
    p.append(image('Blue Marble', (60, 156, 260, 356), fit='Fit', dont_save=False,
                   contents='https://images-assets.nasa.gov/image/as17-148-22727/as17-148-22727~small.jpg'))
    p.append(label('Credit', (40, 360, 280, 392), 'The Blue Marble: Earth from Apollo 17, December 7, 1972. '
                   'Photo: NASA.', 10, align='Center', text_style='italic'))
    p.append(field('Cards', (330, 150, 600, 436), '\n'.join(CARDS), 13, style='Transparent', auto_select=True,
                   dont_wrap=True, script=CONTENTS_SCRIPT.strip('\n')))

    KEY = 'api.nasa.gov · uses your key'

    # ----- Your Key -----
    p = page('Settings', 'For the cards that use api.nasa.gov',
             'Five of the cards ask api.nasa.gov, which wants a key: free, from its "Generate API Key" form. '
             'Until you have one, DEMO_KEY works, shared by everyone, for about 30 requests an hour. Type your '
             'key in the field below, and the cards use it.',
             KEY_CARD_SCRIPT, about_height=64)
    p.append(label('Key Label', (20, 140, 60, 158), 'Key', 12, bold=True))
    p.append(secure('Key', (60, 136, 620, 160)))
    p.append(button('Save key', (20, 170, 200, 190), SAVE_KEY_SCRIPT, 'CheckBox', auto_hilite=True,
                    text_align='Left'))
    p.append(label('Save Means', (20, 192, 620, 226),
                   'Checked, the key is saved with the stack, so it\'s there next time; anyone you give your copy '
                   'to gets it too. Unchecked, no key is saved.', 11, text_style='italic'))
    p.append(button('Get a Key at api.nasa.gov', (20, 236, 250, 262),
                    'on mouseUp\n  open url "https://api.nasa.gov/"\n  if the result is not empty then answer the '
                    'result\nend mouseUp'))

    # ----- APOD -----
    p = page('Picture of the Day', KEY + ' · APOD',
             'A picture of the universe each day since 1995, explained by an astronomer. Give a date, or keep '
             'today\'s. NASA\'s APOD service has been failing about half the time; if it says Internal Service '
             'Error, try again.', APOD_CARD_SCRIPT)
    p.append(label('Date Label', (20, 114, 60, 132), 'Date', 12, bold=True))
    p.append(entry('Date', (60, 110, 180, 134)))
    p.append(button('Show', (190, 109, 270, 135), APOD_SCRIPT))
    sent(p, 140)
    p.append(reply((20, 192, 300, 440)))
    p.append(image('Picture', (310, 192, 620, 440), PICTURE_SCRIPT, fit='Fit'))

    # ----- Asteroids -----
    p = page('Asteroids', KEY + ' · Asteroids NeoWs',
             'The asteroids passing Earth on a day: how big, how near (a lunar distance is as far as the Moon), '
             'and whether they\'re potentially hazardous, which only means big and with an orbit that comes '
             'close.', ASTEROIDS_CARD_SCRIPT)
    p.append(label('Date Label', (20, 114, 60, 132), 'Date', 12, bold=True))
    p.append(entry('Date', (60, 110, 180, 134)))
    p.append(button('Look', (190, 109, 270, 135), ASTEROIDS_SCRIPT))
    sent(p, 140)
    p.append(reply((20, 192, 620, 440)))

    # ----- DONKI -----
    p = page('Space Weather', KEY + ' · DONKI',
             'The Sun\'s storms over the last 30 days, from NASA\'s space weather center: clouds of plasma it '
             'throws out (CMEs), the storms they stir in Earth\'s magnetic field, and the alerts sent.',
             DONKI_CARD_SCRIPT)
    for i, (name, kind, about) in enumerate([('CMEs', 'CME', 'Coronal mass ejections'),
                                             ('Geomagnetic Storms', 'GST', 'Geomagnetic storms'),
                                             ('Alerts', 'notifications', 'The alerts the center sent')]):
        x = 20 + i * 160
        p.append(button(name, (x, 109, x + 150, 135), donki_script(kind, about)))
    sent(p, 140)
    p.append(reply((20, 192, 620, 440)))

    # ----- EPIC -----
    p = page('Earth from Afar', KEY + ' · EPIC',
             'The whole day side of Earth, from a camera a million miles away, about a dozen times a day. Get '
             'the latest day\'s pictures, then click a time to see that one.')
    p.append(button('Latest Pictures', (20, 109, 170, 135), EPIC_SCRIPT))
    sent(p, 140)
    p.append(listing('Times', (20, 192, 200, 330), EPIC_LIST_SCRIPT))
    p.append(reply((20, 336, 200, 440)))
    p.append(image('Picture', (210, 192, 620, 440), PICTURE_SCRIPT, fit='Fit'))
    p.append(data())
    cards[-1]['script'] = EPIC_CARD_SCRIPT.strip('\n')

    # ----- InSight -----
    p = page('Mars Weather', KEY + ' · InSight',
             'The InSight lander measured the weather on Mars until its reports stopped in October 2020, and '
             'the mission ended in 2022. The service still answers, with its last week.')
    p.append(button('Last Reports', (20, 109, 150, 135), INSIGHT_SCRIPT))
    sent(p, 140)
    p.append(reply((20, 192, 620, 440)))

    NO_KEY = 'no key needed'

    # ----- Image Library -----
    p = page('Image Library', 'images-api.nasa.gov · ' + NO_KEY + ' · NASA Image and Video Library',
             'NASA\'s archive of photographs, from Mercury to the James Webb telescope. Search, then click a '
             'title to see the picture.')
    p.append(label('Search Label', (20, 114, 70, 132), 'Search', 12, bold=True))
    f = entry('Search', (70, 110, 300, 134))
    f['contents'] = 'apollo 11'
    p.append(f)
    p.append(button('Search', (310, 109, 390, 135), IMAGES_SCRIPT))
    sent(p, 140)
    p.append(listing('Titles', (20, 192, 300, 330), IMAGES_LIST_SCRIPT))
    p.append(reply((20, 336, 300, 440)))
    p.append(image('Picture', (310, 192, 620, 440), PICTURE_SCRIPT, fit='Fit'))
    p.append(data())

    # ----- EONET -----
    p = page('Natural Events', 'eonet.gsfc.nasa.gov · ' + NO_KEY + ' · EONET',
             'Wildfires, storms, volcanoes and icebergs happening now, as NASA\'s Earth Observatory tracks '
             'them. Click one for where it is.')
    p.append(button('Happening Now', (20, 109, 160, 135), EONET_SCRIPT))
    sent(p, 140)
    p.append(listing('Events', (20, 192, 620, 330), EONET_LIST_SCRIPT))
    p.append(reply((20, 336, 620, 440)))
    p.append(data())

    # ----- GIBS -----
    p = page('Earth Today', 'wvs.earthdata.nasa.gov · ' + NO_KEY + ' · GIBS',
             'The whole Earth on one day, stitched from a satellite\'s passes: true color by day, or the lights '
             'at night (a 2016 composite).', GIBS_CARD_SCRIPT)
    p.append(label('Date Label', (20, 114, 60, 132), 'Date', 12, bold=True))
    p.append(entry('Date', (60, 110, 180, 134)))
    p.append(button('True Color', (190, 109, 300, 135),
                    'on mouseUp\n  showEarth "MODIS_Terra_CorrectedReflectance_TrueColor", field "Date"\nend mouseUp'))
    p.append(button('Night Lights', (310, 109, 420, 135),
                    '-- The night lights are a composite, made for 2012 and 2016 only.\non mouseUp\n  showEarth "VIIRS_Black_Marble", "2016-01-01"\nend mouseUp'))
    sent(p, 140)
    p.append(image('Picture', (20, 192, 620, 440), PICTURE_SCRIPT, fit='Fit'))

    # ----- Trek -----
    p = page('Moon and Mars', 'trek.nasa.gov · ' + NO_KEY + ' · Moon Trek and Mars Trek',
             'Maps of the whole Moon, from the Lunar Reconnaissance Orbiter, and of Mars, from the Viking '
             'orbiters: the first level of the tiles that the Trek portals zoom into.', TREK_CARD_SCRIPT)
    p.append(button('Moon', (20, 109, 120, 135),
                    'on mouseUp\n  showMap "Moon", "LRO_WAC_Mosaic_Global_303ppd_v02"\nend mouseUp'))
    p.append(button('Mars', (130, 109, 230, 135),
                    'on mouseUp\n  showMap "Mars", "Mars_Viking_MDIM21_ClrMosaic_global_232m"\nend mouseUp'))
    sent(p, 140)
    p.append(image('West', (80, 196, 320, 436), PICTURE_SCRIPT, fit='Fit'))
    p.append(image('East', (320, 196, 560, 436), PICTURE_SCRIPT, fit='Fit'))

    # ----- Fireballs -----
    p = page('Fireballs', 'ssd-api.jpl.nasa.gov · ' + NO_KEY + ' · SSD/CNEOS',
             'Rocks from space that burned up bright enough for government sensors to see, and the asteroids '
             'that will pass nearest Earth in the next two months, from JPL.')
    p.append(button('Fireballs', (20, 109, 130, 135), FIREBALLS_SCRIPT))
    p.append(button('Close Approaches', (140, 109, 290, 135), APPROACHES_SCRIPT))
    sent(p, 140)
    p.append(reply((20, 192, 620, 440)))

    # ----- Exoplanets -----
    p = page('Exoplanets', 'exoplanetarchive.ipac.caltech.edu · ' + NO_KEY + ' · Exoplanet Archive',
             'Planets around other stars, over 6,000 of them. The archive answers questions in ADQL, a kind of '
             'SQL: change the question and ask. The table pscomppars has a row for each planet.')
    f = field('Query', (20, 110, 520, 150), 'select top 25 pl_name, hostname, disc_year, disc_method from pscomppars '
              'order by disc_year desc', 11, style='Rectangle', lock=False)
    p.append(f)
    p.append(button('Ask', (530, 116, 620, 142), EXOPLANETS_SCRIPT))
    sent(p, 156)
    p.append(reply((20, 208, 620, 440)))

    # ----- TLE -----
    p = page('Satellites', 'tle.ivanstanojevic.me · ' + NO_KEY + ' · TLE API',
             'Where a satellite\'s orbit is, as the two-line elements that tracking programs use, from '
             'CelesTrak\'s data. Search by name, then click a satellite.')
    p.append(label('Search Label', (20, 114, 70, 132), 'Search', 12, bold=True))
    f = entry('Search', (70, 110, 300, 134))
    f['contents'] = 'ISS'
    p.append(f)
    p.append(button('Search', (310, 109, 390, 135), TLE_SCRIPT))
    sent(p, 140)
    p.append(listing('Satellites', (20, 192, 260, 440), TLE_LIST_SCRIPT))
    p.append(reply((270, 192, 620, 440)))
    p.append(data())

    # ----- Tech Transfer -----
    p = page('Patents and Spinoffs', 'technology.nasa.gov · ' + NO_KEY + ' · TechTransfer',
             'NASA\'s inventions: patents it licenses, software it gives away, and spinoffs, things in everyday '
             'life that began at NASA. Search, then click one.', TECH_CARD_SCRIPT)
    p.append(label('Search Label', (20, 114, 70, 132), 'Search', 12, bold=True))
    f = entry('Search', (70, 110, 260, 134))
    f['contents'] = 'moon'
    p.append(f)
    for i, (name, kind) in enumerate([('Patents', 'patent'), ('Software', 'software'), ('Spinoffs', 'spinoff')]):
        x = 270 + i * 118
        p.append(button(name, (x, 109, x + 110, 135), tech_script(kind)))
    sent(p, 140)
    p.append(listing('Results', (20, 192, 620, 320), TECH_LIST_SCRIPT))
    p.append(reply((20, 326, 620, 440)))
    p.append(data())

    assert [c['name'] for c in cards[1:]] == CARDS, [c['name'] for c in cards]

    # The boxes a request fills are unlocked, so their text can be selected
    # and copied; the lists stay locked, as their clicks choose a line.
    for c in cards:
        for part in c['parts']:
            if part['kind'] == 'Field' and part.get('dont_save') and not part.get('auto_select') \
                    and part['name'] != 'Status':
                part['lock_text'] = False

    return {'format': 1, 'name': 'NASA', 'script': STACK_SCRIPT.strip('\n'), 'width': WIDTH, 'height': HEIGHT,
            'next_id': wi.next_id, 'backgrounds': [main], 'connections': CONNECTIONS, 'cards': cards}


if __name__ == '__main__':
    stack = build()
    with open('examples/NASA.rcstack', 'w') as f:
        json.dump(stack, f, indent=2, ensure_ascii=False)
    print('wrote examples/NASA.rcstack:', len(stack['cards']), 'cards')
