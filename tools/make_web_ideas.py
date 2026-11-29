"""Write examples/Web Ideas.rcstack: a card for each section of WEB_GUIDE.md,
in the guide's order, each doing its one thing with a button or two.

usage: python3 -I tools/make_web_ideas.py   (from the repository's top folder)

In the spirit of HyperCard's Button Ideas and Card Ideas: every card works,
and its scripts are there to read and copy. The services are public and
need no account (api.chucknorris.io, httpbin.org, postman-echo.com,
dog.ceo, countries.trevorblades.com, NASA's api.nasa.gov with DEMO_KEY),
except the OAuth cards, which need a provider of the reader's own (see
WEB_GUIDE.md, "Trying OAuth with a provider of your own").
"""
import json

WIDTH, HEIGHT = 640, 480
next_id = 1


def new_id():
    global next_id
    next_id += 1
    return next_id - 1


def rect(l, t, r, b):
    return {'left': l, 'top': t, 'right': r, 'bottom': b}


def button(name, r, script='', style='RoundRect', **extra):
    p = {'id': new_id(), 'kind': 'Button', 'name': name, 'rect': rect(*r), 'script': script.strip('\n'),
         'style': style}
    p.update(extra)
    return p


def field(name, r, text='', size=12, style='Transparent', lock=True, align='Left', bold=False, **extra):
    p = {'id': new_id(), 'kind': 'Field', 'name': name, 'rect': rect(*r), 'script': '', 'style': style,
         'contents': text, 'text_size': size, 'text_style': 'bold' if bold else 'plain', 'text_align': align,
         'lock_text': lock, 'dont_wrap': False}
    p.update(extra)
    return p


def label(name, r, text, size=12, **extra):
    return field(name, r, text, size, **extra)


def entry(name, r, text=''):
    """A one-line box the user types in."""
    return field(name, r, text, 12, style='Rectangle', lock=False, dont_wrap=True)


def secure(name, r):
    """A password box: dots on screen, never saved."""
    return field(name, r, '', 12, style='Rectangle', lock=False, secure_text=True, dont_save=True)


def reply(r, name='Reply'):
    """Where a card shows what came back."""
    return field(name, r, '', 11, style='Scrolling', dont_save=True)


def image(name, r, script='', **extra):
    p = {'id': new_id(), 'kind': 'Image', 'name': name, 'rect': rect(*r), 'script': script.strip('\n'),
         'style': 'Transparent', 'contents': '', 'dont_save': True}
    p.update(extra)
    return p


def picture():
    return {'width': WIDTH, 'height': HEIGHT, 'data': ''}


# ----- The connections the stack declares (Stack Info ▸ Connections…) -----

def el(name, value='', given='Fixed', hint='', **extra):
    e = {'name': name, 'value': value, 'given': given, 'hint': hint}
    e.update(extra)
    return e


def connection(name, description, *elements):
    return {'name': name, 'description': description, 'elements': list(elements), 'headers': []}


# Secrets and tokens kept until the stack closes, unless a user asks for
# more (sections 8, 9 and 12).
SESSION = el('Remember', 'This session', 'Default')

def oauth(name, grant, section):
    """An OAuth connection to a provider of the reader's own, for one card:
    everything but the grant and the scopes is theirs to give."""
    return connection(name, f'A sign-in provider of your own, such as Keycloak (section {section})',
                      el('Type', 'OAuth'),
                      el('URL', '', 'Open', 'For Keycloak: the provider URL followed by /protocol/openid-connect'),
                      el('Grant', grant),
                      el('Provider URL', '', 'Open', 'Such as http://localhost:8180/realms/ideas'),
                      el('Client ID', '', 'Open', "From your provider's administrator, who registers the app"),
                      el('Scopes', 'openid', 'Default'), SESSION)


CONNECTIONS = [
    connection('Jokes', 'The joke service (section 7)',
               el('Type', 'None'), el('URL', 'https://api.chucknorris.io')),
    dict(connection('Echo', 'httpbin.org, which answers with what it got (section 8)',
                    el('Type', 'None'),
                    el('URL', 'https://httpbin.org/anything/echo', 'Default',
                       'Such as your own copy of httpbin'),
                    el('Tenant', '', 'Open', "Your organization's id, such as acme")),
         headers=[{'name': 'X-Tenant', 'value': '', 'element': 'Tenant'}]),
    connection('NASA', "NASA's open APIs, set up on a settings card (section 9)",
               el('Type', 'Key'), el('URL', 'https://api.nasa.gov'),
               el('Send as', 'Query'), el('Key name', 'api_key'),
               el('Key', '', 'Open', 'DEMO_KEY works; a key of your own from api.nasa.gov allows more'),
               SESSION),
    connection('NASA Key', "NASA's open APIs, with a key (section 10)",
               el('Type', 'Key'), el('URL', 'https://api.nasa.gov'),
               el('Send as', 'Query'), el('Key name', 'api_key'),
               el('Key', '', 'Open', 'DEMO_KEY works; a key of your own from api.nasa.gov allows more'),
               SESSION),
    connection('Basic Test', "httpbin's Basic test, which lets in the user name and password its address names "
                             '(section 11)',
               el('Type', 'Basic'), el('URL', 'https://httpbin.org/basic-auth'),
               el('User name', 'ideas', 'Default'), el('Password', '', 'Open'), SESSION),
    oauth('Password Sign-In', 'Password', 12),
    oauth('Browser Sign-In', 'Authorization code', 13),
    oauth('Single Sign-On', 'Authorization code', 14),
    connection('httpbin', 'An echo service: it answers with what it was sent (sections 15 and 16)',
               el('Type', 'None'), el('URL', 'https://httpbin.org')),
    connection('Postman Echo', 'Another echo service (section 16)',
               el('Type', 'None'), el('URL', 'https://postman-echo.com')),
    connection('Plain http', 'Basic over plain http (section 17)',
               el('Type', 'Basic'),
               el('URL', 'http://httpbin.org', 'Default', 'Such as http://my-server.local:8080'),
               el('User name', 'ideas', 'Default'), el('Password', '', 'Open'), SESSION),
    connection('Not Set Up', 'A key that is never given (section 18)',
               el('Type', 'Key'), el('URL', 'https://httpbin.org/anything/not-set-up'), el('Send as', 'Bearer'),
               el('Key', '', 'Open'), SESSION),
    connection('Never Signed In', 'An OAuth connection no one signs in to (section 18)',
               el('Type', 'OAuth'), el('URL', 'https://httpbin.org/anything/never-signed-in'), el('Grant', 'Password'),
               el('Token URL', 'https://login.example.com/token'), el('Client ID', 'web-ideas'), SESSION),
]


STACK_SCRIPT = r'''
-- Web Ideas: a card for each section of WEB_GUIDE.md, each one working.
-- The recipes are in the buttons' scripts and the cards' scripts.

on openStack
  set the httpTimeout to 15
  pass openStack
end openStack

-- Show what the result says, in a dialog: it's often long (section 18).
on showProblem msg
  answer msg
end showProblem
'''

BG_SCRIPT = ''

CONTENTS = [
    'Part 1: the web without signing in',
    '1. Get something from the web',
    '2. Read the JSON that comes back',
    '3. Send something to a server',
    '4. Keep the stack responsive while it waits',
    '5. Show pictures from the web',
    '6. Ask a GraphQL server',
    'Part 2: connections',
    '7. Named connections: use a service by its name',
    '8. Sharing a stack: which settings each user can change',
    '9. Give each user a settings card',
    'Part 3: signing in',
    '10. A service that gives you a key',
    '11. A user name and password (Basic)',
    "12. OAuth: signing in with your stack's own sign-in card",
    '13. OAuth: "Sign in with…" in the browser',
    '14. Company sign-in and single sign-on',
    '15. A service that signs in its own way',
    'Part 4: the rest',
    '16. Several servers: development, test and the real one',
    '17. A server on your own network, over http',
    '18. When things go wrong',
    '19. What not to do',
]

CONTENTS_SCRIPT = r'''
-- Click a section to go to its card. Card 1 is this one, so section n is
-- card n + 1.
on mouseUp
  put line (word 2 of the clickLine) of me into theLine
  put offset(".", theLine) into dot
  if dot < 2 then exit mouseUp
  put char 1 to dot - 1 of theLine into n
  if n is not a number then exit mouseUp
  visual effect dissolve fast
  go to card (n + 1)
end mouseUp
'''


# ----- The cards' scripts -----

GET_SCRIPT = r'''
-- Fetch the address in the URL box, and show what was sent and what came
-- back: the status, how long it took, the headers and the body.
on mouseUp
  put field "URL" into theURL
  put "GET" && theURL into field "Sent"
  put url theURL into reply
  if the responseStatus is empty then
    put "No answer:" && the result into field "Response Status"
  else
    put the responseStatus && "in" && the responseTime && "ms" into field "Response Status"
  end if
  put the responseHeaders into field "Headers"
  put reply into field "Body"
  if the result is not empty then answer "That didn't work:" && the result
end mouseUp
'''

JSON_SCRIPT = r'''
-- Fetch the URL as typed, then read the JSON that comes back. A joke has
-- the keys value, id and url; other addresses answer with other JSON, and
-- a key that isn't there reads as empty.
on mouseUp
  put field "URL" into theURL
  put "GET" && theURL into field "Sent"
  put url theURL into reply
  if the responseStatus is empty then
    put "No answer:" && the result into field "Response Status"
  else
    put the responseStatus && "in" && the responseTime && "ms" into field "Response Status"
  end if
  put the pretty of json reply into field "Body"
  put key "value" of json reply into field "Value"
  put key "id" of json reply into field "ID"
  put key "url" of json reply into field "Joke URL"
  put the keys of json reply into field "Keys"
  if the result is not empty then answer "That didn't work:" && the result
end mouseUp
'''

PRETTY_SCRIPT = r'''
-- Check the body is JSON, and lay it out a key a line: the pretty of
-- json does both. Text that isn't JSON comes back as it is, and the
-- result says what's wrong.
on mouseUp
  put the pretty of json field "Body" into laidOut
  if the result is not empty then
    answer "That isn't JSON yet:" && the result
    exit mouseUp
  end if
  put laidOut into field "Body"
end mouseUp
'''

POST_SCRIPT = r'''
-- Send the Body box, as it is, to the URL. httpbin.org/post answers with
-- everything it got: look for the body under "json".
on mouseUp
  put field "URL" into theURL
  put field "Body" into body
  -- A body that's JSON goes as application/json, anything else as text.
  get the pretty of json body
  if the result is empty then put "application/json" into kind
  else put "text/plain; charset=utf-8" into kind
  put "POST" && theURL & return & "Content-Type:" && kind & "," && the length of body && "bytes" into field "Sent"
  post body to url theURL
  put it into reply
  if the responseStatus is empty then
    put "No answer:" && the result into field "Response Status"
  else
    put the responseStatus && "in" && the responseTime && "ms" into field "Response Status"
  end if
  if the result is not empty then
    put the result into problem
    put reply into field "Reply"
    answer "That didn't work:" && problem
    exit mouseUp
  end if
  -- httpbin sends the body back twice: as the text it got ("data", so its
  -- quote marks are escaped) and read as JSON ("json").
  put the pretty of json key "json" of json reply into field "Received Body"
  put the pretty of json reply into field "Reply"
end mouseUp
'''

RESPONSIVE_SCRIPT = r'''
-- The script goes on; the answer comes to this button later, as gotJoke.
on mouseUp
  put field "URL" into theURL
  put "GET" && theURL && "with message gotJoke" into field "Sent"
  put empty into field "Joke"
  put "1. Asked, and mouseUp went on." into field "Log"
  load url theURL with message "gotJoke"
  put return & "2. mouseUp ended: the card is free while the answer comes." after field "Log"
end mouseUp

on gotJoke theURL, reply
  put return & "3. gotJoke came:" && the responseStatus && "in" && the responseTime && "ms." after field "Log"
  if the result is not empty then
    put return & "   The result:" && the result after field "Log"
    exit gotJoke
  end if
  put key "value" of json reply into field "Joke"
end gotJoke
'''

SHOW_PICTURE_SCRIPT = r'''
-- Any picture's address goes into the image; it loads in the background.
on mouseUp
  put "Loading the picture…" into field "Status"
  put field "Picture URL" into image "Picture"
  set the fit of image "Picture" to fit
end mouseUp
'''

DOG_SCRIPT = r'''
-- dog.ceo answers with JSON whose "message" is a picture's address.
on mouseUp
  put "https://dog.ceo/api/breeds/image/random" into theURL
  put "GET" && theURL into field "Sent"
  put url theURL into reply
  if the result is not empty then
    answer "That didn't work:" && the result
    exit mouseUp
  end if
  put reply into field "Reply"
  put key "message" of json reply into field "Picture URL"
  send "mouseUp" to button "Show It"
end mouseUp
'''

PICTURE_IMAGE_SCRIPT = r'''
on imageLoaded
  put "The picture came." into field "Status"
end imageLoaded

on imageFailed source, why
  put "No picture:" && why into field "Status"
end imageFailed
'''

GRAPHQL_CARD_SCRIPT = r'''
-- Text as a JSON string, in quotes, so that "1984" stays text.
function jsonString t
  put empty into s
  repeat with i = 1 to the number of chars of t
    put char i of t into c
    put charToNum(c) into code
    if code is 34 then put "\" & quote after s
    else if code is 92 then put "\\" after s
    else if code is 10 or code is 13 then put "\n" after s
    else if code is 9 then put "\t" after s
    else put c after s
  end repeat
  return quote & s & quote
end jsonString
'''

GRAPHQL_SCRIPT = r'''
-- GraphQL is a JSON post: the query and its variables go in the body.
on mouseUp
  put "{}" into vars
  set key "code" of json vars to jsonString(field "Code")
  put "{}" into body
  set key "query" of json body to jsonString(field "Query")
  set key "variables" of json body to vars
  put "POST" && field "Endpoint" into field "Sent"
  put the pretty of json body into field "Body"
  post body to url field "Endpoint"
  put it into reply
  if the responseStatus is empty then
    put "No answer:" && the result into field "Response Status"
  else
    put the responseStatus && "in" && the responseTime && "ms" into field "Response Status"
  end if
  put the pretty of json reply into field "Reply"
  if the result is not empty then
    answer "That didn't work:" && the result
    exit mouseUp
  end if
  -- A GraphQL server answers 200 even when the question was wrong.
  if key "errors" of json reply is not empty then
    answer "The server says:" && key "message" of element 1 of key "errors" of json reply
  end if
end mouseUp
'''

FIRST_CONNECTION_SCRIPT = r'''
-- The connection "Jokes" gives the address; the script gives its name and
-- the rest of the path.
on mouseUp
  put "GET" && setting "URL" of connection "Jokes" & "/jokes/random" && ¬
      "(the connection's URL, then the path)" into field "Sent"
  put url "/jokes/random" with connection "Jokes" into reply
  if the responseStatus is empty then
    put "No answer:" && the result into field "Response Status"
  else
    put the responseStatus && "in" && the responseTime && "ms" into field "Response Status"
  end if
  if the result is not empty then
    answer "That didn't work:" && the result
    exit mouseUp
  end if
  put key "value" of json reply into field "Joke"
end mouseUp
'''

WHO_GIVES_CARD_SCRIPT = r'''
on openCard
  showSettings
end openCard

-- Each setting's value as the connection has it now.
on showSettings
  put setting "Type" of connection "Echo" into field "Type Value"
  put setting "URL" of connection "Echo" into field "URL Value"
  put setting "Tenant" of connection "Echo" into field "Tenant Value"
end showSettings
'''

CHANGE_TYPE_SCRIPT = r'''
-- The Type is Fixed: the stack refuses, and the result says why.
on mouseUp
  set setting "Type" of connection "Echo" to "Basic"
  if the result is not empty then answer "Refused:" && the result
  showSettings
end mouseUp
'''


def saved_box(setting):
    # A box that saves its setting when you leave it, or press Return.
    return f'''-- Saved when you leave the box (closeField), or press Return.
on closeField
  saveIt
end closeField

on returnInField
  saveIt
end returnInField

on saveIt
  set setting "{setting}" of connection "Echo" to me
  if the result is not empty then answer "Refused:" && the result
  showSettings
end saveIt'''


URL_DEFAULT_SCRIPT = r'''
-- Setting it to empty gives back the author's value.
on mouseUp
  set setting "URL" of connection "Echo" to empty
  showSettings
end mouseUp
'''

TRY_ECHO_SCRIPT = r'''
-- The connection adds the X-Tenant header, from the Tenant setting, to
-- every request; httpbin answers with the headers it got.
on mouseUp
  put "GET" && setting "URL" of connection "Echo" & "/" & return & ¬
      "X-Tenant:" && setting "Tenant" of connection "Echo" && "(added by the connection)" into field "Sent"
  put url "/" with connection "Echo" into reply
  if the result is not empty then
    put the result into field "Answer"
    exit mouseUp
  end if
  put the responseStatus & ": httpbin got X-Tenant:" && key "X-Tenant" of key "headers" of json reply into field "Answer"
end mouseUp
'''

SETTINGS_CARD_SCRIPT = r'''
-- The key box is Secure Text and Don't Save: it's never in the file,
-- so it starts empty each time the stack opens. The key itself is kept
-- until the stack closes, or on this computer when the checkbox says so.
on openCard
  set the hilite of button "Remember the key on this computer" to (setting "Remember" of connection "NASA" is "On this computer")
  put "Type DEMO_KEY, or a key of your own, then Save and Test." into field "Status"
end openCard
'''

REMEMBER_KEY_SCRIPT = r'''
-- Changing Remember moves a key already saved, there or back.
on mouseUp
  if the hilite of me then
    set setting "Remember" of connection "NASA" to "On this computer"
  else
    set setting "Remember" of connection "NASA" to "This session"
  end if
  if the result is not empty then answer the result
end mouseUp
'''

SAVE_KEY_SCRIPT = r'''
on mouseUp
  set setting "Key" of connection "NASA" to field "Key"
  if the result is not empty then
    answer "Not saved:" && the result
    exit mouseUp
  end if
  if the hilite of button "Remember the key on this computer" then
    put "Saved, in this computer's secure store." into field "Status"
  else
    put "Saved until the stack closes." into field "Status"
  end if
end mouseUp
'''

TEST_KEY_SCRIPT = r'''
-- One harmless request, to find out at once whether the settings work.
on mouseUp
  put url "/planetary/apod" with connection "NASA" into reply
  if the result is not empty then
    answer "That didn't work:" && the result
  else
    answer "It works. Today's picture is" && quote & key "title" of json reply & quote & "."
  end if
end mouseUp
'''

FORGET_KEY_SCRIPT = r'''
on mouseUp
  set setting "Key" of connection "NASA" to empty
  put "Forgotten. Requests now say the connection isn't set up." into field "Status"
end mouseUp
'''

KEY_SCRIPT = r'''
-- The key goes to the connection, which sends it as ?api_key=…; the
-- request itself never mentions it.
on mouseUp
  set setting "Key" of connection "NASA Key" to field "Key"
  put url "/planetary/apod" with connection "NASA Key" into reply
  if the result contains "isn't set up" then
    answer "Type a key first: DEMO_KEY works."
    exit mouseUp
  end if
  if the result contains "429" then
    answer "NASA's DEMO_KEY is shared by everyone, and it has run out for now. A free key of your own, from api.nasa.gov, takes a minute."
    exit mouseUp
  end if
  if the result is not empty then
    answer "That didn't work:" && the result
    exit mouseUp
  end if
  put key "title" of json reply & return & return & key "explanation" of json reply into field "Reply"
  if key "media_type" of json reply is "image" then
    put key "url" of json reply into image "Picture"
    set the fit of image "Picture" to fit
  else
    put empty into image "Picture"
  end if
end mouseUp
'''

def oauth_card_script(conn):
    """The card script every OAuth card has, for its own connection: the
    provider's boxes filled from it and put into it, whether it's signed
    in, and who signed in."""
    return r'''
on openCard
  put setting "Provider URL" of connection "CONN" into field "Provider URL"
  put setting "Client ID" of connection "CONN" into field "Client ID"
  put setting "URL" of connection "CONN" into field "Service URL"
  showSignedIn
end openCard

on showSignedIn
  if setting "Signed in" of connection "CONN" then
    put "Signed in." into field "Status"
  else
    put "Not signed in." into field "Status"
  end if
end showSignedIn

-- Put the boxes into the connection, in memory: empty when it worked,
-- else why not. Every button does this first, so the boxes are all the
-- card needs.
function setProvider
  set setting "Provider URL" of connection "CONN" to field "Provider URL"
  if the result is not empty then return "Provider URL:" && the result
  set setting "Client ID" of connection "CONN" to field "Client ID"
  if the result is not empty then return "Client ID:" && the result
  set setting "URL" of connection "CONN" to field "Service URL"
  if the result is not empty then return "Service URL:" && the result
  return empty
end setProvider

-- The service is the provider's own userinfo address, which answers a
-- signed-in request with who signed in.
on whoAmI
  put url "/userinfo" with connection "CONN" into reply
  if the result is not empty then
    answer "That didn't work:" && the result
    exit whoAmI
  end if
  put the pretty of json reply into field "Reply"
end whoAmI
'''.replace('CONN', conn)


def oauth_button(conn, body):
    """A button on an OAuth card: the provider's boxes first, then its own work."""
    return ('''on mouseUp
  get setProvider()
  if it is not empty then
    answer "Couldn't use the provider's settings:" && it
    exit mouseUp
  end if
''' + body + '''
end mouseUp''').replace('CONN', conn)


KEEP_SIGNED_IN_SCRIPT = r'''
-- Unchecked, the tokens are forgotten when the stack closes; checked,
-- they're kept in the secure store, and the user stays signed in.
on mouseUp
  if the hilite of me then
    set setting "Remember" of connection "Password Sign-In" to "On this computer"
  else
    set setting "Remember" of connection "Password Sign-In" to "This session"
  end if
  if the result is not empty then answer the result
end mouseUp
'''

PASSWORD_SIGN_IN = '''  sign in connection "CONN" as field "User name" with password field "Password"
  if the result is not empty then
    answer "Couldn't sign in:" && the result
    exit mouseUp
  end if
  showSignedIn'''

BROWSER_SIGN_IN = '''  put "Signing in, in your browser…" into field "Status"
  sign in connection "CONN"
  if the result is not empty then
    put empty into field "Status"
    answer "Couldn't sign in:" && the result
    exit mouseUp
  end if
  showSignedIn'''

WHO_AM_I = '''  whoAmI'''

SIGN_OUT = '''on mouseUp
  sign out connection "CONN"
  put empty into field "Reply"
  showSignedIn
end mouseUp'''

WHEN_NEEDED = '''  -- Sign in only if it isn't already, then ask.
  if not setting "Signed in" of connection "CONN" then
    sign in connection "CONN"
    if the result is not empty then
      answer "Couldn't sign in:" && the result
      exit mouseUp
    end if
  end if
  showSignedIn
  whoAmI'''

SIGN_IN_AGAIN = '''  -- RandomCard forgets its tokens; the browser stays signed in at the
  -- provider, so signing in again comes straight back without asking.
  sign out connection "CONN"
  put "Signing in again, in your browser…" into field "Status"
  put the seconds into started
  sign in connection "CONN"
  if the result is not empty then
    put empty into field "Status"
    answer "Couldn't sign in:" && the result
    exit mouseUp
  end if
  put "Signed in again in" && the seconds - started && "seconds, without a password." into field "Status"'''

BASIC_SCRIPT = r'''
-- httpbin checks the Basic credentials a request carries against the user
-- name and password in its own address: /basic-auth/USER/PASSWORD.
on mouseUp
  put "/" & urlEncode(field "Expected User") & "/" & urlEncode(field "Expected Password") into thePath
  set setting "User name" of connection "Basic Test" to field "User name"
  set setting "Password" of connection "Basic Test" to field "Password"
  put "GET" && setting "URL" of connection "Basic Test" & thePath & return & ¬
      "Authorization: Basic" && base64Encode(field "User name" & ":" & field "Password") & ¬
      "   (added by the connection)" into field "Sent"
  put url thePath with connection "Basic Test" into reply
  if the responseStatus is empty then
    put "Not sent:" && the result into field "Response Status"
  else
    put the responseStatus && "in" && the responseTime && "ms" into field "Response Status"
  end if
  put reply into field "Reply"
end mouseUp
'''

BUILD_HEADER_SCRIPT = r'''
-- Basic by hand: the user name and password, joined by a colon, in Base64.
on mouseUp
  put field "User name" & ":" & field "Password" into pair
  put "Authorization: Basic" && base64Encode(pair) into field "Header"
end mouseUp
'''

OWN_WAY_SCRIPT = r'''
-- The connection "httpbin" is of type None: it gives the address and adds
-- nothing. The header in the box is the script's own, sent as it is.
-- httpbin's /headers answers with the headers it got.
on mouseUp
  set the httpHeaders to field "Header"
  put "GET" && setting "URL" of connection "httpbin" & "/headers" & return & field "Header" into field "Sent"
  put url "/headers" with connection "httpbin" into reply
  -- Headers stay set until changed: clear them, so they don't go to the
  -- next server too.
  set the httpHeaders to empty
  if the responseStatus is empty then
    put "No answer:" && the result into field "Response Status"
  else
    put the responseStatus && "in" && the responseTime && "ms" into field "Response Status"
  end if
  put the pretty of json key "headers" of json reply into field "Reply"
end mouseUp
'''

SEVERAL_CARD_SCRIPT = r'''
on openCard
  put "httpbin:" && setting "URL" of connection "httpbin" & return & ¬
      "Postman Echo:" && setting "URL" of connection "Postman Echo" into field "Servers"
end openCard

-- The connection requests go to: the one named in the box.
function activeConnection
  return field "Active connection"
end activeConnection
'''

ASK_SCRIPT = r'''
-- The same path, to whichever server is active.
on mouseUp
  put "GET" && setting "URL" of connection activeConnection() & "/get?from=web-ideas" into field "Sent"
  put url "/get?from=web-ideas" with connection activeConnection() into reply
  if the responseStatus is empty then
    put "No answer:" && the result into field "Response Status"
  else
    put the responseStatus && "in" && the responseTime && "ms" into field "Response Status"
  end if
  put the pretty of json reply into field "Reply"
  if the result is not empty then answer "That didn't work:" && the result
end mouseUp
'''

PLAIN_HTTP_SCRIPT = r'''
-- Basic, to the server in the URL box. Over http, the connection only
-- signs in to this computer and the local network.
on mouseUp
  set setting "URL" of connection "Plain http" to field "URL"
  if the result is not empty then
    answer the result
    exit mouseUp
  end if
  set setting "Password" of connection "Plain http" to field "Password"
  put "GET" && setting "URL" of connection "Plain http" & "/basic-auth/ideas/web" & return & ¬
      "Authorization: Basic … (the user name and password)" into field "Sent"
  put url "/basic-auth/ideas/web" with connection "Plain http" into reply
  if the responseStatus is not empty then
    put "Sent, and the server answered" && the responseStatus & "." into field "Response Status"
  else
    put the result into field "Response Status"
  end if
end mouseUp
'''


def url_button(url):
    """A button that puts an address into the URL box and tries it."""
    return f'on mouseUp\n  put "{url}" into field "URL"\n  send "mouseUp" to button "Try"\nend mouseUp'


ERRORS_CARD_SCRIPT = r'''
-- Show one failure: the request, what the result said, what it means and
-- what a stack does about it.
on report theResult, sent, means, todo
  put sent into field "Sent"
  if theResult is empty then put "(empty)" into theResult
  put theResult into field "Result"
  put means into field "Means"
  put todo into field "To Do"
end report
'''


def errors_button(request, sent, means, todo):
    """A button on card 18: one request, then report what happened."""
    return (f'on mouseUp\n{request}\n  report the result, "{sent}", ¬\n      "{means}", ¬\n'
            f'      "{todo}"\nend mouseUp')


def build():
    global next_id
    next_id = 1
    main = {'id': new_id(), 'name': 'Main', 'script': BG_SCRIPT, 'picture': picture(), 'show_pict': True,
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

    def section(name, n, about, script='', about_height=60):
        """A card for section n of the guide: its title, where it is in the
        guide, and what it shows."""
        title = next(t for t in CONTENTS if t.startswith(f'{n}. '))
        part = [t for t in CONTENTS[:CONTENTS.index(title)] if t.startswith('Part')][-1].split(':')[0]
        p = card(name, script)
        p.append(label('Title', (20, 12, 620, 40), title, 20, bold=True))
        p.append(label('Where', (20, 40, 620, 56), f'{part}. WEB_GUIDE.md, section {n}.', 11,
                       text_style='italic'))
        p.append(label('About', (20, 60, 620, 60 + about_height), about, 12))
        p.append(label('Status', (220, 448, 620, 468), '', 11, align='Right', dont_save=True))
        return p

    # ----- Contents -----
    p = card('Contents')
    p.append(label('Title', (20, 16, 620, 56), 'Web Ideas', 32, align='Center', bold=True))
    p.append(label('Subtitle', (20, 58, 620, 78), 'Talking to the web, a card for each idea', 14,
                   align='Center', text_style='italic'))
    p.append(label('About', (20, 84, 620, 140),
                   'Each card is a section of WEB_GUIDE.md, and does that section\'s one thing. Click its buttons, '
                   'then read their scripts and copy what you need: choose the Button tool, double-click a '
                   'button, and click Script. For the stack\'s connections, click Connections… in Stack Info.', 12))
    p.append(field('Sections', (20, 146, 620, 436), '\n'.join(CONTENTS), 12, style='Scrolling',
                   auto_select=True, dont_wrap=True, script=CONTENTS_SCRIPT.strip('\n')))

    # ----- Part 1 -----
    def small(name, r, text):
        """A small bold label over a box."""
        return label(name, r, text, 11, bold=True)

    def sent_box(p, top):
        """What the request was: its method, address and anything else sent."""
        p.append(small('Sent Label', (20, top, 120, top + 16), 'Sent'))
        p.append(field('Sent', (20, top + 16, 620, top + 48), '', 11, style='Rectangle', dont_save=True))

    def status_box(p, r):
        """The response's status and how long it took."""
        p.append(field('Response Status', r, '', 11, style='Rectangle', dont_save=True))

    p = section('Get', 1, 'put url fetches an address and waits for the answer. Always check the result: it\'s '
                          'empty when it worked, and says what went wrong when it didn\'t. Change the URL to fetch '
                          'any address.', about_height=46)
    p.append(small('URL Label', (20, 112, 60, 128), 'URL'))
    p.append(entry('URL', (60, 108, 520, 132), 'https://api.chucknorris.io/jokes/random'))
    p.append(button('Get It', (530, 107, 620, 133), GET_SCRIPT))
    sent_box(p, 138)
    p.append(small('Received Label', (20, 192, 120, 208), 'Received'))
    status_box(p, (20, 208, 620, 226))
    p.append(small('Headers Label', (20, 230, 200, 246), 'the responseHeaders'))
    p.append(field('Headers', (20, 246, 250, 436), '', 10, style='Scrolling', dont_save=True))
    p.append(small('Body Label', (260, 230, 620, 246), 'The body (what put url gives)'))
    p.append(field('Body', (260, 246, 620, 436), '', 11, style='Scrolling', dont_save=True))

    p = section('JSON', 2, 'The answer is JSON: keys and their values in curly braces, lists of elements in '
                           'square brackets. key … of json reads a key. Edit the URL to try the service\'s other '
                           'addresses, and see what each answers.', about_height=46)
    p.append(small('URL Label', (20, 112, 60, 128), 'URL'))
    p.append(entry('URL', (60, 108, 500, 132), 'https://api.chucknorris.io/jokes/random'))
    p.append(button('Get and Read', (510, 107, 620, 133), JSON_SCRIPT))
    p.append(label('Addresses', (20, 136, 620, 202),
                   'https://api.chucknorris.io/jokes/random — a random joke\n'
                   '…/jokes/random?category=dev — a random joke from one category\n'
                   '…/jokes/categories — the categories, as a JSON list\n'
                   '…/jokes/search?query=computer — every joke with that word, under "result"\n'
                   '…/jokes/ and an id — one joke: each joke\'s own address is in its "url"', 11))
    p.append(field('Sent', (20, 204, 400, 220), '', 11, dont_save=True))
    status_box(p, (410, 204, 620, 220))
    for name, text, y, h in [('Value', 'key "value"', 226, 32), ('ID', 'key "id"', 260, 16),
                             ('Joke URL', 'key "url"', 278, 16)]:
        p.append(small(f'{name} Label', (20, y, 110, y + 16), text))
        p.append(field(name, (110, y, 620, y + h), '', 11, dont_save=True))
    p.append(small('Keys Label', (20, 298, 200, 314), 'the keys of json'))
    p.append(field('Keys', (20, 314, 200, 436), '', 11, style='Scrolling', dont_save=True))
    p.append(small('Body Label', (210, 298, 620, 314), 'the pretty of json: the whole answer'))
    p.append(field('Body', (210, 314, 620, 436), '', 11, style='Scrolling', dont_save=True))

    p = section('Send', 3, 'post sends a body to a server. Edit the JSON body, and Validate to check it and lay it out; '
                           'Post It sends it exactly as written. httpbin.org/post answers with everything it got, '
                           'so you see the request as the server saw it: the body is under "json".', about_height=46)
    p.append(small('URL Label', (20, 112, 60, 128), 'URL'))
    p.append(entry('URL', (60, 108, 520, 132), 'https://httpbin.org/post'))
    p.append(button('Post It', (530, 107, 620, 133), POST_SCRIPT))
    p.append(small('Body Label', (20, 140, 200, 156), 'The body: edit it'))
    p.append(button('Validate', (180, 138, 300, 160), PRETTY_SCRIPT))
    p.append(field('Body', (20, 164, 300, 436),
                   '{\n  "name": "Ada Lovelace",\n  "email": "ada@example.com",\n  "year": 1843,\n'
                   '  "languages": ["English", "French"]\n}', 11, style='Scrolling', lock=False))
    p.append(small('Sent Label', (310, 140, 620, 156), 'Sent'))
    p.append(field('Sent', (310, 156, 620, 188), '', 11, style='Rectangle', dont_save=True))
    p.append(small('Received Label', (310, 192, 620, 208), 'Received'))
    status_box(p, (310, 208, 620, 226))
    p.append(small('Received Body Label', (310, 230, 620, 246), 'The body, as the server read it ("json")'))
    p.append(field('Received Body', (310, 246, 620, 330), '', 11, style='Scrolling', dont_save=True))
    p.append(small('Reply Label', (310, 334, 620, 350), 'httpbin\'s whole answer'))
    p.append(field('Reply', (310, 350, 620, 436), '', 10, style='Scrolling', dont_save=True))

    p = section('Responsive', 4, 'put url waits. load url … with message doesn\'t: the script goes on, and the '
                                 'answer comes later as a message to the same button. The log shows the order '
                                 'things happen in.', about_height=46)
    p.append(small('URL Label', (20, 112, 60, 128), 'URL'))
    p.append(entry('URL', (60, 108, 430, 132), 'https://api.chucknorris.io/jokes/random'))
    p.append(button('Ask Without Waiting', (440, 107, 620, 133), RESPONSIVE_SCRIPT))
    sent_box(p, 138)
    p.append(small('Log Label', (20, 192, 120, 208), 'What happened'))
    p.append(field('Log', (20, 208, 620, 276), '', 11, style='Rectangle', dont_save=True))
    p.append(small('Joke Label', (20, 282, 120, 298), 'gotJoke put'))
    p.append(field('Joke', (20, 298, 620, 380), '', 13, style='Rectangle', dont_save=True))

    p = section('Pictures', 5, "An image part shows the picture at an address, loaded in the background: imageLoaded when it comes, imageFailed when it can't. Give any picture's address, or ask dog.ceo for one.", about_height=46)
    p.append(small('Picture Label', (20, 112, 100, 128), 'Picture URL'))
    p.append(entry('Picture URL', (100, 108, 480, 132), 'https://images.dog.ceo/breeds/akita/akita_hiking_in_shpella_e_pellumbasit.jpg'))
    p.append(button('Show It', (490, 107, 620, 133), SHOW_PICTURE_SCRIPT))
    p.append(button('A Dog from dog.ceo', (20, 140, 200, 166), DOG_SCRIPT))
    p.append(small('Sent Label', (210, 140, 620, 156), 'Sent to dog.ceo, and its answer'))
    p.append(field('Sent', (210, 156, 620, 172), '', 10, dont_save=True))
    p.append(field('Reply', (210, 172, 620, 204), '', 10, dont_save=True))
    p.append(image('Picture', (20, 210, 620, 436), PICTURE_IMAGE_SCRIPT, fit='Fit'))

    p = section('GraphQL', 6, 'GraphQL is one address, with the question in the body: to HyperTalk, a JSON post. jsonString, in the card script, keeps "JP" text. Check the answer\'s errors as well as the result.',
                GRAPHQL_CARD_SCRIPT, 46)
    p.append(small('Endpoint Label', (20, 112, 80, 128), 'Endpoint'))
    p.append(entry('Endpoint', (80, 108, 520, 132), 'https://countries.trevorblades.com/graphql'))
    p.append(button('Ask', (530, 107, 620, 133), GRAPHQL_SCRIPT))
    p.append(small('Query Label', (20, 140, 80, 156), 'Query'))
    p.append(field('Query', (80, 138, 620, 186),
                   'query ($code: ID!) {\n  country(code: $code) { name capital currency emoji }\n}', 11,
                   style='Scrolling', lock=False))
    p.append(small('Code Label', (20, 196, 80, 212), '$code'))
    p.append(entry('Code', (80, 192, 140, 216), 'JP'))
    p.append(field('Sent', (150, 196, 620, 212), '', 11, dont_save=True))
    status_box(p, (20, 222, 620, 240))
    p.append(small('Body Label', (20, 244, 300, 260), 'The body sent'))
    p.append(field('Body', (20, 260, 300, 436), '', 10, style='Scrolling', dont_save=True))
    p.append(small('Reply Label', (310, 244, 620, 260), 'The answer: data, or errors'))
    p.append(field('Reply', (310, 260, 620, 436), '', 10, style='Scrolling', dont_save=True))

    # ----- Part 2 -----
    p = section('Named Connection', 7, 'A named connection can be stored in the stack and used by scripts, for '
                                       'example: this stack\'s connection "Jokes" holds the address '
                                       'https://api.chucknorris.io, and a script uses it by its name, giving only the '
                                       'rest of the path. Open Stack Info and click Connections… to see it.',
                about_height=62)
    p.append(small('Script Label', (20, 128, 620, 144), 'The button\'s script asks'))
    p.append(label('Script', (20, 144, 620, 162), 'put url "/jokes/random" with connection "Jokes" into reply', 12,
                   text_font='Monaco'))
    p.append(button('Get a Joke', (20, 168, 180, 194), FIRST_CONNECTION_SCRIPT))
    sent_box(p, 200)
    status_box(p, (20, 254, 620, 272))
    p.append(field('Joke', (20, 278, 620, 380), '', 14, style='Rectangle', dont_save=True))

    p = section('Who Gives', 8, 'When you share a stack, its users may need settings of their own: their own server or '
                                'account. For each setting of a connection, the stack\'s author chooses who gives it:\n'
                                '• Fixed: the author\'s value; no one can change it.\n'
                                '• Default: the author\'s value, which each user may change.\n'
                                '• Open: no value until each user gives one.',
                WHO_GIVES_CARD_SCRIPT, 92)
    p.append(small('Setting Head', (20, 160, 90, 176), 'Setting'))
    p.append(small('Given Head', (95, 160, 165, 176), 'Given'))
    p.append(small('Value Head', (170, 160, 410, 176), 'Value'))
    p.append(small('Connection Head', (415, 160, 620, 176), 'of the connection "Echo"'))
    for name, given, y in [('Type', 'Fixed', 180), ('URL', 'Default', 210), ('Tenant', 'Open', 240)]:
        p.append(label(f'{name} Label', (20, y + 3, 90, y + 21), name, 12, bold=True))
        p.append(label(f'{name} Given', (95, y + 3, 165, y + 21), given, 12))
    p.append(field('Type Value', (170, 183, 410, 201), '', 12, dont_save=True))
    p.append(button('Try to Change It', (415, 180, 560, 204), CHANGE_TYPE_SCRIPT))
    p.append(entry('URL Value', (170, 210, 410, 234)))
    p[-1].update(dont_save=True, text_size=11, script=saved_box('URL'))
    p.append(button('Back to the Default', (415, 210, 560, 234), URL_DEFAULT_SCRIPT, text_size=11))
    p.append(entry('Tenant Value', (170, 240, 410, 264)))
    p[-1].update(dont_save=True, script=saved_box('Tenant'))
    p.append(label('Tenant Hint', (415, 243, 620, 261), 'Such as acme', 11,
                   text_style='italic'))
    p.append(label('Saving', (20, 268, 620, 284), 'A box saves when you leave it, or press Return.', 11,
                   text_style='italic'))
    p.append(button('Try It', (20, 290, 120, 316), TRY_ECHO_SCRIPT))
    p.append(field('Sent', (130, 288, 620, 320), '', 11, dont_save=True))
    p.append(field('Answer', (20, 324, 620, 360), '', 12, style='Rectangle', dont_save=True))
    p.append(label('Secrets', (20, 370, 620, 388), 'Passwords and keys are never stored in the stack: see card 9.', 12,
                   text_style='italic'))

    p = section('Settings Card', 9, 'RandomCard has no setup form of its own: the stack shows its own. This is '
                                    'the settings card for the connection "NASA", whose key each user gives. The '
                                    'key box is secure text: dots on screen, never saved in the stack.',
                SETTINGS_CARD_SCRIPT)
    p.append(label('Key Label', (20, 132, 80, 150), 'Key', 12, bold=True))
    p.append(secure('Key', (80, 128, 340, 152)))
    p.append(button('Save', (350, 128, 430, 154), SAVE_KEY_SCRIPT))
    p.append(button('Test', (440, 128, 520, 154), TEST_KEY_SCRIPT))
    p.append(button('Forget', (530, 128, 620, 154), FORGET_KEY_SCRIPT))
    p.append(label('Where', (20, 162, 620, 226),
                   'Get a key at api.nasa.gov: give your name and email under "Generate API Key", and the key '
                   'appears at once. Until then, DEMO_KEY works, shared by everyone: about 30 requests an hour. '
                   'Test asks APOD, the Astronomy Picture of the Day.', 12))
    p.append(button('Get a Key at api.nasa.gov', (20, 230, 250, 254),
                    'on mouseUp\n  open url "https://api.nasa.gov/"\n  if the result is not empty then answer the result\n'
                    'end mouseUp'))
    p.append(button("APOD's Documentation", (260, 230, 460, 254),
                    'on mouseUp\n  open url "https://github.com/nasa/apod-api"\n  if the result is not empty then '
                    'answer the result\nend mouseUp'))
    p.append(button('Remember the key on this computer', (20, 266, 400, 286), REMEMBER_KEY_SCRIPT, 'CheckBox',
                    auto_hilite=True, text_align='Left'))
    p.append(label('Remember Means', (20, 290, 620, 340),
                   'Unchecked, the key is kept until the stack closes, as a web page keeps a sign-in until its tab '
                   'closes: the next time, you type it again. Checked, it goes in this computer\'s secure store. '
                   'This is the connection\'s Remember setting.', 11))

    # ----- Part 3 -----
    p = section('Key', 10, 'The connection "NASA Key" is of type Key, sent as a query parameter named api_key. '
                           'The script gives the connection the key, and its requests need nothing more: the '
                           'connection adds the key, and only to requests under its URL.')
    p.append(label('Key Label', (20, 132, 60, 150), 'Key', 12, bold=True))
    p.append(secure('Key', (60, 128, 300, 152)))
    p.append(label('Key Hint', (20, 156, 300, 190), 'DEMO_KEY works for a few requests an hour; a free key of '
                                                     'your own comes from api.nasa.gov.', 11, text_style='italic'))
    p.append(button("Today's Picture", (20, 196, 180, 222), KEY_SCRIPT))
    p.append(reply((20, 232, 300, 436)))
    p.append(image('Picture', (310, 128, 620, 436), PICTURE_IMAGE_SCRIPT, fit='Fit'))

    p = section('Basic', 11, 'A Basic connection sends a user name and password with every request. "Basic Test" talks to httpbin.org, a free service for trying HTTP: its address /basic-auth/USER/PASSWORD lets in only those, 200 OK when they match and 401 Unauthorized when they don\'t.', about_height=62)
    p.append(small('Expects Label', (20, 128, 300, 144), 'What httpbin expects (it\'s in the address)'))
    p.append(label('Expected User Label', (20, 150, 110, 168), 'User name', 12))
    p.append(entry('Expected User', (110, 146, 300, 170), 'ideas'))
    p.append(label('Expected Password Label', (20, 178, 110, 196), 'Password', 12))
    p.append(entry('Expected Password', (110, 174, 300, 198), 'web'))
    p.append(small('Sends Label', (320, 128, 620, 144), 'What you send (the connection\'s settings)'))
    p.append(label('User Label', (320, 150, 410, 168), 'User name', 12))
    p.append(entry('User name', (410, 146, 620, 170), 'ideas'))
    p.append(label('Password Label', (320, 178, 410, 196), 'Password', 12))
    p.append(secure('Password', (410, 174, 620, 198)))
    p.append(button('Try', (20, 206, 120, 232), BASIC_SCRIPT))
    p.append(label('Try Means', (130, 210, 620, 228), 'Type web as your password to be let in, anything else to '
                                                      'be refused.', 11, text_style='italic'))
    sent_box(p, 238)
    p.append(small('Received Label', (20, 292, 120, 308), 'Received'))
    status_box(p, (20, 308, 620, 326))
    p.append(field('Reply', (20, 330, 620, 436), '', 11, style='Scrolling', dont_save=True))

    def provider_boxes(p, top):
        for i, name in enumerate(['Provider URL', 'Client ID', 'Service URL']):
            y = top + i * 28
            p.append(label(f'{name} Label', (20, y + 4, 120, y + 22), name, 12, bold=True))
            p.append(entry(name, (120, y, 620, y + 24)))

    conn = 'Password Sign-In'
    p = section('OAuth Password', 12,
                'OAuth signs in once at a provider for a token, which RandomCard keeps, sends and refreshes. '
                'No public provider takes a stranger\'s app, so the OAuth cards need one of your own: see '
                '"Trying OAuth with a provider of your own" in WEB_GUIDE.md.',
                oauth_card_script(conn))
    provider_boxes(p, 126)
    p.append(label('User Label', (20, 216, 120, 234), 'User name', 12, bold=True))
    p.append(entry('User name', (120, 212, 300, 236)))
    p.append(label('Password Label', (20, 244, 120, 262), 'Password', 12, bold=True))
    p.append(secure('Password', (120, 240, 300, 264)))
    p.append(button('Sign In', (320, 212, 420, 238), oauth_button(conn, PASSWORD_SIGN_IN)))
    p.append(button('Sign Out', (430, 212, 530, 238), SIGN_OUT.replace('CONN', conn)))
    p.append(button('Who Am I', (320, 242, 420, 268), oauth_button(conn, WHO_AM_I)))
    p.append(button('Keep me signed in', (430, 244, 620, 266), KEEP_SIGNED_IN_SCRIPT, 'CheckBox', auto_hilite=True,
                    text_align='Left'))
    p.append(reply((20, 276, 620, 436)))
    cards[-1]['script'] = cards[-1]['script'].replace(
        'on openCard\n', 'on openCard\n  set the hilite of button "Keep me signed in" to '
                         '(setting "Remember" of connection "Password Sign-In" is "On this computer")\n', 1)

    conn = 'Browser Sign-In'
    p = section('OAuth Browser', 13,
                'With the Authorization code grant you sign in on the provider\'s own page, in your web browser, '
                'and the stack never sees how. The second button signs in only if it isn\'t already, then asks '
                'who signed in. Needs a provider of your own: see WEB_GUIDE.md.', oauth_card_script(conn))
    provider_boxes(p, 126)
    p.append(button('Sign In in the Browser', (20, 212, 220, 238), oauth_button(conn, BROWSER_SIGN_IN)))
    p.append(button('Who Am I, Signing In If Needed', (230, 212, 470, 238), oauth_button(conn, WHEN_NEEDED)))
    p.append(button('Sign Out', (480, 212, 620, 238), SIGN_OUT.replace('CONN', conn)))
    p.append(reply((20, 248, 620, 436)))

    conn = 'Single Sign-On'
    p = section('Single Sign-On', 14,
                'Single sign-on is the provider\'s job: the browser remembers that you\'re signed in there. Sign '
                'in, then click the second button: it signs out of RandomCard\'s tokens and signs in again, and '
                'the browser comes straight back without asking for a password.', oauth_card_script(conn))
    provider_boxes(p, 126)
    p.append(button('Sign In in the Browser', (20, 212, 220, 238), oauth_button(conn, BROWSER_SIGN_IN)))
    p.append(button('Sign Out, Then In Again', (230, 212, 450, 238), oauth_button(conn, SIGN_IN_AGAIN)))
    p.append(label('Company', (20, 252, 620, 330),
                   '"Sign in with your company account" works the same way: the company\'s system sits behind the '
                   'provider, and the provider\'s page shows a button for it. That\'s set up at the provider; the '
                   'stack and its connection don\'t change.', 12))

    p = section('Own Way', 15, "Some services want a header no connection type makes, such as a signature. The script builds it and sets the httpHeaders; the connection (type None) only gives the address. Here, Basic built by hand or any header you type, sent to httpbin's /headers, which shows what it got.",
                about_height=62)
    p.append(label('User Label', (20, 132, 110, 150), 'User name', 12))
    p.append(entry('User name', (110, 128, 300, 152), 'ideas'))
    p.append(label('Password Label', (20, 160, 110, 178), 'Password', 12))
    p.append(secure('Password', (110, 156, 300, 180)))
    p.append(button('Build the Header', (320, 128, 480, 154), BUILD_HEADER_SCRIPT))
    p.append(label('Build Means', (320, 156, 620, 186), 'The user name and password, joined by a colon, in Base64.',
                   11, text_style='italic'))
    p.append(small('Header Label', (20, 188, 400, 204), 'The header: edit it, or build it'))
    p.append(entry('Header', (20, 204, 520, 228), 'X-My-Token: 12345'))
    p.append(button('Send It', (530, 203, 620, 229), OWN_WAY_SCRIPT))
    sent_box(p, 234)
    status_box(p, (20, 288, 620, 306))
    p.append(small('Reply Label', (20, 310, 400, 326), 'The headers httpbin got'))
    p.append(field('Reply', (20, 326, 620, 436), '', 10, style='Scrolling', dont_save=True))

    # ----- Part 4 -----
    p = section('Several Servers', 16, 'A service often runs on several servers: your own computer, a test server, the real one. Make each a connection, and send the same requests to whichever is active. Two echo services stand in here: both answer /get with the address they were asked.',
                SEVERAL_CARD_SCRIPT, 62)
    p.append(small('Servers Label', (20, 128, 400, 144), 'The servers: a connection each'))
    p.append(field('Servers', (20, 144, 620, 178), '', 11, style='Rectangle', dont_save=True))
    p.append(label('Active Label', (20, 190, 150, 208), 'Active connection', 12, bold=True))
    p.append(field('Active connection', (150, 186, 330, 210), 'httpbin', 12, style='Rectangle', lock=False,
                   choices='httpbin\nPostman Echo'))
    p.append(button('Ask', (340, 185, 440, 211), ASK_SCRIPT))
    p.append(label('Ask Means', (450, 186, 620, 210), 'Choose with ▼, then Ask.', 11, text_style='italic'))
    sent_box(p, 216)
    status_box(p, (20, 270, 620, 288))
    p.append(field('Reply', (20, 292, 620, 436), '', 10, style='Scrolling', dont_save=True))

    p = section('Plain http', 17, "Plain http:// isn't encrypted: anyone in between can read it, a password too. So a connection that signs in uses http only to this computer and your local network (.local names, 192.168.…, 10.…). Anywhere else it needs https, and the request isn't sent.",
                about_height=62)
    p.append(small('Try Label', (20, 128, 620, 144), 'Try a server: the connection "Plain http" signs in with Basic'))
    p.append(button('Internet, http', (20, 148, 170, 172), url_button('http://httpbin.org')))
    p.append(button('Internet, https', (180, 148, 330, 172), url_button('https://httpbin.org')))
    p.append(button('This computer, http', (340, 148, 520, 172), url_button('http://localhost:8080')))
    p.append(label('URL Label', (20, 184, 110, 202), 'URL', 12, bold=True))
    p.append(entry('URL', (110, 180, 520, 204), 'http://httpbin.org'))
    p.append(button('Try', (530, 179, 620, 205), PLAIN_HTTP_SCRIPT))
    p.append(label('Password Label', (20, 212, 110, 230), 'Password', 12, bold=True))
    p.append(secure('Password', (110, 208, 300, 232)))
    p.append(label('Password Means', (310, 212, 620, 230), 'Type web: httpbin\'s test password.', 11,
                   text_style='italic'))
    sent_box(p, 238)
    p.append(small('Received Label', (20, 292, 120, 308), 'What happened'))
    p.append(field('Response Status', (20, 308, 620, 360), '', 11, style='Rectangle', dont_save=True))
    p.append(label('Local Means', (20, 366, 620, 420),
                   'This computer, http: with nothing running on port 8080 the result is that the connection was '
                   'refused, which shows the request was sent. Over http to httpbin it isn\'t sent at all.', 11,
                   text_style='italic'))

    p = section('Errors', 18, 'Every request sets the result: empty when it worked, and otherwise what went wrong. '
                              'Each button makes one thing go wrong, and the card shows the request, what the result '
                              'says, what it means and what a stack does. (A real stack shows the result in a '
                              'dialog: it can be long.)', ERRORS_CARD_SCRIPT, 62)
    failures = [
        ('Not Set Up', '  get url "/" with connection "Not Set Up"',
         'GET / with the connection Not Set Up, whose key no one has given',
         'A setting the connection needs is missing. Nothing was sent.', 'Go to the settings card.'),
        ('Not Signed In', '  get url "/" with connection "Never Signed In"',
         'GET / with the connection Never Signed In, an OAuth connection',
         'There is no token: never signed in, or the refresh token ran out. Nothing was sent.',
         'Sign in again.'),
        ('401', '  get url "https://httpbin.org/status/401"', 'GET https://httpbin.org/status/401',
         'The server refused the credentials, or there were none.', 'Ask for the password or key again.'),
        ('403', '  get url "https://httpbin.org/status/403"', 'GET https://httpbin.org/status/403',
         'Signed in, but not allowed to do this.', 'Tell the user: their account needs the right.'),
        ('404', '  get url "https://httpbin.org/status/404"', 'GET https://httpbin.org/status/404',
         'Nothing is at that address.', 'Check the URL setting and the path.'),
        ('No Such Server', '  get url "https://no-such-server.invalid/"', 'GET https://no-such-server.invalid/',
         'The name doesn\'t lead to a server: a typo, or no network.', 'Check the address and the network.'),
        ('Too Slow', '  set the httpTimeout to 2\n  get url "https://httpbin.org/delay/5"\n  put the result into r\n'
                     '  set the httpTimeout to 15\n  report r, "GET https://httpbin.org/delay/5, with the httpTimeout '
                     'at 2 seconds", "The server took longer than the httpTimeout.", "Try again, or raise the '
                     'httpTimeout for a slow server."\n  exit mouseUp', '', '', ''),
        ('It Works', '  get url "https://httpbin.org/get"', 'GET https://httpbin.org/get',
         'Nothing went wrong.', 'Go on with the answer, in it.'),
    ]
    for i, (name, request, sent, means, todo) in enumerate(failures):
        y = 128 + i * 32
        p.append(button(name, (20, y, 160, y + 26), errors_button(request, sent, means, todo)))
    for i, (name, text) in enumerate([('Sent', 'Sent'), ('Result', 'the result'), ('Means', 'It means'),
                                      ('To Do', 'What a stack does')]):
        y = 128 + i * 76
        p.append(small(f'{name} Label', (180, y, 620, y + 16), text))
        p.append(field(name, (180, y + 16, 620, y + 70), '', 11, style='Rectangle', dont_save=True))

    p = section('What Not To Do', 19, 'Each of these keeps a user\'s secrets safe or their patience intact.',
                about_height=20)
    p.append(label('List', (20, 84, 620, 290),
                   '• Don\'t put secrets in the stack: not in a saved field, a script or a custom property. Use the '
                   'connection\'s secret settings, which are never in the file.\n'
                   '• Make a password field Secure Text and Don\'t Save: dots on screen, no copying, and empty in '
                   'the file.\n'
                   '• Don\'t build the Authorization header yourself when a type does it.\n'
                   '• Don\'t turn on Scripts read secrets or Sign in over http: Anywhere unless the stack needs '
                   'it.\n'
                   '• Don\'t show users raw errors in a tiny field. Use a dialog.\n'
                   '• Don\'t ask for a password in a chain of ask dialogs. Give users one settings card with all the '
                   'fields.', 12))
    p.append(label('Secrets', (20, 240, 620, 300),
                   'A script can set a secret setting, but reading one back stops the script with an error, '
                   'unless the connection\'s Scripts read secrets is Yes. So a settings card never shows a saved '
                   'password or key: its box starts empty.', 12, text_style='italic'))

    # The boxes a request fills (what was sent, what came back) are
    # unlocked, so their text can be selected and copied: in HyperCard a
    # locked field's clicks go to its script instead.
    for c in cards:
        for part in c['parts']:
            if part['kind'] == 'Field' and part.get('dont_save') and not part.get('secure_text') \
                    and part['name'] != 'Status':
                part['lock_text'] = False

    stack = {'format': 1, 'name': 'Web Ideas', 'script': STACK_SCRIPT.strip('\n'), 'width': WIDTH,
             'height': HEIGHT, 'next_id': next_id, 'backgrounds': [main], 'connections': CONNECTIONS,
             'cards': cards}
    return stack


if __name__ == '__main__':
    stack = build()
    with open('examples/Web Ideas.rcstack', 'w') as f:
        json.dump(stack, f, indent=2, ensure_ascii=False)
    print('wrote examples/Web Ideas.rcstack:', len(stack['cards']), 'cards')
