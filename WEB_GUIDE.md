# Talking to the web: a guide by example

HyperCard stacks lived on one computer. A RandomCard stack can talk to
services on the web: fetch a joke, look up a color, list a server's
movies, sign in to a company's system. This guide is for HyperTalk
developers who are new to all of that. Each section starts from
something you want to do and gives the whole recipe: what to set up, the
script, and what to do when it doesn't work.

Every section has a working card in the **Web Ideas** stack
(`examples/Web Ideas.rcstack`), in the same order: click its buttons,
then read their scripts and copy what you need.

The words are explained as they come up. [HYPERTALK.md](HYPERTALK.md) has
the full reference ("The web: REST and JSON"), and
[WEB_SECURITY.md](WEB_SECURITY.md) explains why things are built the way
they are.

**Contents**

- Part 1, the web without signing in
  1. [Get something from the web](#1-get-something-from-the-web)
  2. [Read the JSON that comes back](#2-read-the-json-that-comes-back)
  3. [Send something to a server](#3-send-something-to-a-server)
  4. [Keep the stack responsive while it waits](#4-keep-the-stack-responsive-while-it-waits)
  5. [Show pictures from the web](#5-show-pictures-from-the-web)
  6. [Ask a GraphQL server](#6-ask-a-graphql-server)
- Part 2, connections
  7. [Named connections: use a service by its name](#7-named-connections-use-a-service-by-its-name)
  8. [Sharing a stack: which settings each user can change](#8-sharing-a-stack-which-settings-each-user-can-change)
- Part 3, signing in
  9. [A key of your own](#9-a-key-of-your-own)
  10. [A user name and password (Basic)](#10-a-user-name-and-password-basic)
  11. [OAuth: signing in with your stack's own sign-in card](#11-oauth-signing-in-with-your-stacks-own-sign-in-card)
  12. [OAuth: "Sign in with…" in the browser](#12-oauth-sign-in-with-in-the-browser)
  13. [Company sign-in and single sign-on](#13-company-sign-in-and-single-sign-on)
  14. [A service that signs in its own way](#14-a-service-that-signs-in-its-own-way)
- Part 4, the rest
  15. [Several servers: development, test and the real one](#15-several-servers-development-test-and-the-real-one)
  16. [A server on your own network, over http](#16-a-server-on-your-own-network-over-http)
  17. [When things go wrong](#17-when-things-go-wrong)
  18. [What not to do](#18-what-not-to-do)
- [Trying OAuth with a provider of your own](#trying-oauth-with-a-provider-of-your-own)

---

## Part 1: the web without signing in

### 1. Get something from the web

A web service (a web API) is a server that answers addresses with data
instead of pages. You ask by fetching an address, as a browser does:

```hypertalk
on mouseUp
  put url "https://api.chucknorris.io/jokes/random" into reply
  if the result is not empty then
    answer "That didn't work:" && the result
    exit mouseUp
  end if
  put reply into field "Joke"
end mouseUp
```

- `put url … into x` fetches the address (an HTTP GET) and waits for the
  answer. `get url …` puts it into `it`.
- **Always check `the result`.** It's empty when it worked. Otherwise
  it's the server's status, such as `404 Not Found`, or what went wrong,
  such as no network. The server's reply is still in `reply` for you to
  read; servers often explain the problem there.
- A slow server holds the script until `the httpTimeout` (in seconds)
  runs out. Command-period (Ctrl-period) stops the wait.

The answer usually isn't text to show; it's JSON.

### 2. Read the JSON that comes back

JSON is how most services send data. It looks like this:

```json
{ "value": "Chuck Norris counted to infinity. Twice.",
  "categories": ["math"],
  "author": { "name": "Ada", "city": "London" } }
```

Curly braces hold **keys** and their values; square brackets hold a list
of **elements**. HyperTalk reads them with `key` and `element`:

```hypertalk
put key "value" of json reply into field "Joke"
put element 1 of key "categories" of json reply into theCategory
put key "city" of key "author" of json reply into theCity
put the number of elements of json key "categories" of json reply into n
put the keys of json reply into field "Keys"    -- one a line
put the pretty of json reply into field "Raw"   -- indented, for reading
```

Read a path from the inside out: `key "city" of key "author"` is the
author's city. Elements count from 1, and `last` works too. A key that
isn't there gives empty, so a script can test for it.

A list of results is read with a loop:

```hypertalk
put key "results" of json reply into movies
repeat with i = 1 to the number of elements of json movies
  put key "title" of element i of json movies & return after field "Titles"
end repeat
```

### 3. Send something to a server

Fetching is GET. To make or change something, a script sends a **body**,
usually JSON, with another method:

```hypertalk
on mouseUp
  put "{}" into body
  set key "name" of json body to field "Name"
  set key "email" of json body to field "Email"
  post body to url "https://httpbin.org/post"
  if the result is not empty then answer the result
  put the pretty of json it into field "Reply"
end mouseUp
```

- `post B to url U` makes something, `put B to url U` replaces it, `patch
  B to url U` changes part of it, and `delete url U` removes it. A
  service's documentation says which one each address wants. For a method
  with no command of its own, use `request "OPTIONS" to url U`.
- `set key … of json body` builds JSON in a variable, so you don't type
  quotes and commas by hand.
- **Values that look like numbers become numbers.** `set key "year" of
  json body to 1984` sends the number 1984. A title that happens to be
  "1984" needs to stay text: give it as a JSON string in quotes. The
  `jsonString` function in section 6 does that.
- A body goes as `application/json` when it's JSON. To send something
  else, say so: `set the httpHeaders to "Content-Type: text/csv"`.
- Some services want a web form instead of JSON: `formEncode` builds one.

**Headers** are extra lines that go with a request, such as what kind of
answer you want. Set them before the request; they go with every request
until changed:

```hypertalk
set the httpHeaders to "Accept: application/json" & return & "Accept-Language: en"
```

After a request, `the responseStatus`, `the responseHeaders` and `the
responseTime` (in milliseconds) say how it went.

### 4. Keep the stack responsive while it waits

`put url` waits, and the user can't do anything until the answer comes.
For something slow, or several requests at once, add `with message`: the
script goes on, and the answer comes later as a message to the same
object:

```hypertalk
on mouseUp
  put "Loading…" into field "Status"
  load url "https://api.chucknorris.io/jokes/random" with message "gotJoke"
end mouseUp

on gotJoke theURL, reply
  if the result is not empty then
    put "That didn't work:" && the result into field "Status"
    exit gotJoke
  end if
  put empty into field "Status"
  put key "value" of json reply into field "Joke"
end gotJoke
```

Every request takes `with message`: `post body to url U with message
"saved"` too. The handler gets the address and the reply, and `the result`
says how it went, as before.

### 5. Show pictures from the web

An image part shows a picture from an address. It loads in the
background, so the script never waits:

```hypertalk
put key "poster" of json movie into image "Poster"
set the fit of image "Poster" to fill
```

When the picture comes, the image is sent `imageLoaded`; when it can't
come, `imageFailed source, why`. Put a handler in the image's script to
show a placeholder or an error.

### 6. Ask a GraphQL server

Some services speak GraphQL: one address, and the question is in the
body. To HyperTalk it's a JSON post like any other:

```hypertalk
function graphQL query, vars
  put "{}" into body
  set key "query" of json body to jsonString(query)
  if vars is empty then put "{}" into vars
  set key "variables" of json body to vars
  post body to url "https://example.com/graphql"
  if the result is not empty then return "Error:" && the result
  if key "errors" of json it is not empty then
    return "Error:" && key "message" of element 1 of key "errors" of json it
  end if
  return key "data" of json it
end graphQL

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
```

A GraphQL server answers 200 even when the question was wrong, so check
its `errors` as well as `the result`. (A built-in `graphql` command is on
the roadmap.)

---

## Part 2: connections

### 7. Named connections: use a service by its name

A named **connection** can be stored in the stack and used by its scripts:
it holds a service's address, and a script uses the service by giving the
connection's name and the rest of the path. Writing the full address in
every script gets old, and it's wrong the day the service moves. A
connection is also where signing in lives (Part 3), so even an open
service is worth one.

1. Open **Stack Info** and click **Connections…**.
2. Click **+** below the list of connections. Name it, say `Jokes`, and give a description
   ("The joke service").
3. Leave its **Type** as None (no sign-in) and give its **URL**, the
   base address every request starts with:
   `https://api.chucknorris.io`.

Now scripts name the connection and give only the rest of the path:

```hypertalk
put url "/jokes/random" with connection "Jokes" into reply
post body to url "/jokes" with connection "Jokes"
load url "/jokes/random" with connection "Jokes" with message "gotJoke"
```

A path is added to the connection's URL. A full address (`https://…`) is
used as it is.

### 8. Sharing a stack: which settings each user can change

You'll give your stack to other people, and they may not use the same
server, or may have their own accounts. In the Connections window, every
setting has **Given** set to one of:

- **Fixed:** your value, the same for everyone. Use it for a public
  service's address, or the type when only one way of signing in makes
  sense.
- **Default:** your value, which each user may change. Use it for a
  server address most people share but some won't.
- **Open:** each user gives it. Use it for anything personal, like the
  address of their own server.

Secrets (passwords, keys, client secrets) are always each user's own.
They're never saved in the stack, so a stack is safe to share: each copy
holds only its own user's settings.

How long what a user gives is kept is the connection's **Remember**
setting, as a web app keeps a sign-in in session storage unless you tick
"Keep me signed in":

- **This session,** the default: until the stack closes, their server's
  address and user name as well as their password. Nothing of theirs is
  written to the stack's file, and the next time it opens, they give it
  again.
- **On this computer:** their values are saved in their copy of the
  stack, and their secrets in the computer's secure store (the Keychain
  on the Mac, Credential Manager on Windows, the Secret Service on
  Linux), so they're there the next time.

Leave it a Default, and give users the choice on the settings card with
a checkbox:

```hypertalk
-- A "Keep me signed in" checkbox
on mouseUp
  if the hilite of me then
    set setting "Remember" of connection "Movies" to "On this computer"
  else
    set setting "Remember" of connection "Movies" to "This session"
  end if
end mouseUp
```

Changing it moves what's already kept, so ticking the box after signing
in still keeps the user signed in.

The Type can be left open too. Then one stack serves a user whose server
needs no sign-in and another whose server needs a password.

You can add **settings of your own** to a connection, such as a tenant
name or which of a user's systems to show; they're kept and read just like
the built-in ones.

Every connection also has **Headers**: lines of `Name: value` sent with
every request to it, such as `Accept: application/json` or a version a
service asks for. A header value can include `{{$guid}}` for a fresh id
on each request, and `{{$timestamp}}` for the time.

#### A settings card

So how does each user give the settings that are theirs? RandomCard
doesn't show a setup form of its own: your stack decides what its users
see. A request on a connection that isn't set up isn't sent;
`the result` says what's missing, and your stack shows its settings card:

```hypertalk
on mouseUp
  put url "/videos" with connection "Movies" into reply
  if the result contains "isn't set up" then
    answer "Please set up the server first."
    go card "Settings"
    exit mouseUp
  end if
  ...
end mouseUp
```

The settings card reads and saves settings with `setting … of connection`:

```hypertalk
-- On the Settings card
on openCard
  put setting "URL" of connection "Movies" into field "Server"
  put setting "User name" of connection "Movies" into field "User name"
end openCard

-- The Save button
on mouseUp
  set setting "URL" of connection "Movies" to field "Server"
  if the result is not empty then answer the result -- why it was refused
  set setting "User name" of connection "Movies" to field "User name"
  set setting "Password" of connection "Movies" to field "Password"
  answer "Saved."
end mouseUp
```

- Make the password field **Secure Text** and **Don't Save** (both in
  Field Info). Secure Text shows dots, can't be copied, and Find skips
  it. Don't Save keeps it out of the stack's file: it's saved empty, so
  the password is gone once the stack closes.
- A setting that can't be set (a Fixed one, or not one of a choice's
  values) leaves the script running and `the result` says why. Show it.
- `set setting "URL" of connection "Movies" to empty` goes back to your
  default.
- Give the card a **Test** button that makes one harmless request and
  shows the result in a dialog, so users find out at once whether it
  works.

---

## Part 3: signing in

Most services want to know who's asking. How they ask differs, and the
connection's **Type** says which way. Whatever the type, the rule is the
same: **your scripts never handle the credential on each request.** The
connection adds it to every request under its URL, and to nothing else,
so a secret can't leak to another server by mistake.

### 9. A key of your own

Many services give each user an **API key** of their own: a long string
you get from the service's website, which identifies your account.

1. Set the connection's Type to **Key**.
2. The service's documentation says how the key is sent. Set **Send as**:
   - **Bearer:** as `Authorization: Bearer <key>`, the standard way.
   - **Header:** in a header of the service's own; give its name in **Key
     name**, such as `X-API-Key`.
   - **Query:** in the address, as `?key=…`; give the parameter's name in
     **Key name**.
3. Leave **Key** to each user (Given: Open), and give them a field for it,
   Secure Text and Don't Save.

Requests need nothing more: the connection adds the key, and the request
itself never mentions it. How long the connection keeps the key is up to
your stack. The Web Ideas card keeps it only in the field: each button
gives it to the connection for its one request, then takes it back.

```hypertalk
on mouseUp
  set setting "Key" of connection "Weather" to field "Key"
  put url "/forecast?city=Paris" with connection "Weather" into reply
  put the result into problem
  set setting "Key" of connection "Weather" to empty
  if problem is not empty then answer "That didn't work:" && problem
  ...
end mouseUp
```

To keep it instead, set it once, on a settings card (section 8); the
connection's **Remember** says whether it lasts until the stack closes or
stays on this computer.

### 10. A user name and password (Basic)

Some servers, often your own or your company's, want a user name and
password on every request (HTTP Basic authentication).

1. Set the connection's Type to **Basic**.
2. On the settings card, set **User name** and **Password** (section 8).

That's all: each request carries them. Basic sends the password with
every request, so a Basic connection only signs in over https, apart from
your own computer and local network (section 16).

### 11. OAuth: signing in with your stack's own sign-in card

Bigger systems don't take a password on every request. You sign in once
at an **identity provider** (Keycloak, Okta, Microsoft Entra ID, Auth0, a
service's own) and get a **token**, a pass that expires after a few
minutes. Requests carry the token, and when it runs out a **refresh
token** gets a new one without asking the user again. This is OAuth.

RandomCard does all of the token work. Your stack only signs in.

**What to ask the provider's administrator for** (or set up yourself):

- The provider's address, its **issuer**, such as
  `https://login.example.com/realms/movies`.
- A **client**: the provider's record of your app. Ask for a *public*
  client (an app on people's computers can't keep a secret) with "direct
  access grants" (the Password grant) allowed. Its **Client ID** is what
  you need.

**The connection:**

| Setting | Value |
|---|---|
| Type | OAuth |
| URL | the service's own address, such as `https://movies.example.com` |
| Grant | Password |
| Provider URL | the issuer |
| Client ID | your client's id |
| Scopes | `openid offline_access` (ask the administrator; `offline_access` keeps the user signed in across days) |

Make those Fixed or Default, as suits your users (section 8).

**The sign-in card:** fields for the user name and password (the
password Secure Text and Don't Save, section 8), and a Sign In button:

```hypertalk
on mouseUp
  sign in connection "Movies" as field "User name" with password field "Password"
  if the result is not empty then
    answer "Couldn't sign in:" && the result  -- such as "Invalid user credentials"
    exit mouseUp
  end if
  go card "Movies"
end mouseUp
```

And a Sign Out button: `sign out connection "Movies"`.

RandomCard sends the password to the provider once and keeps only the
tokens: until the stack closes, or, when the connection's Remember is On
this computer, in the secure store, so the user stays signed in after
quitting (section 8).
Where your stack keeps the password, if anywhere, is up to you. Not
keeping it is safest: the refresh token keeps the user signed in, and
when that runs out too, the stack asks again.

**Knowing whether the user is signed in:**

```hypertalk
if not setting "Signed in" of connection "Movies" then go card "Sign In"
```

`setting "Token expires"` says when the current token expires, counted as
`the seconds` counts; you never need to act on it, since RandomCard
refreshes the token itself.

The Password grant is the simplest kind of OAuth, but the provider never
gets to show its own sign-in page, so it can't ask for a second factor.
Many providers turn it off. Section 12 is the modern way.

### 12. OAuth: "Sign in with…" in the browser

With the **Authorization code** grant, the user signs in on the
provider's own page, in their usual web browser: with a password, a
passkey, a code from their phone, whatever the provider asks. Your stack
never sees any of it. This is how "Sign in with Google" works in desktop
apps.

**What to ask the administrator for:** a *public* client with the
"standard flow" (authorization code) allowed, **PKCE** required with
method S256, and the redirect URI `http://127.0.0.1/*`. (After signing
in, the provider sends the browser back to RandomCard, which listens
once on this computer, on a port of its own. PKCE makes sure a code that
leaks on the way is no use to anyone else.)

**The connection:** as in section 11, with **Grant** set to
`Authorization code`.

**The sign-in card:** no user name or password fields. Just a button:

```hypertalk
on mouseUp
  put "Signing in, in your browser…" into field "Status"
  sign in connection "Movies"
  if the result is not empty then
    put empty into field "Status"
    answer "Couldn't sign in:" && the result
    exit mouseUp
  end if
  put "Signed in." into field "Status"
end mouseUp
```

The browser opens at the provider. The script waits, as it does for
`answer`, until the user has signed in and the browser comes back
("RandomCard is signed in… You can close this tab"). Command-period stops the wait,
and after 5 minutes `the result` says the sign-in took too long.

If the browser shows an error from the provider and never comes back,
the client isn't set up to allow the `http://127.0.0.1` redirect; the
user stops the wait with Command-period, and the administrator fixes the
client.

**Signing in only when needed.** Rather than a separate step, a stack can
sign in the first time a request needs it:

```hypertalk
-- In the stack script
function signedIn conn
  if setting "Signed in" of connection conn then return empty
  sign in connection conn
  return the result
end signedIn

-- Before a request
get signedIn("Movies")
if it is not empty then
  answer "Couldn't sign in:" && it
  exit mouseUp
end if
put url "/api/me" with connection "Movies" into me
```

### 13. Company sign-in and single sign-on

**Single sign-on (SSO)** means signing in once and being signed in to
every app that uses the same provider. It's the provider's job, not
your stack's, and section 12 already gets it: the browser remembers that
the user is signed in at the provider. A user who signed in to another
app at the same provider this morning clicks Sign In in your stack, the
browser opens, and it comes straight back without asking.

**"Sign in with your company account"** works the same way. The company's
system (Microsoft Entra ID, Okta, Google Workspace, an older SAML system)
sits behind the provider, and the provider's sign-in page shows a button
for it. That's set up entirely at the provider; your stack and its
connection don't change, and they never see SAML or anything else
behind the provider.

What's not built yet (see ROADMAP.md, item 8): `sign out connection`
forgets RandomCard's tokens but leaves the browser signed in at the
provider, so the next sign-in doesn't ask; options to send the provider
hints such as which company sign-in to use; and reading the user's name
from the sign-in.

### 14. A service that signs in its own way

The types cover the common ways. For anything else, sign requests
yourself:

- **Your own header.** Set the connection's Type to None and build the
  header in the script. Anything you put in `the httpHeaders` or a
  connection's Headers is sent as it is, `Authorization` included:

  ```hypertalk
  put setting "User name" of connection "Legacy" into user
  set the httpHeaders to "Authorization: Basic" && base64Encode(user & ":" & field "Password")
  ```

- **Reading secrets in a script.** A secret setting can be read only when
  the connection's **Scripts read secrets** setting is Yes (it's No unless
  you change it). Turn it on only for a stack that has to compute a
  signature from its secret.
- **Tokens you got some other way.** On an OAuth connection, a script can
  set `setting "Access token"` and `setting "Refresh token"` to tokens it
  got itself, and RandomCard uses and refreshes them from then on.

---

## Part 4: the rest

### 15. Several servers: development, test and the real one

A developer usually has several copies of a service: one on their own
computer, a test server, the real one. Make each a connection of its own,
and keep the name of the one in use in a field:

```hypertalk
function activeConnection
  return field "Active connection" of card "Settings"
end activeConnection

put url "/movies" with connection activeConnection() into reply
```

A script can make and remove connections too, for a settings card that
lists servers with New, Edit and Delete buttons:

```hypertalk
put the connections into field "Servers"     -- one a line
create connection "Test server"
set setting "URL" of connection "Test server" to "https://test.example.com"
delete connection "Test server"              -- forgets its secrets too
```

### 16. A server on your own network, over http

Plain `http://` is unencrypted: anyone on the network between you and
the server can read what's sent. So a connection that signs in (Key,
Basic, OAuth) only does it over http to this computer (`localhost`,
`127.0.0.1`) and your local network (`.local` names, addresses like
`192.168.…` and `10.…`). Elsewhere it needs https, and the request isn't
sent; `the result` says why.

For a server that only speaks http and isn't on your network, set the
connection's **Sign in over http** to **Anywhere**. Only do that when you
know the network in between can be trusted.

A URL with no scheme gets https, or http for this computer.

### 17. When things go wrong

Every request sets `the result`. Show it, in a dialog rather than a small
field, since it's often long:

```hypertalk
on showProblem msg
  answer msg
end showProblem
```

| `the result` says | It means | What the stack does |
|---|---|---|
| empty | It worked | Nothing |
| `Connection "X" isn't set up: it needs Password` | A setting is missing | Go to the settings card |
| `Connection "X" isn't signed in` | No token, or the refresh token ran out | Sign in again (section 11 or 13) |
| `401 Unauthorized` | The server refused the credentials | Ask for the password or key again |
| `403 Forbidden` | Signed in, but not allowed | Tell the user; their account needs the right |
| `404 Not Found` | Wrong address | Check the URL setting and the path |
| `… won't sign in over plain http …` | An http server outside your network | Use https (section 16) |
| a 3xx such as `302 Found` | A signed-in request was redirected | Requests that carry credentials don't follow redirects; check the URL |
| no network, timeout | The server didn't answer | Try again; raise `the httpTimeout` for a slow one |

An OAuth request refused with 401 is retried once with a fresh token
before your script hears about it, so a 401 there really means the user
isn't allowed in any more.

### 18. What not to do

- **Don't put secrets in the stack.** Not in a saved field, a script, or
  a custom property: a stack is a file people pass around. Use the
  connection's secret settings, which are kept in memory or the secure
  store, never in the file.
- **Don't let a password field be saved.** Make it Secure Text and
  Don't Save (section 8).
- **Don't build the `Authorization` header yourself** when a type does
  it; the type keeps the secret out of your scripts and away from other
  servers.
- **Don't turn on Scripts read secrets or Sign in over http: Anywhere**
  unless the stack needs it.
- **Don't show users raw errors in a tiny field.** Use a dialog.
- **Don't ask users for a password in a chain of `ask` dialogs.** Give
  them one settings card with all the fields.

---

## Trying OAuth with a provider of your own

No public provider lets a stranger's app sign its users in, so to try
sections 11 to 13 (or the Web Ideas cards for them), run a provider on
your own computer. Keycloak is free and runs in a container:

```sh
docker run -p 8180:8080 -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin quay.io/keycloak/keycloak start-dev
```

(`podman run` works the same way.) Then, at http://localhost:8180, sign
in as admin and:

1. **Create a realm** named `ideas`. A realm is one provider: its users
   and its apps.
2. **Create a client** named `web-ideas`, the provider's record of your
   stack. Leave **Client authentication** off (a public client: an app on
   people's computers can't keep a secret). Turn on **Standard flow**
   (section 12) and **Direct access grants** (section 11). Under **Valid
   redirect URIs**, give `http://127.0.0.1/*`.
3. In the client's **Advanced** tab, set **Proof Key for Code Exchange
   Code Challenge Method** to `S256`.
4. **Create a user**, and under **Credentials** set a password, with
   **Temporary** off.

The settings for the connection:

| Setting | Value |
|---|---|
| Provider URL | `http://localhost:8180/realms/ideas` |
| Client ID | `web-ideas` |
| Scopes | `openid` |
| URL | `http://localhost:8180/realms/ideas/protocol/openid-connect` |

The URL makes the provider itself the service: `put url "/userinfo" with
connection …` answers a signed-in request with who signed in. Plain http
is fine here, since it's this computer (section 16).

For single sign-on (section 13), sign in to the realm's own account page,
http://localhost:8180/realms/ideas/account, in the same browser: the next
sign-in from the stack comes straight back without asking.

---

**Example stacks** in `examples/`: Web Ideas (a card for each section of
this guide), ICNDB (a small REST client, sections 1–4), PostCard (a small
Postman, for trying any request), Swatches (colors from a web
service, with sliders), and NASA (a card for each of NASA's public
services, with a key handed over for each request, as in section 9).
